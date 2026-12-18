#!/usr/bin/env python3
"""Build a storyboard page from a scenario's frames, laid out like a comic strip.

  python3 storyboard.py shots.json [--out storyboard.html] [--scenario md] [--artifact]

shots.json:
{
  "title": "Barbie was Lilli: storyboard",
  "page_title": "Barbie Was Lilli",            (optional; short <title>, 2-4 words)
  "subtitle": "12 frames · ~99 s",          (optional; English)
  "aspect": "16:9",                         (optional; 16:9 lesson frames: no crop, wide panels)
  "labels": {"storyboard": "Strip, 12 frames"},   (optional; the page is always in English,
             the defaults are English - only rename a tab or box if needed)
  "shots": [
    {"part": "Hook", "t": "0:00", "shot": "ECU - hand", "what": "Barbie slides out of the tube",
     "line": "Before Barbie was a toy ...", "hooks": "W: hook · V: doll from tube",
     "props": "Barbie, clear tube", "image": "<https url or local path>"},
    ...
  ]
}
"part" (optional) names the story part - hook, setup, twist, payoff; the first frame of
each part gets a yellow comic caption box ("II The official story") above it. All frames run
in one continuous strip, like a comic page.
"hooks" is split on " · "; each piece becomes a coloured chip by its prefix
(W: written microhook, V: visual, PR: proof, T: twist, SC: on screen, G: graphic). A shot whose "hooks"
starts with "T:" (the twist) gets an accent border and a burst label.

Optional, to make ONE review page with everything:
  "sections_before": [{"title": "...", "items": [...]}, ...]   idea / brand / twist, the three lists
  "sections_after":  [{"title": "...", "items": [...]}, ...]   props list, edit hints, sources
  --scenario <topic>_scenario.md   renders the full scenario: spoken lines as text,
                                   [W:] [T:] [V:] [ON SCREEN:] [You ...] as coloured tags.
  --artifact                       writes the page without the <html>/<head>/<body> wrapper,
                                   ready to publish as a claude.ai Artifact.

  --style comic|watercolor         look of the page. comic (default, user 2026-12-02): thick black
                                   panels, speech bubbles, a burst on the twist. watercolor: light
                                   watercolour - soft bled edges, paper grain, a pastel wash per part
                                   (tried and turned down by the user; only if asked).

  "shoot": {...}                    the shooting plan, shown right after the strip:
                                   {"intro": str, "setups": [{"id": "A", "name", "time",
                                   "frames": [2, 4], "meta": {"Camera": .., "Light": .., "Sound": ..},
                                   "do": [..], "props": [..]}], "day": [["A", "morning"], ..],
                                   "post": [on-screen material made in the edit], "check": [checklist]}
                                   labels.shoot / labels.post / labels.check name the tab and boxes.

  --lifts file.lifts.json            the planned attention curve (Istok's LIFT model), written by the
                                   script skill's script_check.py; drawn as a graph under the strip:
                                   story lifts green, visual orange, both white, the attention line and
                                   the skip line. Taken on its own from <scenario>.lifts.json when
                                   --scenario is given and that file exists.

Order of the page: header, the comic strip (the main thing), the lift graph, the shooting plan, the
scenario, then the lists and the prep notes as collapsible boxes.

A shot with no "image" (no image tool) shows its shot type and what is filmed on a blank
panel; add "image" later (a URL or one's own test photo) and run again.
The checklist ("shoot.check") has tick boxes that stay ticked on that device; printing
opens every box and lays the strip out four panels a row.

Each image is downloaded (if a URL), saved to frames/NN.jpg next to shots.json and
embedded, so the page is one self-contained file. A WIDE image is cropped to a drawn
9:16 frame if it has one (sketch models often draw a portrait frame on a 16:9 canvas);
portrait images (photoreal frames made at 9:16) are never cropped.
"""
import json, base64, urllib.request, pathlib, html, argparse, re
import numpy as np, cv2, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import setup_diagram as SD

ap = argparse.ArgumentParser()
ap.add_argument("shots")
ap.add_argument("--out", default=None)
ap.add_argument("--scenario", default=None)
ap.add_argument("--artifact", action="store_true")
ap.add_argument("--style", choices=["comic", "watercolor"], default="comic")
ap.add_argument("--lifts", default=None, help="<scenario>.lifts.json from the script skill's script_check.py; "
                "found on its own next to --scenario")
a = ap.parse_args()
src = pathlib.Path(a.shots)
spec = json.load(open(src, encoding="utf-8"))
FR = src.parent / "frames"; FR.mkdir(exist_ok=True)
out = pathlib.Path(a.out) if a.out else src.parent / "storyboard.html"
L = spec.get("labels", {})
WIDE = spec.get("aspect") == "16:9"   # 16:9 lesson frames instead of 9:16 reel frames
needs = L.get("needs", "Needs")
esc = lambda x: html.escape(str(x))

TAGL = {"W": "W", "T": "TWIST", "V": "V", "PROOF": "PROOF", "ON SCREEN": "ON SCREEN", "G": "GRAPHIC"}
TAGL.update(L.get("tags", {}))
TAG = {"W": ("w", TAGL["W"]), "T": ("tw", TAGL["T"]), "V": ("v", TAGL["V"]),
       "PROOF": ("v", TAGL["PROOF"]), "PR": ("v", TAGL["PROOF"]),
       "ON SCREEN": ("sc", TAGL["ON SCREEN"]), "SC": ("sc", TAGL["ON SCREEN"]), "G": ("sc", TAGL["G"])}

