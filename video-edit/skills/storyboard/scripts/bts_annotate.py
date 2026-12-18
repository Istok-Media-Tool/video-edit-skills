#!/usr/bin/env python3
"""Draw distance arrows and labels on a bird's-eye (top-down) behind-the-scenes photo.

The AI picture shows the room from the ceiling; this script adds what an AI
cannot be trusted to write: the person <-> lens distance in metres, where the
COB light points (into the white wall / ceiling, never at the person) and what
each thing is. Positions are given by hand after looking at the picture.

usage: bts_annotate.py in.jpg out.jpg spec.json

spec.json:
{
  "arrows": [   # two-headed measure: person <-> phone
    {"a": [512, 240], "b": [512, 700], "label": "3 m", "sub": "zoom 2x", "color": "#ffd84d"}
  ],
  "beams": [    # one-headed: where the light goes
    {"a": [140, 870], "b": [90, 990], "label": "COB into the white wall", "color": "#ffffff"}
  ],
  "tags": [     # a pill with a leader line to the object
    {"at": [512, 240], "text": "YOU", "pos": [700, 120]}
  ]
}
"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont

FONTS = ["/Library/Fonts/Inter-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "/System/Library/Fonts/Helvetica.ttc"]


def font(size):
    for f in FONTS:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def head(d, tip, frm, col, w):
    ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
    L = w * 4.2
    pts = [tip, (tip[0] - L * math.cos(ang - .45), tip[1] - L * math.sin(ang - .45)),
           (tip[0] - L * math.cos(ang + .45), tip[1] - L * math.sin(ang + .45))]
    d.polygon(pts, fill=col, outline="#1a1714")


def line(d, a, b, col, w, dash=False):
    if not dash:
        d.line([a, b], fill="#1a1714", width=w + 4)
        d.line([a, b], fill=col, width=w)
        return
    n = int(math.dist(a, b) // (w * 4)) or 1
    for i in range(0, n, 2):
        p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
        q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
        d.line([p, q], fill="#1a1714", width=w + 4)
        d.line([p, q], fill=col, width=w)


def pill(d, c, text, size, fg="#1a1714", bg="#ffd84d", sub=None):
    f = font(size)
    fs = font(int(size * .55))
    tw = d.textlength(text, font=f)
    sw = d.textlength(sub, font=fs) if sub else 0
    W = max(tw, sw) + size * .9
    H = size * 1.25 + (size * .7 if sub else 0)
    x0, y0 = c[0] - W / 2, c[1] - H / 2
    d.rounded_rectangle([x0, y0, x0 + W, y0 + H], radius=size * .35, fill=bg, outline="#1a1714", width=3)
    d.text((c[0], y0 + size * .62), text, font=f, fill=fg, anchor="mm")
    if sub:
        d.text((c[0], y0 + size * 1.42), sub, font=fs, fill=fg, anchor="mm")


def main(src, dst, spec):
    im = Image.open(src).convert("RGB")
    s = im.width / 1024
    d = ImageDraw.Draw(im)
    w = max(4, int(7 * s))
    for t in spec.get("tags", []):
        line(d, t["at"], t["pos"], "#ffffff", max(2, w // 2))
        d.ellipse([t["at"][0] - w, t["at"][1] - w, t["at"][0] + w, t["at"][1] + w], fill="#ffffff", outline="#1a1714", width=2)
    for b in spec.get("beams", []):
        col = b.get("color", "#ffffff")
        line(d, b["a"], b["b"], col, w, dash=True)
        head(d, b["b"], b["a"], col, w)
        if b.get("label"):
            pill(d, b.get("label_at", b["b"]), b["label"], int(30 * s), bg=col, sub=b.get("sub"))
    for a in spec.get("arrows", []):
        col = a.get("color", "#ffd84d")
        line(d, a["a"], a["b"], col, w)
        head(d, a["a"], a["b"], col, w)
        head(d, a["b"], a["a"], col, w)
        mid = a.get("label_at", ((a["a"][0] + a["b"][0]) / 2, (a["a"][1] + a["b"][1]) / 2))
        pill(d, mid, a["label"], int(54 * s), bg=col, sub=a.get("sub"))
    for t in spec.get("tags", []):
        pill(d, t["pos"], t["text"], int(26 * s), bg=t.get("bg", "#ffffff"))
    im.save(dst, quality=90)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])))
