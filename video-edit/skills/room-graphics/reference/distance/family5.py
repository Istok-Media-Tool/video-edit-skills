#!/usr/bin/env python3
"""Distance v10: the watercolour family WALKS in through the door (real steps: the standing foot stays put on the floor,
knees bend, hips bob, arms swing), gathers around Istok for a family photo, squeezes in on "tight spaces";
on "aunt" the aunt hugs him, on "grandpa" grandpa hugs him, on "everyone" everyone leans in.
Works on the stabilized base (stab2.mp4 + stab.json): the room is drawn in reference coordinates and placed with each
shot's fixed ref->stabilized matrix. Istok cut out (scut/) stays in front of the people behind him; the hugging arms
go in front of him, his own hands (skin) in front of those arms.
   MOCK="88.4,93.4,113.5" python3 family5.py   -> review/mock_<t>.jpg       python3 family5.py -> fam5.mp4 (VT q85)"""
import numpy as np, cv2, json, math, os, subprocess
FPS, W, H = 30, 1920, 1080
S0, S1 = 2511, 3588
YH, CAM, F = 193.0, 1.68, 1129.0
def ppm(yf): return (yf - YH) / CAM
def to_floor(p): q = ppm(p[1]); return np.array([(p[0] - 960) / q, F / q])
def to_img(P): q = F / P[1]; return np.array([960 + P[0] * q, YH + CAM * q])
def ss(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
ref = cv2.imread("ref.png")
ST = json.load(open("track.json"))
CA = 2580
def cutout(n):
    p = f"cm/{n - CA + 1:04d}.png"
    return cv2.imread(p, 0) if n >= CA and os.path.exists(p) else np.zeros((H, W), np.uint8)

# ---------- occluders (ref coords, as v8/v9) ----------
src = open("family3.py").read()
exec(src.split("# ---------- occluders in the reference frame (as v8) ----------")[1].split("# ---------- the family ----------")[0])

# v13: the tripod phone along its real outline (no rectangle of wall around it)
def rrect(x0, y0, x1, y1, r):
    m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 1, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 1, -1)
    for cx_, cy_ in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(m, (cx_, cy_), r, 1, -1)
    return m