def crop(img):
    H, W = img.shape[:2]
    if WIDE: return img            # "aspect": "16:9" in shots.json (lessons): keep the frame whole
    if W <= H: return img          # already portrait (e.g. a 9:16 photo frame): never crop
    dark = (cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) < 110).astype(np.uint8)
    cols = np.where(dark.sum(0) > H * 0.55)[0]
    groups = []
    for c in cols:
        if groups and c - groups[-1][-1] <= 3: groups[-1].append(c)
        else: groups.append([c])
    xs = [int(np.mean(g)) for g in groups]
    best = None
    for i in range(len(xs)):
        for j in range(i + 1, len(xs)):
            r = (xs[j] - xs[i]) / H
            if 0.42 <= r <= 0.70 and (best is None or abs(r - 0.5625) < abs(best[2] - 0.5625)):
                best = (xs[i], xs[j], r)
    return img[:, max(0, best[0] - 3):best[1] + 4] if best else img

def chips(hooks):
    outp = []
    for piece in [p.strip() for p in hooks.split("·") if p.strip()]:
        m = re.match(r"(?i)^(W|T|V|PR|PROOF|SC|ON SCREEN|G)\s*:\s*(.*)$", piece)
        if m:
            cls, lab = TAG[m.group(1).upper()]
            txt = m.group(2)
            if cls == "tw" and txt.strip().upper() == lab.upper(): txt = ""
            outp.append(f'<span class="chip {cls}"><b>{esc(lab)}</b>{(" " + esc(txt)) if txt else ""}</span>')
        else:
            outp.append(f'<span class="chip">{esc(piece)}</span>')
    return "".join(outp)

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
panels, part_n, cur_part = [], 0, object()
for i, s in enumerate(spec["shots"], 1):
    p = FR / f"{i:02d}.jpg"
    srcf = FR / f"{i:02d}.src"   # which image the cached frame came from; a new image rebuilds it
    if s.get("image") and (not p.exists() or not srcf.exists() or srcf.read_text() != s["image"]):
        srcf.write_text(s["image"])
        im = s["image"]
        raw = urllib.request.urlopen(im).read() if im.startswith("http") else (src.parent / pathlib.Path(im).expanduser()).read_bytes()
        img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        cv2.imwrite(str(p), crop(img), [cv2.IMWRITE_JPEG_QUALITY, 85])
    b64 = base64.b64encode(p.read_bytes()).decode() if p.exists() else ""
    hooks = str(s.get("hooks", ""))
    twist = hooks.strip().upper().startswith("T:")
    burst = f'<span class="burst">{esc(TAGL["T"])}!</span>' if twist else ""
    props = f'<p class="props"><b>{esc(needs)}:</b> {esc(s["props"])}</p>' if s.get("props") else ""
    part = s.get("part")
    if part != cur_part:
        cur_part = part
        if part: part_n += 1
        pc = f'<div class="partcap"><b>{ROMAN[(part_n - 1) % 12]}</b> {esc(part)}</div>' if part else '<div class="partcap ghost"></div>'
    else:
        pc = '<div class="partcap ghost" aria-hidden="true"></div>'
    if not any(x.get("part") for x in spec["shots"]): pc = ""
    wash = (part_n - 1) % 6 if part_n else i % 6
    panels.append(f'''<figure class="panel c{wash} m{i % 4}{" twist" if twist else ""}" id="k{i:02d}">{pc}
{f'<div class="frame"><img src="data:image/jpeg;base64,{b64}" alt="{i:02d} {esc(s.get("what", ""))}" loading="lazy">' if b64 else f'<div class="frame noimg"><span class="big">{esc(s.get("shot", ""))}</span><span class="sm">{esc(s.get("what", ""))}</span>'}
<span class="cap"><b>{i:02d}</b> {esc(s.get("t", ""))}</span><span class="shot">{esc(s.get("shot", ""))}</span>{burst}</div>
<blockquote class="bubble">{esc(s.get("line", ""))}</blockquote>
<figcaption><p class="what">{esc(s.get("what", ""))}</p><div class="chips">{chips(hooks)}</div>{props}</figcaption></figure>''')
strip = f'<div class="row"><div class="panels">{"".join(panels)}</div></div>'
rows = [1]

def thumb(n, tw=120):
    if not (FR / f"{n:02d}.jpg").exists(): return ""
    im = cv2.imread(str(FR / f"{n:02d}.jpg"))
    h, w = im.shape[:2]
    im = cv2.resize(im, (tw, int(h * tw / w)), interpolation=cv2.INTER_AREA)
    return base64.b64encode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 72])[1].tobytes()).decode()

def bts_img(path):
    """A behind-the-scenes picture of a setup (plan.bts), resized and embedded."""
    if not path or not (src.parent / path).exists(): return ""
    im = cv2.imread(str(src.parent / path)); h, w = im.shape[:2]
    if w > 1100: im = cv2.resize(im, (1100, int(h * 1100 / w)), interpolation=cv2.INTER_AREA)
    return base64.b64encode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes()).decode()

