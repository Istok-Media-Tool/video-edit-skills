#!/usr/bin/env python3
"""Distance v10: the watercolour family as jointed puppets (same hand as paint_family.py) so they can really walk.
Per character: torso.png (head, hair, neck, body / dress / shorts - no limbs), and limb segments painted vertically
with the pivot at the top: thigh, shin(+shoe, L/R), upper arm, forearm(+hand). rig.json holds every anchor in
sprite pixels (same units as the standing wc_<name>.png).   python3 paint_rig.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paint_family as P
from paint_family import W, ell, poly, face, C, Canvas, parse_path, np
OUT = os.path.join(P.HERE, "rig"); os.makedirs(OUT, exist_ok=True)
RIG = {}

def seg(name, L, w, k, seed, end=None, endk="skin", sleeve=None, sock=None, shoe_dx=0):
    """vertical limb: pivot (cx, top) -> end (cx, top+L); rounded joints; optional hand / shoe / sleeve / sock."""
    pad = int(w * 0.9 + 18); cw = int(w * 2.6 + 40); ch = int(L + pad * 2 + w)
    cv = Canvas(cw, ch, seed=seed); cx, y0 = cw / 2, pad; y1 = y0 + L
    m = np.maximum.reduce([cv.mask_stroke([(cx, y0), (cx, y1)], w), ell(cv, cx, y0, w / 2, w / 2), ell(cv, cx, y1, w * 0.46, w * 0.46)])
    W(cv, m, k, seed, backrun=0.04, light_dir=(-0.5, -0.9))
    if sleeve:
        sk, frac = sleeve
        W(cv, np.maximum(cv.mask_stroke([(cx, y0), (cx, y0 + L * frac)], w * 1.25), ell(cv, cx, y0, w * 0.62, w * 0.62)), sk, seed + 1, backrun=0)
    if sock:
        W(cv, poly(cv, [(cx - w * 0.55, y1 - L * sock), (cx + w * 0.55, y1 - L * sock), (cx + w * 0.55, y1), (cx - w * 0.55, y1)]), "cream", seed + 2, backrun=0)
    if end == "hand":
        W(cv, ell(cv, cx, y1 + w * 0.5, w * 0.44, w * 0.52), endk, seed + 3, backrun=0)
    if end == "shoe":
        W(cv, ell(cv, cx + shoe_dx * w, y1 + w * 0.08, w * 0.66, w * 0.28), "shoe", seed + 4, backrun=0)
    cv.save(os.path.join(OUT, f"{name}.png"))
    return {"pivot": [cx, y0], "end": [cx, y1], "len": L}

def feet(who, lw, seed):
    """shoes as their own parts, pivot at the ankle: <who>_footp (profile, toe to the LEFT), <who>_footf (front)"""
    L = lw * 1.25; cw, ch = int(L * 2 + 30), int(lw + 30)
    cv = Canvas(cw, ch, seed=seed); ax, ay = cw / 2 + L * 0.35, 12
    W(cv, np.maximum(ell(cv, ax - L * 0.42, ay + lw * 0.42, L * 0.62, lw * 0.3), ell(cv, ax, ay + lw * 0.22, lw * 0.36, lw * 0.32)), "shoe", seed, backrun=0)
    cv.save(os.path.join(OUT, f"{who}_footp.png"))
    cv2 = Canvas(int(lw * 1.6 + 20), int(lw + 30), seed=seed + 1); bx = cv2.w / 2
    W(cv2, ell(cv2, bx, 12 + lw * 0.34, lw * 0.5, lw * 0.3), "shoe", seed + 1, backrun=0)
    cv2.save(os.path.join(OUT, f"{who}_footf.png"))
    return {"p_pivot": [ax, ay], "f_pivot": [bx, 12]}

def limbs(who, thigh, shin, lw, lk, upper, fore, aw, uk, fk, seed, sleeve=None, sock=None, shoe=True):
    d = {}
    d["thigh"] = seg(f"{who}_thigh", thigh, lw, lk, seed)
    for s, nm in ((-1, "L"), (1, "R")):
        d["shin" + nm] = seg(f"{who}_shin{nm}", shin, lw * 0.92, lk, seed + 10 + s, end=None, sock=sock)
    d["foot"] = feet(who, lw, seed + 50)
    d["upper"] = seg(f"{who}_upper", upper, aw, uk, seed + 20, sleeve=sleeve)
    d["fore"] = seg(f"{who}_fore", fore, aw * 0.9, fk, seed + 30, end="hand")
    return d

def torso_dad():
    cv = Canvas(300, 760, seed=3); cx = 150
    W(cv, poly(cv, [(110, 392), (190, 392), (192, 430), (108, 430)]), "trou", 9, backrun=0)                     # hips / belt line
    W(cv, poly(cv, [(92, 182), (208, 182), (216, 250), (206, 416), (94, 416), (84, 250)]), "shirt", 20,
      streaks=[[(110 + k * 22, 200), (106 + k * 22, 400)] for k in range(5)], streak_amt=0.12)
    W(cv, poly(cv, [(140, 182), (160, 182), (156, 205), (144, 205)]), "skin", 21, backrun=0)
    W(cv, poly(cv, [(126, 176), (150, 200), (174, 176), (168, 194), (150, 212), (132, 194)]), "shirt", 22, backrun=0, alpha=0.9)
    W(cv, poly(cv, [(140, 150), (160, 150), (162, 186), (138, 186)]), "skin", 40, backrun=0)
    face(cv, cx, 112, 44, 41)
    W(cv, cv.mask_path(parse_path("M104,104 C 100,62 128,50 152,52 C 186,52 200,72 196,104 C 188,86 170,78 150,80 C 130,80 114,88 104,104 Z")), "hair", 50, backrun=0.05)
    return cv

def torso_grandpa():
    cv = Canvas(320, 740, seed=5); cx = 150
    W(cv, poly(cv, [(110, 392), (190, 392), (192, 430), (108, 430)]), "och", 9, backrun=0)
    W(cv, poly(cv, [(98, 190), (206, 190), (210, 250), (204, 410), (100, 410), (92, 250)]), "tee", 20)
    for s, xs in ((-1, (96, 146)), (1, (156, 208))):
        x0, x1 = xs
        W(cv, poly(cv, [(x0, 188), (x1, 196), (x1 - 4 * s, 430), (x0 + 2 * s, 432), (x0 - 6, 250)]), "card", 21 + s,
          streaks=[[(x0 + 12, 210), (x0 + 10, 420)], [(x1 - 12, 210), (x1 - 12, 420)]], streak_amt=0.15)
    W(cv, poly(cv, [(140, 160), (160, 160), (162, 194), (138, 194)]), "skin", 40, backrun=0)
    face(cv, cx, 124, 44, 41, glasses=True)
    W(cv, cv.mask_path(parse_path("M104,120 C 100,94 110,80 124,84 C 128,96 120,108 118,124 Z")), "white", 50, backrun=0)
    W(cv, cv.mask_path(parse_path("M196,120 C 200,94 190,80 176,84 C 172,96 180,108 182,124 Z")), "white", 51, backrun=0)
    W(cv, ell(cv, 150, 84, 26, 10), "white", 52, backrun=0, alpha=0.6)
    return cv

def torso_aunt():
    cv = Canvas(320, 740, seed=7); cx = 160
    dress = cv.mask_path(parse_path("M112,186 C 136,178 184,178 208,186 C 218,240 214,300 210,330 C 236,420 250,520 254,610 "
                                    "C 200,624 120,624 66,610 C 70,520 84,420 110,330 C 106,300 102,240 112,186 Z"))
    W(cv, dress, "dress", 20, streaks=[[(100 + k * 30, 340), (90 + k * 34, 600)] for k in range(6)], streak_amt=0.12)
    r = np.random.default_rng(3); dots = np.zeros((cv.h, cv.w), np.float32)
    for _ in range(34):
        x, y = r.uniform(80, 240), r.uniform(200, 600); dots = np.maximum(dots, ell(cv, x, y, 7, 4, r.uniform(0, 180)))
    W(cv, np.clip(dots * dress, 0, 1), "leaf", 21, backrun=0, pool=0.1, alpha=0.7)
    W(cv, cv.mask_stroke([(126, 196), (214, 352)], 5), "och", 33, backrun=0)                                  # bag strap over the shoulder
    W(cv, poly(cv, [(200, 340), (240, 336), (246, 384), (204, 388)]), "och", 34, backrun=0)                    # bag at the hip
    W(cv, poly(cv, [(150, 150), (170, 150), (172, 190), (148, 190)]), "skin", 40, backrun=0)
    hair = np.zeros((cv.h, cv.w), np.float32)
    for (x, y, rr) in [(116, 88, 34), (150, 64, 38), (190, 70, 36), (214, 104, 32), (104, 128, 30), (214, 146, 30), (110, 168, 26), (208, 180, 24), (160, 56, 30)]:
        hair = np.maximum(hair, ell(cv, x, y, rr, rr * 0.92))
    W(cv, hair, "hair", 50, backrun=0.3, pool=0.5, drift=C["hairL"], drift_amt=0.4)
    face(cv, cx, 122, 42, 41)
    W(cv, cv.mask_path(parse_path("M120,108 C 124,80 144,72 162,74 C 184,74 200,88 202,110 C 190,94 176,90 160,92 C 142,92 128,98 120,108 Z")), "hair", 60, backrun=0)
    return cv

def torso_girl():
    cv = Canvas(240, 560, seed=9); cx = 120
    W(cv, cv.mask_path(parse_path("M86,150 C 104,142 136,142 154,150 C 162,200 176,320 192,420 C 150,432 90,432 48,420 C 64,320 78,200 86,150 Z")),
      "green", 20, streaks=[[(70 + k * 24, 220), (62 + k * 28, 410)] for k in range(5)], streak_amt=0.12)
    W(cv, poly(cv, [(112, 124), (128, 124), (130, 152), (110, 152)]), "skin", 40, backrun=0)
    W(cv, cv.mask_path(parse_path("M150,70 C 176,74 184,104 176,138 C 170,120 160,98 150,90 Z")), "hair", 49, backrun=0)
    face(cv, cx, 88, 38, 41)
    W(cv, cv.mask_path(parse_path("M84,90 C 80,56 104,40 124,42 C 150,44 162,62 158,92 C 150,72 134,64 118,66 C 102,68 90,76 84,90 Z")), "hair", 50, backrun=0.05)
    return cv

def torso_kid():
    cv = Canvas(220, 480, seed=11); cx = 110
    W(cv, poly(cv, [(70, 300), (150, 300), (158, 370), (114, 372), (110, 340), (106, 372), (62, 370)]), "short", 15)
    tee = poly(cv, [(66, 156), (154, 156), (180, 196), (162, 214), (154, 200), (156, 310), (64, 310), (66, 200), (58, 214), (40, 196)])
    W(cv, tee, "cream", 20)
    st = np.zeros((cv.h, cv.w), np.float32)
    for y in range(172, 310, 22): st = np.maximum(st, cv.mask_stroke([(30, y), (190, y + 2)], 9))
    W(cv, np.clip(st * tee, 0, 1), "stripe", 21, backrun=0, pool=0.1, alpha=0.9)
    W(cv, poly(cv, [(102, 128), (118, 128), (120, 158), (100, 158)]), "skin", 40, backrun=0)
    face(cv, cx, 90, 40, 41)
    W(cv, cv.mask_path(parse_path("M72,92 C 64,56 92,36 112,40 C 140,38 160,58 152,92 C 148,80 142,74 136,82 C 130,70 120,70 112,76 "
                                  "C 104,66 92,70 88,80 C 82,76 76,84 72,92 Z")), "hair", 50, backrun=0.05)
    return cv


def face_p(cv, cx, cy, r, seed, glasses=False):
    """profile head facing LEFT"""
    W(cv, ell(cv, cx, cy, r * 0.88, r), "skin", seed, pool=0.42, highlight=(cx - r * 0.3, cy - r * 0.3, r * 0.4, r * 0.4, 0.15))
    W(cv, ell(cv, cx - r * 0.86, cy + r * 0.14, r * 0.17, r * 0.14), "skin", seed + 1, backrun=0)                 # nose
    W(cv, ell(cv, cx + r * 0.18, cy + r * 0.08, r * 0.15, r * 0.22), "skin", seed + 2, backrun=0)                 # ear
    W(cv, ell(cv, cx - r * 0.5, cy - r * 0.02, r * 0.075, r * 0.1), "", seed + 5, light=C["eye"], dark=C["eye"], backrun=0, pool=0, rim=0, alpha=0.85, grain=0.02)
    W(cv, ell(cv, cx - r * 0.42, cy + r * 0.32, r * 0.17, r * 0.11), "", seed + 8, light=C["blush"], dark=C["blush"], backrun=0, pool=0, rim=0, alpha=0.35, grain=0.02)
    W(cv, cv.mask_stroke([(cx - r * 0.74, cy + r * 0.5), (cx - r * 0.56, cy + r * 0.56)], max(1.5, r * 0.06)), "", seed + 11, light=C["skinD"], dark=C["skinD"], backrun=0, pool=0, rim=0, alpha=0.7)
    if glasses:
        ring = np.clip(ell(cv, cx - r * 0.5, cy - r * 0.02, r * 0.24, r * 0.22) - ell(cv, cx - r * 0.5, cy - r * 0.02, r * 0.17, r * 0.15), 0, 1)
        ring = np.maximum(ring, cv.mask_stroke([(cx - r * 0.27, cy - r * 0.04), (cx + r * 0.12, cy - r * 0.02)], r * 0.05))
        W(cv, ring, "", seed + 12, light=C["hairM"], dark=C["hairD"], backrun=0, pool=0, rim=0, alpha=0.8)

def P_dad():
    cv = Canvas(300, 760, seed=13); cx = 150
    W(cv, poly(cv, [(124, 392), (176, 392), (178, 430), (122, 430)]), "trou", 9, backrun=0)
    W(cv, poly(cv, [(124, 186), (176, 182), (182, 250), (176, 416), (124, 416), (116, 260)]), "shirt", 20, streaks=[[(132 + k * 14, 200), (130 + k * 14, 400)] for k in range(3)], streak_amt=0.12)
    W(cv, poly(cv, [(140, 150), (160, 150), (162, 190), (136, 190)]), "skin", 40, backrun=0)
    face_p(cv, 148, 112, 44, 41)
    W(cv, cv.mask_path(parse_path("M112,96 C 114,62 142,52 164,56 C 190,62 198,92 190,124 C 182,106 172,98 160,94 C 142,88 126,90 112,96 Z")), "hair", 50, backrun=0.05)
    return cv

def P_grandpa():
    cv = Canvas(320, 740, seed=15); cx = 150
    W(cv, poly(cv, [(124, 392), (176, 392), (178, 430), (122, 430)]), "och", 9, backrun=0)
    W(cv, poly(cv, [(118, 196), (172, 190), (184, 250), (180, 418), (124, 420), (112, 260)]), "card", 21, streaks=[[(128, 210), (126, 420)], [(168, 210), (172, 420)]], streak_amt=0.15)
    W(cv, poly(cv, [(118, 196), (132, 196), (130, 300), (116, 296)]), "tee", 22, backrun=0)
    W(cv, poly(cv, [(136, 160), (156, 160), (160, 198), (132, 198)]), "skin", 40, backrun=0)
    face_p(cv, 146, 124, 44, 41, glasses=True)
    W(cv, cv.mask_path(parse_path("M158,92 C 186,92 196,116 188,140 C 180,128 172,116 160,112 Z")), "white", 50, backrun=0)
    W(cv, ell(cv, 150, 84, 22, 9), "white", 52, backrun=0, alpha=0.6)
    return cv

def P_aunt():
    cv = Canvas(320, 740, seed=17); cx = 160
    dress = cv.mask_path(parse_path("M138,186 C 152,180 178,180 190,188 C 198,240 194,300 190,330 C 210,420 224,520 232,610 "
                                    "C 188,622 120,622 94,610 C 102,520 118,420 132,330 C 128,300 126,240 138,186 Z"))
    W(cv, dress, "dress", 20, streaks=[[(110 + k * 26, 340), (104 + k * 28, 600)] for k in range(5)], streak_amt=0.12)
    r = np.random.default_rng(4); dots = np.zeros((cv.h, cv.w), np.float32)
    for _ in range(26):
        x, y = r.uniform(100, 230), r.uniform(200, 600); dots = np.maximum(dots, ell(cv, x, y, 7, 4, r.uniform(0, 180)))
    W(cv, np.clip(dots * dress, 0, 1), "leaf", 21, backrun=0, pool=0.1, alpha=0.7)
    W(cv, cv.mask_stroke([(176, 196), (196, 350)], 5), "och", 33, backrun=0)
    W(cv, poly(cv, [(186, 340), (222, 336), (228, 384), (190, 388)]), "och", 34, backrun=0)
    W(cv, poly(cv, [(150, 150), (170, 150), (172, 190), (146, 190)]), "skin", 40, backrun=0)
    hair = np.zeros((cv.h, cv.w), np.float32)
    for (x, y, rr) in [(150, 70, 36), (186, 74, 36), (206, 108, 32), (202, 150, 28), (196, 182, 22), (130, 78, 28), (176, 54, 28)]:
        hair = np.maximum(hair, ell(cv, x, y, rr, rr * 0.92))
    W(cv, hair, "hair", 50, backrun=0.3, pool=0.5, drift=C["hairL"], drift_amt=0.4)
    face_p(cv, 156, 122, 42, 41)
    W(cv, cv.mask_path(parse_path("M120,104 C 126,80 146,72 166,74 C 186,76 196,92 196,112 C 184,98 170,92 156,92 C 140,92 128,98 120,104 Z")), "hair", 60, backrun=0)
    return cv

def P_girl():
    cv = Canvas(240, 560, seed=19); cx = 120
    W(cv, cv.mask_path(parse_path("M104,150 C 114,144 134,144 142,150 C 150,200 160,320 170,420 C 140,432 96,432 70,420 C 82,320 96,200 104,150 Z")),
      "green", 20, streaks=[[(90 + k * 20, 220), (84 + k * 22, 410)] for k in range(4)], streak_amt=0.12)
    W(cv, poly(cv, [(112, 124), (128, 124), (130, 154), (110, 154)]), "skin", 40, backrun=0)
    W(cv, cv.mask_path(parse_path("M146,70 C 176,72 186,104 178,140 C 170,120 160,98 146,90 Z")), "hair", 49, backrun=0)
    face_p(cv, 118, 88, 38, 41)
    W(cv, cv.mask_path(parse_path("M88,80 C 90,52 110,42 128,44 C 150,46 160,64 156,96 C 148,80 138,70 124,68 C 108,66 96,72 88,80 Z")), "hair", 50, backrun=0.05)
    return cv

def P_kid():
    cv = Canvas(220, 480, seed=21); cx = 110
    W(cv, poly(cv, [(84, 300), (138, 300), (142, 370), (82, 370)]), "short", 15)
    tee = poly(cv, [(82, 156), (138, 156), (142, 310), (80, 310)])
    W(cv, tee, "cream", 20)
    st = np.zeros((cv.h, cv.w), np.float32)
    for y in range(172, 310, 22): st = np.maximum(st, cv.mask_stroke([(60, y), (160, y + 2)], 9))
    W(cv, np.clip(st * tee, 0, 1), "stripe", 21, backrun=0, pool=0.1, alpha=0.9)
    W(cv, poly(cv, [(102, 128), (118, 128), (120, 158), (100, 158)]), "skin", 40, backrun=0)
    face_p(cv, 108, 90, 40, 41)
    W(cv, cv.mask_path(parse_path("M76,84 C 74,52 98,36 118,40 C 142,42 158,62 150,98 C 144,84 136,76 126,80 C 118,70 106,70 98,74 C 90,70 82,76 76,84 Z")), "hair", 50, backrun=0.05)
    return cv
PROF = {"dad": P_dad, "grandpa": P_grandpa, "aunt": P_aunt, "girl": P_girl, "kid": P_kid}

SPEC = {   # torso fn, canvas H, cx, hip y, hip half, shoulder y, shoulder half, legs (thigh, shin, w, k), arms (upper, fore, w, upper k, fore k), extras
    "dad":     (torso_dad, 760, 150, 404, 24, 198, 58, (170, 168, 44, "trou"), (104, 100, 38, "shirt", "shirt"), {}),
    "grandpa": (torso_grandpa, 740, 150, 404, 24, 206, 58, (166, 158, 44, "och"), (100, 96, 40, "card", "card"), {}),
    "aunt":    (torso_aunt, 740, 160, 400, 20, 206, 48, (166, 156, 28, "skin"), (98, 94, 25, "skin", "skin"), {"sleeve": ("dress", 0.42)}),
    "girl":    (torso_girl, 560, 120, 300, 14, 160, 38, (130, 116, 22, "skin"), (86, 80, 22, "skin", "skin"), {}),
    "kid":     (torso_kid, 480, 110, 306, 14, 204, 50, (86, 76, 22, "skin"), (54, 50, 20, "skin", "skin"), {"sock": 0.22}),
}
for i, (who, (tf, Hc, cx, hy, hh, sy, sh, lg, ar, ex)) in enumerate(SPEC.items()):
    tf().save(os.path.join(OUT, f"{who}_torso.png")); PROF[who]().save(os.path.join(OUT, f"{who}_ptorso.png"))
    d = limbs(who, lg[0], lg[1], lg[2], lg[3], ar[0], ar[1], ar[2], ar[3], ar[4], 100 + 40 * i, sleeve=ex.get("sleeve"), sock=ex.get("sock"))
    d.update(H=Hc, cx=cx, hip_y=hy, hip_half=hh, sh_y=sy, sh_half=sh)
    if who == "grandpa":
        cv = Canvas(40, 360, seed=77)
        W(cv, cv.mask_stroke([(20, 14), (20, 350)], 7), "cane", 35, backrun=0); W(cv, cv.mask_stroke([(4, 22), (14, 8), (26, 18)], 7), "cane", 36, backrun=0)
        cv.save(os.path.join(OUT, "grandpa_cane.png")); d["cane"] = {"grip": [16, 14], "len": 336}
    RIG[who] = d; print(who, flush=True)
json.dump(RIG, open(os.path.join(OUT, "rig.json"), "w"), indent=1)
