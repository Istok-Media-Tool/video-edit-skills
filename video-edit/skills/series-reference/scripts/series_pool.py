#!/usr/bin/env python3
"""What series people are watching NOW - the pool for a script reference.

Reads Netflix's own weekly Top 10 (tudum/top10, published every Tuesday),
cached for a day in ~/.cache/series-reference/, and prints the TV titles of
the last --weeks weeks ranked by views, plus the all-time phenomenon list
(most views in the first 91 days) with when each last charted.
HBO / Max has no public chart file: find those with WebSearch (see SKILL.md).

  python3 series_pool.py [--weeks 12] [--country US,GB] [--top 25] [--json out.json]

Columns: views in the window (millions), weeks in the global Top 10 in the
window, best rank, last week it charted, longest run (cumulative weeks),
category, and in which of --country it charted (needs the 33 MB country
file, downloaded once a day). Kids shows, docuseries, stand-up and reality
are listed too - the skill decides what can carry a metaphor.
"""
import argparse, csv, io, json, math, os, sys, time, urllib.request, datetime as dt

BASE = "https://www.netflix.com/tudum/top10/data/"
CACHE = os.path.expanduser("~/.cache/series-reference")

def fetch(name):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name)
    if not os.path.exists(p) or time.time() - os.path.getmtime(p) > 86400:
        req = urllib.request.Request(BASE + name, headers={"User-Agent": "Mozilla/5.0 (series-reference skill)"})
        err = None
        for attempt in range(4):              # the CDN sometimes cuts a big file short
            try:
                with urllib.request.urlopen(req, timeout=180) as r, open(p + ".part", "wb") as f:
                    while chunk := r.read(1 << 20):
                        f.write(chunk)
                os.replace(p + ".part", p); err = None; break
            except Exception as e:
                err = e; time.sleep(2 + attempt * 3)
        if err:
            if not os.path.exists(p):
                sys.exit(f"cannot download {name}: {err}")
            print(f"(download failed - using the cached {name} from {time.ctime(os.path.getmtime(p))})", file=sys.stderr)
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def num(x):
    try: return float(x)
    except: return 0.0

ap = argparse.ArgumentParser()
ap.add_argument("--weeks", type=int, default=12)
ap.add_argument("--country", default="", help="ISO2 list, e.g. US,GB or RS")
ap.add_argument("--top", type=int, default=25)
ap.add_argument("--json")
a = ap.parse_args()

rows = [r for r in fetch("all-weeks-global.tsv") if r["category"].startswith("TV")]
weeks = sorted({r["week"] for r in rows})
last = weeks[-1]
since = (dt.date.fromisoformat(last) - dt.timedelta(weeks=a.weeks - 1)).isoformat()
lastcharted = {}
for r in rows:
    lastcharted[r["show_title"]] = max(lastcharted.get(r["show_title"], ""), r["week"])

pool = {}
for r in rows:
    if r["week"] < since: continue
    s = pool.setdefault(r["show_title"], dict(title=r["show_title"], cat=r["category"].replace("TV ", ""),
                                               views=0.0, weeks=set(), best=99, last="", run=0, seasons=set()))
    v = num(r["weekly_views"]) or num(r["weekly_hours_viewed"]) / max(num(r["runtime"]), 1)
    s["views"] += v; s["weeks"].add(r["week"]); s["best"] = min(s["best"], int(r["weekly_rank"]))
    s["last"] = max(s["last"], r["week"]); s["run"] = max(s["run"], int(num(r["cumulative_weeks_in_top_10"])))
    if r["season_title"] not in ("", "N/A"): s["seasons"].add(r["season_title"])

cc = [c.strip().upper() for c in a.country.split(",") if c.strip()]
if cc:
    for r in fetch("all-weeks-countries.tsv"):
        if r["country_iso2"] in cc and r["category"] == "TV" and r["week"] >= since and r["show_title"] in pool:
            pool[r["show_title"]].setdefault("in", set()).add(r["country_iso2"])

ranked = sorted(pool.values(), key=lambda s: -s["views"])
print(f"Netflix global Top 10, TV, {since} .. {last} ({a.weeks} weeks)")
print(f"{'views M':>8} {'wks':>3} {'best':>4} {'last':>10} {'run':>3}  {'category':<12} title" + ("  [in " + ",".join(cc) + "]" if cc else ""))
for s in ranked[:a.top]:
    extra = ("  [" + ",".join(sorted(s.get("in", []))) + "]") if cc else ""
    print(f"{s['views']/1e6:8.1f} {len(s['weeks']):3d} {s['best']:4d} {s['last']:>10} {s['run']:3d}  {s['cat']:<12} {s['title']}{extra}")

mp = [r for r in fetch("most-popular.tsv") if r["category"].startswith("TV")]
print("\nPhenomena - most views in the first 91 days (all time), and when each last charted:")
for r in mp:
    lc = lastcharted.get(r["show_title"], "?")
    age = (dt.date.fromisoformat(last) - dt.date.fromisoformat(lc)).days // 30 if lc != "?" else 999
    print(f"  {num(r['views_first_91_days'])/1e6:6.1f}M  {r['season_title']:<45} last charted {lc} ({age} mo ago)")

if a.json:
    out = [dict(s, weeks=len(s["weeks"]), seasons=sorted(s["seasons"]), **({"in": sorted(s.get("in", []))} if cc else {})) for s in ranked]
    json.dump(dict(window=[since, last], netflix=out,
                   phenomena=[dict(title=r["show_title"], season=r["season_title"], views_91d=num(r["views_first_91_days"]),
                                   last_charted=lastcharted.get(r["show_title"])) for r in mp]),
              open(a.json, "w"), indent=1, default=list)
    print(f"\nwrote {a.json}")
