#!/usr/bin/env python3
"""Monitor v9 - the airport marshaller repainted in the course's watercolour hand = the SoundMusic band
(paint_band.py): tall slender figure, small head, long limbs, muted palette (values ~0.35-0.85), no outlines,
no drawn eyes / mouth (nose bump + ear only), band wash settings.
Profile (facing LEFT, the compositor mirrors it) + back view (facing the aircraft = Istok).
  mar_torso  360x520 hip (180,440) shoulder (186,276)      mar_btorso 300x440 hip (150,400) shoulders (106,252)/(194,252)
  mar_thigh  pivot (60,30) L1        mar_shin / mar_bshin pivot (70,30) L2        mar_knee / mar_elbow discs (40,40)
  mar_uarm   pivot (50,30) LU        mar_farm_open / _thumb pivot (50,30) LF      mar_wand (+ _cone) grip (30,176)
python3 paint_marshal.py -> figs/"""
import os, sys
sys.path.insert(0, os.path.expanduser("$SKILLS/illustrated-story/scripts"))
from watercolor import Canvas, ellipse_poly, hexc

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs"); os.makedirs(OUT, exist_ok=True)
C = {k: hexc(v) for k, v in dict(                         # SoundMusic band palette + muted marshaller colours
    suitL="#7E8CA8", suitM="#5C6A88", suitD="#424C66",
    trouL="#6E7890", trouM="#535C74", trouD="#3C4458",
    vestL="#D2C48E", vestM="#B2A272", vestD="#80724E",
    reflL="#EDE5D2", reflD="#CBBFA6",
    skinL="#E6C2A2", skinM="#C89A7C", skinD="#9A7260",
    capL="#6A6A74", capM="#4C4C56", capD="#36363E",
    mufL="#C68A5A", mufM="#9A5E3A", mufD="#6A3C28",
    shoeL="#5E5048", shoeD="#3A302A",
    wandL="#F0C890", wandM="#D49E66", wandD="#A0704A",
).items()}
L1, L2, LU, LF = 115.0, 112.0, 84.0, 78.0


def W(cv, mask, k, seed, **kw):
    a = dict(seed=seed, backrun=0.12, pool=0.4, rim=0.35, grain=0.08)
    if k: a.update(light=C[k + "L"], mid=C.get(k + "M"), dark=C[k + "D"])
    a.update(kw); cv.wash(mask, **a)


def ell(cv, cx, cy, rx, ry, rot=0): return cv.mask_path(ellipse_poly(cx, cy, rx, ry, rot))
def poly(cv, pts): return cv.mask_path([pts])
def limb(cv, pts, w, k, seed, **kw): W(cv, cv.mask_stroke(pts, w), k, seed, backrun=0.04, **kw)


def torso():
    cv = Canvas(360, 520, seed=81)
    W(cv, poly(cv, [(160, 258), (210, 256), (224, 296), (226, 380), (222, 452), (146, 454), (136, 404), (136, 330), (144, 286)]),
      "suit", 11, light_dir=(-0.8, -0.6))
    W(cv, poly(cv, [(150, 272), (214, 270), (224, 312), (224, 444), (146, 446), (139, 400), (139, 318)]), "vest", 12,
      light_dir=(-0.8, -0.6))
    for y in (372, 404):
        W(cv, poly(cv, [(139, y), (224, y - 1), (224, y + 10), (139, y + 11)]), "refl", 13 + y, backrun=0, alpha=0.75)
    W(cv, poly(cv, [(174, 244), (194, 244), (196, 268), (172, 268)]), "skin", 20, backrun=0)           # neck
    cx, cy, r = 184, 222, 30
    W(cv, ell(cv, cx, cy, r * 0.86, r), "skin", 21, pool=0.45, highlight=(cx - r * 0.3, cy - r * 0.2, r * 0.4, r * 0.5, 0.18))
    W(cv, ell(cv, cx - r * 0.86, cy + 4, 6, 7), "skin", 22, backrun=0)                                # nose bump
    limb(cv, [(cx + 8, cy - 2), (cx + 2, cy - 30), (cx - 6, cy - 34)], 6, "cap", 23)                   # ear-defender band
    W(cv, ell(cv, cx + 9, cy + 2, 11, 14), "muf", 24, light_dir=(-0.6, -0.8))                          # cup over the ear
    crown = [(cx - 27, cy - 14), (cx - 24, cy - 30), (cx - 4, cy - 38), (cx + 18, cy - 34), (cx + 28, cy - 16)]
    W(cv, poly(cv, crown), "cap", 25, light_dir=(-0.6, -0.8))
    W(cv, poly(cv, [(cx - 24, cy - 18), (cx - 50, cy - 13), (cx - 47, cy - 8), (cx - 22, cy - 12)]), "cap", 26, backrun=0)
    return cv


