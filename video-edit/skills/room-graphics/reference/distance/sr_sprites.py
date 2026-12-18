"""Upscale every rig sprite 4x with Swin2SR (PyTorch MPS) -> rig_hr/ (alpha: Lanczos), for sharp face close-ups."""
import os, sys, cv2, numpy as np, torch, time
from transformers import Swin2SRForImageSuperResolution
dev = "mps"
m = Swin2SRForImageSuperResolution.from_pretrained("caidas/swin2SR-realworld-sr-x4-64-bsrgan-psnr").to(dev).eval()
def sr(rgb):   # rgb float 0..1 HxWx3, tiled 192 px with 16 px overlap
    H, W = rgb.shape[:2]; T, O = 192, 16; out = np.zeros((H * 4, W * 4, 3), np.float32); wt = np.zeros((H * 4, W * 4, 1), np.float32)
    for y in range(0, H, T - 2 * O):
        for x in range(0, W, T - 2 * O):
            y0, x0 = max(0, min(y, H - T)), max(0, min(x, W - T)); tile = rgb[y0:y0 + T, x0:x0 + T]
            th, tw = tile.shape[:2]; ph, pw = (8 - th % 8) % 8, (8 - tw % 8) % 8
            tp = np.pad(tile, ((0, ph), (0, pw), (0, 0)), mode="reflect")
            with torch.no_grad():
                r = m(torch.from_numpy(tp.transpose(2, 0, 1))[None].to(dev)).reconstruction[0].clamp(0, 1).cpu().numpy().transpose(1, 2, 0)
            r = r[:th * 4, :tw * 4]; w_ = np.ones((th * 4, tw * 4, 1), np.float32)
            e = O * 4; ramp = np.linspace(0, 1, e, dtype=np.float32)
            if y0 > 0: w_[:e] *= ramp[:, None, None]
            if x0 > 0: w_[:, :e] *= ramp[None, :, None]
            out[y0 * 4:y0 * 4 + th * 4, x0 * 4:x0 * 4 + tw * 4] += r * w_; wt[y0 * 4:y0 * 4 + th * 4, x0 * 4:x0 * 4 + tw * 4] += w_
    return out / np.maximum(wt, 1e-6)
for f in sorted(os.listdir("rig")):
    if not f.endswith(".png") or os.path.exists("rig_hr/" + f): continue
    t = time.time(); a = cv2.imread("rig/" + f, -1); al = a[..., 3]
    # unpremultiplied colour bleeds out of the shape so the edge pixels upscale clean
    rgb = a[..., :3].astype(np.float32) / 255
    mask = (al > 8).astype(np.uint8); fill = cv2.inpaint(a[..., :3], 1 - mask, 3, cv2.INPAINT_TELEA).astype(np.float32) / 255
    rgb = np.where(mask[..., None] > 0, rgb, fill)
    up = sr(rgb[..., ::-1].copy())[..., ::-1]
    A = cv2.resize(al, (al.shape[1] * 4, al.shape[0] * 4), interpolation=cv2.INTER_LANCZOS4)
    o = np.dstack([np.clip(up * 255, 0, 255).astype(np.uint8), A])
    cv2.imwrite("rig_hr/" + f, o); print(f, a.shape, f"{time.time() - t:.1f}s", flush=True)
print("SR DONE")
