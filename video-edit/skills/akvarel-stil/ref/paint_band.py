#!/usr/bin/env python3
"""SoundMusic v7: a watercolour 1930s blues band + string players (Ideas avocado-world hand: muted washes,
values ~0.35-0.85, no outlines). Each figure is painted per animation state:
  guitarist(s)  s = strum phase 0..1  (right hand up -> down)
  bassist(s)    s = pluck phase
  violinist(s, seed) s = bow position 0..1
  cellist(s)    s = bow position
python3 paint_band.py  -> writes figs/<name>_<k>.png"""
import math, os, sys
sys.path.insert(0, os.path.expanduser("$SKILLS/illustrated-story/scripts"))
from watercolor import *

HERE = os.path.dirname(os.path.abspath(__file__))
C = {k: hexc(v) for k, v in dict(
    skinL="#C49A78", skinM="#9A7056", skinD="#6E4E3C",          # warm brown skin
    skin2L="#E6C2A2", skin2M="#C89A7C", skin2D="#9A7260",        # lighter skin (strings)
    hatL="#9A8670", hatM="#6E5E4E", hatD="#4E4238", band="#3E3630",
    shirtL="#F2E6CC", shirtM="#DCCBA8", shirtD="#B09C7C",
    vestL="#7A6E66", vestM="#5A5050", vestD="#403A3C",
    trouL="#A88470", trouM="#86644E", trouD="#5E4838",
    suitL="#7E8CA8", suitM="#5C6A88", suitD="#424C66",         # bassist's blue suit
    blackL="#6A6A74", blackM="#4C4C56", blackD="#36363E",       # strings' concert black (kept >= 0.2)
    gtrL="#F0C886", gtrM="#D49A52", gtrD="#9A6434", gtrDrift="#E8B070",
    woodL="#C68A5A", woodM="#9A5E3A", woodD="#6A3C28", woodDrift="#B8743E",
    neckL="#6A5244", neckD="#463428",
    shoeL="#5E5048", shoeD="#3A302A",
    stoolL="#B49272", stoolD="#7A5E46",
    string="#E8DCC0", hole="#3A2A22",
).items()}


class OC(Canvas):
    """canvas whose drawing coordinates are shifted right by `off` (room for a long guitar neck)"""
    def __init__(self, w, h, seed=1, off=0):
        super().__init__(w, h, seed); self.off = off
    def mask_path(self, polys, f=None):
        return super().mask_path([[((f(p) if f else p)[0] + self.off, (f(p) if f else p)[1]) for p in poly] for poly in polys])
    def mask_stroke(self, pts, width, f=None):
        return super().mask_stroke([((f(p) if f else p)[0] + self.off, (f(p) if f else p)[1]) for p in pts], width)
    def wash(self, mask, **kw):
        if kw.get("highlight"):
            h = kw["highlight"]; kw["highlight"] = (h[0] + self.off, *h[1:])
        if kw.get("streaks"):
            kw["streaks"] = [[(x + self.off, y) for x, y in l] for l in kw["streaks"]]
        return super().wash(mask, **kw)


def W(cv, mask, k, seed, **kw):
    """wash with a palette triple name (k + L/M/D)"""
    a = dict(seed=seed, backrun=0.12, pool=0.4, rim=0.35, grain=0.08)
    if k:
        a.update(light=C[k + "L"], mid=C.get(k + "M"), dark=C[k + "D"])
    a.update(kw)
    cv.wash(mask, **a)


def limb(cv, pts, width, k, seed, **kw):
    W(cv, cv.mask_stroke(pts, width), k, seed, backrun=0.04, **kw)


def ell(cv, cx, cy, rx, ry, rot=0):
    return cv.mask_path(ellipse_poly(cx, cy, rx, ry, rot))


def poly(cv, pts):
    return cv.mask_path([pts])


