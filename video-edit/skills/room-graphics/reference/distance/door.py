#!/usr/bin/env python3
"""Animated room door for the family entrance (ref coords).
The real leaf stands open ~100 deg into the room (left of the doorway). door.py:
  - PLATE: ref with the open leaf removed (wall + parquet painted behind it)
  - TEX:   the real leaf rectified to a flat texture (free edge u=0 .. hinge u=TW, top v=0 .. bottom v=TH)
  - leaf(theta): RGBA of the leaf hinged at the jamb, theta = 0 closed (in the doorway) .. 1 = fully open (real pose)
Floor model shared with family5 (to_floor / to_img); verticals lean like the real lens (k(x))."""
import numpy as np, cv2, math

YH, CAM, F = 193.0, 1.68, 1129.0
W, H = 1920, 1080
def to_floor(p): q = (p[1] - YH) / CAM; return np.array([(p[0] - 960) / q, F / q])
def to_img(P): q = F / P[1]; return np.array([960 + P[0] * q, YH + CAM * q])

ref = cv2.imread("ref.png")
FREE_B, HINGE_B = (1345.0, 727.0), (1530.0, 694.0)          # real open leaf, bottom corners (ref px)
HB = to_floor(HINGE_B); FB = to_floor(FREE_B)
WID = float(np.linalg.norm(FB - HB))
A_OPEN = math.atan2(*(FB - HB)[::-1])
wl = to_floor((1688, 763)) - HB                             # closed: the free edge runs under the far wall edge (no gap)
A_CLOSED = math.atan2(*wl[::-1]); WIDC = float(np.linalg.norm(wl))
ZF = float(FB[1])
def hpx(Z): return 927.0 * ZF / Z                            # leaf height in px (top always above the frame)
def lean(x): return 0.144 + (x - 1400.0) * 0.00022
def lean_free(x, theta):                                     # closed: the free edge follows the measured far-wall edge (lean 0.27)
    w = (1 - min(1.0, theta / 0.35)) ** 2
    return lean(x) * (1 - w) + 0.27 * w

def corners(theta):
    a = A_CLOSED + (A_OPEN - A_CLOSED) * theta
    fb = HB + (WIDC + (WID - WIDC) * theta) * np.array([math.cos(a), math.sin(a)])
    out = []
    for i, P in enumerate((fb, HB)):
        b = to_img(P); h = hpx(P[1]); k = lean_free(b[0], theta) if i == 0 else lean(b[0])
        out.append((b, b + np.array([k * h, -h])))
    (fbi, fti), (hbi, hti) = out
    return np.float32([fti, hti, hbi, fbi])                  # TL(free top), TR(hinge top), BR, BL

