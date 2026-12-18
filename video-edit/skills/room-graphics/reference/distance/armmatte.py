"""v18: Istok's matte = person mask + an animated matte of his arms and hands drawn from MediaPipe landmarks, frame
by frame (hands.json). The vase / bonsai are never him unless his arm is there. Writes am2/NNNN.png (frame coords)."""
import cv2, numpy as np, json
W, H = 1920, 1080
D = {int(k): v for k, v in json.load(open("hands.json")).items()}
ST = json.load(open("track.json"))
def poly(pts): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(pts)], 1); return m
BELOW = np.zeros((H, W), np.uint8); BELOW[618:, :] = 1          # under the desk's front edge (ref): never Istok's matte, the desk covers it
BGFIX = poly([(812, 343), (853, 343), (853, 403), (812, 403)]) | poly([(852, 278), (936, 278), (936, 394), (852, 394)])
N = sorted(D)
# hands assigned to sides by the nearest pose wrist; gaps of <= 4 frames interpolated
side = {"r": {}, "l": {}}
for n in N:
    v = D[n]
    for hnd in v["hands"]:
        w0 = np.array(hnd[0])
        dr = np.hypot(*(w0 - np.array(v["rw"][:2]))) if "rw" in v else 1e9
        dl = np.hypot(*(w0 - np.array(v["lw"][:2]))) if "lw" in v else 1e9
        s = "r" if dr <= dl else "l"
        if n not in side[s]: side[s][n] = np.array(hnd)
for s in "rl":
    ks = sorted(side[s])
    for a, b in zip(ks, ks[1:]):
        if 1 < b - a <= 12:
            for n in range(a + 1, b):
                u = (n - a) / (b - a); side[s][n] = side[s][a] * (1 - u) + side[s][b] * u
for s_ in "rl":
    ks = sorted(side[s_])
    for a in ks:
        for d_ in (1, 2, 3):
            if a + d_ not in side[s_] and a + d_ in D: side[s_][a + d_] = side[s_][a]
            else: break
def J(v, k): return np.array(v[k][:2]) if k in v else None
pw_last = {"r": 40.0, "l": 40.0}
SHOTS = json.load(open("shots.json"))
def shot_of(n):
    for a, b in SHOTS:
        if a <= n <= b: return a, b
    return n, n
SM = {}
for n in N:
    a, b = shot_of(n); acc = {"ls": [], "rs": []}
    for m in range(max(a, n - 2), min(b, n + 2) + 1):
        for k in acc:
            if m in D and k in D[m]: acc[k].append(D[m][k][:2])
    SM[n] = {k: np.median(np.array(v), 0) for k, v in acc.items() if v}
CMRAW = {}
def cm_raw(n):
    if n not in CMRAW: CMRAW[n] = cv2.imread(f"cm/{n - 2580 + 1:04d}.png", 0)
    return CMRAW[n]
