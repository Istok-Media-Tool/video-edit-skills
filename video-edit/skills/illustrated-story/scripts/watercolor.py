#!/usr/bin/env python3
"""
Watercolor / gouache painter for illustrated-story assets: each shape is a WASH, not a flat fill.

A wash = colour that drifts between two (or three) hues across the shape, darker pooling at the edge
(where real watercolour dries), visible brush streaks that follow the form, a slightly ragged soft
edge and paper grain. Shapes are given as SVG-like paths (M / C / L / Z, absolute) or ellipses.

    from watercolor import Canvas, parse_path, xform
    cv = Canvas(400, 400)
    cv.wash(cv.mask_path(parse_path(AVO), xform(scale=1.5, rot=-12, dx=200, dy=210)),
            light=(0.62, 0.75, 0.30), dark=(0.16, 0.29, 0.11), streaks=meridians(...))
    cv.save("avocado.png")

Pure numpy / OpenCV / PIL, deterministic (seeded).
"""
import math
import re

import cv2
import numpy as np
from PIL import Image, ImageDraw


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _noise(h, w, scale, seed):
    r = np.random.default_rng(seed)
    n = r.random((max(2, int(h / scale)) + 3, max(2, int(w / scale)) + 3)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    return (n - n.min()) / (n.max() - n.min() + 1e-6)


def fbm(h, w, seed, scales=(140, 50, 16), weights=(0.55, 0.3, 0.15)):
    return sum(wt * _noise(h, w, s, seed * 7 + i) for i, (s, wt) in enumerate(zip(scales, weights)))


# ---------- paths ----------
def parse_path(d, n=22):
    """M/L/C/Z absolute path -> list of polygons [(x, y), ...]"""
    toks = re.findall(r"[MLCZmlcz]|-?\d*\.?\d+(?:e-?\d+)?", d)
    polys, cur, i, pt = [], [], 0, (0, 0)
    while i < len(toks):
        t = toks[i]
        if t in "Mm":
            if cur: polys.append(cur)
            pt = (float(toks[i + 1]), float(toks[i + 2])); cur = [pt]; i += 3
            while i < len(toks) and toks[i] not in "MLCZmlcz":   # implicit lineto
                pt = (float(toks[i]), float(toks[i + 1])); cur.append(pt); i += 2
        elif t in "Ll":
            i += 1
            while i < len(toks) and toks[i] not in "MLCZmlcz":
                pt = (float(toks[i]), float(toks[i + 1])); cur.append(pt); i += 2
        elif t in "Cc":
            i += 1
            while i < len(toks) and toks[i] not in "MLCZmlcz":
                c = [float(x) for x in toks[i:i + 6]]; i += 6
                p0, p1, p2, p3 = pt, (c[0], c[1]), (c[2], c[3]), (c[4], c[5])
                for k in range(1, n + 1):
                    s = k / n; u = 1 - s
                    cur.append((u ** 3 * p0[0] + 3 * u * u * s * p1[0] + 3 * u * s * s * p2[0] + s ** 3 * p3[0],
                                u ** 3 * p0[1] + 3 * u * u * s * p1[1] + 3 * u * s * s * p2[1] + s ** 3 * p3[1]))
                pt = p3
        else:
            i += 1
    if cur: polys.append(cur)
    return polys


def xform(scale=1.0, rot=0.0, dx=0.0, dy=0.0, ox=0.0, oy=0.0, sx=None, sy=None):
    """point transform: move origin (ox, oy) to 0, scale, rotate (deg), translate to (dx, dy)"""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    kx, ky = (sx or scale), (sy or scale)
    def f(p):
        x, y = (p[0] - ox) * kx, (p[1] - oy) * ky
        return (x * c - y * s + dx, x * s + y * c + dy)
    return f


def ellipse_poly(cx, cy, rx, ry, rot=0, n=64):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [[(cx + rx * math.cos(a) * c - ry * math.sin(a) * s, cy + rx * math.cos(a) * s + ry * math.sin(a) * c)
             for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]]


# ---------- canvas ----------
class Canvas:
    def __init__(self, w, h, seed=1):
        self.w, self.h, self.seed = w, h, seed
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.X, self.Y = xx, yy
        self.paper = _noise(h, w, 2.2, seed + 99) * 0.6 + _noise(h, w, 7, seed + 98) * 0.4

    def mask_path(self, polys, f=None):
        im = Image.new("L", (self.w * 2, self.h * 2), 0)
        d = ImageDraw.Draw(im)
        for poly in polys:
            pts = [f(p) if f else p for p in poly]
            d.polygon([(x * 2, y * 2) for x, y in pts], fill=255)
        return np.asarray(im.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255

    def mask_stroke(self, pts, width, f=None):
        im = Image.new("L", (self.w * 2, self.h * 2), 0)
        pts = [f(p) if f else p for p in pts]
        ImageDraw.Draw(im).line([(x * 2, y * 2) for x, y in pts], fill=255, width=int(width * 2), joint="curve")
        return np.asarray(im.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255

    def wash(self, mask, light, dark, mid=None, light_dir=(-0.55, -0.85), radial=None, seed=0,
             streaks=(), streak_col=None, streak_amt=0.45, pool=0.55, pool_w=None, ragged=1.0, alpha=0.96,
             bloom=0.22, highlight=None, grain=0.13, blend="over", drift=None, drift_amt=0.5, rim=0.5, backrun=0.25):
        """Paint one watercolour wash into the canvas.
        light / dark / mid: colours (0-1); light_dir: where the light comes from (unit-ish vector),
        or radial=(cx, cy) for a centre-out wash. streaks: list of polylines [(x, y), ...] (brush marks),
        pool: darkening at the edge, ragged: edge roughness, bloom: blotchy colour variation,
        highlight: (cx, cy, rx, ry, strength) a soft wet light spot."""
        h, w = self.h, self.w
        sd = self.seed * 31 + seed
        if mask.max() <= 0.01:
            return
        ys, xs = np.where(mask > 0.5)
        if len(xs) == 0:
            return
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        size = max(x1 - x0, y1 - y0, 8)
        nz = fbm(h, w, sd, scales=(size * 0.6, size * 0.22, size * 0.07))
        # ragged, soft edge
        sig = max(0.6, size * 0.008) * ragged
        mb = cv2.GaussianBlur(mask, (0, 0), sig)
        fine = _noise(h, w, max(2.0, size * 0.015), sd + 3)
        m = np.clip((mb - 0.5 + ((nz - 0.5) * 0.22 + (fine - 0.5) * 0.18) * ragged) * 6.0 + 0.5, 0, 1)
        m = cv2.GaussianBlur(m, (0, 0), 0.6)
        # tone across the shape
        if radial:
            rr = np.hypot(self.X - radial[0], self.Y - radial[1]) / (size * 0.55)
            t = np.clip(rr, 0, 1)
        else:
            dx, dy = light_dir; n = math.hypot(dx, dy) or 1; dx, dy = -dx / n, -dy / n
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            t = ((self.X - cx) * dx + (self.Y - cy) * dy) / (size * 0.62) * 0.5 + 0.5
        t = np.clip(t + (nz - 0.5) * 0.45, 0, 1)
        L, D = np.array(light, np.float32), np.array(dark, np.float32)
        if mid is not None:
            M = np.array(mid, np.float32)
            col = np.where((t < 0.5)[..., None], L + (M - L) * (t / 0.5)[..., None], M + (D - M) * ((t - 0.5) / 0.5)[..., None])
        else:
            col = L + (D - L) * t[..., None]
        if drift is not None:
            dn = np.clip((fbm(h, w, sd + 11, scales=(size * 0.5, size * 0.18, size * 0.06)) - 0.45) * 2.2, 0, 1) * drift_amt
            col = col * (1 - dn[..., None]) + np.array(drift, np.float32) * dn[..., None]
        # blotches (blooms) - pigment settling unevenly
        bl = fbm(h, w, sd + 5, scales=(size * 0.35, size * 0.12, size * 0.05))
        col = col * (1 - bloom * (bl - 0.5))[..., None]
        # darker pooling at the dried edge
        dist = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
        pw = pool_w or max(2.0, size * 0.045)
        edge = np.exp(-dist / pw) * pool
        col = col * (1 - 0.55 * edge)[..., None]
        rw = max(1.2, size * 0.008)
        rimm = np.exp(-dist / rw) * rim * (0.6 + 0.8 * (nz - 0.5) + 0.4)
        col = col * (1 - 0.5 * np.clip(rimm, 0, 1))[..., None]
        # back-runs (cauliflower blooms): pale patches with a hard darker border
        if backrun > 0:
            bn = fbm(h, w, sd + 17, scales=(size * 0.25, size * 0.09, size * 0.03))
            th = np.quantile(bn[m > 0.5], 0.82) if (m > 0.5).any() else 1
            inside = np.clip((bn - th) * 25, 0, 1)
            border = np.clip(1 - np.abs(bn - th) * 60, 0, 1)
            col = col + (1 - col) * (inside * backrun * 0.55)[..., None]
            col = col * (1 - border * backrun * 0.35)[..., None]
        # brush streaks following the form
        if streaks:
            sl = np.zeros((h, w), np.float32)
            for k, line in enumerate(streaks):
                pts = np.array(line, np.float32)
                nseg = len(pts) - 1
                for j in range(nseg):
                    taper = math.sin(math.pi * (j + 0.5) / nseg)            # thin - thick - thin
                    wdt = max(1, int(round(size * 0.02 * (0.35 + taper))))
                    cv2.line(sl, tuple(np.round(pts[j]).astype(int)), tuple(np.round(pts[j + 1]).astype(int)),
                             float(0.55 + 0.45 * taper), wdt, cv2.LINE_AA)
            sl = cv2.GaussianBlur(sl, (0, 0), max(0.6, size * 0.0035)) * m
            sl = sl * (0.65 + 0.7 * (_noise(h, w, max(2, size * 0.02), sd + 23) - 0.3))
            sc = np.array(streak_col if streak_col is not None else D * 0.75, np.float32)
            k_ = (sl * streak_amt)[..., None]
            col = col * (1 - k_) + sc * k_
        if highlight:
            hx, hy, hrx, hry, hs = highlight
            g = np.exp(-(((self.X - hx) / hrx) ** 2 + ((self.Y - hy) / hry) ** 2)) * hs
            g = g * (0.7 + 0.6 * (nz - 0.5))
            col = col + (1 - col) * g[..., None]
        # paper grain (granulation)
        col = col * (1 - grain * (self.paper - 0.5) * 2)[..., None]
        col = np.clip(col, 0, 1)
        a = m * alpha * (0.86 + 0.14 * nz)
        if blend == "multiply":      # glazing over what is already there (overlapping washes darken)
            under = self.rgb
            col = np.where((self.a > 0.01)[..., None], col * (under * 0.55 + 0.45), col)
        out_a = a + self.a * (1 - a)
        self.rgb = np.where(out_a[..., None] > 1e-5,
                            (col * a[..., None] + self.rgb * (self.a * (1 - a))[..., None]) / np.maximum(out_a, 1e-5)[..., None], 0)
        self.a = out_a

    def image(self):
        rgba = np.dstack([self.rgb, self.a])
        return Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA")

    def save(self, path):
        self.image().save(path)


def meridians(top, bottom, half_width, n=7, bulge=0.9, seed=0, jitter=0.08, steps=14):
    """brush marks running from a top point to a bottom point around a round body (like the ribs of a fig)"""
    r = np.random.default_rng(seed)
    (tx, ty), (bx, by) = top, bottom
    out = []
    for k in range(n):
        u = (k + 0.5) / n * 2 - 1 + r.uniform(-jitter, jitter)           # -1..1 across the body
        s0, s1 = r.uniform(0.12, 0.35), r.uniform(0.7, 0.95)              # each stroke covers part of the length
        line = []
        for j in range(steps + 1):
            s = s0 + (s1 - s0) * j / steps
            x = tx + (bx - tx) * s + u * half_width * math.sin(math.pi * min(1, s * bulge + 0.08)) * 0.92
            y = ty + (by - ty) * s
            line.append((x, y))
        out.append(line)
    return out
