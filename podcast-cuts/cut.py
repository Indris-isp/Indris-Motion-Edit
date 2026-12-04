#!/usr/bin/env python3
"""Raw-cut renderer for vertical podcast shorts from a locked-off wide shot.

Turns one static 16:9 camera into a virtual multicam:
  * speaker singles (medium + tight) cropped 9:16 from the wide shot
  * a stacked split-screen (host on top, guests below) for reactions
  * a slow push-in on every shot, and auto zoom-flips on jump cuts
  * dead air removed, every audio cut snapped to the quietest nearby point
    and given a short crossfade so splices don't click
All crops stay above the source's burned-in subtitle band.

usage: cut.py SOURCE.mp4 TRANSCRIPT.json OUT.mp4 [--edl edl.json]
"""
import json, subprocess, sys, wave, os, tempfile
import numpy as np
import cv2

FPS = 24
OW, OH = 1080, 1920
SRC_W, SRC_H = 1920, 1080
SUB_TOP = 862          # burned-in subtitles start ~y=875 in the source; stay above
PUSH = 0.035           # slow push-in per shot (3.5%)
GAP_MAX = 0.32         # pauses longer than this inside a segment are cut out

# Face anchors measured on the source wide shot (1920x1080).
FACES = {
    'host': (300, 490),
    'vlad': (1425, 462),
    'anna': (1640, 505),
}
# look: where the face sits horizontally in frame (0.5 = centre). People look
# across the table, so leave lead room in the direction they face.
SINGLES = {
    'host': dict(look=0.42),
    'vlad': dict(look=0.55),
    'anna': dict(look=0.52),
}
HEIGHTS = {'m': 760, 't': 600}   # crop height in source px for medium / tight


def clamp_box(cx, cy, w, h):
    x0 = min(max(cx - w / 2, 0), SRC_W - w)
    y0 = min(max(cy - h / 2, 0), SUB_TOP - h)
    return x0, y0


def single_box(person, size, z):
    fx, fy = FACES[person]
    h = HEIGHTS[size] / z
    w = h * OW / OH
    cx = fx + (0.5 - SINGLES[person]['look']) * w
    cy = fy + (0.5 - 0.37) * h          # eyes ~37% from the top
    x0, y0 = clamp_box(cx, cy, w, h)
    return x0, y0, w, h


PANEL_H = (OH - 6) // 2                  # two stacked panels + 6px divider
PANEL_AR = OW / PANEL_H


def panel_box(which, z):
    if which == 'top':                   # host
        h = 540 / z; fx, fy = FACES['host']; cx = fx + 0.10 * h * PANEL_AR
    else:                                # both guests
        h = 568 / z; fx = (FACES['vlad'][0] + FACES['anna'][0]) / 2
        fy = (FACES['vlad'][1] + FACES['anna'][1]) / 2; cx = fx
    w = h * PANEL_AR
    cy = fy + 0.10 * h
    x0, y0 = clamp_box(cx, cy, w, h)
    return x0, y0, w, h


def warp(frame, box, ow, oh):
    x0, y0, w, h = box
    sx, sy = ow / w, oh / h
    M = np.float32([[sx, 0, -x0 * sx], [0, sy, -y0 * sy]])
    out = cv2.warpAffine(frame, M, (ow, oh), flags=cv2.INTER_LANCZOS4,
                         borderMode=cv2.BORDER_REPLICATE)
    # light sharpening to offset the upscale
    blur = cv2.GaussianBlur(out, (0, 0), 1.6)
    return cv2.addWeighted(out, 1.35, blur, -0.35, 0)


def render_frame(frame, shot, z):
    if shot == 'split':
        top = warp(frame, panel_box('top', z), OW, PANEL_H)
        bot = warp(frame, panel_box('bot', z), OW, PANEL_H)
        canvas = np.full((OH, OW, 3), 12, np.uint8)
        canvas[:PANEL_H] = top
        canvas[OH - PANEL_H:] = bot
        return canvas
    person, size = shot.split('_')
    return warp(frame, single_box(person, size, z), OW, OH)


# ---------------------------------------------------------------- audio utils
def load_mono16k(src):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-ac', '1',
                          '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def snap(a, t, win=0.07):
    """Move t to the quietest 10 ms within +-win seconds."""
    best, bt = 1e9, t
    for k in range(-int(win * 100), int(win * 100) + 1):
        tt = t + k / 100
        s = a[int(tt * 16000):int((tt + 0.01) * 16000)]
        e = float((s ** 2).mean()) if len(s) else 1e9
        if e < best:
            best, bt = e, tt
    return bt


