#!/usr/bin/env python3
"""Cartoon bird's-eye view of a camera setup, drawn from the plan's numbers.

Comic look (thick outlines, flat colours, Bangers labels), everything to
scale so a beginner sees at once:
  YOU - where you sit;  the iPhone on its tripod 2-3 m away (metre arrow + zoom);
  the COB light standing ~0.6 m in front of the WHITE WALL and pointing INTO it
  (beam + glow + the soft light coming back) - never at you;
  the MONITOR close to you, where you can see it.
Each of the four is circled and named.

    from cartoon_plan import cartoon
    svg = cartoon(plan)          # plan = the setup's "plan" dict from shots.json
"""
import math
from html import escape

INK = "#1d1a17"
S = 100            # px per metre
FONT = "Bangers,Impact,sans-serif"
TXT = "-apple-system,system-ui,sans-serif"


def _t(x, y, s, size=14, fill=INK, anchor="middle", font=TXT, w=800, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" font-weight="{w}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def _pill_size(text, size, sub=None):
    w = len(text) * size * .52 + 22
    if sub: w = max(w, len(sub) * 7.0 + 20)
    return w, size + 12 + (15 if sub else 0)


def _pill(x, y, text, size=17, bg="#fff", fg=INK, sub=None, font=FONT):
    w, h = _pill_size(text, size, sub)
    out = (f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="9" fill="{bg}" '
           f'stroke="{INK}" stroke-width="2.5"/>'
           + _t(x, y - h / 2 + size + 3, text, size, fg, font=font, w=400 if font == FONT else 900, extra='letter-spacing=".04em"' if font == FONT else ''))
    if sub: out += _t(x, y + h / 2 - 7, sub, 11.5, fg, w=700)
    return out


def _ring(x, y, r, col):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{INK}" stroke-width="7" opacity=".9"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{col}" stroke-width="4.5" '
            f'stroke-dasharray="14 7"/>')


def _defs():
    return f'''<defs>
<pattern id="parq" width="28" height="28" patternUnits="userSpaceOnUse">
 <rect width="28" height="28" fill="#c98f55"/>
 <path d="M0 14 L14 0 M14 28 L28 14 M0 28 L14 14 L28 28 M14 14 L28 0" stroke="#a96f3b" stroke-width="1.6" fill="none"/>
</pattern>
<pattern id="rugp" width="22" height="22" patternUnits="userSpaceOnUse">
 <rect width="22" height="22" fill="#a8442f"/><circle cx="11" cy="11" r="3.2" fill="#d9a35b"/>
 <circle cx="0" cy="0" r="2" fill="#6e2a1f"/><circle cx="22" cy="22" r="2" fill="#6e2a1f"/>
</pattern>
<radialGradient id="glow"><stop offset="0" stop-color="#fff6c8" stop-opacity="1"/>
 <stop offset=".55" stop-color="#ffe79a" stop-opacity=".55"/><stop offset="1" stop-color="#ffe79a" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe066" stop-opacity=".85"/>
 <stop offset="1" stop-color="#fff3b0" stop-opacity=".55"/></linearGradient>
<marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
 <path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker>
<marker id="ahw" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.4" markerHeight="4.4" orient="auto">
 <path d="M0 0 L10 5 L0 10 z" fill="#f3b61f" stroke="{INK}" stroke-width="1"/></marker>
</defs>'''


def _person(x, y, seat):
    s = ""
    if seat == "armchair":
        s += (f'<rect x="{x - 52}" y="{y - 50}" width="104" height="92" rx="22" fill="#d8c7a3" stroke="{INK}" stroke-width="3"/>'
              f'<rect x="{x - 36}" y="{y - 34}" width="72" height="70" rx="12" fill="#e9dcbc" stroke="{INK}" stroke-width="2"/>')
    else:   # a chair at a table
        s += f'<rect x="{x - 32}" y="{y - 42}" width="64" height="30" rx="7" fill="#7a5232" stroke="{INK}" stroke-width="3"/>'
    # shoulders + arms forward + head (seen from above, facing down the picture)
    s += (f'<path d="M{x - 34} {y + 4} q-6 26 4 40" stroke="{INK}" stroke-width="13" stroke-linecap="round" fill="none"/>'
          f'<path d="M{x + 34} {y + 4} q6 26 -4 40" stroke="{INK}" stroke-width="13" stroke-linecap="round" fill="none"/>'
          f'<path d="M{x - 34} {y + 4} q-6 26 4 40" stroke="#7a4128" stroke-width="8" stroke-linecap="round" fill="none"/>'
          f'<path d="M{x + 34} {y + 4} q6 26 -4 40" stroke="#7a4128" stroke-width="8" stroke-linecap="round" fill="none"/>'
          f'<circle cx="{x - 29}" cy="{y + 46}" r="6" fill="#e8b48f" stroke="{INK}" stroke-width="2"/>'
          f'<circle cx="{x + 29}" cy="{y + 46}" r="6" fill="#e8b48f" stroke="{INK}" stroke-width="2"/>'
          f'<ellipse cx="{x}" cy="{y}" rx="40" ry="20" fill="#7a4128" stroke="{INK}" stroke-width="3"/>'
          f'<circle cx="{x}" cy="{y}" r="17" fill="#e8b48f" stroke="{INK}" stroke-width="3"/>'
          f'<path d="M{x - 16} {y - 4} a16 16 0 0 1 32 0 q-16 -6 -32 0z" fill="#3a2a20" stroke="{INK}" stroke-width="2"/>'
          f'<path d="M{x - 4} {y + 15} l4 7 l4 -7z" fill="#e8b48f" stroke="{INK}" stroke-width="1.5"/>')
    return s