def shoot_html(sh):
    if not sh: return ""
    cards = []
    for st in sh.get("setups", []):
        th = "".join((f'<a class="th" href="#k{n:02d}"><img src="data:image/jpeg;base64,{thumb(n)}" alt="{n:02d}"><span>{n:02d}</span></a>'
                      if thumb(n) else f'<a class="th noimg" href="#k{n:02d}"><span>{n:02d}</span></a>') for n in st.get("frames", []))
        meta = "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in st.get("meta", {}).items())
        dos = "".join(f"<li>{esc(x)}</li>" for x in st.get("do", []))
        props = "".join(f'<span class="chip">{esc(x)}</span>' for x in st.get("props", []))
        pr = f'<div class="chips sp"><b>{esc(needs)}:</b> {props}</div>' if props else ""
        pl = st.get("plan")
        vis = SD.setup_visual(pl, thumb(pl.get("frame", (st.get("frames") or [0])[0]), 260), bts_img(pl.get("bts"))) if pl else ""
        cards.append(f'<article class="setup" id="set{esc(st["id"])}"><div class="sh"><span class="badge">{esc(st["id"])}</span>'
                     f'<h3>{esc(st["name"])}</h3><span class="time">{esc(st.get("time", ""))}</span></div>'
                     f'{vis}<div class="thumbs">{th}</div><dl class="meta">{meta}</dl><ol class="do">{dos}</ol>{pr}</article>')
    day = "".join(f'<li><a href="#set{esc(d[0])}" class="badge sm">{esc(d[0])}</a> {esc(d[1])}</li>' for d in sh.get("day", []))
    def lst(k, ttl, ticks=False):
        if not sh.get(k): return ""
        if ticks:
            lis = "".join(f'<li><label><input type="checkbox" data-k="{k}{j}"><span>{esc(x)}</span></label></li>' for j, x in enumerate(sh[k]))
            return f'<details class="box" open><summary>{esc(ttl)}<span class="cnt">{len(sh[k])}</span></summary><ul class="ticks">{lis}</ul></details>'
        lis = "".join(f"<li>{esc(x)}</li>" for x in sh[k])
        return f'<details class="box" open><summary>{esc(ttl)}<span class="cnt">{len(sh[k])}</span></summary><ul>{lis}</ul></details>'
    dayh = f'<ol class="day">{day}</ol>' if day else ""
    basics = SD.basics_html() if sh.get("basics", any(st.get("plan") for st in sh.get("setups", []))) else ""
    return (f'<p class="intro">{esc(sh.get("intro", ""))}</p>{basics}{dayh}<div class="setups">{"".join(cards)}</div>'
            f'<div class="cols">{lst("post", L.get("post", "In the edit, not filmed"))}{lst("check", L.get("check", "Before the shoot"), True)}</div>')

shoot = shoot_html(spec.get("shoot"))

def boxes(key, open_=False):
    outp = []
    for sec in spec.get(key, []):
        lis = "".join(f"<li>{esc(x)}</li>" for x in sec.get("items", []))
        outp.append(f'<details class="box"{" open" if open_ else ""}><summary>{esc(sec["title"])}'
                    f'<span class="cnt">{len(sec.get("items", []))}</span></summary><ul>{lis}</ul></details>')
    return "".join(outp)

def scenario_html(path):
    lines, notes = [], []
    for raw in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if raw.lstrip().startswith("#"):
            notes.append(esc(raw.lstrip("# ").strip())); continue
        if not raw.strip(): continue
        def tag(m):
            t = m.group(1).strip()
            mm = re.match(r"(?i)^(W|T|V|PROOF|ON SCREEN|G)\s*:\s*(.*)$", t)
            if mm:
                cls, lab = TAG[mm.group(1).upper()]
                return f'<span class="chip {cls}"><b>{esc(lab)}</b> {esc(mm.group(2))}</span>'
            return f'<span class="chip act">{esc(t)}</span>'
        parts = re.split(r"(\[[^\]]*\])", raw)
        h = "".join(tag(re.match(r"\[([^\]]*)\]", x)) if x.startswith("[") else esc(x) for x in parts)
        cls = "dir" if re.fullmatch(r"\s*(\[[^\]]*\]\s*)+", raw) else "say"
        lines.append(f'<p class="{cls}">{h}</p>')
    nb = "".join(f"<li>{n}</li>" for n in notes)
    return (f'<details class="box scen" open><summary>{esc(L.get("scenario", "Scenario"))}</summary>'
            f'<ul class="notes">{nb}</ul>{"".join(lines)}</details>')

before, after = boxes("sections_before"), boxes("sections_after")
scen = scenario_html(a.scenario) if a.scenario else ""

def lifts_svg(path):
    """Istok's LIFT graph: one stick per lift (height = strength), the attention curve, the skip line."""
    d = json.load(open(path, encoding="utf-8"))
    dur = max(1.0, float(d.get("duration") or d["curve"][-1][0]))
    skip = d.get("model", {}).get("skip", .3)
    W, H, PL, PR, PT, PB = 1000, 250, 34, 12, 14, 30
    X = lambda t: PL + (W - PL - PR) * min(1, max(0, t / dur))
    Y = lambda v: PT + (H - PT - PB) * (1 - v)
    col = {"story": "#3ddc84", "visual": "#ff9a2e", "both": "#ffffff"}
    g = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="10" fill="#111214"/>']
    for v in (.25, .5, .75, 1):
        g.append(f'<line x1="{PL}" x2="{W-PR}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#2a2c31" stroke-width="1"/>')
    step = 10 if dur <= 120 else 15 if dur <= 200 else 30
    for t in range(0, int(dur) + 1, step):
        g.append(f'<text x="{X(t):.1f}" y="{H-10}" fill="#8a8f98" font-size="12" text-anchor="middle">{t//60}:{t%60:02d}</text>')
    for L_ in d["lifts"]:
        x = X(L_["t"]); c = col.get(L_["type"], "#ff9a2e")
        tip = esc(f'{L_["t"]:.1f}s · {L_["type"]} {L_["m"]:.2f} · {L_.get("why","")} · {L_.get("q","")}')
        g.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(0):.1f}" y2="{Y(L_["m"]):.1f}" stroke="{c}" stroke-width="3" '
                 f'stroke-linecap="round" opacity=".85"><title>{tip}</title></line>')
    g.append(f'<line x1="{PL}" x2="{W-PR}" y1="{Y(skip):.1f}" y2="{Y(skip):.1f}" stroke="#ff4d4d" stroke-width="2" stroke-dasharray="6 5"/>')
    g.append(f'<text x="{W-PR-4}" y="{Y(skip)-6:.1f}" fill="#ff6b6b" font-size="12" text-anchor="end">skip line {skip}</text>')
    pts = " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in d["curve"])
    g.append(f'<polyline points="{pts}" fill="none" stroke="#e8e8ea" stroke-width="2.4" stroke-linejoin="round"/>')
    lt, lv = min(d["curve"], key=lambda c: c[1])
    g.append(f'<circle cx="{X(lt):.1f}" cy="{Y(lv):.1f}" r="5" fill="#ff4d4d"/>'
             f'<text x="{X(lt):.1f}" y="{Y(lv)-10:.1f}" fill="#ff8a8a" font-size="12" text-anchor="middle">lowest {lv:.2f}</text>')
    for v in (0, .5, 1):
        g.append(f'<text x="{PL-6}" y="{Y(v)+4:.1f}" fill="#8a8f98" font-size="11" text-anchor="end">{v:g}</text>')
    lf = d["lifts"]; big = [x for x in lf if x["m"] >= .5]
    n = {k: sum(x["type"] == k for x in lf) for k in col}
    stats = (f'{len(lf)} lifts ({n["story"]} story · {n["visual"]} visual · {n["both"]} both) · '
             f'a big lift every {dur/max(1,len(big)):.1f} s · lowest attention {lv:.2f}')
    key = "".join(f'<span><i style="background:{c}"></i>{esc(k)}</span>' for k, c in col.items())
    return (f'<div class="liftbox"><div class="lifthead"><b>{esc(L.get("lifts", "Planned attention"))}</b>'
            f'<span class="liftkey">{key}<span><i style="background:#ff4d4d"></i>skip line</span></span></div>'
            f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="attention curve">{"".join(g)}</svg>'
            f'<div class="liftstats">{esc(stats)}</div></div>')

