"""v27: the user - face close-ups must be clean and sharp, not a crop of the wide frame. The relatives are drawn
straight into the close-up from the rig sprites upscaled 4x (rig_hr/, Swin2SR), transform G = Zs . ref2stab;
the room and Istok come from the v6 frame (Lanczos), his matte (am2 + BiRefNet + shoulders) warped the same way.
Writes cuhi.mp4 for the grandpa + aunt close-ups (frames J(95.9) .. J(98.5)-1)."""
import os, json, numpy as np, cv2, subprocess, math
HIRES = True
src = open("family5.py").read().split('if __name__ == "__main__":')[0]
old = "one = pp + one * (1 - pp[..., 3:4] / 255)"; assert old in src
src = src.replace(old, "one = pp if HIRES else " + old[6:])
old2 = "fr *= (cv2.GaussianBlur(allow, (0, 0), 0.8) * vis)[..., None]"; assert old2 in src
src = src.replace(old2, "fr *= cv2.warpAffine(cv2.GaussianBlur(allow, (0, 0), 0.8) * vis, G[:2], (W, H))[..., None]")   # the band is in ref coords
exec(src)
SR = 4
for f in os.listdir("rig_hr"):
    if f.endswith(".png"): SPR[f[:-4]] = load("rig_hr/" + f)
D = np.array([[1 / SR, 0, 0.5 / SR - 0.5], [0, 1 / SR, 0.5 / SR - 0.5], [0, 0, 1]])
G = np.eye(3)
def blit(dst, spr, M, alpha=1.0):          # sprite (4x) -> close-up output, one resampling
    M = (G @ np.vstack([M, [0, 0, 1]]) @ D)[:2]
    h, w = spr.shape[:2]
    c = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], np.float64)
    x0, y0 = int(math.floor(c[0].min())) - 2, int(math.floor(c[1].min())) - 2
    x1, y1 = int(math.ceil(c[0].max())) + 2, int(math.ceil(c[1].max())) + 2
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H: return
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    Mr = M.copy(); Mr[0, 2] -= xa; Mr[1, 2] -= ya
    roi = cv2.warpAffine(spr, Mr, (xb - xa, yb - ya), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    roi[..., 3] = np.clip(roi[..., 3], 0, 255); roi[..., :3] = np.clip(roi[..., :3], 0, roi[..., 3:4])
    over(dst, roi * alpha, xa, ya)
REF = dict(OCC=OCC, OCC_P=OCC_P, SHADE=SHADE, OCC_FRONT=OCC_FRONT, DOORWAY=DOORWAY)
PHONE = (1112.0, 400.0)
def head_frame(who, t):
    n = int(round(t * FPS)); M = np.array(ST[str(n)]["ref2stab"])
    pos, *_ = feet_at(who, t); b = to_img((pos[-1] + pos[1]) / 2)
    p = np.array([b[0], b[1] - PEOPLE[who]["hm"] * ppm(b[1]) * 0.88])
    return M @ np.array([p[0], p[1], 1])
J = lambda s: round(s * FPS)
Z = float(os.environ.get("Z", 3.3)); DY = float(os.environ.get("DY", 70))
FIX = (966.0, 353.0)   # v29: the user's crop - the whole family behind the desk, kids' heads at the bottom (stab coords)
CU = [(94.5, 97.5, None, 2.09, 0, 0),             # v29: no face close-ups; this medium shot twice, 3 s each
      (99.9, 102.9, None, 2.09, 0, 0),
      (102.9, 103.4, ["girl", "kid"], 2.6, 30, 0),
      (112.5, 115.5, None, 2.09, 0, 0)]             # v30: the third time - the hug and "everyone" # kids' arms up, 0.5 s
cent = {}
for t0, t1, who, z, dy, dx in CU:
    if who is None: cent[(t0, t1)] = FIX; continue
    pts = np.array([[head_frame(w, t) for w in who] for t in np.linspace(t0, t1 - 0.04, 6)])
    cent[(t0, t1)] = (pts[..., 0].mean() + dx, pts[..., 1].mean() + dy)
def zs_of(n):
    for t0, t1, who, z, dy, dx in CU:
        if J(t0) <= n < J(t1):
            u = (n - J(t0)) / max(1, J(t1) - J(t0)); zz = z * (1 + 0.03 * u)
            cx, cy = cent[(t0, t1)]; w, h = W / zz, H / zz
            x0 = min(max(0, cx - w / 2), W - w); y0 = min(max(0, cy - h / 2), H - h)
            return np.array([[zz, 0, -x0 * zz], [0, zz, -y0 * zz], [0, 0, 1]])
def istok_alpha(n, base):
    al = cv2.imread(f"am2/{n - 2580 + 1:04d}.png", 0).astype(np.float32) / 255
    al = np.maximum(al, cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))))
    br = bref_at(n)
    if br is not None: al = np.maximum(al, br)
    if n in SHL:
        sm = np.zeros((H, W), np.uint8); (lx, ly), (rx, ry) = SHL[n]; sw_ = abs(lx - rx); mx_ = (lx + rx) / 2
        for x_, y_ in ((lx, ly), (rx, ry)):
            o_ = 1 if x_ > mx_ else -1
            cv2.ellipse(sm, (int(x_ + o_ * 0.03 * sw_), int(y_ + 0.01 * sw_)), (int(0.17 * sw_), int(0.15 * sw_)), 0, 0, 360, 1, -1)
        cv2.fillPoly(sm, [np.int32([(lx, ly - 0.12 * sw_), (rx, ry - 0.12 * sw_), (rx, ry + 0.9 * sw_), (lx, ly + 0.9 * sw_)])], 1)
        al = np.maximum(al, cv2.GaussianBlur(sm.astype(np.float32), (0, 0), 1.0))
    return al
