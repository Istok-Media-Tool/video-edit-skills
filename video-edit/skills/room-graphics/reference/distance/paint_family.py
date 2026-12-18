#!/usr/bin/env python3
"""Distance v10: the family repainted in OUR watercolour hand (Ideas avocado world / SoundMusic band): muted washes,
no outlines, values ~0.35-0.9, a pooled rim, paper grain; faces only as two soft eye dots + a blush.
Front-facing, standing, feet on the bottom rows of the canvas (family4.py scales them by the room's perspective).
Writes wc_<name>.png (dad, grandpa, aunt, girl, kid).   python3 paint_family.py"""
import math, os, sys
sys.path.insert(0, os.path.expanduser("$SKILLS/illustrated-story/scripts"))
from watercolor import *

HERE = os.path.dirname(os.path.abspath(__file__))
C = {k: hexc(v) for k, v in dict(
    skinL="#F0D2B8", skinM="#DCB092", skinD="#B48A70",
    hairL="#9A7860", hairM="#76584A", hairD="#56423A",
    whiteL="#F4F0E8", whiteM="#DEDAD2", whiteD="#B4B0AA",
    shirtL="#9CB0C2", shirtM="#7890A6", shirtD="#56687E",           # dad: grey-blue shirt
    trouL="#B49C88", trouM="#8E7664", trouD="#68564A",
    cardL="#A8B89A", cardM="#82967A", cardD="#5E705C",               # grandpa cardigan
    teeL="#E6E2D2", teeM="#CCC8B6", teeD="#A6A290",
    ochL="#D8B47A", ochM="#B48E58", ochD="#8A6A42",                  # grandpa trousers
    dressL="#D29A84", dressM="#B47864", dressD="#8A5848",            # aunt terracotta dress
    greenL="#B6C8A6", greenM="#94AC86", greenD="#6E8466",            # girl green dress
    stripeL="#D6A08A", stripeM="#BC806A", stripeD="#94604E",
    creamL="#F4EAD6", creamM="#E6D8BC", creamD="#C4B496",
    shortL="#8C9CA6", shortM="#6E7E8A", shortD="#52606A",
    shoeL="#7A685C", shoeD="#4E4038",
    caneL="#8A6A50", caneD="#5A4434",
    leafL="#E8D8B0", leafD="#8AA090",
    eye="#4A3A34", blush="#E8A296",
).items()}


def W(cv, mask, k, seed, **kw):
    a = dict(seed=seed, backrun=0.12, pool=0.4, rim=0.35, grain=0.08)
    if k:
        a.update(light=C[k + "L"], mid=C.get(k + "M"), dark=C[k + "D"])
    a.update(kw)
    cv.wash(mask, **a)


def ell(cv, cx, cy, rx, ry, rot=0):
    return cv.mask_path(ellipse_poly(cx, cy, rx, ry, rot))


def poly(cv, pts):
    return cv.mask_path([pts])


def limb(cv, pts, width, k, seed, **kw):
    W(cv, cv.mask_stroke(pts, width), k, seed, backrun=0.04, **kw)