lp = a.lifts or (str(pathlib.Path(a.scenario).with_suffix(".lifts.json")) if a.scenario else None)
lifts = lifts_svg(lp) if lp and pathlib.Path(lp).exists() else ""
title = esc(spec.get("title", "Storyboard"))
ptitle = esc(spec.get("page_title", spec.get("title", "Storyboard")))
sub = esc(spec.get("subtitle", ""))
legend = "".join(f'<span class="chip {c}"><b>{esc(l)}</b></span>' for c, l in
                 [("w", TAGL["W"]), ("v", TAGL["V"]), ("tw", TAGL["T"]), ("sc", TAGL["ON SCREEN"])])
nav = [("strip", L.get("storyboard", "Storyboard"))]
if shoot: nav.append(("shoot", L.get("shoot", "Shoot plan")))
if scen: nav.append(("scenario", L.get("scenario", "Scenario")))
if before: nav.append(("lists", L.get("lists", "Lists")))
if after: nav.append(("prep", L.get("prep", "Prep")))
navh = "".join(f'<a href="#{k}">{esc(v)}</a>' for k, v in nav)

CSS_COMIC = '''
.liftbox{background:#111214;color:#e8e8ea;border-radius:12px;padding:12px 14px 10px;margin:0 0 26px}
.lifthead{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;justify-content:space-between;margin-bottom:6px;font-size:14px}
.liftkey{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;color:#b9bdc4}
.liftkey i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.liftbox svg{display:block;width:100%;height:auto}
.liftstats{font-size:12px;color:#b9bdc4;margin-top:4px}
@media print{.liftbox{break-inside:avoid;-webkit-print-color-adjust:exact;print-color-adjust:exact}}

:root{--paper:#fbf8f1;--page:#fff;--ink:#141210;--mute:#5d5850;--line:#141210;--dot:rgba(20,18,16,.07);
--cap:#ffe066;--capink:#141210;--acc:#d6336c;--accink:#fff;--bub:#fff;--bubink:#141210;
--w:#dff3e4;--wi:#1b6131;--v:#ffe8cc;--vi:#8a4300;--sc:#e3ecff;--sci:#24438f;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--paper:#15140f;--page:#1f1d18;--ink:#f1ece2;--mute:#b0a99c;
--line:#f1ece2;--dot:rgba(241,236,226,.06);--cap:#ffd43b;--capink:#141210;--acc:#f06595;--accink:#141210;--bub:#2a2822;--bubink:#f1ece2;
--w:#173b23;--wi:#a6e5b9;--v:#46290a;--vi:#ffcb8f;--sc:#1b2a4f;--sci:#b0c6ff;color-scheme:dark}}
:root[data-theme="dark"]{--paper:#15140f;--page:#1f1d18;--ink:#f1ece2;--mute:#b0a99c;
--line:#f1ece2;--dot:rgba(241,236,226,.06);--cap:#ffd43b;--capink:#141210;--acc:#f06595;--accink:#141210;--bub:#2a2822;--bubink:#f1ece2;
--w:#173b23;--wi:#a6e5b9;--v:#46290a;--vi:#ffcb8f;--sc:#1b2a4f;--sci:#b0c6ff;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);background-image:radial-gradient(var(--dot) 1.1px,transparent 1.4px);background-size:9px 9px;
color:var(--ink);font:15px/1.45 -apple-system,system-ui,"Segoe UI",sans-serif}
.wrap{max-width:1240px;margin:0 auto;padding-inline:max(16px,env(safe-area-inset-left,0px)) max(16px,env(safe-area-inset-right,0px))}
header{padding-block:28px 6px}
h1{font-family:Bangers,Impact,sans-serif;font-weight:400;letter-spacing:.04em;font-size:clamp(34px,6vw,56px);line-height:1;margin:0 0 8px}
.sub{margin:0 0 12px;color:var(--mute);max-width:80ch}
.legend{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
nav{position:sticky;top:0;z-index:5;background:var(--paper);border-bottom:3px solid var(--line);margin-top:14px}
nav .wrap{display:flex;gap:6px;overflow-x:auto;padding-block:8px}
nav a{font-family:Bangers,Impact,sans-serif;letter-spacing:.05em;font-size:19px;color:var(--ink);text-decoration:none;
padding:3px 12px;border:2.5px solid var(--line);border-radius:6px;background:var(--page);white-space:nowrap}
nav a:hover{background:var(--cap);color:var(--capink)}
section.anchor{scroll-margin-top:64px;padding-top:18px}
h2{font-family:Bangers,Impact,sans-serif;font-weight:400;letter-spacing:.05em;font-size:30px;margin:6px 0 12px}
.row{background:var(--page);border:3px solid var(--line);box-shadow:6px 6px 0 var(--line);padding:14px;margin:0 0 26px}
.part{display:flex;align-items:center;gap:10px;margin:0 0 12px;font-family:Bangers,Impact,sans-serif;font-weight:400;
letter-spacing:.05em;font-size:24px}
.part span{background:var(--ink);color:var(--page);min-width:38px;height:38px;display:inline-flex;align-items:center;
justify-content:center;border-radius:50%;font-size:20px}
.panels{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(185px,100%),1fr));gap:16px 12px}
.panel{margin:0;display:flex;flex-direction:column;min-width:0}
.partcap{height:30px;margin-bottom:6px;background:var(--cap);color:var(--capink);border:2.5px solid var(--line);font-family:Bangers,Impact,sans-serif;font-size:18px;letter-spacing:.05em;padding:2px 9px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.partcap b{font-weight:400;margin-right:4px;opacity:.65}.partcap.ghost{visibility:hidden}
.frame{position:relative;border:3px solid var(--line);aspect-ratio:9/16;overflow:hidden;background:#111}
.frame img{width:100%;height:100%;object-fit:cover;display:block}
.cap{position:absolute;top:0;left:0;background:var(--cap);color:var(--capink);border-right:3px solid var(--line);
border-bottom:3px solid var(--line);padding:2px 9px;font-size:13px;font-variant-numeric:tabular-nums}
.cap b{font-family:Bangers,Impact,sans-serif;font-weight:400;font-size:19px;letter-spacing:.04em;margin-right:3px}
.shot{position:absolute;bottom:8px;left:8px;background:rgba(10,10,10,.78);color:#fff;font-size:12px;font-weight:600;
padding:2px 8px;border-radius:4px;letter-spacing:.02em}
.twist .frame{border-color:var(--acc);border-width:4px}
.burst{position:absolute;top:10px;right:8px;background:var(--acc);color:var(--accink);font-family:Bangers,Impact,sans-serif;
font-size:24px;letter-spacing:.06em;padding:12px 20px;transform:rotate(-8deg);
clip-path:polygon(50% 0,61% 18%,85% 8%,80% 30%,100% 40%,82% 55%,95% 80%,70% 76%,58% 100%,45% 80%,22% 96%,24% 72%,0 66%,16% 48%,4% 24%,30% 24%)}
.bubble{position:relative;margin:16px 0 8px;background:var(--bub);color:var(--bubink);border:2.5px solid var(--line);
border-radius:18px;padding:9px 12px;font-family:"Comic Neue","Comic Sans MS",system-ui,sans-serif;font-weight:700;
font-size:13.5px;line-height:1.33}
.bubble::before,.bubble::after{content:"";position:absolute;left:26px;border:solid transparent}
.bubble::before{top:-15px;border-width:0 9px 15px 9px;border-bottom-color:var(--line)}
.bubble::after{top:-10.5px;left:28.5px;border-width:0 6.5px 11px 6.5px;border-bottom-color:var(--bub)}
figcaption{padding:0 2px}
.what{margin:0 0 6px;font-weight:650;font-size:14px}
.chips{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:6px}
.chip{display:inline-block;font-size:12px;border-radius:5px;padding:1px 7px;border:1.5px solid var(--line);
background:var(--page);color:var(--ink);line-height:1.5}
.chip b{font-weight:800}
.chip.w{background:var(--w);color:var(--wi)}.chip.v{background:var(--v);color:var(--vi)}
.chip.sc{background:var(--sc);color:var(--sci)}.chip.tw{background:var(--acc);color:var(--accink)}
.chip.act{border-style:dashed;color:var(--mute)}
.props{margin:0;font-size:12.5px;color:var(--mute)}
.box{background:var(--page);border:3px solid var(--line);box-shadow:5px 5px 0 var(--line);margin:0 0 16px;padding:0}
.box summary{cursor:pointer;list-style:none;padding:12px 16px;font-family:Bangers,Impact,sans-serif;font-size:22px;
letter-spacing:.05em;display:flex;align-items:center;gap:10px}
.box summary::-webkit-details-marker{display:none}
.box summary::after{content:"+";margin-left:auto;font-size:26px;line-height:1}
.box[open] summary::after{content:"−"}
.box[open] summary{border-bottom:2px solid var(--line)}
.cnt{font-family:-apple-system,system-ui,sans-serif;font-size:12px;font-weight:700;background:var(--cap);color:var(--capink);
border:1.5px solid var(--line);border-radius:10px;padding:0 7px;letter-spacing:0}
.box ul{margin:0;padding:12px 18px 14px 34px}.box li{margin:4px 0}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:0 18px;align-items:start}
.scen{padding-bottom:10px}.scen p{margin:6px 16px}.scen .say{font-size:16px}
.scen .dir{margin-top:14px}.scen .notes{color:var(--mute);font-size:13px;padding:10px 16px 6px 32px}
footer{height:40px}
@media (max-width:520px){.row{padding:10px;box-shadow:4px 4px 0 var(--line)}.panels{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.bubble{font-size:13px;padding:7px 9px}.what{font-size:13px}.burst{font-size:18px;padding:8px 14px}}
'''