def head(cv, cx, cy, r, sk, seed, hat=True, tilt=0, hatk="hat"):
    W(cv, ell(cv, cx, cy, r * 0.86, r, tilt), sk, seed, pool=0.45, highlight=(cx - r * 0.3, cy - r * 0.2, r * 0.4, r * 0.5, 0.18))
    # ear + jaw shade
    W(cv, ell(cv, cx + r * 0.55, cy + r * 0.05, r * 0.16, r * 0.24), sk, seed + 1, backrun=0)
    if hat:
        f = xform(rot=tilt, dx=cx, dy=cy)
        crown = [f((x * r, y * r)) for x, y in [(-0.78, -0.42), (-0.7, -1.05), (-0.25, -1.22), (0.1, -1.08), (0.45, -1.22), (0.78, -1.0), (0.82, -0.42)]]
        W(cv, poly(cv, crown), hatk, seed + 2, light_dir=(-0.6, -0.8))
        W(cv, cv.mask_stroke([f((-0.8 * r, -0.5 * r)), f((0.84 * r, -0.5 * r))], r * 0.16), "", seed + 3,
          light=C["band"], dark=C["band"], backrun=0, pool=0.1)
        brim = [f((x * r, y * r)) for x, y in [(-1.3, -0.36), (-0.9, -0.52), (0.9, -0.52), (1.32, -0.4), (1.2, -0.28), (-1.2, -0.25)]]
        W(cv, poly(cv, brim), hatk, seed + 4, light_dir=(-0.3, -1))


def guitarist(s):
    """seated on a stool, facing left (toward the speaker), acoustic guitar on the lap; s = strum 0..1"""
    cv = OC(600, 640, seed=7, off=140)
    # stool
    for k, (a, b) in enumerate([((170, 470), (140, 640)), ((290, 470), (318, 640)), ((240, 478), (236, 640))]):
        limb(cv, [a, b], 13, "stool", 10 + k)
    W(cv, ell(cv, 230, 466, 92, 18), "stool", 14, light_dir=(0, -1))
    # back leg then front leg (trousers) + shoes
    limb(cv, [(262, 450), (180, 486), (172, 600)], 50, "trou", 20, light_dir=(-0.4, -0.9))
    W(cv, ell(cv, 160, 612, 34, 14), "shoe", 21, backrun=0)
    limb(cv, [(236, 440), (140, 462), (122, 598)], 54, "trou", 22, light_dir=(-0.4, -0.9))
    W(cv, ell(cv, 108, 610, 36, 15), "shoe", 23, backrun=0)
    # torso: shirt, then the vest over it
    W(cv, poly(cv, [(196, 262), (300, 262), (308, 330), (290, 452), (206, 456), (190, 330)]), "shirt", 30)
    W(cv, poly(cv, [(196, 276), (232, 270), (246, 360), (240, 456), (206, 456), (192, 336)]), "vest", 31, light_dir=(-0.7, -0.7))
    W(cv, poly(cv, [(266, 270), (300, 274), (306, 334), (290, 452), (256, 456), (262, 360)]), "vest", 32, light_dir=(-0.7, -0.7))
    # fretting arm (far side) behind the guitar neck
    f = xform(rot=28, dx=222, dy=418)
    fh = f((-232, 6))
    limb(cv, [(206, 284), (170, 360), (fh[0] + 14, fh[1] + 12)], 34, "shirt", 40)
    # guitar
    f = xform(rot=28, dx=222, dy=418)
    body = [f((x, y)) for x, y in ellipse_poly(30, 0, 92, 74)[0]]
    upper = [f((x, y)) for x, y in ellipse_poly(-50, 0, 66, 56)[0]]
    W(cv, np.clip(cv.mask_path([body]) + cv.mask_path([upper]), 0, 1), "gtr", 50, drift=C["gtrDrift"], drift_amt=0.35,
      light_dir=(-0.5, -0.9), streaks=[[f((x, y)) for x, y in [(-100, k * 14), (-20, k * 16 + 4), (100, k * 12)]] for k in (-3, -1, 1, 3)],
      streak_amt=0.18, highlight=(*f((-40, -20)), 40, 26, 0.25), pool=0.5)
    W(cv, ell(cv, *f((-14, 0)), 21, 21), "", 51, light=C["hole"], dark=C["hole"], backrun=0, pool=0.1, rim=0.1)
    W(cv, poly(cv, [f(p) for p in [(64, -22), (80, -22), (80, 22), (64, 22)]]), "neck", 52, backrun=0)   # bridge
    neck = [f(p) for p in [(-110, -11), (-300, -9), (-300, 9), (-110, 11)]]
    W(cv, poly(cv, neck), "neck", 53, backrun=0, pool=0.2)
    W(cv, poly(cv, [f(p) for p in [(-298, -14), (-345, -16), (-345, 16), (-298, 14)]]), "neck", 54, backrun=0)
    for k in (-4, 0, 4):
        W(cv, cv.mask_stroke([f((-330, k)), f((72, k * 2.2))], 1.2), "", 55 + k, light=C["string"], dark=C["string"],
          alpha=0.55, backrun=0, pool=0, rim=0, ragged=0.3, grain=0.02)
    # fretting hand on the neck
    W(cv, ell(cv, *fh, 17, 14), "skin", 60, backrun=0)
    # strumming arm: shoulder -> elbow -> hand over the sound hole (moves with s)
    sx, sy = f((10, -30 + 60 * s))
    limb(cv, [(290, 284), (326, 372), (sx + 10, sy)], 36, "shirt", 61)
    W(cv, ell(cv, sx, sy + 2, 18, 15), "skin", 62, backrun=0)
    # head, slightly bowed toward the guitar
    W(cv, poly(cv, [(234, 238), (258, 238), (260, 268), (232, 268)]), "skin", 70, backrun=0)
    head(cv, 244, 208, 40, "skin", 71, tilt=-8)
    return cv


