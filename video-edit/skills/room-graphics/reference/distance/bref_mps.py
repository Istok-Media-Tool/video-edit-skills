"""v26: BiRefNet-portrait (PyTorch, Apple GPU / MPS) - same masks as bref_run.py, from the END backwards; skips frames already done."""
import cv2, numpy as np, json, os, sys, time, torch
from transformers import AutoModelForImageSegmentation
dev = "mps"
model = AutoModelForImageSegmentation.from_pretrained("ZhengPeng7/BiRefNet-portrait", trust_remote_code=True).to(dev).eval().half()
MEAN = torch.tensor([0.485, 0.456, 0.406], device=dev).view(1, 3, 1, 1); STD = torch.tensor([0.229, 0.224, 0.225], device=dev).view(1, 3, 1, 1)
@torch.no_grad()
def mask(bgr):
    h, w = bgr.shape[:2]
    x = cv2.resize(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), (1024, 1024), interpolation=cv2.INTER_AREA)
    x = torch.from_numpy(x).to(dev).permute(2, 0, 1)[None].float() / 255
    x = ((x - MEAN) / STD).half()
    y = model(x)[-1].sigmoid().float()[0, 0].cpu().numpy()
    return cv2.resize(y, (w, h), interpolation=cv2.INTER_LINEAR)
HJ = {int(k): v for k, v in json.load(open("hands.json")).items()}
b = cv2.VideoCapture("../../Distance_edit_v6.mp4")
todo = list(range(2580, 3589))   # v26b: EVERY frame - each frame has its own mask (his hands move fast)
if len(sys.argv) > 1 and sys.argv[1] == "test":
    b.set(1, round(96.3 * 30)); f = b.read()[1]; crop = f[180:740, 640:1280]
    for i in range(3):
        t0 = time.time(); m = mask(crop); print("time", round(time.time() - t0, 2), flush=True)
    cv2.imwrite("review/bref_mps_test.png", (m * 255).astype(np.uint8)); sys.exit()
t0 = time.time(); k = 0
for n in todo:
    out = f"bref/{n:04d}.png"
    if os.path.exists(out): continue
    near = [m for m in range(n - 6, n + 7) if m in HJ and "ls" in HJ[m] and "rs" in HJ[m]]
    v = HJ[min(near, key=lambda m: abs(m - n))]; mx, sy = int((v["ls"][0] + v["rs"][0]) / 2), int((v["ls"][1] + v["rs"][1]) / 2)
    x0 = min(max(0, mx - 320), 1920 - 640); y0 = min(max(0, sy - 300), 1080 - 560)
    b.set(1, n); f = b.read()[1]; m = mask(f[y0:y0 + 560, x0:x0 + 640])
    full = np.zeros((1080, 1920), np.uint8); full[y0:y0 + 560, x0:x0 + 640] = (m * 255).astype(np.uint8)
    if not os.path.exists(out): cv2.imwrite(out, full)
    k += 1
    if k % 10 == 0: print(k, n, round((time.time() - t0) / k, 2), "s/frame", flush=True)
print("MPS DONE", flush=True)