dphone = np.zeros((H, W), np.uint8); box = (slice(428, 600), slice(1000, 1105))
dphone[box] = (hsv[box][..., 2] < 95).astype(np.uint8)
dphone = cv2.morphologyEx(dphone, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
dphone = dphone | rrect(1045, 351, 1085, 430, 6) | rrect(1039, 391, 1091, 406, 3) | poly([(1050, 428), (1079, 428), (1079, 446), (1050, 446)]) \
    | rrect(1061, 443, 1080, 462, 8)
# v24: the desk top's right end follows its real diagonal edge, so the armchair and the black dog behind it are NOT occluders
desk = poly([(567, 497), (1244, 505), (1249, 521), (1337, 596), (1341, 613), (561, 613)])
istok_legs = poly([(847, 600), (1043, 600), (1043, 700), (1066, 700), (1070, 795), (840, 795)])   # his legs + chair under the desk (floor visible right of his right knee)
OCC = cv2.GaussianBlur(np.maximum.reduce([desk, leg, laptop, dphone, glass, bigphone, istok_legs]).astype(np.float32), (0, 0), 0.8)
SOFA = cv2.GaussianBlur(poly([(1476, 758), (1705, 752), (1800, 585), (1920, 560), (1920, 1080), (1690, 1080), (1478, 885)]).astype(np.float32), (0, 0), 1.5)
def wall_y(x): return 700 + (x - 1556) * 0.42           # floor line of the right wall (the doorway's wall)
_xx = np.mgrid[0:H, 0:W][1].astype(np.float32); _yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
DOORWAY = ((_xx >= 1559) & (_xx < 1690 + (760 - _yy) * 0.26)).astype(np.float32)      # right edge = the real slanted white jamb
DOORWAY = cv2.GaussianBlur(DOORWAY, (0, 0), 1.0)
SIDEBOARD = poly([(772, 386), (890, 386), (890, 525), (772, 525)]).astype(np.float32)
PLATE = cv2.imread("cleanplate.png"); PCONF = cv2.imread("plate_conf.png", 0)
BGFIX = poly([(812, 343), (853, 343), (853, 403), (812, 403)]) | poly([(852, 278), (936, 278), (936, 394), (852, 394)])   # vase + bonsai: never part of Istok

# ---------- rig sprites ----------
RIG = json.load(open("rig/rig.json"))
def load(p):
    a = cv2.imread(p, -1).astype(np.float32)
    a[..., 3] = np.clip((a[..., 3] - 25) * 255 / (175 - 25), 0, 255)       # v20: solid bodies (the paint was ~88 % opaque: the room showed through)
    a[..., :3] *= a[..., 3:4] / 255; return a
SPR = {}
for f in os.listdir("rig"):
    if f.endswith(".png"): SPR[f[:-4]] = load("rig/" + f)

def over(dst, src_, x0, y0):
    h, w = src_.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya: return
    s = src_[ya - y0:yb - y0, xa - x0:xb - x0]; d = dst[ya:yb, xa:xb]
    d[:] = s + d * (1 - s[..., 3:4] / 255)

def blit(dst, spr, M, alpha=1.0):
    h, w = spr.shape[:2]
    c = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], np.float64)
    x0, y0 = int(math.floor(c[0].min())) - 1, int(math.floor(c[1].min())) - 1
    x1, y1 = int(math.ceil(c[0].max())) + 1, int(math.ceil(c[1].max())) + 1
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H: return
    Mr = M.copy(); Mr[0, 2] -= x0; Mr[1, 2] -= y0
    roi = cv2.warpAffine(spr, Mr, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    over(dst, roi * alpha, x0, y0)

def seg_M(part, A, B, k):
    """sprite pivot -> A, sprite end -> B, width scale k"""
    p, e, L = np.array(part["pivot"]), np.array(part["end"]), part["len"]
    v = np.asarray(B, float) - np.asarray(A, float); Lt = max(1e-3, np.hypot(*v)); u = v / Lt
    Ml = np.array([[u[1] * k, u[0] * Lt / L], [-u[0] * k, u[1] * Lt / L]])
    return np.hstack([Ml, (np.asarray(A) - Ml @ p)[:, None]])

def ik(J, T, a, b, bend):
    """two-bone: joint J, target T, lengths a, b; bend = unit-ish 2-vector the middle joint should go towards"""
    J, T = np.asarray(J, float), np.asarray(T, float); v = T - J; d = np.hypot(*v)
    if d < 1e-3: return J + np.array([0, a]), J + np.array([0, a + b])
    u = v / d
    if d >= a + b - 0.5: return J + u * a * d / (a + b), T
    x = (a * a - b * b + d * d) / (2 * d); h = math.sqrt(max(0.0, a * a - x * x))
    n = np.array([u[1], -u[0]]);  n = n if n @ bend >= 0 else -n
    return J + u * x + n * h, T

# ---------- Istok's head, per frame (ref coords), from the cutout ----------
INV = {n: cv2.invertAffineTransform(np.float32(ST[str(n)]["ref2stab"])) for n in range(S0, S1 + 1)}
CT = json.load(open("istok_contour.json")); CT_OFF = np.array(CT["off"], float)
if True:
    HEAD = {int(k): np.array(v) for k, v in CT["head"].items()}
else:
    raw = {}
    for n in range(S0, S1 + 1):
        a = cutout(max(n, CA))
        a = cv2.warpAffine(a, INV[n], (W, H)) > 128
        a[:, :700] = 0; a[:, 1250:] = 0; a[620:] = 0
        rows = np.where(a.sum(1) > 25)[0]
        top = rows[0] if len(rows) else 309
        band = a[top + 8:top + 50]; xs = np.where(band.any(0))[0]
        raw[n] = [float(np.median(np.where(band)[1])) if len(xs) else 965.0, float(top)]
    ns = sorted(raw); arr = np.array([raw[n] for n in ns])
    sm = np.array([np.median(arr[max(0, i - 3):i + 4], 0) for i in range(len(ns))])
    sm = np.array([sm[max(0, i - 2):i + 3].mean(0) for i in range(len(ns))])
    HEAD = {n: sm[i] for i, n in enumerate(ns)}
    json.dump({n: HEAD[n].tolist() for n in ns}, open("istok_head_v6.json", "w"))
def ihead(t): return HEAD[min(S1, max(S0, int(round(t * FPS))))]           # (centre x, top y)

# ---------- people ----------
PEOPLE = {  # height m, step length m, step time s, colours of shadow, depth layer
    "dad":     dict(hm=1.80, Ls=0.46, Ts=0.43),
    "grandpa": dict(hm=1.68, Ls=0.36, Ts=0.46),
    "aunt":    dict(hm=1.65, Ls=0.41, Ts=0.41),
    "girl":    dict(hm=1.08, Ls=0.31, Ts=0.34),
    "kid":     dict(hm=0.92, Ls=0.27, Ts=0.31),
}
DOOR = (1630, 672)                                   # in the corridor, behind the doorway
DOOR0 = (1960, 650)                                  # deeper in the corridor, fully behind the right jamb: they slide into view
IN1, IN2 = (1596, 736), (1440, 748)                  # out of the doorway, then along the floor in front of the door leaf (never on the sofa)
# walks: (start time, [image floor points]); the last point of one walk is where the next starts
A1, A2, A3, A4 = (1600, 730), (1490, 737), (1372, 794), (1290, 762)   # v26: around the open door leaf with a gap (never into it): out of
                                                                       # the doorway, between the leaf and the bed, round its free corner
# v30: the user - they come in nicely one after another with space between them (no overlapping), straight, without turning:
# fewer, gentler waypoints (in front of the leaf's free corner, then up to the back wall), the farthest goes first
A1W = (1600, 726)
B0, B1, B2 = (1490, 729), (1356, 795), (1240, 662)
K1, K2 = (1450, 736), (1406, 880)
WALKS = {
    "dad":     [(86.15, [DOOR0, DOOR, A1W, B0, B1, B2, (700, 650)]), (92.70, [(700, 650), (752, 650)])],
    "grandpa": [(86.95, [DOOR0, DOOR, A1W, B0, B1, B2, (836, 655)], (1.15, 0.90)), (92.95, [(836, 655), (868, 655)])],
    "aunt":    [(87.85, [DOOR0, DOOR, A1W, B0, B1, B2, (1108, 656)]), (92.80, [(1108, 656), (1076, 656)]),
                (112.40, [(1076, 656), (1100, 656)])],
    "girl":    [(89.75, [DOOR0, DOOR, A1W, K1, K2, (1282, 988)], (1.0, 0.91)), (114.15, [(1282, 988), (1256, 986)])],
    "kid":     [(89.05, [DOOR0, DOOR, A1W, K1, K2, (1250, 966), (1046, 968)], (1.06, 0.92)), (114.20, [(1046, 968), (1022, 966)])],
}
def _idle(who, t_from, t_to, x0, y0, t_first, offs):
    out = []; x = x0; t = t_first; i = 0
    while t + 2.2 < t_to:
        nx = x0 + offs[i % len(offs)]; out.append((t, [(x, y0), (nx, y0)])); x = nx; t += 1.45 + 0.55 * ((i * 7) % 5) / 4; i += 1
    if x != x0: out.append((t_to - 0.70, [(x, y0), (x0, y0)]))
    return out
for who, seq in (("girl", [(93.60, 113.90, 1282, 988, 94.15, [9, 15, 4, 12, 6, 14]), (115.40, 119.70, 1256, 986, 115.90, [12, -9, 6])]),
                 ("kid",  [(93.60, 113.95, 1046, 968, 94.85, [13, -10, 7, -15, 4, -8]), (115.40, 119.70, 1022, 966, 116.40, [-11, 8, -5])])):
    base_ = WALKS[who]; last = base_[-1]; mid = base_[:-1]
    ins = _idle(who, *seq[0]); fin = _idle(who, *seq[1])
    if fin and fin[-1][1][1][0] != seq[1][2]: pass
    WALKS[who] = mid + ins + [last]          # after "everyone" they lean in to him: no steps then
for who, seq in (("dad", [(93.70, 114.50, 752, 650, 95.9, [-9, 6, -4, 8])]),
                 ("grandpa", [(93.70, 113.00, 868, 655, 97.2, [7, -6, 5])]),
                 ("aunt", [(93.70, 112.20, 1076, 656, 96.4, [8, -7, 5, -4]),])):
    for sq in seq: WALKS[who] += _idle(who, *sq)
    WALKS[who].sort(key=lambda w: w[0])
APPEAR = {k: v[0][0] for k, v in WALKS.items()}
def pulse(t, centers, dur):
    return max([ss((t - c) / 0.35) * (1 - ss((t - c - dur + 0.35) / 0.75)) for c in centers] + [0.0])   # slow release
GEST = {"dad": (+1, [95.2, 99.4, 103.6, 107.9, 111.3, 117.2], 1.7, 2.25), "grandpa": (+1, [99.5, 101.9, 106.3, 110.1], 1.5, 1.95)}
FRONT = {"girl", "kid"}
YY = np.mgrid[0:H, 0:W][0].astype(np.float32)
LW = {w: (SPR[f"{w}_thigh"].shape[1] - 40) / 2.6 for w in ["dad", "grandpa", "aunt", "girl", "kid"]}                                      # in front of the desk and of Istok
SHO = {int(k): v for k, v in json.load(open("istok_shoulders.json")).items()}
SHR = {int(k): v for k, v in json.load(open("istok_shoulders_raw.json")).items()}
def arm_over(t, sd):
    """1 when his own arm / hand is up at that shoulder (raw silhouette top well above the smoothed shoulder line), smoothed over +-3 frames"""
    n0 = int(round(t * FPS)); v = []
    for n in range(n0 - 3, n0 + 4):
        n = min(S1, max(2580, n)); i = 0 if sd < 0 else 1; v.append(1.0 if SHR[n][i] < SHO[n][i] - 22 else 0.0)
    return float(np.mean(v))
def cline(t, xoff, raw=False):
    """y of the top of Istok's silhouette at head-centre + xoff (ref coords); shoulder line (arms removed) or raw"""
    n = str(min(S1, max(2580, int(round(t * FPS))))); L = np.array(CT["raw" if raw else "line"][n]); top = CT["head"][n][1]
    y = float(np.interp(xoff, CT_OFF, L))
    if y > top + 300 and not raw: y = float(np.interp(-xoff, CT_OFF, L))     # hidden (desk phone): mirror the other shoulder
    return y
def arm_up(t, xoff):
    v = []
    for dt in (-0.1, -0.066, -0.033, 0, 0.033, 0.066, 0.1):
        v.append(1.0 if cline(t + dt, xoff, True) < cline(t + dt, xoff) - 20 else 0.0)
    return float(np.mean(v))
def ishoulder(t, sd): return SHO[min(S1, max(2580, int(round(t * FPS))))][0 if sd < 0 else 1]
HUG = {"aunt": dict(t=112.85, side=+1, crouch=0.10), "grandpa": dict(t=113.55, side=-1, crouch=0.17)}   # in place on the word
def shtop(t, xr, fallback):
    """top of his shoulder outline at ref x (from the tracked MediaPipe shoulders), ref coords"""
    n = int(round(t * FPS))
    if n not in SHL or str(n) not in ST: return fallback
    Mi = cv2.invertAffineTransform(np.float32(ST[str(n)]["ref2stab"]))
    p = [Mi @ np.array([*q, 1.0]) for q in SHL[n]]; p.sort(key=lambda q: q[0])
    sw = abs(p[1][0] - p[0][0]); y = float(np.interp(xr, [p[0][0], p[1][0]], [p[0][1], p[1][1]]))
    return y - 0.15 * sw
def SHM(o):   # Istok's shoulder line (arms down) below his head top, ref px, from the median of his silhouette
    return float(np.interp(abs(o), [0, 36, 48, 60, 72, 84, 96, 108, 120, 160], [60, 68, 74, 80, 88, 98, 110, 125, 145, 190]))
LEAN_ALL = 114.80                                              # "everyone"

HXa = ihead(112.9)[0]; HXg = ihead(113.6)[0]
WALKS["aunt"][-1] = (112.30, [(1076, 656), (HXa + 155, 656)])
WALKS["grandpa"].append((113.05, [(868, 655), (HXg - 128, 655)]))

# v28: the user - at the end they all LEAVE the room through the door (never just vanish at the cut): they let go of him
# after "everyone", then one by one walk out the way they came in (round the door leaf), a bit brisker
EXIT_REL = 115.55
A1_, A2_, A3_, A4_ = (1600, 730), (1490, 737), (1372, 794), (1290, 762)
EXITS = {
    "kid":     (115.58, [(1022, 966), (1250, 966), (1420, 880), (1440, 790), (1484, 737), A1_, DOOR, DOOR0], (1.20, 0.85)),
    "girl":    (115.62, [(1256, 986), (1420, 880), (1440, 790), (1484, 737), A1_, DOOR, DOOR0], (1.20, 0.85)),
    "aunt":    (116.15, [(HXa + 155, 656), (1240, 670), (1286, 760), A3_, A2_, A1_, DOOR, DOOR0], (1.20, 0.85)),
    "grandpa": (115.70, [(HXg - 128, 655), (1060, 652), (1240, 659), A4_, A3_, A2_, A1_, DOOR, DOOR0], (1.30, 0.80)),
    "dad":     (116.25, [(752, 650), (1060, 650), (1240, 656), A4_, A3_, A2_, A1_, DOOR, DOOR0], (1.20, 0.85)),
}
for w_, (t_, p_, pace_) in EXITS.items(): WALKS[w_].append((t_, p_, pace_))

WALKDIR = {w: [] for w in PEOPLE}
def plan_steps(who):
    """steps: (t0, t1, foot side, from, to, dir, long-walk?, Ls) in floor metres"""
    pr = PEOPLE[who]; steps = []; feet = None
    for wk in WALKS[who]:
        t0, pts = wk[0], wk[1]; lm, tm = wk[2] if len(wk) > 2 else (1.0, 1.0)
        pr = dict(PEOPLE[who]); pr["Ls"] *= lm; pr["Ts"] *= tm
        P = [to_floor(p) for p in pts]
        seglen = [np.hypot(*(P[i + 1] - P[i])) for i in range(len(P) - 1)]; S = sum(seglen)
        def at(s):
            for i, L in enumerate(seglen):
                if s <= L or i == len(seglen) - 1:
                    u = min(1, s / max(L, 1e-6)); d = (P[i + 1] - P[i]) / max(L, 1e-6); return P[i] + (P[i + 1] - P[i]) * u, d
                s -= L
        lat = 0.11 * pr["hm"] / 1.7
        def foot_at(s, side):
            p, d = at(s); n = np.array([-d[1], d[0]]); return p + n * lat * side
        if feet is None: feet = {-1: foot_at(0, -1), 1: foot_at(0, 1)}
        long = S > 0.5
        if long: WALKDIR[who].append([t0, P[-1][0] - P[0][0]])
        n = max(1, int(math.ceil(S / pr["Ls"]))); Ls = S / n
        t = t0; side = 1
        for k in range(1, n + 1):
            tgt = foot_at(k * Ls, side) if long else feet[side] + (at(S)[0] - at(0)[0]) / n * 1.0
            steps.append((t, t + pr["Ts"], side, feet[side].copy(), tgt, at(k * Ls)[1], long, Ls)); feet[side] = tgt
            t += pr["Ts"]; side = -side
        tgt = foot_at(S, side) if long else feet[side] + (at(S)[0] - at(0)[0]) * 0 + (feet[-side] - feet[side]) * 0 + (at(S)[0] - at(0)[0]) / n * 0
        if long:
            steps.append((t, t + pr["Ts"] * 0.8, side, feet[side].copy(), tgt, at(S)[1], long, Ls)); feet[side] = tgt
        else:
            tgt = feet[side] + (at(S)[0] - at(0)[0]) if n == 1 else feet[side]
            steps.append((t, t + pr["Ts"] * 0.8, side, feet[side].copy(), tgt, at(S)[1], long, Ls)); feet[side] = tgt
    return steps
STEPS = {w: plan_steps(w) for w in PEOPLE}
INIT = {}
for w in PEOPLE:
    first = {}
    for st in STEPS[w]: first.setdefault(st[2], st[3])
    INIT[w] = first
# profile view while on a long walk (+0.2 s turn to the camera after it)
LONGW = {}
for w in PEOPLE:
    spans = []; cur = None
    for st in STEPS[w]:
        if st[6]:
            if cur and abs(st[0] - cur[1]) < 1e-6: cur[1] = st[1]
            else:
                cur = [st[0], st[1], st[5]]; spans.append(cur)
    LONGW[w] = spans

def feet_at(who, t):
    pos = dict(INIT[who]); lift = {-1: 0.0, 1: 0.0}; toe = {-1: -1.0, 1: -1.0}; d = None; walking = 0.0; Ls = 0.5
    for t0, t1, side, A, B, dd, long, L in STEPS[who]:
        if t >= t1: pos[side] = B; d = dd; continue
        if t >= t0:
            u = (t - t0) / (t1 - t0); e = ss(u)
            pos[side] = A + (B - A) * e; lift[side] = (0.075 if long else 0.035) * math.sin(math.pi * min(1, u * 1.15)) ** 1.3 * (PEOPLE[who]["hm"] / 1.7); toe[side] = u
            d = dd; walking = 1.0 if long else 0.4; Ls = L
        break
    TOE[who] = toe
    return pos, lift, d, walking, Ls
TOE = {}

def view_of(who, t):
    """(profile weight, facing: +1 = left, -1 = right)"""
    for t0, t1, d in LONGW[who]:
        if t0 - 0.01 <= t <= t1 + 0.2:
            fac = 1
            for ws_, dx_ in WALKDIR[who]:
                if ws_ <= t + 0.01: fac = 1 if dx_ <= 0 else -1
            return (1.0 if t <= t1 + 0.08 else 0.0), fac        # a turn drawing, never a dissolve
    return 0.0, 1

def person(who, t, back, front):
    if t < APPEAR[who]: return
    pw, fac = view_of(who, t)
    views = []
    if pw > 0.001: views.append(("prof", pw))
    if pw < 0.999: views.append(("front", 1 - pw))
    one = np.zeros((H, W, 4), np.float32); fr = np.zeros((H, W, 4), np.float32); yb = 0
    for v, wgt in views:
        yb, o, f = draw(who, t, v, fac)
        one += o * wgt; fr += f * wgt
    pos, *_ = feet_at(who, t); rb = to_img((pos[-1] + pos[1]) / 2)
    if rb[1] < wall_y(rb[0]) + 4:                      # still in the corridor: only seen through the doorway
        one *= DOORWAY[..., None]; fr *= DOORWAY[..., None]
    return yb, one, fr

def draw(who, t, view, fac):
    R = RIG[who]; pr = PEOPLE[who]; prof = view == "prof"
    pos, lift, d, walking, Ls = feet_at(who, t)
    Pb = (pos[-1] + pos[1]) / 2
    img_b = to_img(Pb); k = pr["hm"] * ppm(img_b[1]) / R["H"]
    ank = {}
    for s in (-1, 1):
        fi = to_img(pos[s]); ank[s] = np.array([fi[0], fi[1] - lift[s] * ppm(fi[1]) - 0.62 * LW[who] * k])
    if not prof:                                                   # facing the camera: feet side by side at the body's depth
        ym = (to_img(pos[-1])[1] + to_img(pos[1])[1]) / 2
        for s in (-1, 1):
            fi = to_img(pos[s]); dxf = fi[0] - img_b[0]
            dxf = 0.45 * dxf if dxf * s > 0 else 0.15 * dxf                 # never crossed / knock-kneed legs: each foot on its own side
            ank[s] = np.array([img_b[0] + s * R["hip_half"] * k * 1.05 + dxf, ym - lift[s] * ppm(ym) - 0.62 * LW[who] * k])
    leg = (R["thigh"]["len"] + R["shinL"]["len"]) * k
    lean = 0.0; crouch = 0.0; hugw = 0.0
    breath = 0.006 * math.sin(2 * math.pi * 0.22 * t + (sum(map(ord, who)) % 7))
    hx, htop = ihead(t)
    if who in HUG:
        hg = HUG[who]; hugw = ss((t - hg["t"] + 0.05) / 0.45) * (1 - ss((t - EXIT_REL) / 0.35)); crouch = hg["crouch"] * hugw
    if t > LEAN_ALL and who not in HUG:
        lw = ss((t - LEAN_ALL) / 0.5) * (1 - ss((t - EXIT_REL - 0.05) / 0.35)); lean += (1 if img_b[0] < hx else -1) * math.radians(7 if who == "dad" else (5 if who in FRONT else 9)) * lw
    if 92.86 < t < 93.6 and who not in HUG:
        lean += (1 if img_b[0] < hx else -1) * math.radians(4) * math.sin(math.pi * (t - 92.86) / 0.74)
    if who not in FRONT and not prof and hugw == 0 and t > 93.4:      # adults: a slow, small weight sway
        ph = {"dad": 0.4, "grandpa": 2.1, "aunt": 3.7}[who]
        lean += math.radians(0.9) * math.sin(2 * math.pi * 0.27 * t + ph) + math.radians(0.4) * math.sin(2 * math.pi * 0.61 * t + ph)
    if who in FRONT and not prof and t < LEAN_ALL:                  # kids never stand still: a soft side-to-side weight sway
        ph = 1.3 if who == "kid" else 0.0
        lean += math.radians(1.6) * math.sin(2 * math.pi * 0.47 * t + ph) + math.radians(0.8) * math.sin(2 * math.pi * 1.13 * t + 2 * ph)
    hh = 0 if prof else R["hip_half"]
    yh = []
    for s in (-1, 1):
        dx = ank[s][0] - (img_b[0] + s * hh * k)
        yh.append(ank[s][1] - math.sqrt(max(0.0, ((0.962 if prof else 0.985) * leg) ** 2 - dx * dx)))
    hip_c = np.array([img_b[0], max(yh) + crouch * ppm(img_b[1]) + breath * leg])
    if prof:  # slight forward lean when walking
        lean += -fac * 0.04 * walking
    if who in HUG and hugw > 0:
        lean += -HUG[who]["side"] * 0.13 * hugw                     # leans in a little, the body does not tip
    c, s_ = math.cos(lean), math.sin(lean)
    flip = -1 if (prof and fac < 0) else 1
    Mt = np.array([[k * c * flip, -k * s_, 0], [k * s_ * flip, k * c, 0]]); Mt[:, 2] = hip_c - Mt[:, :2] @ np.array([R["cx"], R["hip_y"]])
    P = lambda x, y: Mt @ np.array([x, y, 1.0])
    fwd = np.array([-fac, 0.0])                                    # screen forward when in profile
    legs, armsB, armsF, front_arms = [], [], [], []; hand_pts = []
    # depth order of the feet: the farther foot (smaller y) is the far leg
    order = sorted((-1, 1), key=lambda s: ank[s][1])
    for s in order:
        J = P(R["cx"], R["hip_y"]) if prof else P(R["cx"] + s * R["hip_half"], R["hip_y"])
        bend = fwd if prof else np.array([s * 0.10, -0.05])
        Kn, A = ik(J, ank[s], R["thigh"]["len"] * k, R["shinL"]["len"] * k, bend)
        shin = ("shinL" if fac > 0 else "shinR") if prof else ("shinL" if s < 0 else "shinR")
        dark = 0.82 if (prof and s == order[0]) else 1.0
        legs += [(f"{who}_thigh", seg_M(R["thigh"], J, Kn, k), dark), (f"{who}_{shin}", seg_M(R[shin], Kn, A, k), dark)]
        if prof:
            u_ = TOE.get(who, {}).get(s, -1.0)
            rot = 0.0 if u_ < 0 else (0.45 * (1 - u_) - 0.25 * u_) * math.sin(math.pi * u_) * 1.6   # toe-off -> heel strike
            pv = R["foot"]["p_pivot"]; fl = -1 if fac < 0 else 1
            c_, s2 = math.cos(rot * fl), math.sin(rot * fl)
            Mf = np.array([[k * c_ * fl, -k * s2, 0], [k * s2 * fl, k * c_, 0]]); Mf[:, 2] = A - Mf[:, :2] @ np.array(pv)
            legs.append((f"{who}_footp", Mf, dark))
        else:
            pv = R["foot"]["f_pivot"]; Mf = np.array([[k, 0, 0], [0, k, 0]], float); Mf[:, 2] = A - Mf[:, :2] @ np.array(pv)
            legs.append((f"{who}_footf", Mf, 1.0))
    for s in (-1, 1):
        if prof:
            S = P(R["cx"] + 4, R["sh_y"] + 8)
        else:
            S = P(R["cx"] + s * R["sh_half"], R["sh_y"])
        u, f = R["upper"]["len"] * k, R["fore"]["len"] * k
        if who in HUG and hugw > 0 and s == -HUG[who]["side"] and not prof:
            sd = HUG[who]["side"]
            aw = (SPR[f"{who}_fore"].shape[1] - 40) / 2.6 / 0.9 * k                 # forearm width in px
            if sd < 0:   # grandpa: elbow on his outer left shoulder, forearm along the shoulder, hand by the collar
                E_t = np.array([hx - 102, shtop(t, hx - 102, htop + SHM(102)) - 0.30 * aw]); H_t = np.array([hx - 54, shtop(t, hx - 54, htop + SHM(54)) - 0.05 * aw])   # v20: hand resting ON his real shoulder top (MediaPipe)   # v20: draped over the top of the shoulder   # on the jacket seam, clear of his face
            else:        # aunt: elbow just above the desk phone, hand on his right shoulder between his head and the phone
                E_t = np.array([hx + 92, htop + 40]); H_t = np.array([hx + 45, htop + 80 - 0.40 * aw])   # his right shoulder sits lower
            E0 = S + np.array([s * 0.1 * u, u]); H0 = E0 + np.array([0, f])
            e1 = ss(hugw * 1.4); e2 = ss(hugw * 1.2 - 0.2)
            E = E0 + (E_t - E0) * e1; Hh = H0 + (H_t - H0) * e2
            armsB.append((f"{who}_upper", seg_M(R["upper"], S, E, k), 1.0))
            vis = 1.0
            front_arms.append((f"{who}_fore", seg_M(R["fore"], E, Hh, k), 1.0)); hand_pts.append((hx, t, aw, vis))
            armsB.append((f"{who}_fore", seg_M(R["fore"], E, Hh, k), 1.0))
            continue
        if prof:
            ft = pos[s] - Pb; rel = float(np.clip(ft @ (d if d is not None else np.array([-1.0, 0])) / max(0.05, Ls / 2), -1, 1))
            ang = lean - rel * 0.38 * fac * walking
            da = ang + 0.28 * fac
        else:
            ang = lean + s * 0.07; da = ang + s * 0.1
        if who == "grandpa" and s == -1 and not prof: ang = lean - 0.16; da = ang - 0.05
        if not prof and t > 93.4:                                    # idle life: talking gestures, clasped hands, small swings
            if who in GEST and s == GEST[who][0] and not (who in HUG and hugw > 0):
                p = pulse(t, GEST[who][1], GEST[who][2])
                ang = ang - s * 0.22 * p; da = da * (1 - p) + (s * GEST[who][3] + 0.16 * math.sin(2 * math.pi * 1.5 * t)) * p
            if who == "aunt" and hugw == 0:
                p = ss((t - 93.9) / 0.6) * (1 - ss((t - 111.9) / 0.4))
                rub = 0.10 * math.sin(2 * math.pi * 2.2 * t) * pulse(t, [95.3, 103.9, 108.4], 1.3)
                ang = ang * (1 - p) + (lean + s * 0.04) * p; da = da * (1 - p) + (s * 1.12 + s * rub) * p      # v20: hands meet in front, no overshoot
            if who in FRONT and not (t > LEAN_ALL):
                da += s * 0.07 * math.sin(2 * math.pi * 0.5 * t + (1.1 if who == "kid" else 0) + s)
        E = S + np.array([-math.sin(ang), math.cos(ang)]) * u; Hh = E + np.array([-math.sin(da), math.cos(da)]) * f
        if who in ("girl", "kid") and not prof and (t > LEAN_ALL or 102.35 < t < 104.35):
            c0 = 102.50 if who == "girl" else 102.65          # v26: the user - the kids throw their arms up when they laugh (CU earlier)
            up = ss((t - LEAN_ALL - 0.1) / 0.4) * (1 - ss((t - 115.55) / 0.35)) if t > LEAN_ALL else ss((t - c0) / 0.35) * (1 - ss((t - 103.80) / 0.4))
            E = S + (np.array([s * 0.5 * u, -0.85 * u]) * up + (E - S) * (1 - up)); Hh = E + (np.array([s * 0.2 * f, -0.98 * f]) * up + (Hh - E) * (1 - up))
        far = prof and s == order[0]
        item = [(f"{who}_upper", seg_M(R["upper"], S, E, k), 0.82 if far else 1.0), (f"{who}_fore", seg_M(R["fore"], E, Hh, k), 0.82 if far else 1.0)]
        if who == "grandpa" and s == -1 and not prof:
            tip = to_img(pos[-1] + np.array([-0.14, -0.02])); g = Hh + (Hh - E) / max(1, np.hypot(*(Hh - E))) * f * 0.25
            item.append(("grandpa_cane", seg_M({"pivot": RIG["grandpa"]["cane"]["grip"], "end": [16, 14 + RIG["grandpa"]["cane"]["len"]], "len": RIG["grandpa"]["cane"]["len"]}, g, tip, k), 1.0))
        if who == "grandpa" and prof and s == order[1]:
            tip = to_img(pos[order[1]] + np.array([-0.25 * fac, 0.0])); g = Hh
            item.append(("grandpa_cane", seg_M({"pivot": RIG["grandpa"]["cane"]["grip"], "end": [16, 14 + RIG["grandpa"]["cane"]["len"]], "len": RIG["grandpa"]["cane"]["len"]}, g, tip, k), 1.0))
        (armsB if (far or not prof) else armsF).extend(item)
    sh = np.zeros((H, W), np.float32)
    for s in (-1, 1):
        fi = to_img(pos[s]); q = ppm(fi[1]); a_ = (0.62 if who in FRONT else 0.48) * (1 - min(1, lift[s] * 12))
        cv2.ellipse(sh, (int(fi[0]), int(fi[1])), (max(3, int(0.15 * q)), max(2, int(0.035 * q))), 0, 0, 360, a_, -1)
    cv2.ellipse(sh, (int(img_b[0]), int(img_b[1])), (int(0.32 * ppm(img_b[1])), int(0.06 * ppm(img_b[1]))), 0, 0, 360, 0.18, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), max(2.0, 0.02 * ppm(img_b[1])))
    pp = np.zeros((H, W, 4), np.float32)
    tor = (f"{who}_ptorso" if prof else f"{who}_torso", Mt, 1.0)
    for name, M, dk in (legs + armsB + [tor] + armsF if prof else legs + [tor] + armsB):
        spr = SPR[name] if dk == 1.0 else SPR[name] * np.array([dk, dk, dk, 1], np.float32)
        blit(pp, spr, M)
    yf = img_b[1]; SX, SY = 0.30, 0.17
    Ms = np.float32([[1, -SX, SX * yf], [0, SY, (1 - SY) * yf]])
    cast = cv2.warpAffine(pp[..., 3] / 255, Ms, (W, H), flags=cv2.INTER_LINEAR)
    fadeY = np.clip((YY - (yf - 0.9 * ppm(yf) * SY * pr["hm"])) / max(1, 0.9 * ppm(yf) * SY * pr["hm"]), 0, 1)   # lighter far from the feet
    cast = cv2.GaussianBlur(cast * (0.35 + 0.65 * fadeY), (0, 0), max(2.0, 0.035 * ppm(yf))) * 0.30
    cast[:int(yf - 0.02 * ppm(yf))] *= 0                                                # only on the floor
    sh = np.clip(sh + cast, 0, 0.7) * (1 - SOFA)
    one = np.zeros((H, W, 4), np.float32)
    one[..., 3] = sh * 255; one[..., :3] = np.array((34, 28, 24), np.float32) * sh[..., None]
    one = pp + one * (1 - pp[..., 3:4] / 255)
    fr = np.zeros((H, W, 4), np.float32)
    for name, M, dk in front_arms: blit(fr, SPR[name], M)
    if hand_pts:                                                   # keep only the hand + wrist over his shoulder
        # the arm lies ON his shoulder: in front only in a thin band along the top of his silhouette, so whatever
        # of him rises above that band (his own arm / hand while he gestures) stays in front of the hugging arm
        hx0, t0_, aw, vis = hand_pts[0]
        allow = np.zeros((H, W), np.float32)
        for o in CT_OFF:
            x = int(hx0 + o); yr = cline(t0_, o)          # v20: his shoulder line (arms removed): a raised arm no longer lifts the band
            allow[:int(max(0, min(H, yr + 1.4 * aw))), max(0, x - 3):min(W, x + 4)] = 1.0
        allow[:, :int(hx0 + CT_OFF[0])] = 1.0; allow[:, int(hx0 + CT_OFF[-1]):] = 1.0
        fr *= (cv2.GaussianBlur(allow, (0, 0), 0.8) * vis)[..., None]
    return img_b[1], one, fr

