#!/usr/bin/env python3
"""Check a yellow-bird scenario and write the spoken-only script.

Scenario format (scenario.md): the words to say as plain text; every
direction in square brackets. Tags:
  [W: ...]              a written microhook lands at this sentence
  [T: belief -> truth]  the twist lands here (counts as a microhook)
  [V: ...]              an object / action / proof appears (visual microhook)
  [ON SCREEN: ...]      a picture / graphic / proof on screen (something new to look at)
  [You ...] / [...]     any other direction (action, handling, pause)
Lines starting with '#' are notes, not spoken.

Prints: words, estimated length, the timeline, and
  GAP    - more than --max-gap s (15) without a microhook (W / T / V)
  STATIC - more than --max-static s (12) with nothing new to look at (V / ON SCREEN / You)
  NO OBJECT IN THE HOOK - no [V: ...] in the first 3 s
  NO TWIST - no [T: ...] anywhere
Writes <scenario>.spoken.txt: only the spoken words, one sentence per line
(the script the basic skill cuts by).

  python3 script_check.py scenario.md [--wps 2.9] [--max-gap 15] [--max-static 12]
"""
import re, argparse, pathlib

ap = argparse.ArgumentParser()
ap.add_argument("scenario")
ap.add_argument("--wps", type=float, default=2.9, help="spoken words per second (Istok reels: 2.6-3.3, mean 2.9)")
ap.add_argument("--max-gap", type=float, default=15.0)
ap.add_argument("--max-static", type=float, default=12.0)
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
    elif re.match(r"(?i)^ON SCREEN\s*:", tag): k = "S"
    elif tag: k = "A"                     # other direction / action
    if k:
        events.append((t, k, tag.split(":", 1)[1].strip() if k in "WTVS" else tag))
    pos = m.end()

total = n_words / a.wps
flat = re.sub(r"\s+", " ", " ".join(spoken)).strip()
out = src.with_suffix(".spoken.txt")
out.write_text("\n".join(s for s in re.split(r"(?<=[.!?])\s+", flat) if s) + "\n", encoding="utf-8")

cnt = {k: sum(e[1] == k for e in events) for k in "WTVSA"}
print(f"{n_words} words, about {total:.0f} s at {a.wps} words/s")
print(f"microhooks: {cnt['W']} written, {cnt['T']} twist, {cnt['V']} visual | on screen: {cnt['S']} | actions: {cnt['A']}")
for t, k, d in events:
    print(f"  {t:6.1f}s  {dict(W='W ',T='T ',V='V ',S='SC',A='  ')[k]}  {d[:80]}")

def gaps(kinds, limit):
    ts = [0.0] + [t for t, k, _ in events if k in kinds] + [total]
    # the stretch before the first event counts from 0 only if nothing is at 0
    return [(x, y) for x, y in zip(ts, ts[1:]) if y - x > limit]

bad = False
hook = [e for e in events if e[0] <= 3]
if not any(k == "V" for _, k, _ in hook):
    print("NO OBJECT IN THE HOOK - put the subject in the hands in the first 3 s ([V: ...])"); bad = True
if not any(k in "WTV" for _, k, _ in hook):
    print("NO HOOK in the first 3 s"); bad = True
if not cnt["T"]:
    print("NO TWIST - lead the audience into a belief, then turn it ([T: belief -> truth])"); bad = True
for x, y in gaps("WTV", a.max_gap):
    print(f"GAP {x:.1f}-{y:.1f}s ({y-x:.0f}s) without a microhook - the bird falls here"); bad = True
for x, y in gaps("VSA", a.max_static):
    print(f"STATIC {x:.1f}-{y:.1f}s ({y-x:.0f}s) with nothing new to look at"); bad = True
if not bad:
    print(f"OK - hook with an object, a twist, a microhook every <= {a.max_gap:.0f} s, something new to see every <= {a.max_static:.0f} s")
print(f"spoken script -> {out}")