def hug_keep(n, base, al):
    M = np.float32(ST[str(n)]["ref2stab"]); keep = np.ones((H, W), np.float32)
    ycc = cv2.cvtColor(base, cv2.COLOR_BGR2YCrCb)
    skin = (cv2.inRange(ycc, (40, 138, 80), (255, 180, 128)) > 0) & (al > 0.5)
    nl, lab, stt, _ = cv2.connectedComponentsWithStats(skin.astype(np.uint8))
    hx, htop = ihead(n / FPS); hp = cv2.transform(np.float32([[[hx, htop + 60]]]), M)[0, 0]
    face = lab[min(H - 1, int(hp[1])), min(W - 1, int(hp[0]))]
    hands = np.zeros((H, W), np.float32); sc = float(np.hypot(M[0, 0], M[1, 0]))
    for i in range(1, nl):
        if i == face or stt[i, 4] < 900: continue
        cxx, cyy = stt[i, 0] + stt[i, 2] / 2, stt[i, 1] + stt[i, 3] / 2
        if abs(cxx - hp[0]) < 75 * sc and cyy < hp[1] + 110 * sc: continue
        hands[lab == i] = 1
    hands = cv2.GaussianBlur(cv2.morphologyEx(hands, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), (0, 0), 1.2)
    if n in SHL:
        (lx, ly), (rx, ry) = SHL[n]; sw_ = abs(lx - rx); xs_ = np.arange(W, dtype=np.float32)
        yl = np.interp(xs_, sorted([lx, rx]), [ly, ry] if lx < rx else [ry, ly])
        below = (YY > (yl + 0.10 * sw_)[None, :]).astype(np.float32)
        keep *= 1 - below * (al > 0.5)
    fh = cv2.imread(f"am2h/{n - 2580 + 1:04d}.png", 0).astype(np.float32) / 255
    hz = cv2.dilate((fh > 0.3).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))).astype(np.float32)
    fh = np.maximum(cv2.dilate(fh, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), np.clip(al * 1.6 - 0.2, 0, 1) * hz)
    hands = np.maximum(hands, cv2.GaussianBlur(fh, (0, 0), 1.2))
    return keep * (1 - hands)
def render(n, base):
    global G
    Zs = zs_of(n); Mst = np.vstack([np.array(ST[str(n)]["ref2stab"]), [0, 0, 1]]); G = Zs @ Mst
    for k, v in REF.items(): globals()[k] = cv2.warpAffine(v, G[:2], (W, H), flags=cv2.INTER_LINEAR)
    back, front, kids = frame_layers(n)
    al = cv2.warpAffine(istok_alpha(n, base), Zs[:2], (W, H), flags=cv2.INTER_LINEAR)
    bg = cv2.warpAffine(base, Zs[:2], (W, H), flags=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(bg, (0, 0), 2.2); bg = cv2.addWeighted(bg, 1.35, bl, -0.35, 0)
    back *= (1 - al)[..., None]
    if front[..., 3].max() > 0: front *= cv2.warpAffine(hug_keep(n, base, istok_alpha(n, base)), Zs[:2], (W, H), flags=cv2.INTER_LINEAR)[..., None]
    out = bg.astype(np.float32)
    for L in (back, front, kids): out = L[..., :3] + out * (1 - L[..., 3:4] / 255)
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    cap = cv2.VideoCapture("../../Distance_edit_v6.mp4")
    if os.environ.get("MOCK"):
        cmp_src = cv2.VideoCapture(os.environ.get("CMP", "fam17.mp4"))
        for t in [float(x) for x in os.environ["MOCK"].split(",")]:
            n = int(round(t * FPS)); cap.set(1, n); base = cap.read()[1]
            o = render(n, base)
            cmp_src.set(1, n - 2511); f = cmp_src.read()[1]
            old_ = cv2.warpAffine(f, zs_of(n)[:2], (W, H), flags=cv2.INTER_LANCZOS4)
            bl = cv2.GaussianBlur(old_, (0, 0), 2.2); old_ = cv2.addWeighted(old_, 1.45, bl, -0.45, 0)
            cv2.imwrite(f"review/cuhi_{t:.2f}.jpg", o, [cv2.IMWRITE_JPEG_QUALITY, 92])
            cv2.imwrite(f"review/cuold_{t:.2f}.jpg", old_, [cv2.IMWRITE_JPEG_QUALITY, 92]); print("mock", t, flush=True)
    else:
        for k, (t0, t1, *_r) in enumerate(CU):
            A, B = J(t0), J(t1) - 1; cap.set(1, A)
            ff = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
                                   "-i", "-", "-c:v", "h264_videotoolbox", "-q:v", "85", "-pix_fmt", "yuv420p", f"cuhi_{k}.mp4"], stdin=subprocess.PIPE)
            for n in range(A, B + 1): ff.stdin.write(render(n, cap.read()[1]).tobytes())
            ff.stdin.close(); ff.wait(); print("cuhi", k, A, B, flush=True)
        print("cuhi done")