def back_torso():
    cv = Canvas(300, 440, seed=91)
    W(cv, poly(cv, [(100, 236), (200, 236), (212, 262), (204, 404), (96, 404), (88, 262)]), "suit", 11, light_dir=(-0.4, -0.9))
    W(cv, poly(cv, [(104, 244), (196, 244), (206, 270), (200, 396), (100, 396), (94, 270)]), "vest", 12, light_dir=(-0.4, -0.9))
    for y in (330, 362):
        W(cv, poly(cv, [(96, y), (204, y), (204, y + 11), (96, y + 11)]), "refl", 13 + y, backrun=0, alpha=0.75)
    W(cv, poly(cv, [(116, 248), (128, 248), (188, 326), (176, 326)]), "refl", 15, backrun=0, alpha=0.55)   # soft X
    W(cv, poly(cv, [(172, 248), (184, 248), (124, 326), (112, 326)]), "refl", 16, backrun=0, alpha=0.55)
    W(cv, poly(cv, [(140, 204), (160, 204), (162, 244), (138, 244)]), "skin", 20, backrun=0)
    cx, cy, r = 150, 184, 30
    W(cv, ell(cv, cx, cy, r * 0.9, r), "skin", 21, pool=0.4)
    W(cv, poly(cv, [(cx - 26, cy - 4), (cx + 26, cy - 4), (cx + 22, cy + 20), (cx, cy + 26), (cx - 22, cy + 20)]), "", 22,
      light=hexc("#8A7464"), dark=hexc("#5E4E42"), backrun=0.05, alpha=0.9)                           # hair at the nape
    W(cv, poly(cv, [(cx - 29, cy - 6), (cx - 26, cy - 26), (cx, cy - 36), (cx + 26, cy - 26), (cx + 29, cy - 6)]), "cap", 23)
    limb(cv, [(cx - 30, cy + 2), (cx - 22, cy - 32), (cx + 22, cy - 32), (cx + 30, cy + 2)], 6, "cap", 24)
    for sx in (-1, 1): W(cv, ell(cv, cx + sx * 30, cy + 4, 10, 14), "muf", 26 + sx, light_dir=(-0.4, -0.8))
    return cv


def thigh():
    cv = Canvas(120, int(L1 + 70), seed=72)
    limb(cv, [(60, 30), (60, 30 + L1 * 0.55), (60, 30 + L1)], 46, "trou", 10, light_dir=(-0.4, -0.9))
    return cv


def shin(back=False):
    cv = Canvas(140, int(L2 + 80), seed=73)
    limb(cv, [(70, 30), (70, 30 + L2 * 0.6), (70, 30 + L2)], 40, "trou", 10, light_dir=(-0.4, -0.9))
    if back: W(cv, ell(cv, 70, 30 + L2 + 6, 22, 11), "shoe", 11, backrun=0)
    else: W(cv, ell(cv, 54, 30 + L2 + 6, 30, 11), "shoe", 11, backrun=0)
    return cv


def disc(r, k, seed):
    cv = Canvas(80, 80, seed=seed)
    W(cv, ell(cv, 40, 40, r, r), k, 10, backrun=0.03, pool=0.3, rim=0.2, light_dir=(-0.4, -0.9))
    return cv


def uarm():
    cv = Canvas(100, int(LU + 60), seed=74)
    limb(cv, [(50, 30), (50, 30 + LU)], 30, "suit", 10, light_dir=(-0.6, -0.8))
    return cv


def farm(hand):
    cv = Canvas(100, int(LF + 80), seed=75)
    limb(cv, [(50, 30), (50, 30 + LF)], 26, "suit", 10, light_dir=(-0.6, -0.8))
    y = 30 + LF
    W(cv, ell(cv, 50, y + 8, 12, 13), "skin", 11, backrun=0)
    if hand == "thumb": limb(cv, [(45, y + 12), (45, y + 26)], 7, "skin", 12)
    return cv


def wand(cone_only=False):
    cv = Canvas(60, 210, seed=77)
    W(cv, poly(cv, [(20, 16), (40, 16), (38, 162), (22, 162)]), "wand", 10, light_dir=(-0.3, -0.95), pool=0.3)
    W(cv, ell(cv, 30, 18, 10, 5), "", 11, light=hexc("#F8E2B8"), dark=hexc("#F4CE8E"), backrun=0, alpha=0.9)
    if not cone_only:
        W(cv, poly(cv, [(22, 160), (38, 160), (37, 194), (23, 194)]), "cap", 12, backrun=0)
    return cv


if __name__ == "__main__":
    torso().save(f"{OUT}/mar_torso.png"); back_torso().save(f"{OUT}/mar_btorso.png")
    thigh().save(f"{OUT}/mar_thigh.png"); shin().save(f"{OUT}/mar_shin.png"); shin(True).save(f"{OUT}/mar_bshin.png")
    disc(23, "trou", 66).save(f"{OUT}/mar_knee.png"); disc(15, "suit", 67).save(f"{OUT}/mar_elbow.png")
    uarm().save(f"{OUT}/mar_uarm.png")
    for h in ("open", "thumb"): farm(h).save(f"{OUT}/mar_farm_{h}.png")
    wand().save(f"{OUT}/mar_wand.png"); wand(True).save(f"{OUT}/mar_wand_cone.png")
    print("ok")