def face(cv, cx, cy, r, seed, hairk="hair", glasses=False):
    W(cv, ell(cv, cx, cy, r * 0.84, r), "skin", seed, pool=0.42, highlight=(cx - r * 0.25, cy - r * 0.3, r * 0.4, r * 0.4, 0.15))
    for s in (-1, 1):
        W(cv, ell(cv, cx + s * r * 0.86, cy + r * 0.08, r * 0.14, r * 0.22), "skin", seed + 2 + s, backrun=0)       # ears
        W(cv, ell(cv, cx + s * r * 0.33, cy - r * 0.02, r * 0.075, r * 0.1), "", seed + 5 + s, light=C["eye"],
          dark=C["eye"], backrun=0, pool=0, rim=0, alpha=0.85, ragged=0.4, grain=0.02)
        W(cv, ell(cv, cx + s * r * 0.48, cy + r * 0.3, r * 0.17, r * 0.11), "", seed + 8 + s, light=C["blush"],
          dark=C["blush"], backrun=0, pool=0, rim=0, alpha=0.35, grain=0.02)
    W(cv, cv.mask_stroke([(cx - r * 0.2, cy + r * 0.45), (cx, cy + r * 0.55), (cx + r * 0.2, cy + r * 0.45)], max(1.5, r * 0.06)),
      "", seed + 11, light=C["skinD"], dark=C["skinD"], backrun=0, pool=0, rim=0, alpha=0.7)
    if glasses:
        for s in (-1, 1):
            ring = np.clip(ell(cv, cx + s * r * 0.36, cy - r * 0.02, r * 0.27, r * 0.24) - ell(cv, cx + s * r * 0.36, cy - r * 0.02, r * 0.2, r * 0.17), 0, 1)
            W(cv, ring, "", seed + 12 + s, light=C["hairM"], dark=C["hairD"], backrun=0, pool=0, rim=0, alpha=0.8)


def leg_pair(cv, hipy, footy, cx, gap, width, k, seed, shoe=True):
    for i, s in enumerate((-1, 1)):
        limb(cv, [(cx + s * gap, hipy), (cx + s * gap * 1.05, (hipy + footy) / 2), (cx + s * gap * 1.1, footy - 10)], width, k, seed + i,
             light_dir=(-0.5, -0.9))
        if shoe:
            W(cv, ell(cv, cx + s * gap * 1.1 + s * width * 0.18, footy - 6, width * 0.62, width * 0.26), "shoe", seed + 4 + i, backrun=0)


def arms(cv, sh_y, cx, half, hand_y, width, k, seed, out=8, hands=True):
    for i, s in enumerate((-1, 1)):
        limb(cv, [(cx + s * half, sh_y), (cx + s * (half + out), (sh_y + hand_y) / 2), (cx + s * (half + out * 0.6), hand_y)], width, k, seed + i)
        if hands:
            W(cv, ell(cv, cx + s * (half + out * 0.6), hand_y + width * 0.45, width * 0.42, width * 0.5), "skin", seed + 3 + i, backrun=0)


def dad():
    cv = Canvas(300, 760, seed=3)
    cx = 150
    leg_pair(cv, 400, 750, cx, 24, 44, "trou", 10)
    W(cv, poly(cv, [(92, 182), (208, 182), (216, 250), (206, 416), (94, 416), (84, 250)]), "shirt", 20,
      streaks=[[(110 + k * 22, 200), (106 + k * 22, 400)] for k in range(5)], streak_amt=0.12)
    W(cv, poly(cv, [(140, 182), (160, 182), (156, 205), (144, 205)]), "skin", 21, backrun=0)
    W(cv, poly(cv, [(126, 176), (150, 200), (174, 176), (168, 194), (150, 212), (132, 194)]), "shirt", 22, backrun=0, alpha=0.9)
    arms(cv, 196, cx, 58, 400, 32, "shirt", 30, out=10)
    W(cv, poly(cv, [(140, 150), (160, 150), (162, 186), (138, 186)]), "skin", 40, backrun=0)
    face(cv, cx, 112, 44, 41)
    W(cv, cv.mask_path(parse_path("M104,104 C 100,62 128,50 152,52 C 186,52 200,72 196,104 C 188,86 170,78 150,80 C 130,80 114,88 104,104 Z")),
      "hair", 50, backrun=0.05)
    return cv