import urllib.parse
def _svg(s): return "url(\"data:image/svg+xml," + urllib.parse.quote(s) + "\")"
MASKS = [_svg("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 90 160' preserveAspectRatio='none'>"
              f"<filter id='f' x='-20%' y='-20%' width='140%' height='140%'><feTurbulence type='fractalNoise' baseFrequency='0.05' numOctaves='3' seed='{sd}'/>"
              "<feDisplacementMap in='SourceGraphic' scale='10' xChannelSelector='R' yChannelSelector='G'/><feGaussianBlur stdDeviation='1.8'/></filter>"
              "<rect x='6' y='6' width='78' height='148' rx='3' fill='white' filter='url(#f)'/></svg>") for sd in (3, 11, 23, 37)]
PAPER = _svg("<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.75' numOctaves='3' stitchTiles='stitch'/>"
             "<feColorMatrix values='0 0 0 0 .42  0 0 0 0 .36  0 0 0 0 .28  0 0 0 .10 0'/></filter><rect width='100%' height='100%' filter='url(#n)'/></svg>")
CSS_WATER = """
.liftbox{background:#111214;color:#e8e8ea;border-radius:12px;padding:12px 14px 10px;margin:0 0 26px}
.lifthead{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;justify-content:space-between;margin-bottom:6px;font-size:14px}
.liftkey{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;color:#b9bdc4}
.liftkey i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.liftbox svg{display:block;width:100%;height:auto}
.liftstats{font-size:12px;color:#b9bdc4;margin-top:4px}
@media print{.liftbox{break-inside:avoid;-webkit-print-color-adjust:exact;print-color-adjust:exact}}

:root{--paper:#fbf7ef;--ink:#2e2925;--mute:#7a7066;--page:rgba(255,253,248,.72);--bub:rgba(255,253,249,.9);--capbg:rgba(255,252,246,.88);
--rose:#e9a3b0;--ochre:#ebc77f;--sage:#a6cbab;--sky:#a9c8e8;--lav:#c3b3de;--peach:#f2ba98;--wa:.55;
--wbg:rgba(166,203,171,.42);--wi:#2f5a37;--vbg:rgba(242,186,152,.45);--vi:#7a4520;--scbg:rgba(169,200,232,.5);--sci:#2a4a75;
--twbg:rgba(233,163,176,.6);--twi:#7d2238;--acc:#c94f6d;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--paper:#1c1a17;--ink:#ece6da;--mute:#a99f92;--page:rgba(42,39,34,.7);
--bub:rgba(48,44,38,.92);--capbg:rgba(30,28,25,.85);--wa:.30;--wbg:rgba(166,203,171,.22);--wi:#b9e0bf;--vbg:rgba(242,186,152,.22);--vi:#f5c7a8;
--scbg:rgba(169,200,232,.22);--sci:#c3d8f2;--twbg:rgba(233,163,176,.3);--twi:#f6c0cb;--acc:#ef8fa6;color-scheme:dark}}
:root[data-theme="dark"]{--paper:#1c1a17;--ink:#ece6da;--mute:#a99f92;--page:rgba(42,39,34,.7);
--bub:rgba(48,44,38,.92);--capbg:rgba(30,28,25,.85);--wa:.30;--wbg:rgba(166,203,171,.22);--wi:#b9e0bf;--vbg:rgba(242,186,152,.22);--vi:#f5c7a8;
--scbg:rgba(169,200,232,.22);--sci:#c3d8f2;--twbg:rgba(233,163,176,.3);--twi:#f6c0cb;--acc:#ef8fa6;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);font:15px/1.5 -apple-system,system-ui,"Segoe UI",sans-serif;background-color:var(--paper);
background-image:PAPER,radial-gradient(60% 45% at 8% 4%,rgba(233,163,176,.22),transparent 70%),
radial-gradient(50% 40% at 96% 18%,rgba(169,200,232,.22),transparent 70%),radial-gradient(55% 40% at 50% 100%,rgba(166,203,171,.18),transparent 70%);
background-attachment:scroll,fixed,fixed,fixed}
.wrap{max-width:1240px;margin:0 auto;padding-inline:max(16px,env(safe-area-inset-left,0px)) max(16px,env(safe-area-inset-right,0px))}
header{padding-block:34px 4px}
h1{font-family:Fraunces,Georgia,serif;font-weight:400;font-style:italic;font-size:clamp(38px,6vw,62px);line-height:1.02;margin:0 0 10px;letter-spacing:-.01em}
.sub{margin:0 0 14px;color:var(--mute);max-width:78ch}
.legend{display:flex;flex-wrap:wrap;gap:6px}
nav{position:sticky;top:0;z-index:5;background:linear-gradient(var(--paper) 70%,transparent);margin-top:12px}
nav .wrap{display:flex;gap:8px;overflow-x:auto;padding-block:10px 14px}
nav a{font-family:Caveat,"Bradley Hand",cursive;font-size:23px;line-height:1.1;color:var(--ink);text-decoration:none;padding:3px 14px 5px;
border-radius:46% 54% 50% 50%/60% 50% 50% 40%;background:rgba(235,199,127,.28);white-space:nowrap}
nav a:hover{background:rgba(235,199,127,.55)}
section.anchor{scroll-margin-top:70px;padding-top:14px}
h2{font-family:Caveat,"Bradley Hand",cursive;font-weight:600;font-size:38px;margin:4px 0 14px}
.row{padding:4px 0 10px}
.panels{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(185px,100%),1fr));gap:26px 16px}
.panel{margin:0;display:flex;flex-direction:column;min-width:0;position:relative;isolation:isolate}
.c0{--wash:var(--rose)}.c1{--wash:var(--ochre)}.c2{--wash:var(--sage)}.c3{--wash:var(--sky)}.c4{--wash:var(--lav)}.c5{--wash:var(--peach)}
.panel::before{content:"";position:absolute;inset:18px -12px 34% -12px;z-index:-1;background:radial-gradient(closest-side,var(--wash),transparent);
opacity:var(--wa);filter:blur(16px);border-radius:45% 55% 50% 50%}
.partcap{position:relative;height:36px;margin-bottom:4px;font-family:Caveat,"Bradley Hand",cursive;font-size:27px;font-weight:600;line-height:36px;
padding:0 10px;white-space:nowrap;width:max-content;max-width:calc(200% + 16px);z-index:3;isolation:isolate}
.partcap::before{content:"";position:absolute;inset:6px 4% 4px -2px;z-index:-1;background:var(--wash);opacity:calc(var(--wa) + .1);
border-radius:40% 60% 55% 45%/60% 40% 60% 40%;filter:blur(5px)}
.partcap b{font-weight:500;margin-right:6px;opacity:.6}.partcap.ghost{visibility:hidden}
.frame{position:relative;aspect-ratio:9/16}
.frame img,.frame::after{position:absolute;inset:0;width:100%;height:100%}
.frame img{object-fit:cover;display:block;filter:saturate(.92) contrast(.96);-webkit-mask-size:100% 100%;mask-size:100% 100%}
.frame::after{content:"";background-image:PAPER;mix-blend-mode:multiply;opacity:.9;pointer-events:none;-webkit-mask-size:100% 100%;mask-size:100% 100%}
.m0 .frame img,.m0 .frame::after{-webkit-mask-image:M0;mask-image:M0}.m1 .frame img,.m1 .frame::after{-webkit-mask-image:M1;mask-image:M1}
.m2 .frame img,.m2 .frame::after{-webkit-mask-image:M2;mask-image:M2}.m3 .frame img,.m3 .frame::after{-webkit-mask-image:M3;mask-image:M3}
.cap{position:absolute;z-index:2;top:2px;left:0;font-family:Caveat,"Bradley Hand",cursive;font-size:18px;color:var(--ink);padding:0 12px 2px 10px;
background:radial-gradient(closest-side,var(--capbg) 60%,transparent);font-variant-numeric:tabular-nums}
.cap b{font-size:28px;font-weight:600;margin-right:2px}
.shot{position:absolute;z-index:2;bottom:16px;left:14px;background:var(--capbg);color:var(--ink);font-size:11.5px;font-weight:600;
padding:2px 10px;border-radius:999px;letter-spacing:.02em}
.twist::before{opacity:calc(var(--wa) + .3);inset:6px -18px 30% -18px}
.burst{position:absolute;z-index:2;top:8px;right:0;font-family:Caveat,"Bradley Hand",cursive;font-size:34px;font-weight:700;color:var(--acc);
transform:rotate(-7deg);padding:0 14px;background:radial-gradient(closest-side,var(--capbg) 55%,transparent)}
.bubble{position:relative;margin:14px 4px 8px;background:var(--bub);color:var(--ink);border-radius:24px 28px 22px 30px/26px 22px 30px 24px;
padding:10px 13px;font-family:Kalam,"Comic Sans MS",cursive;font-size:14px;line-height:1.38;
box-shadow:0 8px 22px -12px rgba(90,60,30,.35),0 0 22px 3px color-mix(in srgb,var(--wash) 30%,transparent)}
.bubble::before{content:"";position:absolute;top:-11px;left:24px;border:solid transparent;border-width:0 9px 12px 9px;border-bottom-color:var(--bub)}
figcaption{padding:0 4px}
.what{margin:0 0 6px;font-weight:600;font-size:13.5px}
.chips{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:6px}
.chip{display:inline-block;font-size:12px;border-radius:999px;padding:1px 9px;background:rgba(160,150,135,.18);color:var(--ink);line-height:1.6}
.chip b{font-weight:700}
.chip.w{background:var(--wbg);color:var(--wi)}.chip.v{background:var(--vbg);color:var(--vi)}
.chip.sc{background:var(--scbg);color:var(--sci)}.chip.tw{background:var(--twbg);color:var(--twi)}
.chip.act{background:transparent;color:var(--mute);box-shadow:inset 0 0 0 1px rgba(150,135,115,.4)}
.props{margin:0;font-size:12.5px;color:var(--mute)}
.box{background:var(--page);border-radius:22px 26px 20px 28px;margin:0 0 16px;box-shadow:0 14px 34px -22px rgba(90,60,30,.4)}
.box summary{cursor:pointer;list-style:none;padding:10px 18px;font-family:Caveat,"Bradley Hand",cursive;font-size:27px;font-weight:600;
display:flex;align-items:center;gap:10px}
.box summary::-webkit-details-marker{display:none}
.box summary::after{content:"+";margin-left:auto;font-size:28px;color:var(--mute)}
.box[open] summary::after{content:"\\2212"}
.box[open] summary{border-bottom:1px dashed rgba(150,135,115,.4)}
.cnt{font-family:-apple-system,system-ui,sans-serif;font-size:12px;font-weight:700;background:rgba(235,199,127,.4);border-radius:999px;padding:0 8px}
.box ul{margin:0;padding:12px 20px 14px 36px}.box li{margin:4px 0}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:0 18px;align-items:start}
.scen{padding-bottom:10px}.scen p{margin:6px 18px}.scen .say{font-size:16px}
.scen .dir{margin-top:14px}.scen .notes{color:var(--mute);font-size:13px;padding:10px 18px 6px 34px}
footer{height:40px}
@media (max-width:520px){.panels{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 10px}.bubble{font-size:13px;padding:8px 10px}
.what{font-size:13px}.burst{font-size:26px}.partcap{font-size:23px}}
"""
CSS_WATER = CSS_WATER.replace("PAPER", PAPER)
for k, m in enumerate(MASKS): CSS_WATER = CSS_WATER.replace(f"M{k}", m)
SHOOT_CSS = """
.frame.noimg{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:44px 14px 40px;text-align:center;
background:var(--page);background-image:repeating-linear-gradient(135deg,transparent 0 11px,rgba(128,120,110,.10) 11px 12px);color:var(--ink)}
.noimg .big{font-family:Bangers,Caveat,Impact,sans-serif;font-size:30px;letter-spacing:.04em;line-height:1}
.noimg .sm{font-size:13px;color:var(--mute);max-width:24ch}
.noimg .shot{display:none}
.th.noimg{display:flex;align-items:center;justify-content:center;aspect-ratio:9/16;background:var(--page);font-size:10px;color:var(--mute)}
.ticks{list-style:none;padding:12px 18px 14px 16px!important}
.ticks label{display:flex;gap:10px;align-items:flex-start;cursor:pointer}
.ticks input{width:20px;height:20px;flex:none;margin:1px 0 0;accent-color:var(--acc)}
.ticks input:checked+span{text-decoration:line-through;color:var(--mute)}
@media print{nav,.legend{display:none}body{background:#fff!important;color:#000}
.row,.setup,.box{box-shadow:none!important}.panels{grid-template-columns:repeat(4,1fr)!important}
.panel,.setup,.box{break-inside:avoid}section.anchor{break-before:auto}.burst{print-color-adjust:exact;-webkit-print-color-adjust:exact}
.cap,.chip,.partcap,.badge{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
.intro{max-width:80ch;margin:0 0 12px}
.day{display:flex;flex-wrap:wrap;gap:8px 18px;list-style:none;padding:0;margin:0 0 18px}
.day li{display:flex;align-items:center;gap:8px;font-size:14px}
.setups{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(460px,100%),1fr));gap:18px;margin-bottom:22px}
.setup{background:var(--page);border:3px solid var(--line,transparent);box-shadow:5px 5px 0 var(--line,rgba(90,60,30,.18));padding:14px 16px;min-width:0}
.sh{display:flex;align-items:center;gap:10px;margin-bottom:10px}
.sh h3{margin:0;font-size:17px;line-height:1.25}
.badge{flex:none;display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;background:var(--cap,#ebc77f);color:var(--capink,#2e2925);border:2.5px solid var(--line,transparent);font-family:Bangers,Caveat,Impact,sans-serif;font-size:24px;text-decoration:none}
.badge.sm{width:28px;height:28px;font-size:17px;border-width:2px}
.time{margin-left:auto;flex:none;font-size:12.5px;font-weight:700;color:var(--mute);white-space:nowrap}
.thumbs{display:flex;gap:8px;margin-bottom:10px;flex-wrap:wrap}
.th{position:relative;display:block;width:58px;border:2px solid var(--line,transparent);text-decoration:none}
.th img{display:block;width:100%;aspect-ratio:9/16;object-fit:cover}
.th span{position:absolute;top:0;left:0;background:var(--cap,#ebc77f);color:var(--capink,#2e2925);font-size:11px;font-weight:800;padding:0 4px}
.meta{display:grid;grid-template-columns:auto 1fr;gap:4px 10px;margin:0 0 10px;font-size:13.5px}
.meta dt{font-weight:800}.meta dd{margin:0;color:var(--mute)}
.do{margin:0 0 10px;padding-left:20px;font-size:14px}.do li{margin:4px 0}
.chips.sp{align-items:center;font-size:12.5px}.chips.sp b{margin-right:2px}
"""
css = (CSS_WATER if a.style == "watercolor" else CSS_COMIC) + SHOOT_CSS + SD.CSS
if WIDE: css = css.replace("aspect-ratio:9/16", "aspect-ratio:16/9").replace("minmax(min(185px,100%),1fr)", "minmax(min(320px,100%),1fr)").replace(".panels{grid-template-columns:repeat(2,minmax(0,1fr))", ".panels{grid-template-columns:1fr").replace(".panels{grid-template-columns:repeat(4,1fr)!important}", ".panels{grid-template-columns:repeat(2,1fr)!important}").replace(".th{position:relative;display:block;width:58px", ".th{position:relative;display:block;width:110px") + "@page{size:A4 landscape;margin:12mm}"   # print: 2 wide frames a row, landscape
FONTS = {"comic": "family=Bangers&family=Comic+Neue:wght@400;700",
         "watercolor": "family=Caveat:wght@400;600;700&family=Fraunces:ital,wght@1,400&family=Kalam:wght@400;700"}
