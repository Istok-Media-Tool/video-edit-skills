#!/usr/bin/env python3
"""
Build the HyperFrames project of an illustrated story over a talking-head reel
from one story.json - the look of an explainer where ONE drawn world and its
characters move between the drawing and the live shot.

  make_story.py story.json [--project DIR]

DIR (default: the folder of story.json) gets index.html (the video + the story
layer) and compositions/story.html. Assets (SVG / PNG with alpha) must already be
in DIR/assets/. Then: npx hyperframes check / snapshot / render (see SKILL.md).

story.json (times in seconds of the video; x / y / w in output pixels):
{
  "size": [1080, 1920], "fps": 25, "duration": 27.0,
  "video": "assets/bg.mp4",
  "track": "track.json",                     # track_anchors.py output (props on face / palm)

  "scenes": [{                               # full-frame drawn worlds that replace the shot
    "id": "city", "from": 11.0, "to": 16.2, "bg": "#121212",
    "wipe_in":  {"src": "assets/wipe.svg", "dur": 0.6},   # a leaf (or any) cluster sweeps
    "wipe_out": {"src": "assets/wipe.svg", "dur": 0.6},   # across and carries the cut; or "cut"
    "camera": [[11.0, 1.0, 0, 0], [16.2, 1.35, -60, 140]],  # [t, scale, x, y] keyframes
    "layers": [                              # back to front
      {"id": "sky",  "src": "assets/city_back.svg", "x": 0, "y": 0, "w": 1080, "depth": 0.3},
      {"id": "sign", "src": "assets/sign_citta.svg", "x": 300, "y": 900, "w": 480,
       "depth": 1.0, "hidden": true, "sway": 2}             # sway: idle rotation in degrees
    ],
    "events": [                              # what the drawing does on a word
      {"at": 12.3, "id": "sign", "do": "pop"},             # pop | in | out | swap
      {"at": 13.8, "id": "cat", "do": "in", "from": [0, 300]},
      {"at": 14.9, "id": "sign", "do": "swap", "to": "sign2"}
    ]
  }],

  "rooms": [{                                # the drawing IN the live shot: behind and in front of the
    "id": "stage", "from": 49.24, "to": 54.84,  # speaker (cut out with `hyperframes remove-background`)
    "plate": "assets/plate.mp4",             # optional clean bg for this span (e.g. without a baked overlay)
    "cutout": "assets/cut.webm",             # the speaker with alpha, same frames, starting at "from"
    "joins": [53.32, 54.2],                  # zoom cuts inside: the world rescales with the face per shot
    "soften": "blur(1.2px) saturate(0.88)",  # optional CSS filter on the drawing behind (match the room's focus)
    "behind": [{"id": "tree", "src": "assets/tree.svg", "x": 0, "y": 300, "w": 520, "hidden": true},
               {"id": "rider", "src": "assets/bike.svg", "x": 0, "y": 760, "w": 240,
                "move": [[50.0, -300, 0], [53.2, 2200, 0]]}],     # x / y offsets over time
    "front":  [{"id": "curtain", "src": "assets/curtain.svg", "x": 0, "y": 0, "w": 400, "hidden": true,
                "fixed": true}],                     # fixed: stays on the frame, not on the room
    "events": [{"at": 49.3, "id": "tree", "do": "grow"},           # pop | grow | shrink | in | out | slide | slideout
               {"at": 53.75, "id": "curtain", "do": "slide", "from": [-400, 0]}]
  }],

  "props": [{                                # a drawn object held by / next to the speaker
    "id": "lemon", "src": "assets/lemon.svg", "from": 21.9, "to": 26.0,
    "anchor": "face",                        # face | chest | palm | palmL | palmR | [x, y]
    "dx": 0.95, "dy": 0.25, "size": 0.75,    # offset and width in face widths (palm: hand sizes)
    "bob": 6, "swap": [[25.4, "assets/lemon_bite.svg"]]
  }],

  "flyers": [{                               # a character that leaves the drawing and flies
    "id": "bee", "src": "assets/bee.svg", "w": 120, "from": 16.1, "to": 18.6,  # over the live shot
    "path": [[900, 700], [640, 520], [420, 760], [180, 600], [-150, 420]],
    "flap": 0.08,                            # wing flap (scaleY wobble) period, 0 = none
    "vanish": false                          # true: shrinks away at the end (flies INTO something)
  }],

  "rain": [{                                 # many copies fall and frame the face
    "src": "assets/lemon.svg", "from": 0.3, "to": 3.4, "count": 40, "seed": 7,
    "w": [150, 230], "keep_free": [270, 140, 810, 1180],  # rectangle left empty (the face)
    "pile": 0.2                              # share of the duration spent settling into the pile
  }]
}

Everything is a function of timeline time (seeded randomness only), so every
render is identical - the HyperFrames contract.
"""
import argparse
import json
import math
import os
import random
from bisect import bisect_left

