"""Per-frame camera motion of the reference: similarity transform (dx, dy, scale, rot) between consecutive frames
via sparse optical flow + RANSAC, plus mean pixel change. Writes motion.csv (30 fps, 736x414 pixels)."""
import cv2, numpy as np, glob, csv, sys, os
fs = sorted(glob.glob(os.path.join(sys.argv[1], 'f*.png')))
prev = cv2.cvtColor(cv2.imread(fs[0]), cv2.COLOR_BGR2GRAY); rows = []
for i, f in enumerate(fs[1:], 1):
    cur = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY)
    diff = float(np.abs(cur.astype(int) - prev.astype(int)).mean())
    p0 = cv2.goodFeaturesToTrack(prev, 400, 0.01, 6); dx = dy = rot = 0; sc = 1; n = 0
    if p0 is not None and len(p0) > 8:
        p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, p0, None, winSize=(21, 21), maxLevel=3)
        g = st.ravel() == 1
        if g.sum() > 8:
            M, inl = cv2.estimateAffinePartial2D(p0[g], p1[g], method=cv2.RANSAC, ransacReprojThreshold=2)
            if M is not None:
                sc = float(np.hypot(M[0, 0], M[1, 0])); rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                # translation of the frame centre
                c = np.array([368, 207, 1.0]); d = M @ c - c[:2]; dx, dy = float(d[0]), float(d[1]); n = int(inl.sum())
    rows.append([i, round(i / 30, 3), round(dx, 2), round(dy, 2), round(sc, 4), round(rot, 3), n, round(diff, 2)])
    prev = cur
with open('motion.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['frame', 't', 'dx', 'dy', 'scale', 'rot', 'inliers', 'diff']); w.writerows(rows)
print(len(rows))
