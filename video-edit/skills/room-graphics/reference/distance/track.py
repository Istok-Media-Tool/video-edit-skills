"""Distance v10b: NO warping of the picture. Per shot one ref->frame similarity (median of align_ext over the shot),
plus the small per-frame drift measured with phase correlation on the room (door/wall, upper right) against the
shot's middle frame, lightly smoothed. Writes track.json in the stab.json format (ref2stab = ref -> v6 frame)."""
import cv2, numpy as np, json
S0, S1, FPS = 2511, 3588, 30
al = {int(k): np.array(v, np.float64) for k, v in json.load(open("align_ext.json")).items()}
J = [S0] + [round(float(l.split()[0]) * FPS) for l in open("../joins.txt") if S0 < round(float(l.split()[0]) * FPS) <= S1] + [S1 + 1]
c = cv2.VideoCapture("../../Distance_edit_v6.mp4"); c.set(1, S0)
G = {n: cv2.cvtColor(c.read()[1], cv2.COLOR_BGR2GRAY).astype(np.float32) for n in range(S0, S1 + 1)}
win = cv2.createHanningWindow((800, 460), cv2.CV_32F)
out = {}
for a, b in zip(J[:-1], J[1:]):
    M = np.median(np.stack([al[n] for n in range(a, b)]), 0)
    m = (a + b) // 2; R = G[m][40:500, 1100:1900]
    d = np.array([cv2.phaseCorrelate(R, G[n][40:500, 1100:1900], win)[0] for n in range(a, b)])
    ds = np.array([d[max(0, i - 2):i + 3].mean(0) for i in range(len(d))])
    # anchor: the shot median transform corresponds to the shot's average position
    ds -= ds.mean(0)
    for i, n in enumerate(range(a, b)):
        A = M.copy(); A[:, 2] += ds[i]; out[n] = {"ref2stab": A.tolist()}
    print(f"{a/FPS:6.2f}-{b/FPS:6.2f} drift range x {np.ptp(d[:,0]):.1f} y {np.ptp(d[:,1]):.1f}px")
json.dump(out, open("track.json", "w"))