def bassist(s):
    """standing behind an upright bass, facing left; s = pluck 0..1"""
    cv = Canvas(400, 960, seed=17)
    # legs + shoes (behind the bass)
    limb(cv, [(250, 600), (240, 760), (236, 925)], 48, "suit", 10, light_dir=(-0.4, -0.9))
    limb(cv, [(290, 600), (306, 760), (316, 925)], 46, "suit", 11, light_dir=(-0.4, -0.9))
    W(cv, ell(cv, 222, 935, 36, 14), "shoe", 12, backrun=0)
    W(cv, ell(cv, 330, 935, 34, 14), "shoe", 13, backrun=0)
    # torso: jacket over shirt, tie
    W(cv, poly(cv, [(214, 330), (332, 330), (346, 400), (334, 630), (226, 634), (206, 400)]), "suit", 20)
    W(cv, poly(cv, [(256, 332), (290, 332), (284, 404), (262, 404)]), "shirt", 21, backrun=0)
    W(cv, poly(cv, [(268, 338), (280, 338), (284, 396), (272, 408), (264, 396)]), "wood", 22, backrun=0)
    # far arm up to the neck
    limb(cv, [(226, 350), (186, 400), (184, 380)], 38, "suit", 23)
    # bass: body (two lobes + waist), neck, scroll, f-holes, strings, endpin
    body = cv.mask_path(parse_path("M170,470 C 130,470 104,500 108,548 C 112,590 94,610 92,660 C 88,740 120,800 170,806 "
                                   "C 220,800 252,740 248,660 C 246,610 228,590 232,548 C 236,500 210,470 170,470 Z"))
    W(cv, body, "wood", 30, drift=C["woodDrift"], drift_amt=0.4, light_dir=(-0.6, -0.8),
      streaks=[[(170 + u, 480), (170 + u * 1.25, 640), (170 + u, 795)] for u in (-50, -22, 22, 50)], streak_amt=0.16,
      highlight=(140, 560, 34, 70, 0.22), pool=0.55)
    W(cv, poly(cv, [(162, 140), (178, 140), (182, 480), (158, 480)]), "neck", 31, backrun=0)
    W(cv, poly(cv, [(150, 470), (190, 470), (186, 640), (154, 640)]), "neck", 32, backrun=0, alpha=0.9)   # fingerboard on body
    W(cv, ell(cv, 172, 118, 17, 24), "wood", 33, backrun=0)
    W(cv, ell(cv, 176, 112, 8, 9), "neck", 34, backrun=0)
    for x0 in (128, 212):
        W(cv, cv.mask_stroke([(x0, 610), (x0 + (6 if x0 < 170 else -6), 650), (x0, 700)], 4), "", 35 + x0,
          light=C["hole"], dark=C["hole"], backrun=0, pool=0, rim=0)
    W(cv, poly(cv, [(156, 690), (186, 690), (184, 702), (158, 702)]), "neck", 36, backrun=0)      # bridge
    for k in (-6, -2, 2, 6):
        W(cv, cv.mask_stroke([(170 + k, 140), (170 + k * 1.6, 760)], 1.3), "", 37 + k, light=C["string"],
          dark=C["string"], alpha=0.5, backrun=0, pool=0, rim=0, ragged=0.3, grain=0.02)
    W(cv, cv.mask_stroke([(170, 800), (170, 935)], 5), "neck", 40, backrun=0)
    # hands: fretting hand on the neck, plucking hand by the fingerboard end (moves with s)
    W(cv, ell(cv, 180, 384, 17, 15), "skin", 41, backrun=0)
    px = 196 - 18 * s
    limb(cv, [(318, 356), (336, 470), (px + 14, 560)], 40, "suit", 42)
    W(cv, ell(cv, px, 572, 18, 16), "skin", 43, backrun=0)
    # head
    W(cv, poly(cv, [(258, 296), (288, 296), (290, 336), (256, 336)]), "skin", 50, backrun=0)
    head(cv, 270, 262, 42, "skin", 51, tilt=-6, hatk="vest")
    return cv


