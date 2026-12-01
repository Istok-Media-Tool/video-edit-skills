#!/usr/bin/env python3
"""
Where the speaker's face and palms are, frame by frame - the anchors that let a
drawn prop sit on a palm, float beside the head or rest on the chest.

  track_anchors.py video.mp4 track.json [--every 2] [--joins joins.txt]

Writes {"W", "H", "fps", "pts": [{"t", "face": [cx, top, w, chin] | null,
"hands": [[x, y, size, side], ...]}]} in output pixels. face: centre x, hair top
(face top - 0.37 * face width), face width, chin. hands: palm centre, hand size
(wrist to middle fingertip), side "L"/"R".

Smoothing (median of 5, then mean of 3) never crosses a join of the cut list
(--joins, one time per line): at a zoom change the anchor jumps with the
picture instead of sliding. Needs macOS (Apple Vision, swiftc).
"""
import argparse
import json
import os
import statistics as st
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SWIFT = HERE / "anchors.swift"
BIN = Path(os.path.expanduser("~/.cache/video-edit/anchors_bin"))


def build():
    if not BIN.exists() or BIN.stat().st_mtime < SWIFT.stat().st_mtime:
        BIN.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["swiftc", "-O", str(SWIFT), "-o", str(BIN)], check=True)


def probe(v):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=width,height,r_frame_rate", "-of", "csv=p=0", v], text=True).strip().split(",")
    n, d = o[2].split("/")
    return int(o[0]), int(o[1]), float(n) / float(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--every", type=int, default=2, help="look at every Nth frame (default 2)")
    ap.add_argument("--joins", help="cut-list joins, one time (s) per line")
    a = ap.parse_args()
    build()
    W, H, fps = probe(a.video)
    joins = [float(l) for l in open(a.joins) if l.strip()] if a.joins else []
    piece = lambda t: sum(1 for j in joins if j <= t + 1e-6)
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", a.video, "-vf",
                        f"select='not(mod(n,{a.every}))',scale=540:-2", "-fps_mode", "passthrough",
                        f"{d}/f%07d.jpg"], check=True)
        lines = subprocess.run([str(BIN), d], capture_output=True, text=True, check=True).stdout.splitlines()
    raw = []
    for l in lines:
        p = l.split()
        t = (int(p[0][1:8]) - 1) * a.every / fps   # k-th picture = frame (k-1)*every
        face, hands, i = None, [], 1
        while i < len(p):
            if p[i] == "F":
                x, y, w, h = map(float, p[i + 1:i + 5]); i += 5
                face = [(x + w / 2) * W, y * H - 0.37 * w * W, w * W, (y + h) * H]
            elif p[i] == "P":
                side, x, y, s, c = p[i + 1], *map(float, p[i + 2:i + 6]); i += 6
                if c >= 0.4:
                    hands.append([x * W, y * H, s * W, side])
            else:
                i += 1
        raw.append({"t": round(t, 3), "face": face, "hands": hands})
    raw.sort(key=lambda r: r["t"])

    def smooth(vals):
        """vals: list of (t, vector|None) -> same, smoothed inside each clip and run"""
        out = []
        for k, (t, v) in enumerate(vals):
            if v is None:
                out.append(None); continue
            nb = [w for tt, w in vals[max(0, k - 2):k + 3] if w is not None and piece(tt) == piece(t)]
            out.append([st.median(q[j] for q in nb) for j in range(len(v))])
        res = []
        for k, (t, v) in enumerate(vals):
            if out[k] is None:
                res.append(None); continue
            nb = [out[m] for m in range(max(0, k - 1), min(len(out), k + 2))
                  if out[m] is not None and piece(vals[m][0]) == piece(t)]
            res.append([round(sum(q[j] for q in nb) / len(nb), 1) for j in range(len(v))])
        return res

    faces = smooth([(r["t"], r["face"]) for r in raw])
    for side in ("L", "R"):
        hv = [(r["t"], next((h[:3] for h in r["hands"] if h[3] == side), None)) for r in raw]
        hs = smooth(hv)
        for r, h in zip(raw, hs):
            r.setdefault("hs", []).append(None if h is None else h + [side])
    pts = [{"t": r["t"], "face": f, "hands": [h for h in r["hs"] if h]} for r, f in zip(raw, faces)]
    json.dump({"W": W, "H": H, "fps": fps, "pts": pts}, open(a.out, "w"))
    nf = sum(1 for p in pts if p["face"]); nh = sum(1 for p in pts if p["hands"])
    print(f"{len(pts)} frames looked at: face in {nf}, a hand in {nh} -> {a.out}")


if __name__ == "__main__":
    main()