fonts = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         f'<link href="https://fonts.googleapis.com/css2?{FONTS[a.style]}&display=swap" rel="stylesheet">')
body = f'''<header class="wrap"><h1>{title}</h1><p class="sub">{sub}</p><div class="legend">{legend}</div></header>
<nav><div class="wrap">{navh}</div></nav>
<main class="wrap">
<section class="anchor" id="strip"><h2>{esc(L.get("storyboard", "Storyboard"))}</h2>{strip}{lifts}</section>
{f'<section class="anchor" id="shoot"><h2>{esc(L.get("shoot", "Shoot plan"))}</h2>{shoot}</section>' if shoot else ""}
{f'<section class="anchor" id="scenario">{scen}</section>' if scen else ""}
{f'<section class="anchor" id="lists"><h2>{esc(L.get("lists", "Lists"))}</h2><div class="cols">{before}</div></section>' if before else ""}
{f'<section class="anchor" id="prep"><h2>{esc(L.get("prep", "Prep"))}</h2><div class="cols">{after}</div></section>' if after else ""}
</main><footer></footer>'''
head = (f'<title>{ptitle}</title><meta name="claude:viewport-fit-sides" content="cover">'
        f'{fonts}<style>{css}</style>')
TICK_JS = """<script>
(function(){
  var key="sb:"+document.title;
  var st={};try{st=JSON.parse(localStorage.getItem(key)||"{}")}catch(e){}
  document.querySelectorAll(".ticks input").forEach(function(c){
    if(st[c.dataset.k])c.checked=true;
    c.addEventListener("change",function(){st[c.dataset.k]=c.checked;try{localStorage.setItem(key,JSON.stringify(st))}catch(e){}});
  });
  window.addEventListener("beforeprint",function(){document.querySelectorAll("details").forEach(function(d){d.open=true})});
})();
</script>
"""
body += TICK_JS
if a.artifact:
    page = head + "\n" + body
else:
    page = (f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1,viewport-fit=cover">{head}</head><body>{body}</body></html>')
out.write_text(page, encoding="utf-8")
print(f"{out} ({len(page)//1024} KB, {len(spec['shots'])} frames)")