def violinist(s, seed=0, flip=False):
    """seated, violin under the chin pointing left, bow arm on the right; s = bow 0..1"""
    cv = Canvas(300, 470, seed=27 + seed)
    for k, (a, b) in enumerate([((110, 330), (96, 470)), ((200, 330), (214, 470))]):
        limb(cv, [a, b], 10, "stool", 10 + k + seed)
    W(cv, ell(cv, 156, 328, 66, 12), "stool", 12 + seed)
    limb(cv, [(170, 316), (100, 336), (92, 450)], 40, "black", 13 + seed)
    W(cv, ell(cv, 80, 456, 26, 11), "shoe", 14 + seed, backrun=0)
    limb(cv, [(186, 318), (128, 350), (128, 452)], 40, "black", 15 + seed)
    W(cv, ell(cv, 118, 458, 26, 11), "shoe", 16 + seed, backrun=0)
    W(cv, poly(cv, [(124, 170), (210, 170), (218, 230), (204, 330), (130, 334), (118, 230)]), "black", 17 + seed)
    W(cv, poly(cv, [(156, 170), (178, 170), (174, 220), (160, 220)]), "shirt", 18 + seed, backrun=0)
    # fiddle arm (far) holding the scroll
    limb(cv, [(132, 186), (88, 232), (54, 186)], 28, "black", 19 + seed)
    # violin from chin to the left
    f = xform(rot=24, dx=128, dy=160)
    vb = cv.mask_path(parse_path("M0,-24 C 20,-24 28,-12 26,0 C 28,12 20,24 0,24 C -10,24 -14,14 -24,14 "
                                 "C -40,14 -50,22 -60,18 C -70,12 -70,-12 -60,-18 C -50,-22 -40,-14 -24,-14 C -14,-14 -10,-24 0,-24 Z"), f)
    W(cv, vb, "wood", 20 + seed, drift=C["woodDrift"], drift_amt=0.4, backrun=0.05, pool=0.5)
    W(cv, poly(cv, [f(p) for p in [(-60, -4), (-112, -3), (-112, 3), (-60, 4)]]), "neck", 21 + seed, backrun=0)
    W(cv, ell(cv, *f((-118, 0)), 7, 6), "wood", 22 + seed, backrun=0)
    W(cv, ell(cv, *f((-104, 2)), 10, 8), "skin2", 23 + seed, backrun=0)
    # bow across the strings near the bridge, moving with s
    bx, by = f((-22, 0))
    off = (s - 0.5) * 130
    ang = math.radians(24 + 90 - 8)
    ux, uy = math.cos(ang - math.pi / 2), math.sin(ang - math.pi / 2)
    a = (bx + ux * (off - 95) + 10, by + uy * (off - 95))
    b = (bx + ux * (off + 95) + 10, by + uy * (off + 95))
    W(cv, cv.mask_stroke([a, b], 3.4), "", 24 + seed, light=C["string"], dark=C["shirtD"], backrun=0, pool=0, rim=0, grain=0.02)
    W(cv, cv.mask_stroke([(a[0] - 3, a[1] - 3), (b[0] - 3, b[1] - 3)], 2.0), "neck", 124 + seed, backrun=0, pool=0, rim=0)
    hand = (bx + ux * (off + 80) + 10, by + uy * (off + 80))
    limb(cv, [(206, 190), (236, 260), (hand[0] + 8, hand[1] + 6)], 28, "black", 25 + seed)
    W(cv, ell(cv, *hand, 12, 11), "skin2", 26 + seed, backrun=0)
    W(cv, poly(cv, [(158, 140), (180, 140), (180, 172), (156, 172)]), "skin2", 27 + seed, backrun=0)
    head(cv, 166, 118, 30, "skin2", 28 + seed, hat=False, tilt=14)
    # hair cap
    W(cv, cv.mask_path(parse_path("M140,104 C 142,80 186,74 194,100 C 186,96 168,92 150,104 Z")), "hat", 29 + seed, backrun=0)
    if flip:
        im = cv.image().transpose(0)
        return im
    return cv.image()


