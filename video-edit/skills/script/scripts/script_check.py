#!/usr/bin/env python3
"""Check a yellow-bird scenario and write the spoken-only script.

Scenario format (scenario.md): the words to say as plain text; every
direction in square brackets. Tags:
  [W: ...]              a written microhook lands at this sentence
  [T: belief -> truth]  the twist lands here (counts as a microhook)
  [V: ...]              an object / action in the hands (visual microhook)
  [PROOF: ...]          a visual proof held or shown into the camera - printed document,
                        photo, book page, contract, a video on a phone / tablet (visual microhook)
  [ON SCREEN: ...]      a picture added in the edit (something new to look at)
  [G: ...]              a watercolour graphic inside the shot (something new to look at)
  [SHOT: CU|face|top|wide|location]  the camera changes (something new to look at)
  [SOUND: ...]          a real action sound or a music hit (a note, counts as nothing)
  [REF: ...]            a reference to a series people watch now (series-reference skill;
                        a story microhook, lift 0.45)
  [You ...] / [...]     any other direction (action, handling, pause)
Lines starting with '#' are notes, not spoken.

Prints: words, estimated length, the timeline, and
  GAP    - more than --max-gap s (15) without a microhook (W / T / V)
  STATIC - more than --max-static s (12) with nothing new to look at (V / ON SCREEN / You)
  NO OBJECT IN THE HOOK - no [V: ...] in the first 3 s
  NO TWIST - no [T: ...] anywhere
  NO PROOF - no [PROOF: ...] anywhere
  DIGITAL HEAVY - more pictures added in the edit (ON SCREEN) than real things (V + PROOF)
Writes <scenario>.spoken.txt: only the spoken words, one sentence per line
(the script the basic skill cuts by).

LIFTS and the attention curve (Istok's course, "How Attention Works: The LIFT"):
every tag and every question / number in the words is a LIFT - a story lift
(surprising to hear) or a visual lift (surprising to see) - with a strength
0..1 taken from Istok's own marking of the avocado reel (66 lifts, 133 s; see
../examples/avocado_lifts.json). A cut back to the wide shot follows every
close-up on its own (+0.18, ~2 s later), as in the edit. Any tag can set its
strength: "m=0.8" inside the brackets. The curve: attention starts at 0.9,
fades with tau 9 s, each lift lifts it by m of the way to the top; below 0.3
the viewer skips. Prints
  LIFTS  - count, big lifts (m >= 0.5), their mean and longest spacing
  SKIP   - where the curve falls under 0.3 (the viewer leaves)
  LOW    - where it falls under 0.4 (the proven avocado reel never did)
  SLOW   - big lifts on average more than 8 s apart (avocado: 6.3 s)
and writes <scenario>.lifts.json (lifts + curve) for the storyboard page.

  python3 script_check.py scenario.md [--wps 2.9] [--max-gap 15] [--max-static 12]
"""
import re, argparse, pathlib, json, math

ap = argparse.ArgumentParser()
ap.add_argument("scenario")
ap.add_argument("--wps", type=float, default=2.9, help="spoken words per second (Istok reels: 2.6-3.3, mean 2.9)")
ap.add_argument("--max-gap", type=float, default=15.0)
ap.add_argument("--max-static", type=float, default=12.0)
ap.add_argument("--edit-gap", type=float, default=3.0, help="assumed punch-in every N s where the scenario names nothing")
ap.add_argument("--no-edit", action="store_true", help="no assumed edit punch-ins")
a = ap.parse_args()

