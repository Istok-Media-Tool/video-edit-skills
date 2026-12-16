#!/usr/bin/env python3
"""Edit visualizer: a full-screen "editing software" shot that shows how a finished
reel was put together from its pieces (clips fly out of two media bins onto a
timeline, the program monitor shows each one, the final reel plays at the end).

  python3 make_visualizer.py edit_map.json <out_dir>

edit_map.json (paths relative to the json file):
{
  "project": "kako_je_nastao_ajvar",          # file-style name shown in the UI
  "render":  "out_v10nc/reel_nocap.mp4",       # the finished edit WITHOUT captions (loops are cut from it)
  "final":   "reel_v12_share.mp4",             # the delivered reel (plays at the end, with sound)
  "music":   {"name": "Foxtrot Follies", "start": 2.24},   # optional
  "sfx":     [[5.22, "whoosh"], ...],          # optional, output seconds
  "lufs":    -14,                              # optional
  "pieces":  [                                 # everything that is NOT the plain a-roll, in output seconds
     {"s": 5.22, "e": 8.41, "kind": "FAL", "label": "MAPA SRBIJE", "src": "anim/k12.mp4"},
     {"s": 15.9, "e": 17.1, "kind": "CU",  "label": "CU · LIMENKA", "src": "close ups.MP4 @ 12.8s"},
     ...
  ]
}
kind: AROLL, ZOOM (punch-in), CU (close-up), BROLL, SCREEN, STUDIO, STILL (photo),
FAL (generated clip / cartoon), GFX (graphics). Every gap between pieces is a-roll:
the gaps are grouped into up to 5 a-roll clips automatically. ZOOM loops get a
center crop (optional "crop": "w:h:x:y" on the piece, in render pixels).

Writes <out_dir>/index.html, manifest.js, loops/, big/, final.mp4 (720p).
Open locally with open_visualizer.sh <out_dir>, or deploy the folder to Vercel.
"""
import array, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec_path, OUT = sys.argv[1], os.path.abspath(sys.argv[2])
SPEC = json.load(open(spec_path)); BASE = os.path.dirname(os.path.abspath(spec_path))
P = lambda p: p if os.path.isabs(p) else os.path.join(BASE, p)
RENDER, FINAL = P(SPEC["render"]), P(SPEC["final"])
for d in ("loops", "big"): os.makedirs(f"{OUT}/{d}", exist_ok=True)

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", f]).decode().strip())
TOTAL = round(SPEC.get("total") or dur(RENDER), 2)
W, H = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                         "stream=width,height", "-of", "csv=p=0", RENDER]).decode().split(",")[:2])
SCREEN_GRADE = ",curves=master='0/0 0.25/0.13 0.5/0.39 0.85/0.83 1/0.97'"

nodes, pieces = [], []
for i, p in enumerate(sorted(SPEC["pieces"], key=lambda p: p["s"])):
    k = p["kind"].upper(); id = p.get("id") or f"{k.lower()}{i}"
    nodes.append(dict(id=id, label=p.get("label", k), kind=k, src=str(p.get("src", k.lower())),
                      a=round(p["s"], 2), b=round(p["e"], 2), crop=p.get("crop")))
    pieces.append((round(p["s"], 2), round(p["e"], 2), id))

# a-roll: every gap, grouped into up to 5 clips by time
gaps, t = [], 0.0
for s, e, _ in pieces:
    if s > t + 0.05: gaps.append((t, s))
    t = max(t, e)
if t < TOTAL - 0.05: gaps.append((t, TOTAL))
n_ar = max(1, min(5, len(gaps)))
groups = [gaps[round(g * len(gaps) / n_ar):round((g + 1) * len(gaps) / n_ar)] for g in range(n_ar)]
for g, grp in enumerate(groups):
    if not grp: continue
    a, b = max(grp, key=lambda x: x[1] - x[0])
    id = f"ar{g}"
    nodes.append(dict(id=id, label=f"A-ROLL · {g + 1}", kind="AROLL", src="a-roll", a=round(a, 2), b=round(b, 2)))
    pieces += [(round(s, 2), round(e, 2), id) for s, e in grp]
pieces.sort()

def cut(nd, size, folder, crf):
    out = f"{OUT}/{folder}/{nd['id']}.mp4"
    if os.path.exists(out): return
    d = min(2.6, max(0.4, nd["b"] - nd["a"])); st = nd["a"] + max(0, (nd["b"] - nd["a"] - d) / 2)
    vf = ""
    if nd["kind"] == "ZOOM":
        c = nd.get("crop") or f"{int(W * .7)}:{int(H * .7)}:{int(W * .15)}:{int(H * .08)}"
        vf = f"crop={c},"
    vf += f"scale={size}" + (SCREEN_GRADE if nd["kind"] == "SCREEN" else "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{st:.2f}", "-t", f"{d:.2f}", "-i", RENDER, "-an",
                    "-vf", vf, "-c:v", "libx264", "-crf", str(crf), "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", out], check=True)
for nd in nodes:
    cut(nd, "270:480", "loops", 24); cut(nd, "540:960", "big", 26)
    nd["loop"], nd["big"] = f"loops/{nd['id']}.mp4", f"big/{nd['id']}.mp4"
    nd.pop("crop", None)

# final reel (720p, no sound needed for the look, but keep it: it plays at the end)
if not os.path.exists(f"{OUT}/final.mp4"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", FINAL, "-vf", "scale=720:-2", "-c:v", "libx264", "-crf", "25",
                    "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", f"{OUT}/final.mp4"], check=True)
# loudness envelope of the final (25 values a second) for the A1 waveform
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", FINAL, "-ac", "1", "-ar", "1000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
a = array.array("h"); a.frombytes(raw[:len(raw) // 2 * 2])
env = [round((sum(x * x for x in a[i:i + 40]) / 40) ** .5 / 32768, 3) for i in range(0, len(a) - 39, 40)]
top = max(env) or 1; env = [round(v / top, 3) for v in env]

M = dict(project=SPEC.get("project", "projekat"), final="final.mp4", total=TOTAL, nodes=nodes,
         pieces=[list(p) for p in pieces], sfx=SPEC.get("sfx", []),
         music=SPEC.get("music") or dict(name="muzika", start=0), lufs=SPEC.get("lufs", -14),
         env=env, envRate=25)
open(f"{OUT}/manifest.js", "w").write("window.M=" + json.dumps(M, ensure_ascii=False) + ";")
shutil.copy(f"{HERE}/index.html", f"{OUT}/index.html")
open(f"{OUT}/vercel.json", "w").write('{"cleanUrls":true}\n')
print(f"{len(nodes)} clips, {len(pieces)} pieces, {TOTAL}s -> {OUT}")