def grandpa():
    cv = Canvas(320, 740, seed=5)
    cx = 150
    leg_pair(cv, 400, 730, cx, 24, 44, "och", 10)
    W(cv, poly(cv, [(98, 190), (206, 190), (210, 250), (204, 410), (100, 410), (92, 250)]), "tee", 20)
    for s, xs in ((-1, (96, 146)), (1, (156, 208))):            # cardigan halves
        x0, x1 = xs
        W(cv, poly(cv, [(x0, 188), (x1, 196), (x1 - 4 * s, 430), (x0 + 2 * s, 432), (x0 - 6, 250)]), "card", 21 + s,
          streaks=[[(x0 + 12, 210), (x0 + 10, 420)], [(x1 - 12, 210), (x1 - 12, 420)]], streak_amt=0.15)
    arms(cv, 204, cx, 58, 396, 34, "card", 30, out=12)
    # cane in the right hand (viewer's right)
    W(cv, cv.mask_stroke([(224, 410), (232, 730)], 7), "cane", 35, backrun=0)
    W(cv, cv.mask_stroke([(206, 408), (222, 398), (236, 410)], 7), "cane", 36, backrun=0)
    W(cv, poly(cv, [(140, 160), (160, 160), (162, 194), (138, 194)]), "skin", 40, backrun=0)
    face(cv, cx, 124, 44, 41, glasses=True)
    W(cv, cv.mask_path(parse_path("M104,120 C 100,94 110,80 124,84 C 128,96 120,108 118,124 Z")), "white", 50, backrun=0)
    W(cv, cv.mask_path(parse_path("M196,120 C 200,94 190,80 176,84 C 172,96 180,108 182,124 Z")), "white", 51, backrun=0)
    W(cv, ell(cv, 150, 84, 26, 10), "white", 52, backrun=0, alpha=0.6)
    return cv


def aunt():
    cv = Canvas(320, 740, seed=7)
    cx = 160
    leg_pair(cv, 600, 730, cx, 20, 28, "skin", 10)
    dress = cv.mask_path(parse_path("M112,186 C 136,178 184,178 208,186 C 218,240 214,300 210,330 C 236,420 250,520 254,610 "
                                    "C 200,624 120,624 66,610 C 70,520 84,420 110,330 C 106,300 102,240 112,186 Z"))
    W(cv, dress, "dress", 20, streaks=[[(100 + k * 30, 340), (90 + k * 34, 600)] for k in range(6)], streak_amt=0.12)
    r = np.random.default_rng(3)
    dots = np.zeros((cv.h, cv.w), np.float32)
    for _ in range(34):
        x, y = r.uniform(80, 240), r.uniform(200, 600)
        dots = np.maximum(dots, ell(cv, x, y, 7, 4, r.uniform(0, 180)))
    W(cv, np.clip(dots * dress, 0, 1), "leaf", 21, backrun=0, pool=0.1, alpha=0.7)
    for i, sg in enumerate((-1, 1)):
        limb(cv, [(cx + sg * 46, 200), (cx + sg * 50, 236)], 30, "dress", 28 + i)                # short sleeve
        limb(cv, [(cx + sg * 48, 228), (cx + sg * 54, 286), (cx + sg * 24, 328)], 20, "skin", 30 + i)
    # little bag held in front with both hands
    W(cv, poly(cv, [(136, 330), (184, 330), (190, 380), (130, 380)]), "och", 34, backrun=0)
    W(cv, cv.mask_stroke([(144, 330), (160, 312), (176, 330)], 4), "och", 35, backrun=0)
    for s in (-1, 1):
        W(cv, ell(cv, cx + s * 22, 330, 13, 11), "skin", 36 + s, backrun=0)
    W(cv, poly(cv, [(150, 150), (170, 150), (172, 190), (148, 190)]), "skin", 40, backrun=0)
    # big curly hair behind and around the face
    hair = np.zeros((cv.h, cv.w), np.float32)
    for k, (x, y, rr) in enumerate([(116, 88, 34), (150, 64, 38), (190, 70, 36), (214, 104, 32), (104, 128, 30), (214, 146, 30),
                                    (110, 168, 26), (208, 180, 24), (160, 56, 30)]):
        hair = np.maximum(hair, ell(cv, x, y, rr, rr * 0.92))
    W(cv, hair, "hair", 50, backrun=0.3, pool=0.5, drift=C["hairL"], drift_amt=0.4)
    face(cv, cx, 122, 42, 41)
    W(cv, cv.mask_path(parse_path("M120,108 C 124,80 144,72 162,74 C 184,74 200,88 202,110 C 190,94 176,90 160,92 C 142,92 128,98 120,108 Z")), "hair", 60, backrun=0)
    return cv