TW, TH = 300, 1100
_q = corners(1.0); _q[2] = HINGE_B; _q[3] = FREE_B
_R = np.float32([[0, 0], [TW, 0], [TW, TH], [0, TH]])
_Hm = cv2.getPerspectiveTransform(_q, _R)
TEX = cv2.warpPerspective(ref, _Hm, (TW, TH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
_val = cv2.warpPerspective(np.full((H, W), 255, np.uint8), _Hm, (TW, TH), flags=cv2.INTER_NEAREST, borderValue=0)
for u in range(TW):                                           # rows above the frame top: continue the stile/glass upward
    vv = np.nonzero(_val[:, u] > 0)[0]
    if len(vv): v0 = vv[0] + 3; TEX[:v0, u] = TEX[v0, u]
# real leaf region in ref (to be replaced by the plate when the leaf moves)
LEAF_OPEN = np.zeros((H, W), np.uint8)
_qq = _q.copy(); _qq[2] += (3, 16); _qq[3] += (-16, 18); _qq[0] += (-6, 0)      # the white bottom rail reaches a bit lower
cv2.fillConvexPoly(LEAF_OPEN, np.int32(np.round(_qq)), 1)
LEAF_OPEN = cv2.dilate(LEAF_OPEN, np.ones((7, 7), np.uint8))

# ---------- plate behind the open leaf ----------
def build_plate():
    P = ref.astype(np.float32).copy()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    corner_x = 1392.0
    def floor_y(x):
        return np.where(x < corner_x, 630.0, 700.0 + (x - 1556.0) * 0.42)
    fy = floor_y(xx)
    reg = LEAF_OPEN > 0
    # wall: back wall (left of the corner) and the doorway wall face (right of it), smooth tones from clean samples
    cl = 1392.0 + lean(1392.0) * (630.0 - yy)                # corner line leans like the verticals
    # tones sampled row by row from the clean wall just left of the open leaf (so the fill joins it seamlessly)
    hsv = cv2.cvtColor(ref, cv2.COLOR_BGR2HSV); rows, vals = [], []
    for y in range(0, 640, 8):
        ex = int(FREE_B[0] + 0.144 * (FREE_B[1] - y)); b = ref[y, ex - 45:ex - 6].astype(np.float32); v = hsv[y, ex - 45:ex - 6]
        ok = (v[:, 1] < 40) & (v[:, 2] > 120)
        if ok.sum() >= 12: rows.append(y); vals.append(np.median(b[ok], 0))
    vals = np.array(vals); rows = np.array(rows, np.float32)
    prof = np.stack([np.interp(np.arange(H), rows, cv2.GaussianBlur(vals[:, c:c + 1], (1, 0), 0, sigmaY=2).ravel()) for c in range(3)], 1)
    back = np.broadcast_to(prof[:, None, :], (H, W, 3)).astype(np.float32)
    side = back * np.array([0.955, 0.96, 0.965], np.float32)
    k = np.clip((xx - cl + 1.5) / 3.0, 0, 1)[..., None]
    wall = back * (1 - k) + side * k
    wall *= (1 - 0.10 * np.exp(-np.abs(xx - cl) / 2.0))[..., None]                 # a soft corner line
    # parquet: mirror the clean floor in front of the leaf bottom across the bottom line
    p0, p1 = np.array(FREE_B) + (0, 19), np.array(HINGE_B) + (0, 17)
    n = np.array([p1[1] - p0[1], -(p1[0] - p0[0])]); n /= np.linalg.norm(n)       # unit normal
    if n[1] < 0: n = -n                                                           # pointing down (toward the camera)
    d = (xx - p0[0]) * n[0] + (yy - p0[1]) * n[1]
    mx = xx - 2 * d * n[0] * 1.15; my = yy - 2 * d * n[1] * 1.15
    lo, hi = 745.0, 757.0                                                         # clean parquet band in front of the leaf
    per = 2 * (hi - lo); r_ = np.mod(my - lo, per); my = lo + np.where(r_ > hi - lo, per - r_, r_)
    mx = np.minimum(mx, 1468.0 - np.abs(mx - 1468.0) * (mx > 1468.0))
    flo = cv2.remap(ref, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    flo *= 0.93                                                                  # a touch darker behind the door
    m_wall = (yy < fy)[..., None].astype(np.float32)
    ao = (1 - 0.18 * np.exp(-np.maximum(yy - fy, 0) / 3.0) * (yy >= fy))[..., None]
    fill = wall * m_wall + flo * ao * (1 - m_wall)
    rng = np.random.default_rng(3); fill += rng.normal(0, 2.2, fill.shape).astype(np.float32)
    fill = cv2.GaussianBlur(fill, (0, 0), 0.6)
    a = cv2.GaussianBlur(reg.astype(np.float32), (0, 0), 1.2)[..., None]
    P = P * (1 - a) + fill * a
    return np.clip(P, 0, 255).astype(np.uint8)
PLATE = build_plate()
# ---- Nano Banana Pro reconstruction (closed door, full armchair, wall behind the open leaf), aligned to ref
NB = cv2.imread("nb2_ref.png").astype(np.float32)
_yy0, _xx0 = np.mgrid[0:H, 0:W].astype(np.float32)
HINGE_X = 1522.0 + 0.22 * (694.0 - _yy0)                      # hinge edge of the closed door in NB
WALL_X = 1881.0 - 0.265 * _yy0
DOOR_C = ((_xx0 > HINGE_X - 3) & (_xx0 < WALL_X + 2) & (_yy0 < 775 + 0.4 * (_xx0 - 1522))).astype(np.float32)
_lo = LEAF_OPEN.astype(np.float32) * (1 - np.clip((_xx0 - HINGE_X + 6) / 4, 0, 1))
_lo = cv2.GaussianBlur(_lo, (0, 0), 1.5)
PLATE = np.clip(PLATE.astype(np.float32) * (1 - _lo[..., None]) + NB * _lo[..., None], 0, 255).astype(np.uint8)
CLOSED_A = cv2.GaussianBlur(np.maximum(LEAF_OPEN.astype(np.float32), DOOR_C), (0, 0), 1.2)
SOFA = np.zeros((H, W), np.uint8); cv2.fillPoly(SOFA, [np.int32([(1476, 758), (1705, 752), (1800, 585), (1920, 560), (1920, 1080), (1690, 1080), (1478, 885)])], 1)
SOFA = cv2.GaussianBlur(SOFA.astype(np.float32), (0, 0), 1.5)
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_we = 1881.0 - 0.265 * _yy                                   # measured edge of the white wall (dark->white per row)
JAMB_CLIP = np.clip(_we - _xx + 0.5, 0, 1).astype(np.float32)
SEAM = np.exp(-((_xx - _we + 1.5) ** 2) / 2.0).astype(np.float32)   # thin contact shadow where the leaf meets the wall

def leaf(theta, shade=1.0):
    q = corners(theta)
    Hm = cv2.getPerspectiveTransform(_R, q)
    rgb = cv2.warpPerspective(TEX, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    al = cv2.warpPerspective(np.ones((TH, TW), np.float32), Hm, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    # the leaf's thickness: a thin white edge strip along the free edge while it swings
    if 0.02 < theta < 0.98:
        e = np.zeros((H, W), np.float32)
        a = A_CLOSED + (A_OPEN - A_CLOSED) * theta
        nrm = np.array([-math.sin(a), math.cos(a)]) * 0.04
        fb = HB + (WIDC + (WID - WIDC) * theta) * np.array([math.cos(a), math.sin(a)])
        b0 = to_img(fb); b1 = to_img(fb + nrm)
        h0 = hpx(fb[1]); h1 = hpx((fb + nrm)[1])
        poly = np.int32(np.round([b0, b0 + [lean_free(b0[0], theta) * h0, -h0], b1 + [lean_free(b1[0], theta) * h1, -h1], b1]))
        cv2.fillConvexPoly(e, poly, 1.0); e = cv2.GaussianBlur(e, (0, 0), 0.7)
        rgb = rgb * (1 - e[..., None]) + np.array([214, 218, 218], np.float32) * e[..., None]
        al = np.maximum(al, e)
    rgb *= shade
    if theta < 0.12: rgb *= (1 - 0.35 * SEAM)[..., None]
    al *= JAMB_CLIP if theta < 0.12 else 1.0
    al *= (1 - SOFA)                  # closed: the far jamb (wall edge) is in front of it
    return rgb, al

def theta_at(t):
    """0 closed .. 1 open (the real pose). Unlatch, then a swing that slows into the open position."""
    T0, T1, T2 = 86.70, 86.82, 87.62
    if t <= T0: return 0.0
    if t <= T1: return 0.025 * (t - T0) / (T1 - T0)
    u = min(1.0, (t - T1) / (T2 - T1))
    e = 1 - (1 - u) ** 2.4                                   # pushed, then it glides and settles
    return 0.025 + 0.975 * e

XF0, XF1 = 86.70, 86.92                                       # NB closed door -> animated leaf
def closed_layer():
    A = CLOSED_A * (1 - SOFA)
    return NB.copy(), A, DOOR_C * (1 - SOFA)
def door_layer(t):
    """returns (rgb, alpha, leaf_alpha) in ref coords to put over the base, or None when the real open leaf is right."""
    if t <= XF0: return closed_layer()
    if t < XF1:
        k = (t - XF0) / (XF1 - XF0); k = k * k * (3 - 2 * k)
        r0, a0, l0 = closed_layer(); r1, a1, l1 = _swing(t)
        A = a0 * (1 - k) + a1 * k
        rgb = (r0 * (a0 * (1 - k))[..., None] + r1 * (a1 * k)[..., None]) / np.maximum(A, 1e-4)[..., None]
        return rgb, A, np.maximum(l0 * (1 - k), l1)
    return _swing(t)
def _swing(t):
    th = theta_at(t)
    if th >= 0.999: return None
    rgb, al = leaf(th, 1.0 - 0.05 * math.sin(math.pi * th))
    pl = PLATE.astype(np.float32); pa = cv2.GaussianBlur(LEAF_OPEN.astype(np.float32), (0, 0), 1.2)
    out = pl * pa[..., None] * (1 - al[..., None]) + rgb * al[..., None]
    A = np.maximum(pa, al)
    out = out / np.maximum(A, 1e-4)[..., None]
    return out, A, al

if __name__ == "__main__":
    print("leaf width m", round(WID, 3), "open-closed deg", round(math.degrees(A_OPEN - A_CLOSED), 1))
    for th in (0.0, 0.3, 0.6, 1.0): print(th, corners(th).round(0).tolist())
    cv2.imwrite("review/door_plate.jpg", PLATE[0:820, 1150:1950])
    cv2.imwrite("review/door_tex.jpg", TEX)
    tiles = []
    for th in (0.0, 0.15, 0.4, 0.7):
        rgb, al = leaf(th)
        pl = PLATE.astype(np.float32); o = pl * (1 - al[..., None]) + rgb * al[..., None]
        tiles.append(cv2.resize(o[0:820, 1150:1950].astype(np.uint8), (400, 410)))
    cv2.imwrite("review/door_sweep.jpg", np.hstack(tiles))
