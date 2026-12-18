#!/usr/bin/env python3
"""Upscale RGBA drawings (rig sprites, character cut-outs) 4x with Swin2SR on the Apple GPU, for SHARP close-ups.

A close-up must never be a crop of the 1080p composite (the user, Distance 2026-12-02: "nemoj samo da cropujes,
ubaci čistu i bistru grafiku"). Upscale the sprites once, then draw the characters straight into the close-up frame
(see SKILL.md, "Close-ups"). Colour is upscaled by the model (the paper colour bled outward first so edges stay clean),
alpha with Lanczos. ~20 s for a 740x320 sprite, 2 s for a limb.

  python3 upscale_sprites.py rig/ rig_hr/            (skips files already done)"""
import os, sys, time
import cv2, numpy as np, torch
from transformers import Swin2SRForImageSuperResolution

src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
dev = "mps" if torch.backends.mps.is_available() else "cpu"
m = Swin2SRForImageSuperResolution.from_pretrained("caidas/swin2SR-realworld-sr-x4-64-bsrgan-psnr").to(dev).eval()

def sr(rgb):   # float 0..1 HxWx3, tiles of 192 px with 16 px feathered overlap
    H, W = rgb.shape[:2]; T, O = 192, 16
    out = np.zeros((H * 4, W * 4, 3), np.float32); wt = np.zeros((H * 4, W * 4, 1), np.float32)
    for y in range(0, H, T - 2 * O):
        for x in range(0, W, T - 2 * O):
            y0, x0 = max(0, min(y, H - T)), max(0, min(x, W - T)); tile = rgb[y0:y0 + T, x0:x0 + T]
            th, tw = tile.shape[:2]; ph, pw = (8 - th % 8) % 8, (8 - tw % 8) % 8
            tp = np.pad(tile, ((0, ph), (0, pw), (0, 0)), mode="reflect")
            with torch.no_grad():
                r = m(torch.from_numpy(np.ascontiguousarray(tp.transpose(2, 0, 1)))[None].to(dev)).reconstruction[0]
            r = r.clamp(0, 1).cpu().numpy().transpose(1, 2, 0)[:th * 4, :tw * 4]
            w_ = np.ones((th * 4, tw * 4, 1), np.float32); e = O * 4; ramp = np.linspace(0, 1, e, dtype=np.float32)
            if y0 > 0: w_[:e] *= ramp[:, None, None]
            if x0 > 0: w_[:, :e] *= ramp[None, :, None]
            out[y0 * 4:y0 * 4 + th * 4, x0 * 4:x0 * 4 + tw * 4] += r * w_; wt[y0 * 4:y0 * 4 + th * 4, x0 * 4:x0 * 4 + tw * 4] += w_
    return out / np.maximum(wt, 1e-6)

for f in sorted(os.listdir(src)):
    if not f.lower().endswith(".png") or os.path.exists(os.path.join(dst, f)): continue
    t = time.time(); a = cv2.imread(os.path.join(src, f), -1)
    if a.ndim == 2 or a.shape[2] == 3: a = cv2.cvtColor(a if a.ndim == 3 else cv2.cvtColor(a, cv2.COLOR_GRAY2BGR), cv2.COLOR_BGR2BGRA)
    al = a[..., 3]; mask = (al > 8).astype(np.uint8)
    fill = cv2.inpaint(a[..., :3], 1 - mask, 3, cv2.INPAINT_TELEA)
    rgb = np.where(mask[..., None] > 0, a[..., :3], fill).astype(np.float32) / 255
    up = sr(rgb[..., ::-1].copy())[..., ::-1]
    A = cv2.resize(al, (al.shape[1] * 4, al.shape[0] * 4), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(os.path.join(dst, f), np.dstack([np.clip(up * 255, 0, 255).astype(np.uint8), A]))
    print(f, a.shape[:2], f"{time.time() - t:.1f}s", flush=True)
print("SR DONE")