def girl():
    cv = Canvas(240, 560, seed=9)
    cx = 120
    leg_pair(cv, 400, 552, cx, 14, 22, "skin", 10)
    W(cv, cv.mask_path(parse_path("M86,150 C 104,142 136,142 154,150 C 162,200 176,320 192,420 C 150,432 90,432 48,420 "
                                  "C 64,320 78,200 86,150 Z")), "green", 20, streaks=[[(70 + k * 24, 220), (62 + k * 28, 410)] for k in range(5)],
      streak_amt=0.12)
    arms(cv, 160, cx, 38, 330, 20, "skin", 30, out=6)
    W(cv, poly(cv, [(112, 124), (128, 124), (130, 152), (110, 152)]), "skin", 40, backrun=0)
    W(cv, cv.mask_path(parse_path("M150,70 C 176,74 184,104 176,138 C 170,120 160,98 150,90 Z")), "hair", 49, backrun=0)   # ponytail
    face(cv, cx, 88, 38, 41)
    W(cv, cv.mask_path(parse_path("M84,90 C 80,56 104,40 124,42 C 150,44 162,62 158,92 C 150,72 134,64 118,66 C 102,68 90,76 84,90 Z")),
      "hair", 50, backrun=0.05)
    return cv


def kid():
    cv = Canvas(220, 480, seed=11)
    cx = 110
    leg_pair(cv, 330, 472, cx, 14, 22, "skin", 10)
    for s in (-1, 1):
        W(cv, poly(cv, [(cx + s * 4, 420), (cx + s * 30, 420), (cx + s * 30, 446), (cx + s * 4, 446)]), "cream", 12 + s, backrun=0)   # socks
    W(cv, poly(cv, [(70, 300), (150, 300), (158, 370), (114, 372), (110, 340), (106, 372), (62, 370)]), "short", 15)
    tee = poly(cv, [(66, 156), (154, 156), (180, 196), (162, 214), (154, 200), (156, 310), (64, 310), (66, 200), (58, 214), (40, 196)])
    W(cv, tee, "cream", 20)
    st = np.zeros((cv.h, cv.w), np.float32)
    for y in range(172, 310, 22):
        st = np.maximum(st, cv.mask_stroke([(30, y), (190, y + 2)], 9))
    W(cv, np.clip(st * tee, 0, 1), "stripe", 21, backrun=0, pool=0.1, alpha=0.9)
    for i, s in enumerate((-1, 1)):
        limb(cv, [(cx + s * 58, 210), (cx + s * 60, 260), (cx + s * 58, 296)], 18, "skin", 30 + i)
        W(cv, ell(cv, cx + s * 58, 302, 9, 10), "skin", 33 + i, backrun=0)
    W(cv, poly(cv, [(102, 128), (118, 128), (120, 158), (100, 158)]), "skin", 40, backrun=0)
    face(cv, cx, 90, 40, 41)
    W(cv, cv.mask_path(parse_path("M72,92 C 64,56 92,36 112,40 C 140,38 160,58 152,92 C 148,80 142,74 136,82 C 130,70 120,70 112,76 "
                                  "C 104,66 92,70 88,80 C 82,76 76,84 72,92 Z")), "hair", 50, backrun=0.05)
    return cv


if __name__ == "__main__":
    for name, fn in [("dad", dad), ("grandpa", grandpa), ("aunt", aunt), ("girl", girl), ("kid", kid)]:
        fn().save(os.path.join(HERE, f"wc_{name}.png"))
        print(name, flush=True)