def cellist(s, seed=0):
    """seated, cello between the knees, bow horizontal; s = bow 0..1"""
    cv = Canvas(340, 520, seed=41 + seed)
    for k, (a, b) in enumerate([((150, 350), (136, 520)), ((240, 350), (254, 520))]):
        limb(cv, [a, b], 11, "stool", 10 + k)
    W(cv, ell(cv, 196, 348, 70, 13), "stool", 12)
    limb(cv, [(190, 340), (120, 380), (110, 500)], 42, "black", 13)
    limb(cv, [(214, 340), (250, 390), (262, 500)], 42, "black", 14)
    W(cv, ell(cv, 98, 506, 28, 12), "shoe", 15, backrun=0)
    W(cv, ell(cv, 276, 506, 28, 12), "shoe", 16, backrun=0)
    W(cv, poly(cv, [(160, 180), (248, 180), (256, 240), (244, 352), (166, 356), (152, 240)]), "black", 17)
    W(cv, poly(cv, [(194, 180), (216, 180), (212, 230), (198, 230)]), "shirt", 18, backrun=0)
    # cello, leaning against the chest, neck past the left side of the head
    g = xform(scale=1.12, rot=-12, ox=180, oy=490, dx=176, dy=506)
    body = cv.mask_path(parse_path("M180,300 C 150,300 136,320 140,350 C 142,372 128,384 128,410 C 126,460 150,490 180,492 "
                                   "C 210,490 234,460 232,410 C 232,384 218,372 220,350 C 224,320 210,300 180,300 Z"), g)
    W(cv, body, "wood", 20, drift=C["woodDrift"], drift_amt=0.4, highlight=(*g((160, 340)), 20, 40, 0.22), pool=0.5)
    W(cv, poly(cv, [g(p) for p in [(174, 130), (186, 130), (188, 300), (172, 300)]]), "neck", 21, backrun=0)
    W(cv, ell(cv, *g((180, 122)), 10, 13), "wood", 22, backrun=0)
    W(cv, cv.mask_stroke([g((180, 490)), g((180, 520))], 4), "neck", 23, backrun=0)
    for x0 in (156, 204):
        W(cv, cv.mask_stroke([g((x0, 390)), g((x0 + (4 if x0 < 180 else -4), 410)), g((x0, 432))], 3), "", 24 + x0,
          light=C["hole"], dark=C["hole"], backrun=0, pool=0, rim=0)
    # far arm to the neck
    nh = g((180, 236))
    limb(cv, [(196, 196), (150, 260), (nh[0] + 8, nh[1] + 4)], 30, "black", 26)
    W(cv, ell(cv, *nh, 12, 11), "skin2", 27, backrun=0)
    # bow, horizontal across the strings
    off = (s - 0.5) * 140
    bc = g((180, 440))
    a, b = (bc[0] + off - 110, bc[1] + 4), (bc[0] + off + 110, bc[1])
    W(cv, cv.mask_stroke([a, b], 3.6), "", 28, light=C["string"], dark=C["shirtD"], backrun=0, pool=0, rim=0, grain=0.02)
    W(cv, cv.mask_stroke([(a[0], a[1] - 3), (b[0], b[1] - 3)], 2.2), "neck", 128, backrun=0, pool=0, rim=0)
    hx = bc[0] + off + 92
    limb(cv, [(246, 196), (272, 330), (hx, bc[1] - 4)], 30, "black", 29)
    W(cv, ell(cv, hx, bc[1], 13, 12), "skin2", 30, backrun=0)
    W(cv, poly(cv, [(214, 150), (238, 150), (238, 182), (212, 182)]), "skin2", 31, backrun=0)
    head(cv, 226, 122, 32, "skin2", 32, hat=False, tilt=-10)
    W(cv, cv.mask_path(parse_path("M200,106 C 202,80 250,78 258,104 C 246,96 226,94 208,108 Z")), "hat", 33, backrun=0)
    return cv.image()


if __name__ == "__main__":
    out = os.path.join(HERE, "figs"); os.makedirs(out, exist_ok=True)
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    for k in range(N):
        s = 0.5 - 0.5 * math.cos(2 * math.pi * k / max(N, 1)) if N > 1 else 0.4
        guitarist(s).save(f"{out}/guitar_{k}.png")
        bassist(s).save(f"{out}/bass_{k}.png")
        violinist(s, 0).save(f"{out}/vio1_{k}.png")
        violinist(1 - s, 3).save(f"{out}/vio2_{k}.png")
        cellist(s).save(f"{out}/cello_{k}.png")
        print("state", k, flush=True)