OCC_P = np.maximum(OCC, SOFA)
def frame_layers(n):
    t = n / FPS
    items = []
    for w in PEOPLE:
        r = person(w, t, None, None)
        if r: items.append((w,) + r)
    back = np.zeros((H, W, 4), np.float32); front = np.zeros((H, W, 4), np.float32); kids = np.zeros((H, W, 4), np.float32)
    for w, yb, one, fr in sorted(items, key=lambda r: r[1]):
        if w in FRONT and yb > 900:
            one *= (1 - OCC_FRONT)[..., None]
            kids[:] = one + kids * (1 - one[..., 3:4] / 255); continue
        if yb < 760:
            one[..., :3] *= (1 - 0.3 * SHADE[..., None])
        one *= (1 - OCC_P)[..., None]                            # v26: + the bed - whoever walks behind it has it in front of the legs
        back[:] = one + back * (1 - one[..., 3:4] / 255)
        fr *= (1 - OCC)[..., None]                               # the desk phone etc. still cover the hand
        front[:] = fr + front * (1 - fr[..., 3:4] / 255)
    return back, front, kids

c2v = cv2.VideoCapture("../../Distance_edit_v2.mp4")
def label_mask(n):
    if not (104.9 * FPS <= n <= 112.0 * FPS): return None
    c2v.set(1, n); b2 = c2v.read()[1]; c6v.set(1, n); b6 = c6v.read()[1]
    d = np.abs(b6.astype(np.float32) - b2.astype(np.float32)).max(2)
    return cv2.GaussianBlur(cv2.dilate((d > 22).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8)
c6v = cv2.VideoCapture("../../Distance_edit_v6.mp4")
_HJ = {int(k): v for k, v in json.load(open("hands.json")).items()}; SHL = {}
_SH = json.load(open("shots.json")); _shot = {m: i for i, (p, q) in enumerate(_SH) for m in range(p, q + 1)}
for _n in _HJ:
    _r = [m for m in range(_n - 2, _n + 3) if m in _HJ and _shot.get(m) == _shot.get(_n)]
    _a = [np.array(_HJ[m]["ls"][:2]) for m in _r if "ls" in _HJ[m]]
    _b = [np.array(_HJ[m]["rs"][:2]) for m in _r if "rs" in _HJ[m]]
    if _a and _b: SHL[_n] = (np.median(_a, 0), np.median(_b, 0))

XX = np.mgrid[0:H, 0:W][1].astype(np.float32)
_BR = sorted(int(f[:4]) for f in os.listdir("bref") if f.endswith(".png")) if os.path.isdir("bref") else []
def _brload(m):
    a = cv2.imread(f"bref/{m:04d}.png", 0).astype(np.float32) / 255
    nl, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.35).astype(np.uint8))
    if nl > 2:                                                    # only HIM: the phone screen (his image on it) is dropped
        keep = 1 + int(np.argmax(st[1:, 4])); a *= cv2.dilate((lab == keep).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    return a
def bref_at(n):
    """BiRefNet mask (every 3rd frame) blended linearly between the two nearest computed frames of the same shot"""
    if os.path.exists(f"bref/{n:04d}.png"): return _brload(n)
    if not _BR or n < _BR[0] or n > _BR[-1]: return None
    i = int(np.searchsorted(_BR, n)); 
    if _BR[i] == n: return _brload(n)
    a, b = _BR[i - 1], _BR[i]
    if _shot.get(a) != _shot.get(b): return _brload(a if _shot.get(a) == _shot.get(n) else b)
    u = (n - a) / (b - a); return _brload(a) * (1 - u) + _brload(b) * u

def compose(n, base):
    back, front, kids = frame_layers(n)
    M = np.float32(ST[str(n)]["ref2stab"])
    back = cv2.warpAffine(back, M, (W, H), flags=cv2.INTER_LINEAR); front = cv2.warpAffine(front, M, (W, H), flags=cv2.INTER_LINEAR)
    kids = cv2.warpAffine(kids, M, (W, H), flags=cv2.INTER_LINEAR)
    # v18: his matte = person mask + an animated matte of his arms and hands drawn frame by frame from MediaPipe
    # landmarks (armmatte.py -> am2/): wherever his hand is, the relatives are behind it; vase / bonsai never him
    al = cv2.imread(f"am2/{n - 2580 + 1:04d}.png", 0).astype(np.float32) / 255
    # v26: the user - his shoulders must ALWAYS stay in front of the relatives (only the hugging hand goes over them,
    # and that is the separate front layer): a solid shoulder / torso shape from his tracked shoulders + his matte grown 2 px
    al = np.maximum(al, cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))))
    br = bref_at(n)                                   # v26: BiRefNet catches his white shoulder on the white wall
    if br is not None:                                # v26b: his own BiRefNet mask for this frame, the WHOLE of him (shoulders, arms,
        al = np.maximum(al, br)                       # moving hands) - no relative's body ever goes over him
    if n in SHL:
        sm = np.zeros((H, W), np.uint8); (lx, ly), (rx, ry) = SHL[n]; sw_ = abs(lx - rx); mx_ = (lx + rx) / 2
        for x_, y_ in ((lx, ly), (rx, ry)):
            o_ = 1 if x_ > mx_ else -1
            cv2.ellipse(sm, (int(x_ + o_ * 0.03 * sw_), int(y_ + 0.01 * sw_)), (int(0.17 * sw_), int(0.15 * sw_)), 0, 0, 360, 1, -1)
        cv2.fillPoly(sm, [np.int32([(lx, ly - 0.12 * sw_), (rx, ry - 0.12 * sw_), (rx, ry + 0.9 * sw_), (lx, ly + 0.9 * sw_)])], 1)
        al = np.maximum(al, cv2.GaussianBlur(sm.astype(np.float32), (0, 0), 1.0))
    back *= (1 - al)[..., None]
    if front[..., 3].max() > 0:                                   # his hands stay in front of the hugging arms
        ycc = cv2.cvtColor(base, cv2.COLOR_BGR2YCrCb)
        skin = (cv2.inRange(ycc, (40, 138, 80), (255, 180, 128)) > 0) & (al > 0.5)
        nl, lab, stt, _ = cv2.connectedComponentsWithStats(skin.astype(np.uint8))
        hx, htop = ihead(n / FPS); hp = cv2.transform(np.float32([[[hx, htop + 60]]]), M)[0, 0]
        face = lab[min(H - 1, int(hp[1])), min(W - 1, int(hp[0]))]
        hands = np.zeros((H, W), np.float32)
        sc = float(np.hypot(M[0, 0], M[1, 0]))
        for i in range(1, nl):
            if i == face or stt[i, 4] < 900: continue
            cxx, cyy = stt[i, 0] + stt[i, 2] / 2, stt[i, 1] + stt[i, 3] / 2
            if abs(cxx - hp[0]) < 75 * sc and cyy < hp[1] + 110 * sc: continue      # his neck / ear, not a hand
            hands[lab == i] = 1
        hands = cv2.GaussianBlur(cv2.morphologyEx(hands, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), (0, 0), 1.2)
        if n in SHL:
            (lx, ly), (rx, ry) = SHL[n]; sw_ = abs(lx - rx); xs_ = np.arange(W, dtype=np.float32)
            yl = np.interp(xs_, sorted([lx, rx]), [ly, ry] if lx < rx else [ry, ly])
            below = (YY > (yl + 0.10 * sw_)[None, :]).astype(np.float32)
            front *= (1 - below * (al > 0.5))[..., None]
        fh = cv2.imread(f"am2h/{n - 2580 + 1:04d}.png", 0).astype(np.float32) / 255     # his tracked hand + forearm (v19)
        # v22: the drawn hand is a bit thinner than his real hand - every pixel of HIM (al) in a zone around his
        # tracked hands / forearms stays in front of the hugging arm (finger edges and tips no longer eaten)
        hz = cv2.dilate((fh > 0.3).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))).astype(np.float32)
        fh = np.maximum(cv2.dilate(fh, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), np.clip(al * 1.6 - 0.2, 0, 1) * hz)
        hands = np.maximum(hands, cv2.GaussianBlur(fh, (0, 0), 1.2))
        front *= (1 - hands)[..., None]
    out = base.astype(np.float32)
    out = back[..., :3] + out * (1 - back[..., 3:4] / 255)
    out = front[..., :3] + out * (1 - front[..., 3:4] / 255)
    out = kids[..., :3] + out * (1 - kids[..., 3:4] / 255)
    lm = label_mask(n)
    if lm is not None: out = out * (1 - lm[..., None]) + base.astype(np.float32) * lm[..., None]   # the label stays on top
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    cap = cv2.VideoCapture("../../Distance_edit_v6.mp4"); cap.set(1, S0)
    if os.environ.get("MOCK"):
        tiles = []
        for t in [float(x) for x in os.environ["MOCK"].split(",")]:
            n = int(round(t * FPS)); cap.set(1, n); base = cap.read()[1]
            o = compose(n, base); cv2.imwrite(f"review/mock_{t:.3f}.jpg", o, [cv2.IMWRITE_JPEG_QUALITY, 90])
            tiles.append(cv2.resize(o, (960, 540))); print("mock", t, flush=True)
        while len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]
        cv2.imwrite("review/storyboard.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else:
        ff = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
                               "-i", "-", "-c:v", "h264_videotoolbox", "-q:v", "85", "-pix_fmt", "yuv420p", "fam19.mp4"], stdin=subprocess.PIPE)
        for n in range(S0, S1 + 1):
            base = cap.read()[1]
            ff.stdin.write((compose(n, base) if n / FPS >= 86.1 else base).tobytes())
            if n % 100 == 0: print(n, flush=True)
        ff.stdin.close(); ff.wait(); print("fam19.mp4 done")
