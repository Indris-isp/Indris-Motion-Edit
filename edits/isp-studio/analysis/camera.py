"""Cumulative camera path of the reference per segment, from motion.csv. Outlier frames (few inliers / cuts) are
interpolated, then each channel is smoothed (5-frame moving average) and composed into a 2x3 matrix per frame.
Writes ../video/cam.js: window.CAM[seg] = {t0, m:[[scale, rot deg, centre dx, centre dy] per frame]} in 1920x1080 pixels."""
import csv, json, numpy as np
R = list(csv.DictReader(open('motion.csv'))); K = 1920 / 736
f = np.array([int(r['frame']) for r in R]); ls = np.log([float(r['scale']) for r in R]); rot = np.radians([float(r['rot']) for r in R])
dx = np.array([float(r['dx']) for r in R]); dy = np.array([float(r['dy']) for r in R]); n = np.array([int(r['inliers']) for r in R]); df = np.array([float(r['diff']) for r in R])
SEG = {'b1': (0.03, 2.87), 'b2': (2.93, 4.83), 'b3': (4.87, 6.43), 'b4': (6.47, 8.77), 'b5a': (8.8, 10.0), 'b5b': (10.03, 18.27), 'b8a': (18.3, 18.77),
       'b8b': (18.8, 20.1), 'b9': (20.13, 22.93), 'b10': (22.97, 25.87), 'b11': (25.9, 27.57), 'b12': (27.6, 28.67), 'b13': (28.7, 30.37),
       'b14': (30.4, 32.17), 'b15a': (32.2, 33.83), 'b15b': (33.87, 36.5), 'b16': (36.53, 37.57), 'b17': (37.6, 38.93), 'b18': (38.97, 41.13)}
out = {}
for k, (a, b) in SEG.items():
    i0, i1 = int(round(a * 30)), int(round(b * 30))      # frame numbers; motion row j describes frame j-1 -> j
    idx = [j for j in range(len(R)) if i0 < f[j] <= i1]
    ch = [ls[idx].copy(), rot[idx].copy(), dx[idx].copy(), dy[idx].copy()]
    bad = (n[idx] < 12) | (df[idx] > 40)
    good = ~bad
    for c in ch:
        if good.sum() >= 2: c[bad] = np.interp(np.where(bad)[0], np.where(good)[0], c[good])
        else: c[:] = 0
        if len(c) >= 5: c[:] = np.convolve(np.pad(c, 2, mode='edge'), np.ones(5) / 5, 'valid')
    M = np.eye(3); mats = [[1, 0, 0, 0]]
    cx, cy = 368, 207
    for s_, r_, x_, y_ in zip(*ch):
        s = np.exp(s_); A = np.array([[s * np.cos(r_), -s * np.sin(r_)], [s * np.sin(r_), s * np.cos(r_)]])
        t = np.array([cx + x_, cy + y_]) - A @ np.array([cx, cy])      # maps centre to centre + (dx, dy)
        Mi = np.eye(3); Mi[:2, :2] = A; Mi[:2, 2] = t; M = Mi @ M
        c = M @ np.array([cx, cy, 1.0]); mats.append([round(float(np.hypot(M[0, 0], M[1, 0])), 5), round(float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), 3), round(float((c[0] - cx) * K), 2), round(float((c[1] - cy) * K), 2)])
    out[k] = {'t0': round(i0 / 30, 4), 'm': mats}
    end = mats[-1]; print(f"{k:5s} {a:6.2f}-{b:6.2f} frames {len(mats):3d}  end s {end[0]:.3f} rot {end[1]:7.2f} dx {end[2]:8.1f} dy {end[3]:8.1f}")
open('../video/cam.js', 'w').write('window.CAM=' + json.dumps(out, separators=(',', ':')) + ';\n')