E_POP = "back.out(2.2)"


def load_track(path):
    if not path or not os.path.exists(path):
        return None
    return json.load(open(path))["pts"]


def anchor_points(track, a, b, anchor, dx, dy, size, step=0.08):
    """[(t, x, y, w)] of a prop between a and b, in output px."""
    if isinstance(anchor, list):
        return [(a, anchor[0], anchor[1], size)]
    ts = [p["t"] for p in track]
    out, t, last = [], a, None
    while t <= b + 1e-6:
        i = min(max(bisect_left(ts, t), 0), len(track) - 1)
        p = track[i]
        v = None
        if anchor in ("face", "chest") and p["face"]:
            cx, top, fw, chin = p["face"]
            if anchor == "face":
                v = (cx + dx * fw, top + 0.5 * fw + dy * fw, size * fw)
            else:
                v = (cx + dx * fw, chin + 0.55 * fw + dy * fw, size * fw)
        elif anchor.startswith("palm") and p["hands"]:
            hs = p["hands"]
            if anchor in ("palmL", "palmR"):
                hs = [h for h in hs if h[3] == anchor[-1]]
            if hs:
                x, y, hsz, _ = max(hs, key=lambda h: h[2])
                v = (x + dx * hsz, y - 0.55 * hsz + dy * hsz, size * hsz)  # sits ON the palm
        if v is None:
            v = last
        if v is not None:
            out.append((round(t, 3),) + tuple(round(q, 1) for q in v))
            last = v
        t += step
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--project")
    a = ap.parse_args()
    S = json.load(open(a.story))
    root = a.project or os.path.dirname(os.path.abspath(a.story))
    W, H = S.get("size", [1080, 1920])
    dur = float(S["duration"])
    track = load_track(os.path.join(root, S["track"])) if S.get("track") else None
    css, html, js = [], [], []
    J = js.append

    css.append(f"""
#root {{ position:absolute; inset:0; width:{W}px; height:{H}px; overflow:hidden; }}
#root .clip {{ position:absolute; inset:0; }}
#root .scn {{ position:absolute; inset:0; overflow:hidden; }}
#root .lay {{ position:absolute; left:0; top:0; transform-origin:{W / 2}px {H / 2}px; }}
#root .lay img, #root .el img {{ display:block; width:100%; height:auto; }}
#root .el {{ position:absolute; left:0; top:0; }}
#root .wipe {{ position:absolute; top:0; height:{H}px; }}
#root .wipe img {{ height:100%; width:auto; display:block; }}
""")

    # ---------- scenes ----------
    for sc in S.get("scenes", []):
        sid, a0, b0 = sc["id"], float(sc["from"]), float(sc["to"])
        d = round(b0 - a0, 3)
        lays = []
        for L in sc["layers"]:
            lid = f"{sid}_{L['id']}"
            style = f"width:{L.get('w', W)}px;" + ("opacity:0;" if L.get("hidden") else "")
            lays.append(f'<div class="lay" id="{lid}" data-depth="{L.get("depth", 1)}"><div class="el" id="{lid}_i" '
                        f'style="left:{L.get("x", 0)}px;top:{L.get("y", 0)}px;{style}"><img src="{L["src"]}" alt=""></div></div>')
        wi, wo = sc.get("wipe_in", "cut"), sc.get("wipe_out", "cut")
        cw = max([w.get("w", 900) for w in (wi, wo) if isinstance(w, dict)] or [0])
        MW = W + cw    # the mask is wider than the frame so it still covers it mid-sweep
        html.append(f'<div id="{sid}" class="clip" data-start="{a0}" data-duration="{d}">'
                    f'<div class="msk" id="{sid}_m" style="position:absolute;left:0;top:0;width:{MW}px;height:{H}px;overflow:hidden">'
                    f'<div class="scn" id="{sid}_s" style="width:{W}px;height:{H}px;background:{sc.get("bg", "#111")}">{"".join(lays)}</div></div>'
                    + (f'<div class="wipe" id="{sid}_wi" style="width:{cw}px"><img src="{wi["src"]}" alt=""></div>' if isinstance(wi, dict) else "")
                    + (f'<div class="wipe" id="{sid}_wo" style="width:{cw}px"><img src="{wo["src"]}" alt=""></div>' if isinstance(wo, dict) else "")
                    + "</div>")
        # A wipe is two plain x moves: the mask's edge E rides with the centre of the
        # leaf cluster, the scene inside moves by -E so the drawing itself stays put.
        # (clip-path tweens are not interpolated reliably when frames are seeked.)
        def sweep(mask_x0, mask_x1, cl, t, wd, park=False):
            J(f'tl.fromTo("#{sid}_m",{{x:{mask_x0}}},{{x:{mask_x1},duration:{wd},ease:"power2.inOut",immediateRender:false}},{t});')
            J(f'tl.fromTo("#{sid}_s",{{x:{-mask_x0}}},{{x:{-mask_x1},duration:{wd},ease:"power2.inOut",immediateRender:false}},{t});')
            J(f'tl.fromTo("#{sid}_{cl}",{{x:{W}}},{{x:{-cw},duration:{wd},ease:"power2.inOut",immediateRender:false}},{t});')
        J(f'tl.set("#{sid}_m",{{x:{-cw / 2 if cw else 0}}},{a0});tl.set("#{sid}_s",{{x:{cw / 2 if cw else 0}}},{a0});')
        for k in ("wi", "wo"):
            if isinstance(sc.get("wipe_" + ("in" if k == "wi" else "out")), dict):
                J(f'tl.set("#{sid}_{k}",{{x:{W}}},{a0});')
        if isinstance(wi, dict):
            wd = float(wi.get("dur", 0.6))
            sweep(W + cw / 2, -cw / 2, "wi", a0, wd)          # edge enters from the right
        if isinstance(wo, dict):
            wd = float(wo.get("dur", 0.6))
            sweep(-cw / 2, -cw / 2 - (W + cw), "wo", round(b0 - wd, 3), wd)   # right edge leaves to the left
        # camera: each layer moves by its depth (parallax)
        cam = sc.get("camera") or [[a0, 1, 0, 0]]
        for L in sc["layers"]:
            lid = f"{sid}_{L['id']}"; dep = L.get("depth", 1)
            f = lambda k: (1 + (k[1] - 1) * dep, k[2] * dep, k[3] * dep)
            s0, x0, y0 = f(cam[0])
            J(f'tl.set("#{lid}",{{scale:{s0:.4f},x:{x0:.1f},y:{y0:.1f}}},{a0});')
            for k0, k1 in zip(cam, cam[1:]):
                s1, x1, y1 = f(k1)
                J(f'tl.to("#{lid}",{{scale:{s1:.4f},x:{x1:.1f},y:{y1:.1f},duration:{k1[0] - k0[0]:.3f},'
                  f'ease:"{k1[4] if len(k1) > 4 else "sine.inOut"}"}},{k0[0]});')
            if L.get("sway"):
                per = 1.6; n = max(1, int(d / per))
                J(f'tl.fromTo("#{lid}_i",{{rotation:{-L["sway"]}}},{{rotation:{L["sway"]},duration:{per},ease:"sine.inOut",'
                  f'yoyo:true,repeat:{n - 1}}},{a0});')
        for ev in sc.get("events", []):
            q = f"#{sid}_{ev['id']}_i"; t = ev["at"]
            if ev["do"] == "pop":
                J(f'tl.fromTo("{q}",{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.35,ease:"{E_POP}"}},{t});')
            elif ev["do"] == "in":
                fx, fy = ev.get("from", [0, 260])
                J(f'tl.fromTo("{q}",{{opacity:0,x:{fx},y:{fy}}},{{opacity:1,x:0,y:0,duration:0.45,ease:"power3.out"}},{t});')
            elif ev["do"] == "out":
                J(f'tl.to("{q}",{{opacity:0,scale:0.6,duration:0.25,ease:"power2.in"}},{t});')
            elif ev["do"] == "swap":   # cross-fade with a squash, like a state change of one object
                to = f"#{sid}_{ev['to']}_i"
                J(f'tl.to("{q}",{{opacity:0,scaleY:0.85,duration:0.12,ease:"power2.in"}},{t});')
                J(f'tl.fromTo("{to}",{{opacity:0,scaleY:0.85}},{{opacity:1,scaleY:1,duration:0.22,ease:"{E_POP}"}},{t + 0.1:.3f});')

    # ---------- rooms: the drawing lives IN the live shot, behind / in front of the speaker ----------
    rooms_out = []
    for R in S.get("rooms", []):
        rid, a0, b0 = R["id"], float(R["from"]), float(R["to"])
        d = round(b0 - a0, 3)
        html_main, js_main = html, js
        html, js = [], []
        J = js.append
        # one transform per shot: the drawn world is glued to the room, so on a zoom cut it jumps with the picture
        shots = R.get("shots")
        if not shots:
            joins = [a0] + [j for j in R.get("joins", []) if a0 < j < b0]
            segs, ref = [], None
            for k, t0 in enumerate(joins):
                t1 = joins[k + 1] if k + 1 < len(joins) else b0
                fs = [p["face"] for p in (track or []) if t0 + 0.08 <= p["t"] < t1 - 0.08 and p["face"]]
                if not fs:
                    segs.append((t0, None)); continue
                med = lambda j: sorted(f[j] for f in fs)[len(fs) // 2]
                cx, cy, fw = med(0), med(1) + 0.5 * med(2), med(2)
                ref = ref or (cx, cy, fw)
                sc_ = fw / ref[2]
                segs.append((t0, (round(sc_, 4), round(cx - ref[0] * sc_, 1), round(cy - ref[1] * sc_, 1))))
            shots = [[t] + list(v) for t, v in segs if v]
        def lay_html(L, grp):
            lid = f"{rid}_{L['id']}"
            o = L.get("origin", "bottom")
            org = {"bottom": "50% 100%", "center": "50% 50%", "top": "50% 0%"}.get(o, o)   # or any CSS origin, e.g. "40% 86%"
            return (f'<div class="el" id="{lid}_i" style="left:{L.get("x", 0)}px;top:{L.get("y", 0)}px;width:{L.get("w", W)}px;'
                    f'transform-origin:{org};' + ("opacity:0;" if L.get("hidden") else "") + f'"><img src="{L["src"]}" alt=""></div>')
        if R.get("plate"):
            html.append(f'<video id="{rid}_plate" class="clip" src="{R["plate"]}" muted playsinline data-start="{a0}" data-duration="{d}" '
                        f'style="position:absolute;inset:0;width:{W}px;height:{H}px;object-fit:cover"></video>')
        html.append(f'<div id="{rid}_b" class="clip" data-start="{a0}" data-duration="{d}"><div class="el" id="{rid}_bw" '
                    f'style="width:{W}px;height:{H}px;transform-origin:0 0;{("filter:" + R["soften"] + ";") if R.get("soften") else ""}">'
                    f'{"".join(lay_html(L, "b") for L in R.get("behind", []))}</div></div>')   # soften: match the soft-focus room
        html.append(f'<video id="{rid}_cut" class="clip" src="{R["cutout"]}" muted playsinline data-start="{a0}" data-duration="{d}" '
                    f'data-layout-allow-occlusion style="position:absolute;inset:0;width:{W}px;height:{H}px;object-fit:cover"></video>')
        html.append(f'<div id="{rid}_f" class="clip" data-start="{a0}" data-duration="{d}"><div class="el" id="{rid}_fw" '
                    f'style="width:{W}px;height:{H}px;transform-origin:0 0">{"".join(lay_html(L, "f") for L in R.get("front", []) if not L.get("fixed"))}</div>'
                    f'{"".join(lay_html(L, "f") for L in R.get("front", []) if L.get("fixed"))}</div>')   # fixed: glued to the frame (curtains)
        for t, s_, x_, y_ in shots:
            for g in ("bw", "fw"):
                J(f'tl.set("#{rid}_{g}",{{scale:{s_},x:{x_},y:{y_}}},{t});')
        for L in R.get("behind", []) + R.get("front", []):
            q = f"#{rid}_{L['id']}_i"
            if L.get("sway"):
                per = 1.6; n = max(1, int(d / per))
                J(f'tl.fromTo("{q} img",{{rotation:{-L["sway"]}}},{{rotation:{L["sway"]},duration:{per},ease:"sine.inOut",yoyo:true,repeat:{n - 1}}},{a0});')
            mv = L.get("move")
            if mv:
                J(f'tl.set("{q}",{{x:{mv[0][1]},y:{mv[0][2]}}},{a0});')
                for k0, k1 in zip(mv, mv[1:]):
                    J(f'tl.to("{q}",{{x:{k1[1]},y:{k1[2]},duration:{k1[0] - k0[0]:.3f},ease:"none"}},{k0[0]});')
        for ev in R.get("events", []):
            q = f"#{rid}_{ev['id']}_i"; t = ev["at"]; du = ev.get("dur")
            if ev["do"] == "pop":       # a real object turns into its drawing (layer placed exactly over it)
                J(f'tl.fromTo("{q}",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:{du or 0.3},ease:"back.out(2)"}},{t});')
            elif ev["do"] == "grow":    # rises out of the table / floor
                J(f'tl.fromTo("{q}",{{opacity:1,scaleY:0,scaleX:0.6}},{{opacity:1,scaleY:1,scaleX:1,duration:{du or 0.7},ease:"back.out(1.6)"}},{t});')
            elif ev["do"] == "shrink":  # back down into it
                J(f'tl.to("{q}",{{scaleY:0,scaleX:0.6,duration:{du or 0.35},ease:"back.in(1.4)"}},{t});')
            elif ev["do"] == "in":
                fx, fy = ev.get("from", [0, 30])
                J(f'tl.fromTo("{q}",{{opacity:0,x:"+={fx}",y:"+={fy}"}},{{opacity:1,x:"-={fx}",y:"-={fy}",duration:{du or 0.45},ease:"power3.out"}},{t});')
            elif ev["do"] == "slide":   # moves in from an offset (curtains) without a fade
                fx, fy = ev.get("from", [0, 0])
                J(f'tl.fromTo("{q}",{{opacity:1,x:{fx},y:{fy}}},{{opacity:1,x:0,y:0,duration:{du or 0.45},ease:"power3.out"}},{t});')
            elif ev["do"] == "slideout":
                fx, fy = ev.get("to", [0, 0])
                J(f'tl.to("{q}",{{x:{fx},y:{fy},duration:{du or 0.35},ease:"power2.in"}},{t});')
            elif ev["do"] == "out":
                J(f'tl.to("{q}",{{opacity:0,duration:{du or 0.25},ease:"power2.in"}},{t});')
        rooms_out.append((rid, a0, d, html, js))
        html, js = html_main, js_main
        J = js.append

    # ---------- props ----------
    for P in S.get("props", []):
        pid, a0, b0 = P["id"], float(P["from"]), float(P["to"])
        pts = anchor_points(track or [], a0, b0, P.get("anchor", "face"), P.get("dx", 0), P.get("dy", 0), P.get("size", 0.8))
        if not pts:
            raise SystemExit(f"prop {pid}: no face / hand found between {a0} and {b0} - pick another anchor")
        imgs = [f'<img id="{pid}_0" src="{P["src"]}" alt="">'] + [
            f'<img id="{pid}_{k + 1}" src="{s}" alt="" style="position:absolute;left:0;top:0;opacity:0">'
            for k, (_, s) in enumerate(P.get("swap", []))]
        html.append(f'<div id="{pid}" class="clip" data-start="{a0}" data-duration="{round(b0 - a0, 3)}">'
                    f'<div class="el" id="{pid}_p"><div class="el" id="{pid}_b" style="position:relative">{"".join(imgs)}</div></div></div>')
        t, x, y, w = pts[0]
        J(f'tl.set("#{pid}_p",{{x:{x - w / 2:.1f},y:{y - w / 2:.1f},width:{w:.1f}}},{a0});')
        for (t0, *_), (t1, x1, y1, w1) in zip(pts, pts[1:]):
            J(f'tl.to("#{pid}_p",{{x:{x1 - w1 / 2:.1f},y:{y1 - w1 / 2:.1f},width:{w1:.1f},duration:{t1 - t0:.3f},ease:"none"}},{t0});')
        J(f'tl.fromTo("#{pid}_b",{{scale:0,rotation:-25}},{{scale:1,rotation:0,duration:0.4,ease:"{E_POP}"}},{a0});')
        J(f'tl.to("#{pid}_b",{{scale:0,rotation:20,duration:0.25,ease:"back.in(2)"}},{b0 - 0.27:.3f});')
        if P.get("bob"):
            per = 0.9; n = max(1, int((b0 - a0 - 0.7) / per))
            J(f'tl.fromTo("#{pid}_b",{{y:{-P["bob"]}}},{{y:{P["bob"]},duration:{per},ease:"sine.inOut",yoyo:true,repeat:{n - 1}}},{a0 + 0.4:.3f});')
        for k, (ts, _) in enumerate(P.get("swap", [])):
            J(f'tl.set("#{pid}_{k}",{{opacity:0}},{ts});tl.set("#{pid}_{k + 1}",{{opacity:1}},{ts});')
            J(f'tl.fromTo("#{pid}_b",{{scaleX:1.12,scaleY:0.9}},{{scaleX:1,scaleY:1,duration:0.3,ease:"elastic.out(1,0.4)"}},{ts});')

    # ---------- flyers ----------
    for F in S.get("flyers", []):
        fid, a0, b0 = F["id"], float(F["from"]), float(F["to"])
        w = F.get("w", 120); path = F["path"]
        html.append(f'<div id="{fid}" class="clip" data-start="{a0}" data-duration="{round(b0 - a0, 3)}">'
                    f'<div class="el" id="{fid}_p" style="width:{w}px"><div class="el" id="{fid}_f" style="position:relative;width:{w}px">'
                    f'<img src="{F["src"]}" alt=""></div></div></div>')
        seg = [math.dist(p, q) for p, q in zip(path, path[1:])]
        tot = sum(seg) or 1
        t = a0
        J(f'tl.set("#{fid}_p",{{x:{path[0][0] - w / 2},y:{path[0][1] - w / 2}}},{a0});')
        for (p, q), L in zip(zip(path, path[1:]), seg):
            dt = (b0 - a0) * L / tot
            flip = -1 if q[0] < p[0] else 1
            J(f'tl.set("#{fid}_f",{{scaleX:{flip}}},{t:.3f});')
            J(f'tl.to("#{fid}_p",{{x:{q[0] - w / 2},y:{q[1] - w / 2},duration:{dt:.3f},ease:"sine.inOut"}},{t:.3f});')
            t += dt
        if F.get("vanish"):   # shrinks into its target (a phone, a pocket) instead of just ending
            J(f'tl.to("#{fid}_f",{{scale:0.15,opacity:0,duration:0.3,ease:"power2.in"}},{b0 - 0.3:.3f});')
        if F.get("flap", 0.08):
            per = F.get("flap", 0.08); n = max(1, int((b0 - a0) / per))
            J(f'tl.fromTo("#{fid}_f img",{{scaleY:1}},{{scaleY:0.82,duration:{per},ease:"none",yoyo:true,repeat:{n - 1}}},{a0});')

    # ---------- rain ----------
    for k, R in enumerate(S.get("rain", [])):
        rid = f"rain{k}"; a0, b0 = float(R["from"]), float(R["to"])
        rnd = random.Random(R.get("seed", 1))
        fx0, fy0, fx1, fy1 = R.get("keep_free", [0, 0, 0, 0])
        items, tries = [], 0
        while len(items) < R.get("count", 40) and tries < 5000:
            tries += 1
            w = rnd.uniform(*R.get("w", [150, 230]))
            x = rnd.uniform(-60, W - w + 60)
            y = (H - w + 40) - abs(rnd.gauss(0, R.get("pile", 0.22) * H)) if rnd.random() < 0.7 else rnd.uniform(-80, fy0 - w * 0.4)
            if x + w > fx0 and x < fx1 and y + w > fy0 and y < fy1:
                continue
            items.append((x, y, w, rnd.uniform(-35, 35), rnd.uniform(0, 0.7)))
        items.sort(key=lambda it: it[1])   # lower ones in front
        html.append(f'<div id="{rid}" class="clip" data-start="{a0}" data-duration="{round(b0 - a0, 3)}">'
                    + "".join(f'<div class="el" id="{rid}_{i}" style="width:{it[2]:.0f}px;left:{it[0]:.0f}px;top:{it[1]:.0f}px">'
                              f'<img src="{R["src"]}" alt=""></div>' for i, it in enumerate(items)) + "</div>")
        for i, (x, y, w, rot, dl) in enumerate(items):
            q = f"#{rid}_{i}"
            J(f'tl.fromTo("{q}",{{y:{-(y + w + 200):.0f},rotation:{rot * 2:.0f}}},{{y:0,rotation:{rot:.0f},duration:0.55,'
              f'ease:"bounce.out"}},{a0 + dl:.3f});')
            J(f'tl.to("{q}",{{y:{H + 300 - y:.0f},rotation:{rot * 3:.0f},duration:0.45,ease:"power2.in"}},'
              f'{b0 - 0.5 + dl * 0.05:.3f});')

    os.makedirs(os.path.join(root, "compositions"), exist_ok=True)
    open(os.path.join(root, "compositions", "story.html"), "w").write(f"""<template>
  <style>{"".join(css)}</style>
  <div id="root" data-composition-id="story" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
{chr(10).join(html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + s for s in js)}
    window.__timelines["story"] = tl;
  </script>
</template>
""")
    import re as _re
    hosts = ""
    for rid, a0, d, rh, rj in rooms_out:
        loc = lambda txt: _re.sub(r'data-start="([0-9.]+)"', lambda m: f'data-start="{round(float(m.group(1)) - a0, 3)}"', txt)
        rjs = [_re.sub(r',([0-9.]+)\);$', lambda m: f',{round(float(m.group(1)) - a0, 3)});', x) for x in rj]
        open(os.path.join(root, "compositions", f"room_{rid}.html"), "w").write(f"""<template>
  <style>{"".join(css)}</style>
  <div id="root" data-composition-id="room_{rid}" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
{loc(chr(10).join(rh))}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + x for x in rjs)}
    window.__timelines["room_{rid}"] = tl;
  </script>
</template>
""")
        hosts += (f'\n  <div id="room_{rid}" data-composition-id="room_{rid}" data-composition-src="compositions/room_{rid}.html" '
                  f'data-start="{a0}" data-duration="{d}" data-track-index="2" data-track-kind="graphics" data-width="{W}" '
                  f'data-height="{H}" style="position:absolute;inset:0;z-index:1"></div>')
    open(os.path.join(root, "index.html"), "w").write(f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden}}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-fps="{S.get('fps', 30)}" data-width="{W}" data-height="{H}">
  <video id="bg" class="clip" src="{S['video']}" data-start="0" data-duration="{dur}" data-track-index="0" data-has-audio="true"
         style="position:absolute;inset:0;width:{W}px;height:{H}px;object-fit:cover"></video>
  <div id="story" data-composition-id="story" data-composition-src="compositions/story.html" data-start="0" data-duration="{dur}"
       data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="position:absolute;inset:0;z-index:2"></div>{hosts}
</div>
<script>const tl = gsap.timeline({{ paused: true }}); window.__timelines["main"] = tl;</script>
</body></html>
""")
    print(f"{len(S.get('scenes', []))} scenes, {len(S.get('props', []))} props, {len(S.get('flyers', []))} flyers, "
          f"{len(S.get('rain', []))} rain, {len(rooms_out)} rooms -> {root}/index.html, compositions/")


if __name__ == "__main__":
    main()