src = pathlib.Path(a.scenario)
text = "\n".join(l for l in src.read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#"))

events, spoken, n_words, pos = [], [], 0, 0
for m in re.finditer(r"\[([^\]]*)\]", text + "[]"):
    chunk = text[pos:m.start()]
    n_words += len([w for w in re.findall(r"\S+", chunk) if re.search(r"\w", w)])
    if chunk.strip():
        spoken.append(chunk)
    tag = m.group(1).strip()
    t = n_words / a.wps
    k = None
    if re.match(r"(?i)^W\s*:", tag): k = "W"
    elif re.match(r"(?i)^T\s*:", tag): k = "T"
    elif re.match(r"(?i)^V\s*:", tag): k = "V"
    elif re.match(r"(?i)^PROOF\s*:", tag): k = "P"
    elif re.match(r"(?i)^ON SCREEN\s*:", tag): k = "S"
    elif re.match(r"(?i)^G\s*:", tag): k = "G"
    elif re.match(r"(?i)^SHOT\s*:", tag): k = "C"
    elif re.match(r"(?i)^SOUND\s*:", tag): k = "N"
    elif re.match(r"(?i)^REF\s*:", tag): k = "R"
    elif tag: k = "A"                     # other direction / action
    if k:
        events.append((t, k, tag.split(":", 1)[1].strip() if k in "WTVPSGCNR" else tag))
    pos = m.end()

total = n_words / a.wps
flat = re.sub(r"\s+", " ", " ".join(spoken)).strip()
out = src.with_suffix(".spoken.txt")
out.write_text("\n".join(s for s in re.split(r"(?<=[.!?])\s+", flat) if s) + "\n", encoding="utf-8")

cnt = {k: sum(e[1] == k for e in events) for k in "WTVPSGCNAR"}
print(f"{n_words} words, about {total:.0f} s at {a.wps} words/s")
print(f"microhooks: {cnt['W']} written, {cnt['T']} twist, {cnt['V']} in the hands, {cnt['P']} proof, {cnt['R']} series ref"
      f" | on screen: {cnt['S']}, graphics: {cnt['G']} | shots: {cnt['C']}, sounds: {cnt['N']}, actions: {cnt['A']}")
for t, k, d in events:
    print(f"  {t:6.1f}s  {dict(W='W ',T='T ',V='V ',P='PR',S='SC',G='G ',C='SH',N='SN',A='  ',R='RF')[k]}  {d[:80]}")

def gaps(kinds, limit):
    ts = [0.0] + [t for t, k, _ in events if k in kinds] + [total]
    # the stretch before the first event counts from 0 only if nothing is at 0
    return [(x, y) for x, y in zip(ts, ts[1:]) if y - x > limit]

bad = False
hook = [e for e in events if e[0] <= 3]
if not any(k in "VP" for _, k, _ in hook):
    print("NO OBJECT IN THE HOOK - put the subject in the hands in the first 3 s ([V: ...])"); bad = True
if not any(k in "WTVP" for _, k, _ in hook):
    print("NO HOOK in the first 3 s"); bad = True
if not cnt["T"]:
    print("NO TWIST - lead the audience into a belief, then turn it ([T: belief -> truth])"); bad = True
if not cnt["P"]:
    print("NO PROOF - back the big claim with something the viewer can see ([PROOF: printed document / photo / video on a phone into the camera])"); bad = True
if cnt["S"] > cnt["V"] + cnt["P"]:
    print(f"DIGITAL HEAVY - {cnt['S']} pictures added in the edit vs {cnt['V'] + cnt['P']} real things; print them or show them on a phone into the camera"); bad = True
for x, y in gaps("WTVPR", a.max_gap):
    print(f"GAP {x:.1f}-{y:.1f}s ({y-x:.0f}s) without a microhook - the bird falls here"); bad = True
for x, y in gaps("VPSGCA", a.max_static):
    print(f"STATIC {x:.1f}-{y:.1f}s ({y-x:.0f}s) with nothing new to look at"); bad = True
if not bad:
    print(f"OK - hook with an object, a twist, a proof, a microhook every <= {a.max_gap:.0f} s, something new to see every <= {a.max_static:.0f} s")

# ---------------- LIFTS and the attention curve ----------------
def lift_of(k, d):
    lo = d.lower()
    m = re.search(r"\bm\s*=\s*([01](?:\.\d+)?|\.\d+)", d)
    if k == "V":   kind, v, why = "visual", (.65 if re.search(r"tear|torn|rip|break|smash|burn", lo) else .5), "real object in hand"
    elif k == "P": kind, v, why = "visual", .55, "proof held to the lens"
    elif k == "S": kind, v, why = "visual", .55, "picture on screen"
    elif k == "G": kind, v, why = "visual", .45, "graphic in the shot"
    elif k == "C":
        if re.search(r"face|punch", lo):     kind, v, why = "visual", .25, "punch-in"
        elif re.search(r"wide", lo):         kind, v, why = "visual", .18, "close -> wide"
        elif re.search(r"location", lo):     kind, v, why = "visual", .5, "new place"
        else:                                kind, v, why = "visual", .3, "close-up"
    elif k == "W": kind, v, why = "story", .5, "written microhook"
    elif k == "T": kind, v, why = "story", .75, "twist"
    elif k == "R": kind, v, why = "story", .45, "series reference"
    elif k == "A": kind, v, why = "visual", .3, "action on screen"
    else: return None
    return kind, float(m.group(1)) if m else v, why

lifts = []
for t, k, d in events:
    r = lift_of(k, d)
    if not r: continue
    kind, m, why = r
    lifts.append({"t": round(t, 2), "type": kind, "m": m, "q": d[:70], "why": why})
    if k in "VPC" and why != "close -> wide" and why != "punch-in":
        lifts.append({"t": round(t + 2.0, 2), "type": "visual", "m": .18, "q": "back to the wide shot", "why": "close -> wide"})
# questions and concrete numbers in the words are story lifts
wpos = 0
for sent in re.split(r"(?<=[.!?])\s+", flat):
    n = len([w for w in re.findall(r"\S+", sent) if re.search(r"\w", w)])
    t_end = (wpos + n) / a.wps
    if sent.strip().endswith("?"):
        lifts.append({"t": round(t_end, 2), "type": "story", "m": .45, "q": sent[:70], "why": "open question"})
    elif re.search(r"[$€£]\s?\d|\b\d[\d,.]*\b", sent):
        lifts.append({"t": round(t_end, 2), "type": "story", "m": .3, "q": sent[:70], "why": "concrete number"})
    wpos += n
# the edit cuts between the wide shot and the face punch-in on its own (zoom / plan-editor skills):
# in the proven reel a visual lift came every 2.8 s. Where the scenario names nothing for EDIT_GAP s,
# count one assumed punch-in every 3 s (calibrated: the avocado scenario then bottoms at 0.38, as the reel did; --no-edit to see the bare scenario)
if not a.no_edit:
    marks = sorted(L["t"] for L in lifts) + [total]
    prev = 0.0
    for t in marks:
        x = prev + a.edit_gap
        while x < t - 1.0:
            lifts.append({"t": round(x, 2), "type": "visual", "m": .22, "q": "edit: cut wide <-> face", "why": "punch-in (edit)"})
            x += a.edit_gap
        prev = max(prev, t)
lifts.sort(key=lambda x: x["t"])
# merge lifts that land within 0.4 s: keep the strongest, mark "both" when story meets visual
merged = []
for L in lifts:
    if merged and L["t"] - merged[-1]["t"] < .4:
        M = merged[-1]
        if M["type"] != L["type"]: M["type"] = "both"
        if L["m"] > M["m"]: M.update(m=L["m"], q=L["q"], why=L["why"])
        M["m"] = min(.95, M["m"] + .1) if M["type"] == "both" else M["m"]
    else:
        merged.append(dict(L))
lifts = merged

START, TAU, SKIP, LOWL, DT = .9, 9.0, .3, .4, .05
curve, av, li, tt = [], START, 0, 0.0
while tt <= total + 1e-6:
    while li < len(lifts) and lifts[li]["t"] <= tt:
        av = min(.98, av + lifts[li]["m"] * (.98 - av) * .85 + .03); li += 1
    curve.append((round(tt, 2), round(av, 3)))
    av *= math.exp(-DT / TAU); tt += DT

def spans(th):
    out, s0 = [], None
    for x, y in curve:
        if y < th and s0 is None: s0 = x
        if y >= th and s0 is not None: out.append((s0, x)); s0 = None
    if s0 is not None: out.append((s0, curve[-1][0]))
    return out

big = [L for L in lifts if L["m"] >= .5]
bg = [y["t"] - x["t"] for x, y in zip(big, big[1:])]
mean_big = (total / max(1, len(big))) if big else total
print(f"LIFTS {len(lifts)} ({sum(L['type']=='story' for L in lifts)} story, {sum(L['type']=='visual' for L in lifts)} visual, "
      f"{sum(L['type']=='both' for L in lifts)} both) - one every {total/max(1,len(lifts)):.1f} s; "
      f"big lifts {len(big)}, one every {mean_big:.1f} s, longest wait {max(bg) if bg else total:.0f} s; "
      f"lowest attention {min(y for _, y in curve):.2f}  (avocado reel: 66 lifts, big every 6.3 s, lowest 0.38)")
for x, y in spans(SKIP):
    print(f"SKIP {x:.1f}-{y:.1f}s - attention under the skip line, the viewer leaves; add a lift before {x:.0f} s")
for x, y in spans(LOWL):
    if not any(sx <= x <= sy for sx, sy in spans(SKIP)):
        print(f"LOW  {x:.1f}-{y:.1f}s - attention under 0.4; a close-up, an object or a question here")
if mean_big > 8:
    print(f"SLOW - a big lift only every {mean_big:.1f} s (the proven reel: 6.3 s); add objects in the hands, proofs, twists")
lj = src.with_suffix(".lifts.json")
lj.write_text(json.dumps({"duration": round(total, 2), "model": {"start": START, "tau": TAU, "skip": SKIP},
                          "lifts": lifts, "curve": curve[::5]}, ensure_ascii=False), encoding="utf-8")
print(f"lifts + curve -> {lj}")
print(f"spoken script -> {out}")
