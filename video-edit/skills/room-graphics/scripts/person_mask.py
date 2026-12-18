#!/usr/bin/env python3
"""Per-frame matte of the speaker (or any person) with BiRefNet-portrait on the Apple GPU (PyTorch MPS, fp16).

ONE mask per frame, written as <out>/NNNN.png (full frame size, 0..255), so it is always known which mask covers
which frame. Measured on Distance (2026-12-02): ~1.05 s per frame on an M-series Mac; the ONNX CPU route was 15 s per
frame and CoreML hung - do not go back to them. Catches what Apple Vision / remove-background miss (a white jacket on
a white wall, fast hands).

  python3 person_mask.py video.mp4 out_dir --from 2580 --to 3588 [--crop x0,y0,w,h | --track track.json]
                                    [--largest] [--every 1] [--reverse]

  --crop     a fixed crop (faster, sharper than the whole frame); the mask is pasted back into the full frame
  --track    per-frame crop centre from a JSON {frame: [cx, cy]} (e.g. the shoulders' middle from MediaPipe),
             crop size from --crop's w,h (default 640x560)
  --largest  keep only the largest connected piece (drops a phone screen that shows the same person)
  Skips frames already written, so it can be stopped and resumed (and two runs can work from both ends).
Needs: torch with MPS, transformers; first run downloads ZhengPeng7/BiRefNet-portrait (remote code - the user
approved it on 2026-12-02)."""
import argparse, json, os, sys, time
import cv2, numpy as np, torch
from transformers import AutoModelForImageSegmentation

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--from", dest="a", type=int, required=True); ap.add_argument("--to", dest="b", type=int, required=True)
ap.add_argument("--crop"); ap.add_argument("--track"); ap.add_argument("--largest", action="store_true")
ap.add_argument("--every", type=int, default=1); ap.add_argument("--reverse", action="store_true")
o = ap.parse_args()
os.makedirs(o.out, exist_ok=True)
dev = "mps" if torch.backends.mps.is_available() else "cpu"
if dev == "cpu": print("WARNING: no MPS - this will be slow", file=sys.stderr)
model = AutoModelForImageSegmentation.from_pretrained("ZhengPeng7/BiRefNet-portrait", trust_remote_code=True).to(dev).eval()
if dev == "mps": model = model.half()
MEAN = torch.tensor([0.485, 0.456, 0.406], device=dev).view(1, 3, 1, 1); STD = torch.tensor([0.229, 0.224, 0.225], device=dev).view(1, 3, 1, 1)

@torch.no_grad()
def mask(bgr):
    h, w = bgr.shape[:2]
    x = cv2.resize(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), (1024, 1024), interpolation=cv2.INTER_AREA)
    x = torch.from_numpy(x).to(dev).permute(2, 0, 1)[None].float() / 255
    x = (x - MEAN) / STD
    if dev == "mps": x = x.half()
    y = model(x)[-1].sigmoid().float()[0, 0].cpu().numpy()
    return cv2.resize(y, (w, h), interpolation=cv2.INTER_LINEAR)

cap = cv2.VideoCapture(o.video); W, H = int(cap.get(3)), int(cap.get(4))
cw, ch = 640, 560; fixed = None
if o.crop:
    p = [int(v) for v in o.crop.split(",")]
    if len(p) == 4: fixed = p[:2]; cw, ch = p[2], p[3]
    else: cw, ch = p
TR = {int(k): v for k, v in json.load(open(o.track)).items()} if o.track else {}
todo = list(range(o.a, o.b + 1, o.every))
if o.reverse: todo = todo[::-1]
t0 = time.time(); k = 0
for n in todo:
    out = f"{o.out}/{n:04d}.png"
    if os.path.exists(out): continue
    cap.set(1, n); ok, f = cap.read()
    if not ok: break
    if fixed: x0, y0 = fixed
    elif TR:
        m_ = min(TR, key=lambda m: abs(m - n)); cx, cy = TR[m_]
        x0, y0 = int(cx - cw / 2), int(cy - ch / 2)
    else: x0, y0, cw, ch = 0, 0, W, H
    x0 = min(max(0, x0), W - cw); y0 = min(max(0, y0), H - ch)
    m = mask(f[y0:y0 + ch, x0:x0 + cw])
    full = np.zeros((H, W), np.float32); full[y0:y0 + ch, x0:x0 + cw] = m
    if o.largest:
        nl, lab, st, _ = cv2.connectedComponentsWithStats((full > 0.35).astype(np.uint8))
        if nl > 2:
            keep = 1 + int(np.argmax(st[1:, 4]))
            full *= cv2.dilate((lab == keep).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    if not os.path.exists(out): cv2.imwrite(out, (full * 255).astype(np.uint8))
    k += 1
    if k % 20 == 0: print(k, n, round((time.time() - t0) / k, 2), "s/frame", flush=True)
print("MASKS DONE", o.out, flush=True)