def _tripod(x, y, col="#2f6fd6", label_phone=True):
    s = ""
    for a in (210, 330, 90):
        r = math.radians(a)
        s += f'<line x1="{x}" y1="{y}" x2="{x + 30 * math.cos(r):.1f}" y2="{y + 30 * math.sin(r):.1f}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
    if label_phone:
        s += (f'<rect x="{x - 22}" y="{y - 9}" width="44" height="18" rx="4" fill="{col}" stroke="{INK}" stroke-width="3"/>'
              f'<circle cx="{x}" cy="{y - 9}" r="4.5" fill="#111" stroke="#fff" stroke-width="1.5"/>')
    return s


def _cob(x, y, dirn):
    """COB light on a stand; dirn = 'down' (into the wall below) or 'up' (ceiling: drawn as glow)."""
    s = _tripod(x, y, label_phone=False)
    if dirn == "ceiling":
        return s + (f'<rect x="{x - 18}" y="{y - 18}" width="36" height="36" rx="6" fill="#2a2a2a" stroke="{INK}" stroke-width="3"/>'
                    f'<circle cx="{x}" cy="{y}" r="13" fill="#fff3b0" stroke="{INK}" stroke-width="2.5"/>')
    return s + (f'<rect x="{x - 16}" y="{y - 34}" width="32" height="40" rx="6" fill="#2a2a2a" stroke="{INK}" stroke-width="3"/>'
                f'<path d="M{x - 16} {y + 6} L{x - 28} {y + 34} L{x + 28} {y + 34} L{x + 16} {y + 6} z" fill="#3a3a3a" stroke="{INK}" stroke-width="3"/>'
                f'<ellipse cx="{x}" cy="{y + 34}" rx="28" ry="6" fill="#fff3b0" stroke="{INK}" stroke-width="2.5"/>')


def _monitor(x, y, ang):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
            f'<rect x="-34" y="-6" width="68" height="44" rx="5" fill="#b9bec4" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="-27" y="2" width="54" height="26" rx="3" fill="#8b9097"/>'
            f'<rect x="-34" y="-30" width="68" height="24" rx="5" fill="#2b2f36" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="-29" y="-26" width="58" height="16" rx="2" fill="#7cc4ff"/>'
            f'<circle cx="0" cy="-18" r="5" fill="#e8b48f"/></g>')


