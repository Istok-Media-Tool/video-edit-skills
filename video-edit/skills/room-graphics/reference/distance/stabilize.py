"""Distance v10 step 1: lock the handheld shot 83.70-119.63 s (frames 2511..3588).
Each shot (between the joins of the cut) gets ONE fixed framing = median of its per-frame ref->frame similarity;
every frame is warped onto it, with the smallest zoom (per shot, about the centre) that hides the edges.
Base = v2 (same picture as v6 without the 105-112 s label); the label + its scrim are put back from v6 in screen space.
Writes align_ext.json, stab.json (per frame: ref->stabilized frame matrix, zoom) and stab.mp4 (VT q85, 1078 frames)."""
import cv2, numpy as np, json, subprocess, os
FPS, W, H = 30, 1920, 1080
S0, S1 = 2511, 3588
V6, V2 = "../../Distance_edit_v6.mp4", "../../Distance_edit_v2.mp4"
# 1. per-frame alignment (extend align.json back to the shot start 83.70)
al = {int(k): np.array(v[0], np.float64) for k, v in json.load(open("align.json")).items()}
if not os.path.exists("align_ext.json"):
    cap = cv2.VideoCapture(V6); cap.set(1, int(95.0 * FPS))
    ref = cv2.cvtColor(cap.read()[1], cv2.COLOR_BGR2GRAY)
    orb = cv2.ORB_create(4000); kr, dr = orb.detectAndCompute(ref, None); bf = cv2.BFMatcher(cv2.NORM_HAMMING)
    cap.set(1, S0)
    for n in range(S0, min(al)):
        g = cv2.cvtColor(cap.read()[1], cv2.COLOR_BGR2GRAY); k, d = orb.detectAndCompute(g, None)
        m = [a for a, b in bf.knnMatch(dr, d, k=2) if a.distance < 0.75 * b.distance]
        M, inl = cv2.estimateAffinePartial2D(np.float32([kr[x.queryIdx].pt for x in m]), np.float32([k[x.trainIdx].pt for x in m]),
                                             method=cv2.RANSAC, ransacReprojThreshold=2.5)
        al[n] = M; print("align", n, int(inl.sum()))
    json.dump({n: al[n].tolist() for n in sorted(al)}, open("align_ext.json", "w"))
al = {int(k): np.array(v, np.float64) for k, v in json.load(open("align_ext.json")).items()}
h3 = lambda M: np.vstack([M, [0, 0, 1]])
# 2. shots from the cut's joins
J = [round(float(l.split()[0]) * FPS) for l in open("../joins.txt") if l.strip()]
J = sorted(set([S0] + [j for j in J if S0 < j <= S1] + [S1 + 1]))
corn = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1]], float).T
def zmat(z): return np.array([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)], [0, 0, 1]])
out = {}
for a, b in zip(J[:-1], J[1:]):
    T = np.median(np.stack([al[n] for n in range(a, b)]), 0)
    Q = {n: h3(T) @ np.linalg.inv(h3(al[n])) for n in range(a, b)}          # source frame -> locked frame
    def ok(z):
        for n in range(a, b):
            c = np.linalg.inv(zmat(z) @ Q[n]) @ corn
            if c[0].min() < 0 or c[1].min() < 0 or c[0].max() > W or c[1].max() > H: return False
        return True
    lo, hi = 1.0, 1.2
    if ok(1.0): hi = 1.0
    for _ in range(30):
        mid = (lo + hi) / 2; lo, hi = (lo, mid) if ok(mid) else (mid, hi)
    z = hi + 0.003
    for n in range(a, b):
        out[n] = {"ref2stab": (zmat(z) @ h3(T))[:2].tolist(), "src2stab": (zmat(z) @ Q[n])[:2].tolist(), "zoom": z}
    print(f"shot {a/FPS:6.2f}-{b/FPS:6.2f}  zoom {z:.3f}  max shake {max(np.abs(Q[n][:2,2]).max() for n in Q):.1f}px")
json.dump(out, open("stab.json", "w"))
# 3. render
c2, c6 = cv2.VideoCapture(V2), cv2.VideoCapture(V6); c2.set(1, S0); c6.set(1, S0)
ff = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
                       "-i", "-", "-c:v", "h264_videotoolbox", "-q:v", "85", "-pix_fmt", "yuv420p", "stab.mp4"], stdin=subprocess.PIPE)
for n in range(S0, S1 + 1):
    f2 = c2.read()[1]; f6 = c6.read()[1]
    o = cv2.warpAffine(f2, np.float32(out[n]["src2stab"]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    if 104.9 * FPS <= n <= 112.0 * FPS:                                          # label + scrim, fixed on screen
        a6, a2 = f6.astype(np.float32), f2.astype(np.float32)
        d = np.abs(a6 - a2).max(2)
        reg = cv2.GaussianBlur((cv2.GaussianBlur(d, (0, 0), 12) > 3.5).astype(np.float32), (0, 0), 15)[..., None]
        g = cv2.GaussianBlur(a6, (0, 0), 8) / np.maximum(cv2.GaussianBlur(a2, (0, 0), 8), 1)
        r = a6 - a2 * g
        o = o * (1 - reg) + (o * g + r) * reg
    ff.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
    if n % 200 == 0: print("render", n, flush=True)
ff.stdin.close(); ff.wait(); print("stab.mp4 done")