def build_pieces(edl, words, a):
    pieces = []
    cover_cursor = {}   # cover group -> next source frame for the cover video
    for seg in edl:
        A, B, shots = seg['in'], seg['out'], seg['shots']
        # split segment on long pauses
        ws = [w for w in words if w['s'] >= A - 0.05 and w['e'] <= B + 0.05]
        ranges, cur = [], A
        for w1, w2 in zip(ws, ws[1:]):
            if w2['s'] - w1['e'] > GAP_MAX:
                ranges.append((cur, w1['e'] + 0.08)); cur = w2['s'] - 0.06
        ranges.append((cur, B))
        do_snap = seg.get('snap', True)
        for i, (a0, b0) in enumerate(ranges):
            if do_snap:
                a0 = snap(a, a0 - 0.02)
                b0 = snap(a, b0 + 0.04)
            f0, f1 = int(np.floor(a0 * FPS)), int(np.ceil(b0 * FPS))
            mute_at = None
            if seg.get('tail') and i == len(ranges) - 1:
                # hold the picture a beat after the last word; audio fades out
                mute_at = f1; f1 += int(round(seg['tail'] * FPS))
            # split further at shot changes (audio stays continuous there)
            # (a shot change within 6 frames of a cut moves onto the cut: no slivers)
            sf = [(int(round(t * FPS)), s) for t, s in shots]
            sf = [(f0 if abs(f - f0) <= 6 else f1 if abs(f - f1) <= 6 else f, s)
                  for f, s in sf]
            cuts = sorted({f0, f1} | {f for f, _ in sf[1:] if f0 < f < f1})
            for c0, c1 in zip(cuts, cuts[1:]):
                shot = [s for f, s in sf if f <= c0] or [shots[0][1]]
                pieces.append(dict(f0=c0, f1=c1, shot=shot[-1], vf0=c0,
                                   mute_at=mute_at if c1 == f1 else None))
            cov = seg.get('cover')
            if cov:
                # audio from this segment, picture from a continuous cover shot
                g = cov.get('group', str(cov['src']))
                cur = cover_cursor.setdefault(g, int(round(cov['src'] * FPS)))
                for p in pieces[-(len(cuts) - 1):]:
                    p.update(vf0=cur, shot=cov['shot'], cover=g); cur += p['f1'] - p['f0']
                cover_cursor[g] = cur
    # contiguity + auto zoom flip on jump cuts
    for i, p in enumerate(pieces):
        prev = pieces[i - 1] if i else None
        p['contig_prev'] = bool(prev and prev['f1'] == p['f0'])
        same_cover = p.get('cover') and p.get('cover') == prev.get('cover') if prev else False
        if prev and not p['contig_prev'] and not same_cover and p['shot'] == prev['shot'] \
                and p['shot'] != 'split':
            person, size = p['shot'].split('_')
            p['shot'] = f"{person}_{'t' if size == 'm' else 'm'}"
    for i, p in enumerate(pieces):
        nxt = pieces[i + 1] if i + 1 < len(pieces) else None
        p['contig_next'] = bool(nxt and nxt['contig_prev'])
    return pieces


def main():
    src, tjson, out = sys.argv[1:4]
    edl_path = sys.argv[sys.argv.index('--edl') + 1] if '--edl' in sys.argv else \
        os.path.join(os.path.dirname(__file__), 'edl.json')
    edl = json.load(open(edl_path))
    words = [w for s in json.load(open(tjson)) for w in s['words']]
    a = load_mono16k(src)
    pieces = build_pieces(edl['segments'], words, a)

    tmp = tempfile.mkdtemp()
    # ---- audio: trims + 12 ms fades on real cuts, concat, loudness-normalise
    parts, labels = [], []
    for i, p in enumerate(pieces):
        t0, d = p['f0'] / FPS, (p['f1'] - p['f0']) / FPS
        f = f"[0:a]atrim=start={t0:.5f}:duration={d:.5f},asetpts=PTS-STARTPTS"
        if not p['contig_prev']:
            f += ",afade=t=in:d=0.012"
        if p.get('mute_at'):
            m = (p['mute_at'] - p['f0']) / FPS
            f += f",afade=t=out:st={m - 0.06:.5f}:d=0.06"
        elif not p['contig_next']:
            f += f",afade=t=out:st={d - 0.012:.5f}:d=0.012"
        parts.append(f + f"[a{i}]"); labels.append(f"[a{i}]")
    fc = ";".join(parts) + ";" + "".join(labels) + \
        f"concat=n={len(pieces)}:v=0:a=1,highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=9[aout]"
    wav = os.path.join(tmp, 'a.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', fc,
                    '-map', '[aout]', '-ar', '48000', '-ac', '2', wav], check=True)

    # ---- video
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo',
                            '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS),
                            '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                            '-shortest', '-movflags', '+faststart', out],
                           stdin=subprocess.PIPE)
    fsz = SRC_W * SRC_H * 3
    log = []
    t_out = 0.0
    for p in pieces:
        n = p['f1'] - p['f0']
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{p['vf0'] / FPS:.5f}",
                                '-i', src, '-frames:v', str(n), '-f', 'rawvideo',
                                '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        for k in range(n):
            buf = dec.stdout.read(fsz)
            if len(buf) < fsz:
                break
            frame = np.frombuffer(buf, np.uint8).reshape(SRC_H, SRC_W, 3)
            z = 1 + PUSH * k / max(n - 1, 1)
            enc.stdin.write(render_frame(frame, p['shot'], z).tobytes())
        dec.stdout.close(); dec.wait()
        vid = f"  (picture from {p['vf0'] / FPS:.2f})" if p['vf0'] != p['f0'] else ''
        log.append(f"{t_out:6.2f}s  src {p['f0'] / FPS:8.2f}-{p['f1'] / FPS:8.2f}  {p['shot']}{vid}")
        t_out += n / FPS
    enc.stdin.close(); enc.wait()
    print("\n".join(log))
    print(f"total {t_out:.2f}s, {len(pieces)} pieces")


if __name__ == '__main__':
    main()
