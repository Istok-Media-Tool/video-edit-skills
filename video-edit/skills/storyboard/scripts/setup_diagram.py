"""Drawn "how to film it" for the storyboard page: a bird's-eye floor plan per camera setup,
the iPhone screen with the zoom button to tap, and a "how to film - the basics" section.
Everything is plain SVG drawn from numbers (no AI images), so distances, lens angles and
the light path are exact. The rules come from Istok's mini course (lessons 03 WhyMyReels,
04 Light, 06 WideClose, 08 Monitor, 09 Distance, 11 MiseEnScene, 12 SoundMusic); see
../references/filming_iphone.md.

A setup in shots.json gets "plan" (all keys optional):
  {"view": "front" | "insert" | "top" | "location",
   "seat": "armchair" | "table" | "sofa" | "desk" | "standing",
   "distance": 3,            metres from the phone to you: ALWAYS 2-3 m (insert: 2 m to the hands, zoom 3x)
   "lens": 2,                the zoom to tap or dial: 1.6 - 5 (never 1x or 0.5x)
   "height": "eye level",    camera height, in words
   "key": "wall" | "ceiling" | "softbox",   how the one big soft light is made
   "key_side": "left" | "right",            where the COB light stands
   "backlight": true,        optional second light behind you (hair, long shadows)
   "projector": false,       optional leaf / window shadow on the background
   "monitor": true,          a laptop / screen beside the phone mirroring the iPhone
   "mic": "lav",             lav mic on a cable, colour of the shirt
   "frame": 3,               which storyboard frame to show on the iPhone screen (default: the first)
   "notes": ["..."],         short extra tips under the drawing
   "bts": "bts/A.jpg"}       a behind-the-scenes picture of the setup (path next to shots.json), shown on top
"""
import html, math

esc = lambda x: html.escape(str(x))
INK, MUTE, PAPER = "#2e2925", "#7a6f66", "#fffdf7"
LIGHT, LIGHT_SOFT, CAM, YOU, WOOD = "#ffcf3f", "rgba(255,207,63,.28)", "#2f6fd6", "#e8a777", "#b98a5e"
PX = 72  # pixels per metre on the floor plan


def _hfov_half(z):
    """Half the horizontal angle of a vertical 9:16 iPhone video at zoom z (1x = 24 mm equiv.)."""
    return math.atan(10.125 / (24.0 * max(z, 0.5)))


def _t(x, y, s, size=11, w=400, anchor="middle", fill=INK, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" '
            f'fill="{fill}" {extra}>{esc(s)}</text>')


def _arrow_defs():
    return ('<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>'
            '<marker id="ahl" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#d9a400"/></marker>'
            '<radialGradient id="glow"><stop offset="0" stop-color="#ffe27a" stop-opacity=".75"/>'
            '<stop offset="1" stop-color="#ffe27a" stop-opacity="0"/></radialGradient>'
            '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="6" stroke="{MUTE}" stroke-width="1"/></pattern></defs>')


def _phone_tripod(x, y, ang=-90):
    """Phone on a tripod seen from above, pointing at angle ang (degrees, -90 = up the page)."""
    legs = "".join(f'<line x1="{x}" y1="{y}" x2="{x + 15*math.cos(math.radians(a)):.1f}" '
                   f'y2="{y + 15*math.sin(math.radians(a)):.1f}" stroke="{INK}" stroke-width="2"/>' for a in (30, 150, 270))
    return (legs + f'<g transform="translate({x},{y}) rotate({ang + 90})">'
            f'<rect x="-11" y="-4" width="22" height="8" rx="2" fill="{CAM}" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="0" cy="-4" r="2.2" fill="{INK}"/></g>')


def _cob(x, y, ang):
    """COB light from above: a lamp head with its beam direction ang."""
    r = math.radians(ang)
    return (f'<g transform="translate({x},{y}) rotate({ang})"><rect x="-9" y="-7" width="16" height="14" rx="3" '
            f'fill="{LIGHT}" stroke="{INK}" stroke-width="1.5"/><path d="M7,-7 L14,-11 L14,11 L7,7 z" fill="{LIGHT}" '
            f'stroke="{INK}" stroke-width="1.3"/></g>'
            f'<line x1="{x}" y1="{y}" x2="{x - 13*math.cos(r):.1f}" y2="{y - 13*math.sin(r):.1f}" stroke="{INK}" stroke-width="2"/>')