def cartoon(p):
    view = p.get("view", "front")
    seat = p.get("seat", "armchair" if view == "front" else "table")
    d = float(p.get("distance", 3.0 if view != "insert" else 2.0))
    zoom = p.get("lens", 2)
    key = p.get("key", "wall")
    side = -1 if p.get("key_side", "left") == "left" else 1
    RW = 6.0                                   # room width, m
    W = RW * S + 40; cx = W / 2
    top = 54                                   # back wall thickness (px)
    ys = top + (0.85 if seat == "armchair" else 0.75) * S          # person
    if view == "insert":
        tbl = (cx - 0.75 * S, ys + 0.32 * S, 1.5 * S, 0.62 * S)     # the table they sit at
        yref = ys + 0.62 * S                                        # the hands / the object
    else:
        tbl = (cx - 0.42 * S, ys + 0.58 * S, 0.84 * S, 0.42 * S)    # small table in front
        yref = ys
    yc = yref + d * S                         # phone
    ywall = yc + 1.25 * S                     # white wall behind the phone
    H = ywall + 70
    ylight = ywall - 0.62 * S - 34            # COB stands ~0.6 m in front of the wall
    xlight = cx + side * 1.8 * S
    xmon, ymon = cx + 1.65 * S, ys + 1.35 * S  # monitor: close to you, beside the camera line
    out = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" class="cartoon-plan" role="img" '
           f'aria-label="Bird\'s-eye cartoon of the setup">', _defs()]
    # room
    out.append(f'<rect x="20" y="{top}" width="{RW * S:.0f}" height="{ywall - top:.0f}" fill="url(#parq)" stroke="{INK}" stroke-width="4"/>')
    out.append(f'<rect x="8" y="8" width="{W - 16:.0f}" height="{top - 8}" rx="6" fill="#6b4a33" stroke="{INK}" stroke-width="4"/>')
    out.append(_t(cx, top - 16, "BACK WALL", 15, "#f4e6cf", font=FONT, w=400, extra='letter-spacing=".08em"'))
    rx0, ry0 = cx - 1.9 * S, top + 0.25 * S
    out.append(f'<rect x="{rx0:.0f}" y="{ry0:.0f}" width="{3.8 * S:.0f}" height="{(yc - 0.35 * S) - ry0:.0f}" rx="10" fill="url(#rugp)" stroke="{INK}" stroke-width="3"/>'
               f'<rect x="{rx0 + 12:.0f}" y="{ry0 + 12:.0f}" width="{3.8 * S - 24:.0f}" height="{(yc - 0.35 * S) - ry0 - 24:.0f}" rx="6" fill="none" stroke="#e1b064" stroke-width="5"/>')
    # white wall + glow
    out.append(f'<rect x="8" y="{ywall:.0f}" width="{W - 16:.0f}" height="58" rx="6" fill="#fbfaf6" stroke="{INK}" stroke-width="4"/>')
    # field of view (vertical 9:16 video)
    half = math.atan(10.125 / (24 * zoom))
    wv = (yc - yref) * math.tan(half)
    out.append(f'<path d="M{cx:.1f} {yc - 10:.1f} L{cx - wv:.1f} {yref - 25:.1f} L{cx + wv:.1f} {yref - 25:.1f} z" fill="#2f6fd6" opacity=".13"/>')
    # table
    tx, ty, tw, th = tbl
    out.append(f'<rect x="{tx:.0f}" y="{ty:.0f}" width="{tw:.0f}" height="{th:.0f}" rx="8" fill="#7a4d2b" stroke="{INK}" stroke-width="3"/>')
    out.append(_person(cx, ys, seat))
    if view == "insert":
        out.append(f'<rect x="{cx - 26:.0f}" y="{yref - 26:.0f}" width="52" height="34" rx="3" fill="#f2e6c9" stroke="{INK}" stroke-width="2.5"/>'
                   f'<line x1="{cx}" y1="{yref - 26:.0f}" x2="{cx}" y2="{yref + 8:.0f}" stroke="{INK}" stroke-width="2"/>')
    else:
        out.append(f'<circle cx="{cx - 18:.0f}" cy="{ty + th / 2:.0f}" r="8" fill="#e9e0c7" stroke="{INK}" stroke-width="2"/>'
                   f'<circle cx="{cx + 16:.0f}" cy="{ty + th / 2:.0f}" r="10" fill="#a0703a" stroke="{INK}" stroke-width="2"/>')
    # light: beam + wall glow + soft light back
    if key == "ceiling":
        out.append(f'<circle cx="{xlight:.0f}" cy="{ylight:.0f}" r="70" fill="url(#glow)"/>')
    else:
        mouth = ylight + 40
        out.append(f'<ellipse cx="{xlight:.0f}" cy="{ywall + 6:.0f}" rx="150" ry="46" fill="url(#glow)"/>')
        out.append(f'<path d="M{xlight - 26:.0f} {mouth:.0f} L{xlight - 95:.0f} {ywall:.0f} L{xlight + 95:.0f} {ywall:.0f} L{xlight + 26:.0f} {mouth:.0f} z" '
                   f'fill="url(#beam)" stroke="#e0a800" stroke-width="2" stroke-dasharray="6 5"/>')
        # soft light bouncing back from the wall toward you
        for dx in (-50, 50):
            x0 = xlight + dx * .9
            out.append(f'<path d="M{x0:.0f} {ywall - 10:.0f} Q{(x0 + cx) / 2 + dx:.0f} {(ywall + ys) / 2 + 40:.0f} {cx + dx * .5:.0f} {ys + 1.25 * S:.0f}" '
                       f'fill="none" stroke="#f3b61f" stroke-width="3.5" stroke-dasharray="3 9" stroke-linecap="round" marker-end="url(#ahw)" opacity=".95"/>')
    out.append(_cob(xlight, ylight, key))
    out.append(_tripod(cx, yc))
    if p.get("monitor", True):
        ang = math.degrees(math.atan2(ys - ymon, cx - xmon)) + 90
        out.append(_monitor(xmon, ymon, ang))
    if p.get("backlight"):
        bx, by = cx - side * 1.2 * S, top + 0.35 * S
        out.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="34" fill="url(#glow)"/>'
                   f'<rect x="{bx - 12:.0f}" y="{by - 12:.0f}" width="24" height="24" rx="5" fill="#2a2a2a" stroke="{INK}" stroke-width="2.5"/>'
                   + _t(bx, by + 34, "backlight (optional)", 11.5, INK, w=800))
    # distance arrow person/hands -> phone
    ax = cx + wv + 30 if view == "insert" else cx
    a0, a1 = (yref + 14, yc - 14) if view == "insert" else (ys + 70 if seat == "armchair" else ys + 60, yc - 16)
    if view != "insert":
        a0 = ty + th + 10
        out.append(f'<line x1="{cx}" y1="{ys + 22:.0f}" x2="{cx}" y2="{ty - 4:.0f}" stroke="{INK}" stroke-width="3" stroke-dasharray="5 5"/>')
    out.append(f'<line x1="{ax:.0f}" y1="{a0:.0f}" x2="{ax:.0f}" y2="{a1:.0f}" stroke="#fff" stroke-width="9"/>'
               f'<line x1="{ax:.0f}" y1="{a0:.0f}" x2="{ax:.0f}" y2="{a1:.0f}" stroke="{INK}" stroke-width="4" marker-start="url(#ah)" marker-end="url(#ah)"/>')
    dist = f"{d:g} m".replace(".", ",") if d % 1 else f"{int(d)} m"
    out.append(_pill(ax, (a0 + a1) / 2, dist, 30, "#ffd84d", sub=f"iPhone zoom {zoom}×", font=TXT))
    # light <-> wall gap
    if key != "ceiling":
        gx = xlight + side * 58
        out.append(f'<line x1="{gx:.0f}" y1="{ylight + 42:.0f}" x2="{gx:.0f}" y2="{ywall - 3:.0f}" stroke="{INK}" stroke-width="2.5" marker-start="url(#ah)" marker-end="url(#ah)"/>'
                   + _t(gx + side * 8, (ylight + 42 + ywall) / 2 + 4, "~0.6 m", 12, INK, "start" if side > 0 else "end"))
    out.append(_t(cx + (1.2 * S if side < 0 else -1.2 * S), ywall + 36, "WHITE WALL", 22, INK, font=FONT, w=400, extra='letter-spacing=".08em"'))
    # rings + labels
    who = "YOUR HANDS" if view == "insert" else "YOU"
    rings = [((cx, yref if view == "insert" else ys + 6), 62 if view != "insert" else 52, "#ff5a5a", who, None, "left"),
             ((cx, yc), 46, "#2f6fd6", "IPHONE", f"tripod · zoom {zoom}×", "right"),
             ((xlight, ylight + 6), 58, "#f3b61f", "COB LIGHT", "into the wall, not at you", "above"),
             ]
    if p.get("monitor", True):
        rings.append(((xmon, ymon), 52, "#38b26b", "MONITOR", "close to you", "above"))
    for (x, y), r, col, name, sub, _ in rings:
        out.append(_ring(x, y, r, col))
    for (x, y), r, col, name, sub, where in rings:
        w, h = _pill_size(name, 19, sub)
        if where == "left": lx, ly = x - r - w / 2 - 6, y
        elif where == "right": lx, ly = x + r + w / 2 + 6, y
        elif where == "below": lx, ly = x, y + r + h / 2 + 4
        else: lx, ly = x, y - r - h / 2 - 4
        lx = min(W - w / 2 - 6, max(w / 2 + 6, lx))
        out.append(_pill(lx, ly, name, 19, col, "#fff" if col in ("#2f6fd6", "#ff5a5a", "#38b26b") else INK, sub))
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    import json, sys
    d = json.load(open(sys.argv[1]))
    for st in d["shoot"]["setups"]:
        if st.get("plan") and st["plan"].get("view") in ("front", "insert"):
            open(f"{sys.argv[2]}_{st['id']}.svg", "w").write(cartoon(st["plan"]))
            print(st["id"])