last_good = None
PLATE = cv2.imread("cleanplate.png"); PCONF = cv2.imread("plate_conf.png", 0)
import os; os.makedirs("am2h", exist_ok=True)
FR = cv2.VideoCapture("../../Distance_edit_v6.mp4"); FR.set(1, N[0])
FINGERS = [[0, 1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16], [17, 18, 19, 20]]
for n in N:
    v = D[n]; arm = np.zeros((H, W), np.uint8); fore = np.zeros((H, W), np.uint8)
    for s in "rl":
        hnd = side[s].get(n); sh, el, wr = J(v, s + "s"), J(v, s + "e"), J(v, s + "w")
        if hnd is not None:
            pw = float(np.hypot(*(hnd[5] - hnd[17]))); pw = max(18.0, min(70.0, pw)); pw_last[s] = pw
            hm = np.zeros((H, W), np.uint8)
            cv2.fillConvexPoly(hm, np.int32(cv2.convexHull(np.float32(hnd[[0, 1, 2, 5, 9, 13, 17]]))), 1)
            for f in FINGERS:
                for i in range(len(f) - 1):
                    cv2.line(hm, tuple(np.int32(hnd[f[i]])), tuple(np.int32(hnd[f[i + 1]])), 1, max(3, int(pw * 0.30)))
            for i in (4, 8, 12, 16, 20): cv2.circle(hm, tuple(np.int32(hnd[i])), max(2, int(pw * 0.15)), 1, -1)
            arm |= hm; fore |= hm; wr = hnd[0]
        pw = pw_last[s]
        sw = abs(v["ls"][0] - v["rs"][0]) if ("ls" in v and "rs" in v) else 110
        vis_ok = s + "e" in v and v[s + "e"][2] > 0.5
        if el is not None and (not vis_ok or wr is None or np.hypot(*(wr - el)) > 1.1 * sw or (sh is not None and np.hypot(*(el - sh)) > 1.1 * sw)): el = None
        if wr is not None and el is not None:
            cv2.line(arm, tuple(np.int32(wr)), tuple(np.int32(el)), 1, int(pw * 1.05)); cv2.line(fore, tuple(np.int32(wr)), tuple(np.int32(el)), 1, int(pw * 1.05))
            if sh is not None: cv2.line(arm, tuple(np.int32(el)), tuple(np.int32(sh)), 1, int(pw * 1.25))
            cv2.circle(arm, tuple(np.int32(el)), int(pw * 0.6), 1, -1)
    a_, b_ = shot_of(n)
    st_ = [cm_raw(m) for m in (n - 1, n, n + 1) if a_ <= m <= b_ and 2580 <= m <= 3588]
    c = np.median(np.stack(st_), 0).astype(np.uint8) if len(st_) == 3 else cm_raw(n)
    for k_ in [k_ for k_ in CMRAW if k_ < n - 2]: del CMRAW[k_]
    ys_, xs_ = np.nonzero(c > 128)
    mx_ = (v["ls"][0] + v["rs"][0]) / 2 if ("ls" in v and "rs" in v) else xs_.mean()
    if len(xs_) == 0 or abs(xs_.mean() - mx_) > 120 or ys_.mean() > 560:      # segmentation grabbed the person on the phone screen
        c = last_good
    else: last_good = c
    M = np.float32(ST[str(n)]["ref2stab"]); bg = cv2.warpAffine(BGFIX.astype(np.float32), M, (W, H)) > 0.5
    head = np.zeros((H, W), np.uint8)
    if "ls" in v and "rs" in v:
        sw = abs(v["ls"][0] - v["rs"][0]); mx = (v["ls"][0] + v["rs"][0]) / 2; sy = (v["ls"][1] + v["rs"][1]) / 2
        cv2.ellipse(head, (int(mx), int(sy - 0.95 * sw)), (int(0.42 * sw), int(0.85 * sw)), 0, 0, 360, 1, -1)
    below = cv2.warpAffine(BELOW.astype(np.float32), M, (W, H)) > 0.5
    cm_ = (c > 128) & (~bg | (head > 0)) & ~below
    body = np.zeros((H, W), np.uint8)
    if "ls" in SM[n] and "rs" in SM[n]:
        L_, R_ = SM[n]["ls"], SM[n]["rs"]; sw_ = abs(L_[0] - R_[0]); r_ = int(0.13 * sw_)
        cv2.line(body, tuple(np.int32(L_)), tuple(np.int32(R_)), 1, 2 * r_)
        for P_ in (L_, R_): cv2.circle(body, tuple(np.int32(P_)), int(0.15 * sw_), 1, -1)
        d_ = 1.4 * sw_; o_ = 0.10 * sw_
        cv2.fillPoly(body, [np.int32([(R_[0] - o_, R_[1]), (L_[0] + o_, L_[1]), (L_[0] + o_ * 0.6, L_[1] + d_), (R_[0] - o_ * 0.6, R_[1] + d_)])], 1)
        mx2 = (L_[0] + R_[0]) / 2; my2 = (L_[1] + R_[1]) / 2
        cv2.rectangle(body, (int(mx2 - 0.17 * sw_), int(my2 - 0.45 * sw_)), (int(mx2 + 0.17 * sw_), int(my2)), 1, -1)   # neck
    body &= ~below.astype(np.uint8)
    # the drawn shapes are a little wider than his real arm: outside his person mask keep only pixels that are not the
    # empty room (differ from the clean plate) or are skin - no room-coloured rim over a relative (v18 review B3/B4)
    fr_ = FR.read()[1]
    pl = cv2.warpAffine(PLATE, M, (W, H)); cf = cv2.warpAffine(PCONF, M, (W, H)) > 128
    dif = np.abs(fr_.astype(np.int16) - pl.astype(np.int16)).max(2) > 24
    sk = cv2.inRange(cv2.cvtColor(fr_, cv2.COLOR_BGR2YCrCb), (40, 136, 78), (255, 182, 130)) > 0
    real = (dif | sk | ~cf)
    real = cv2.morphologyEx(real.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0
    drawn = (arm > 0) | (body > 0)
    K9 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    core = cv2.erode(drawn.astype(np.uint8), K9) > 0                    # v20: the inside of his drawn body is always him
    al = cm_ | core | (drawn & real)                                    # the room test only on the thin outer rim
    fcore = cv2.erode((fore > 0).astype(np.uint8), K9) > 0
    cv2.imwrite(f"am2h/{n - 2580 + 1:04d}.png", ((fcore | ((fore > 0) & real)) * 255).astype(np.uint8))
    al = cv2.morphologyEx(al.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    out = cv2.GaussianBlur(al.astype(np.float32) * 255, (0, 0), 1.0)
    cv2.imwrite(f"am2/{n - 2580 + 1:04d}.png", out.astype(np.uint8))
print("am2 done", len(N))