def _person(x, y, face="down"):
    """You from above: shoulders and head; face toward the camera."""
    return (f'<ellipse cx="{x}" cy="{y}" rx="22" ry="11" fill="{YOU}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{x}" cy="{y}" r="9" fill="#5b3a26" stroke="{INK}" stroke-width="1.5"/>'
            f'<path d="M{x-4},{y+7} L{x},{y+12} L{x+4},{y+7}" fill="{YOU}" stroke="{INK}" stroke-width="1.2"/>')


def _mk(x, y, n):
    """A numbered marker on the drawing; the legend under it says what it is."""
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="#ffd84d" stroke="{INK}" stroke-width="1.8"/>'
            + _t(x, y + 4.5, str(n), 12.5, 800))


def floor_plan(p):
    """Returns (svg, legend items)."""
    view = p.get("view", "front")
    if view == "top":
        return side_top(p)
    z = float(p.get("lens", 2))
    d = float(p.get("distance", 3.0 if view != "insert" else 2.0))
    seat = p.get("seat", "table" if view == "insert" else "armchair")
    side = p.get("key_side", "left")
    key = p.get("key", "wall")
    W = 360
    sx = W / 2
    top_wall = 22
    you_y = top_wall + 70
    target_y = you_y + (34 if view == "insert" else 0)
    cam_y = target_y + d * PX
    H = int(cam_y + (70 if key == "wall" else 46))
    L, n = [], 0
    def mark(x, y, text):
        nonlocal n
        n += 1; L.append(text); return _mk(x, y, n)
    o = [f'<svg viewBox="0 0 {W} {H}" class="plan" role="img" aria-label="Floor plan seen from above">', _arrow_defs()]
    o.append(f'<rect x="8" y="{top_wall}" width="{W-16}" height="{H-top_wall-8}" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>')
    o.append(f'<rect x="8" y="{top_wall-12}" width="{W-16}" height="12" fill="url(#hatch)" stroke="{INK}" stroke-width="1.5"/>')
    half = _hfov_half(z)
    reach = cam_y - top_wall
    dx = math.tan(half) * reach
    o.append(f'<path d="M{sx},{cam_y} L{sx-dx:.1f},{top_wall} L{sx+dx:.1f},{top_wall} z" fill="rgba(47,111,214,.10)" '
             f'stroke="{CAM}" stroke-width="1.4" stroke-dasharray="6 4"/>')
    if seat in ("armchair", "sofa"):
        w = 58 if seat == "armchair" else 120
        o.append(f'<rect x="{sx-w/2}" y="{you_y-24}" width="{w}" height="46" rx="12" fill="#c9a27a" stroke="{INK}" stroke-width="1.8"/>')
        o.append(f'<rect x="{sx-w/2+8}" y="{you_y-16}" width="{w-16}" height="32" rx="8" fill="#ddbb94" stroke="{INK}" stroke-width="1"/>')
        o.append(f'<rect x="{sx-34}" y="{you_y+30}" width="68" height="24" rx="4" fill="{WOOD}" stroke="{INK}" stroke-width="1.6"/>')
    elif seat in ("table", "desk"):
        o.append(f'<rect x="{sx-20}" y="{you_y-26}" width="40" height="20" rx="5" fill="#c9a27a" stroke="{INK}" stroke-width="1.5"/>')
        o.append(f'<rect x="{sx-70}" y="{you_y+14}" width="140" height="40" rx="4" fill="{WOOD}" stroke="{INK}" stroke-width="1.8"/>')
    o.append(_person(sx, you_y))
    if view == "insert":
        o.append(f'<circle cx="{sx-14}" cy="{target_y}" r="5" fill="{YOU}" stroke="{INK}" stroke-width="1.2"/>'
                 f'<circle cx="{sx+14}" cy="{target_y}" r="5" fill="{YOU}" stroke="{INK}" stroke-width="1.2"/>')
    # 1 you
    seat_txt = {"armchair": "in the armchair", "sofa": "on the sofa", "table": "at the table", "desk": "at the desk", "standing": "standing"}.get(seat, "")
    if view == "insert":
        o.append(mark(sx + 86, target_y + 4, f"Your hands and the object, over the table - the close-up is only of them."))
    else:
        o.append(mark(sx - 44, you_y - 2, f"You {seat_txt}, facing the phone. The background stays 1-1.5 m behind you (depth)."))
        if seat in ("armchair", "sofa", "table", "desk"):
            o.append(mark(sx + 50, you_y + 42, "A small table with the props, inside the picture, in the order they appear."))
    # the phone
    o.append(_phone_tripod(sx, cam_y))
    o.append(mark(sx + 26, cam_y + 2, f"The iPhone on a tripod, {p.get('height', 'eye level')}. Zoom {z:g}× (not 1×), {d:g} m away. It never moves."))
    # key light
    lx = 46 if side == "left" else W - 46
    if key == "wall":
        ly = cam_y + 22
        o.append(f'<rect x="8" y="{H-16}" width="{W-16}" height="8" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
        o.append(f'<rect x="30" y="{H-30}" width="{W-60}" height="14" fill="url(#glow)"/>')
        o.append(_cob(lx, ly, 90))
        o.append(f'<line x1="{lx}" y1="{ly+12}" x2="{lx}" y2="{H-20}" stroke="#d9a400" stroke-width="2.4" marker-end="url(#ahl)"/>')
        for k in (-1, 0, 1):
            o.append(f'<line x1="{sx + k*80}" y1="{H-22}" x2="{sx + k*18:.1f}" y2="{you_y+16}" stroke="#d9a400" stroke-width="1.4" '
                     f'stroke-dasharray="3 4" marker-end="url(#ahl)" opacity=".85"/>')
        o.append(mark(lx + (24 if side == "left" else -24), ly, "COB light turned AWAY from you, into the white wall behind the phone. "
                      "The whole wall lights you: big and soft."))
    elif key == "ceiling":
        ly = you_y + 70
        o.append(f'<circle cx="{lx}" cy="{ly}" r="38" fill="url(#glow)"/>')
        o.append(_cob(lx, ly, -90))
        o.append(mark(lx, ly + 30, "COB light pointing straight UP at a white ceiling, a little in front of you. The ceiling becomes the light."))
    else:
        ly = you_y + 85
        ang = math.degrees(math.atan2(you_y - ly, sx - lx))
        o.append(_cob(lx, ly, ang))
        r = math.radians(ang)
        bx, by = lx + 22 * math.cos(r), ly + 22 * math.sin(r)
        px, py = -math.sin(r) * 26, math.cos(r) * 26
        o.append(f'<line x1="{bx-px:.1f}" y1="{by-py:.1f}" x2="{bx+px:.1f}" y2="{by+py:.1f}" stroke="#fff" stroke-width="9"/>'
                 f'<line x1="{bx-px:.1f}" y1="{by-py:.1f}" x2="{bx+px:.1f}" y2="{by+py:.1f}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="2 2"/>')
        o.append(mark(lx, ly + 28, "COB light with a softbox, 45° in front of you, pointing at you (no white wall needed)."))
    if p.get("backlight"):
        bx = W - 40 if side == "left" else 40
        by = top_wall + 22
        o.append(_cob(bx, by, math.degrees(math.atan2(you_y - by, sx - bx))))
        o.append(mark(bx, by + 26, "Optional: a backlight behind you - light on the hair, long shadows on the table."))
    if p.get("monitor", True):
        mx = sx + (60 if side == "left" else -60)
        o.append(f'<g transform="translate({mx},{cam_y-2}) rotate({-12 if side == "left" else 12})"><rect x="-17" y="-4" width="34" height="8" rx="1.5" '
                 f'fill="#555" stroke="{INK}" stroke-width="1.2"/><rect x="-17" y="4" width="34" height="9" rx="1.5" fill="#999" stroke="{INK}" stroke-width="1"/></g>')
        o.append(mark(mx + (30 if side == "left" else -30), cam_y - 6, "A laptop / screen next to the phone mirroring the iPhone: you see yourself while filming."))
    if p.get("projector"):
        o.append(mark(sx + 120 * (1 if side == "right" else -1), top_wall + 14, "Optional: a projector light throws leaf / window shadows on the background."))
    # distance
    dxl = W - 22 if side == "left" else 22
    y1 = target_y + (12 if view != "insert" else 0)
    o.append(f'<line x1="{dxl}" y1="{y1}" x2="{dxl}" y2="{cam_y}" stroke="{INK}" stroke-width="1.8" marker-start="url(#ah)" marker-end="url(#ah)"/>')
    o.append(f'<g transform="translate({dxl + (-9 if side == "left" else 15)},{(y1+cam_y)/2}) rotate(-90)">' + _t(0, 0, f"{d:g} m", 15, 800) + "</g>")
    fw = 2 * math.tan(half) * d
    o.append(_t(sx, top_wall + 14, f"picture ≈ {fw:.1f} m wide", 10.5, 800, fill=CAM))
    sxl = 16 if side == "right" else 16
    o.append(f'<line x1="{W-16-PX}" y1="{top_wall+40}" x2="{W-16}" y2="{top_wall+40}" stroke="{INK}" stroke-width="2"/>'
             f'<line x1="{W-16-PX}" y1="{top_wall+35}" x2="{W-16-PX}" y2="{top_wall+45}" stroke="{INK}" stroke-width="2"/>'
             f'<line x1="{W-16}" y1="{top_wall+35}" x2="{W-16}" y2="{top_wall+45}" stroke="{INK}" stroke-width="2"/>'
             + _t(W - 16 - PX / 2, top_wall + 34, "1 m", 10, 800)) if side == "right" else \
        o.append(f'<line x1="16" y1="{top_wall+40}" x2="{16+PX}" y2="{top_wall+40}" stroke="{INK}" stroke-width="2"/>'
                 f'<line x1="16" y1="{top_wall+35}" x2="16" y2="{top_wall+45}" stroke="{INK}" stroke-width="2"/>'
                 f'<line x1="{16+PX}" y1="{top_wall+35}" x2="{16+PX}" y2="{top_wall+45}" stroke="{INK}" stroke-width="2"/>'
                 + _t(16 + PX / 2, top_wall + 34, "1 m", 10, 800))
    o.append("</svg>")
    return "".join(o), L


def side_top(p):
    """Top-down setup, seen from the side: table, arm, phone looking straight down."""
    z = float(p.get("lens", 2))
    hgt = float(p.get("distance", 1.0))
    W, H = 360, 300
    ty = 230
    py = ty - hgt * 110
    o = [f'<svg viewBox="0 0 {W} {H}" class="plan" role="img" aria-label="Top-down setup seen from the side">', _arrow_defs()]
    o.append(f'<rect x="8" y="8" width="{W-16}" height="{H-16}" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>')
    o.append(f'<rect x="70" y="{ty}" width="200" height="12" fill="{WOOD}" stroke="{INK}" stroke-width="1.8"/>'
             f'<line x1="85" y1="{ty+12}" x2="85" y2="{H-10}" stroke="{INK}" stroke-width="3"/>'
             f'<line x1="255" y1="{ty+12}" x2="255" y2="{H-10}" stroke="{INK}" stroke-width="3"/>')
    # stand with an arm
    o.append(f'<line x1="300" y1="{H-10}" x2="300" y2="{py-14}" stroke="{INK}" stroke-width="3"/>'
             f'<line x1="300" y1="{py-14}" x2="170" y2="{py-14}" stroke="{INK}" stroke-width="3"/>'
             f'<line x1="170" y1="{py-14}" x2="170" y2="{py-4}" stroke="{INK}" stroke-width="2"/>')
    o.append(f'<rect x="150" y="{py-4}" width="40" height="8" rx="2" fill="{CAM}" stroke="{INK}" stroke-width="1.5"/>')
    half = _hfov_half(z) * 1.25
    dx = math.tan(half) * (ty - py)
    o.append(f'<path d="M170,{py+4} L{170-dx:.1f},{ty} L{170+dx:.1f},{ty} z" fill="rgba(47,111,214,.12)" stroke="{CAM}" stroke-dasharray="5 4"/>')
    o.append(f'<circle cx="{170 - dx*0.4:.1f}" cy="{ty-6}" r="6" fill="{YOU}" stroke="{INK}"/><circle cx="{170 + dx*0.4:.1f}" cy="{ty-6}" r="6" fill="{YOU}" stroke="{INK}"/>')
    o.append(f'<line x1="40" y1="{py}" x2="40" y2="{ty}" stroke="{INK}" stroke-width="1.5" marker-start="url(#ah)" marker-end="url(#ah)"/>')
    o.append(f'<g transform="translate(30,{(py+ty)/2}) rotate(-90)">' + _t(0, 0, f"{hgt:g} m", 13, 800) + "</g>")
    o.append(_mk(212, py, 1))
    o.append(f'<circle cx="320" cy="46" r="30" fill="url(#glow)"/>' + _mk(320, 46, 2))
    o.append(_mk(110, ty - 22, 3))
    o.append("</svg>")
    return "".join(o), [f"The iPhone on an arm, {hgt:g} m above the table, looking straight down, zoom {z:g}×. Phone exactly level.",
                        "Soft light from the side or above - turn it until your hand throws no shadow on the table.",
                        "Your hands work in the middle of the table; only the table and hands are in the picture."]


def phone_screen(p, thumb_b64):
    """The iPhone in portrait with the frame on screen and the zoom button to tap."""
    z = float(p.get("lens", 2))
    W, H = 150, 318
    sx, sy, sw, sh = 14, 18, 122, 217
    o = [f'<svg viewBox="0 0 {W} {H}" class="phone" role="img" aria-label="iPhone screen, zoom {z:g}x">']
    o.append(f'<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="22" fill="#1d1d1f" stroke="{INK}" stroke-width="2"/>')
    if thumb_b64:
        o.append(f'<image href="data:image/jpeg;base64,{thumb_b64}" x="{sx}" y="{sy}" width="{sw}" height="{sh}" preserveAspectRatio="xMidYMid slice"/>')
    else:
        o.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="#444"/>')
    # thirds grid (turn on: Settings > Camera > Grid)
    for k in (1, 2):
        o.append(f'<line x1="{sx + sw*k/3:.1f}" y1="{sy}" x2="{sx + sw*k/3:.1f}" y2="{sy+sh}" stroke="#fff" stroke-opacity=".45" stroke-width=".8"/>'
                 f'<line x1="{sx}" y1="{sy + sh*k/3:.1f}" x2="{sx+sw}" y2="{sy + sh*k/3:.1f}" stroke="#fff" stroke-opacity=".45" stroke-width=".8"/>')
    o.append(f'<rect x="{sx+6}" y="{sy+sh-48}" width="{sw-12}" height="26" fill="none" stroke="#ffd84d" stroke-width="1" stroke-dasharray="3 2"/>')
    o.append(_t(W / 2, sy + sh - 31, "captions go here", 7.5, 700, fill="#ffd84d"))
    # zoom buttons
    tele = z if z >= 3 else 3
    btns = [(".5", 0.5), ("1×", 1), ("2×", 2), (f"{tele:g}×", tele)]
    if 1.5 <= z < 2 or 2 < z < 3:
        btns[2] = (f"{z:g}×", z)
    bw, gap = 28, 4
    x0 = W / 2 - (len(btns) * bw + (len(btns) - 1) * gap) / 2
    by = sy + sh + 18
    for i, (lab, v) in enumerate(btns):
        on = abs(v - z) < 0.01
        cx = x0 + i * (bw + gap) + bw / 2
        o.append(f'<circle cx="{cx:.1f}" cy="{by}" r="{12 if on else 10}" fill="{"#ffd84d" if on else "#3a3a3c"}" '
                 f'stroke="{"#fff" if on else "none"}" stroke-width="1.5"/>')
        o.append(_t(cx, by + 3.5, lab, 9 if on else 8, 800, fill=INK if on else "#bbb"))
        if v < 1.5:
            o.append(f'<line x1="{cx-8:.1f}" y1="{by-8}" x2="{cx+8:.1f}" y2="{by+8}" stroke="#e5484d" stroke-width="2"/>')
    o.append(_t(W / 2, by + 30, f"tap {z:g}×", 13, 800, fill="#ffd84d"))
    o.append(_t(W / 2, by + 46, "red = never for this", 8.5, 400, fill="#bbb"))
    o.append("</svg>")
    return "".join(o)


def setup_visual(p, thumb_b64, bts_b64=""):   # bts_b64 kept for old callers, unused
    notes = "".join(f"<li>{esc(n)}</li>" for n in p.get("notes", []))
    mic = p.get("mic", "lav")
    chips = ["4K · 25/30 fps", "back camera", "lock focus + exposure: hold your finger on you"]
    if mic: chips.append("lav mic in the shirt opening")
    ch = "".join(f'<span class="pchip">{esc(c)}</span>' for c in chips)
    if p.get("view") in ("front", "insert"):
        from cartoon_plan import cartoon
        return (f'<div class="howto"><div class="howto-row"><figure class="howto-plan howto-cartoon">{cartoon(p)}'
                f'<figcaption>Seen from above, to scale. Circled: you, the iPhone, the COB light, the monitor.</figcaption></figure>'
                f'<figure class="howto-phone">{phone_screen(p, thumb_b64)}<figcaption>What you see on the iPhone</figcaption></figure></div>'
                f'<div class="pchips">{ch}</div>{f"<ul class=howto-notes>{notes}</ul>" if notes else ""}</div>')
    svg, legend = floor_plan(p)
    leg = "".join(f'<li><span class="mk">{i}</span>{esc(t)}</li>' for i, t in enumerate(legend, 1))
    cap = "Seen from the side" if p.get("view") == "top" else "Seen from above · drawn to scale"
    return (f'<div class="howto"><div class="howto-row"><figure class="howto-plan">{svg}'
            f'<figcaption>{cap}</figcaption></figure>'
            f'<figure class="howto-phone">{phone_screen(p, thumb_b64)}<figcaption>What you see on the iPhone</figcaption></figure></div>'
            f'<ol class="legend-plan">{leg}</ol>'
            f'<div class="pchips">{ch}</div>{f"<ul class=howto-notes>{notes}</ul>" if notes else ""}</div>')


# ---------- the basics: one card per rule, each with a small drawing ----------

def _mini_light():
    o = ['<svg viewBox="0 0 240 150" class="mini">', _arrow_defs(),
         f'<rect x="4" y="4" width="232" height="142" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>',
         f'<rect x="4" y="130" width="232" height="16" fill="#fff" stroke="{INK}" stroke-width="1.5"/>',
         f'<rect x="20" y="112" width="200" height="18" fill="url(#glow)"/>',
         _person(120, 40), _cob(60, 92, 90),
         f'<line x1="60" y1="104" x2="60" y2="126" stroke="#d9a400" stroke-width="2" marker-end="url(#ahl)"/>']
    for k in (-1, 0, 1):
        o.append(f'<line x1="{120+k*55}" y1="126" x2="{120+k*12}" y2="56" stroke="#d9a400" stroke-width="1.2" stroke-dasharray="3 3" marker-end="url(#ahl)"/>')
    o.append(_t(120, 143, "white wall", 9, 800, fill="#a87b00"))
    o.append("</svg>")
    return "".join(o)


def _mini_lens():
    o = ['<svg viewBox="0 0 240 150" class="mini">', _arrow_defs(),
         f'<rect x="4" y="4" width="232" height="142" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>']
    # bad: 1x close
    o.append(_person(60, 40) + _phone_tripod(60, 78))
    o.append(f'<path d="M60,78 L22,20 L98,20 z" fill="rgba(229,72,77,.12)" stroke="#e5484d" stroke-dasharray="4 3"/>')
    o.append(_t(60, 104, "1× · 0.5 m", 10, 800, fill="#e5484d") + _t(60, 117, "big hands, bent face", 8.5, 400, fill=MUTE))
    o.append(f'<line x1="44" y1="126" x2="76" y2="142" stroke="#e5484d" stroke-width="3"/><line x1="76" y1="126" x2="44" y2="142" stroke="#e5484d" stroke-width="3"/>')
    # good: 2-3x far
    o.append(_person(180, 30) + _phone_tripod(180, 128))
    o.append(f'<path d="M180,128 L162,12 L198,12 z" fill="rgba(47,111,214,.12)" stroke="{CAM}" stroke-dasharray="4 3"/>')
    o.append(_t(180, 72, "2-3×", 11, 800, fill=CAM) + _t(180, 84, "2-3 m", 10, 800, fill=CAM))
    o.append(_t(208, 140, "✓", 16, 800, fill="#2e9d57"))
    o.append("</svg>")
    return "".join(o)


def _mini_close():
    o = ['<svg viewBox="0 0 240 150" class="mini">', _arrow_defs(),
         f'<rect x="4" y="4" width="232" height="142" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>',
         f'<rect x="60" y="24" width="120" height="30" rx="4" fill="{WOOD}" stroke="{INK}" stroke-width="1.6"/>',
         f'<circle cx="104" cy="40" r="6" fill="{YOU}" stroke="{INK}"/><circle cx="136" cy="40" r="6" fill="{YOU}" stroke="{INK}"/>',
         f'<circle cx="120" cy="38" r="5" fill="#6aa84f" stroke="{INK}"/>',
         _phone_tripod(120, 120),
         f'<path d="M120,120 L108,34 L132,34 z" fill="rgba(47,111,214,.12)" stroke="{CAM}" stroke-dasharray="4 3"/>',
         f'<line x1="200" y1="44" x2="200" y2="120" stroke="{INK}" stroke-width="1.5" marker-start="url(#ah)" marker-end="url(#ah)"/>',
         _t(196, 86, "2 m+", 11, 800, "end"), _t(120, 142, "step back and zoom 2-3×", 9.5, 800, fill=CAM), "</svg>"]
    return "".join(o)


def _mini_monitor():
    o = ['<svg viewBox="0 0 240 150" class="mini">', _arrow_defs(),
         f'<rect x="4" y="4" width="232" height="142" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>',
         _person(120, 34), _phone_tripod(120, 118),
         f'<g transform="translate(172,112) rotate(-14)"><rect x="-22" y="-5" width="44" height="10" rx="1.5" fill="#555" stroke="{INK}"/>'
         f'<rect x="-22" y="5" width="44" height="11" fill="#999" stroke="{INK}"/></g>',
         f'<line x1="132" y1="40" x2="166" y2="100" stroke="{MUTE}" stroke-dasharray="3 3" marker-end="url(#ah)"/>',
         _t(228, 140, "screen", 9, 800, "end"), _t(14, 140, "mirror the iPhone", 9, 800, "start", MUTE), "</svg>"]
    return "".join(o)


def _mini_mic():
    o = ['<svg viewBox="0 0 240 150" class="mini">',
         f'<rect x="4" y="4" width="232" height="142" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>',
         f'<path d="M70,150 L80,70 Q120,52 160,70 L170,150 z" fill="#6b4a33" stroke="{INK}" stroke-width="2"/>',
         f'<path d="M108,66 L120,96 L132,66" fill="none" stroke="{INK}" stroke-width="1.8"/>',
         f'<circle cx="120" cy="40" r="26" fill="{YOU}" stroke="{INK}" stroke-width="2"/>',
         f'<circle cx="120" cy="92" r="3.2" fill="#2b1d14" stroke="#ffd84d" stroke-width="1.4"/>',
         f'<line x1="123" y1="94" x2="176" y2="108" stroke="#ffd84d" stroke-width="1.2"/>',
         _t(178, 112, "lav mic", 10, 800, "start"), _t(178, 124, "shirt colour", 8.5, 400, "start", MUTE),
         f'<rect x="20" y="82" width="22" height="22" rx="3" fill="#111"/>',
         f'<line x1="16" y1="78" x2="46" y2="108" stroke="#e5484d" stroke-width="3"/>',
         _t(31, 120, "no box", 8.5, 800, fill="#e5484d"), _t(31, 131, "on the chest", 8.5, 400, fill=MUTE), "</svg>"]
    return "".join(o)


def _mini_phone():
    return phone_screen({"lens": 2}, "")


BASICS = [
    ("1 · One big soft light", _mini_light,
     ["A COB light pointed AWAY from you, at a white wall (or the white ceiling). The whole wall becomes the light: big, soft, beautiful skin and colours.",
      "No white wall? Put a softbox on the COB and point it at you from 45° in front.",
      "A small ring light or a lamp is not enough - the bigger the light source, the better.",
      "Optional later: a backlight behind you (hair, long shadows on the table)."]),
    ("2 · Step back and zoom", _mini_lens,
     ["Never the 1× (default) or the selfie camera for you - hands grow bigger than the head and everything bends.",
      "Tap 2× (or 3×) and move the phone back 2-3 m - about 3 m for the wide shot. At least 1.6×; anything less still bends.",
      "Camera on a tripod at your eye level. It does not move - the stillness is part of the film look."]),
    ("3 · Close-ups the same way", _mini_close,
     ["Everything smaller than ~50 cm is invisible in the wide shot - it needs its own close-up.",
      "Do NOT bring the phone up to the object: the phone stays 2-3 m away and you zoom 3× (or more).",
      "Film the close-ups after the wide shot, with the same light. The voice from the wide shot stays in the edit.",
      "The face close-up is made in the edit (zoom ≥30%), so film the wide shot in 4K."]),
    ("4 · See yourself while you film", _mini_monitor,
     ["Mirror the iPhone to a laptop or a small wireless screen next to the camera.",
      "You see where you are, how high to lift a prop, and keep props out of the caption area."]),
    ("5 · Hide the microphone", _mini_mic,
     ["A lav mic on a cable (into a Rode / DJI transmitter), clipped in the opening of the shirt where a button would be.",
      "Black mic on a dark shirt, white on a light one. Never the black box clipped under your face."]),
    ("6 · The phone, before you press record", _mini_phone,
     ["Settings › Camera › Record Video: 4K at 25 fps (Europe, 50 Hz lamps) or 30 fps. Turn on Grid.",
      "Back camera, phone vertical on the tripod, lens wiped clean, airplane mode, 30+ GB free.",
      "Hold your finger on yourself on the screen until AE/AF LOCK appears - focus and brightness stay put.",
      "Record 3 s of silence before and after; the whole script 2-3 times."]),
]


def basics_html():
    cards = "".join(f'<article class="basic"><div class="basic-fig">{fn()}</div><h4>{esc(t)}</h4>'
                    f'<ul>{"".join(f"<li>{esc(x)}</li>" for x in items)}</ul></article>' for t, fn, items in BASICS)
    return (f'<details class="box basics" open><summary>How to film it: the basics<span class="cnt">{len(BASICS)}</span></summary>'
            f'<div class="basics-grid">{cards}</div></details>')


CSS = """
.howto-row:has(.howto-cartoon){flex-wrap:wrap}.howto-plan.howto-cartoon{flex:1 1 420px;max-width:640px}.howto-cartoon svg{width:100%;height:auto;display:block}
.basics{margin-bottom:22px}
.basics-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(250px,100%),1fr));gap:14px;padding:14px}
.basic{background:var(--paper,#fff);border:2px solid var(--line,transparent);padding:10px 12px}
.basic h4{margin:8px 0 4px;font-size:15px}
.basic ul{margin:0;padding-left:18px;font-size:13px}.basic li{margin:3px 0}
.basic-fig svg{display:block;width:100%;height:auto;max-height:170px}
.howto{margin:4px 0 12px}
.howto-bts{margin:0 0 12px}.howto-bts img{display:block;width:100%;max-width:640px;border:3px solid var(--line,#2e2925)}
.howto-row{display:flex;gap:12px;align-items:flex-start}
.howto-plan{flex:1 1 auto;margin:0;min-width:0}
.howto-phone{flex:0 0 31%;margin:0;max-width:150px}
.howto svg{display:block;width:100%;height:auto}
.howto figcaption{font-size:11px;color:var(--mute);text-align:center;margin-top:3px}
.pchips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0}
.pchip{font-size:11.5px;font-weight:700;padding:2px 8px;border:1.5px solid var(--line,#ccc);border-radius:12px;background:#eef4ff}
.setups:has(.howto){grid-template-columns:1fr}
.howto-plan{max-width:430px}
.legend-plan{list-style:none;padding:0;margin:10px 0 0;font-size:14px}
.legend-plan li{display:flex;gap:8px;align-items:flex-start;margin:5px 0}
.legend-plan .mk{flex:none;display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:50%;background:#ffd84d;border:1.8px solid #2e2925;font-weight:800;font-size:12.5px}
.howto-notes{margin:8px 0 0;padding-left:18px;font-size:13px}
"""
