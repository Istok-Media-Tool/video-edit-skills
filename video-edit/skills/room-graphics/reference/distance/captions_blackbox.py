"""Captions for the family scene (84 .. 119.63 s) in the course identity: white Inter Bold, centred at the bottom,
no shadow, ONE diffuse scrim behind the block only where the picture is bright (identity.block_scrim), soft fade."""
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "<your project>/_identitet"); import identity as I
FPS, W, H = 30, 1920, 1080
CUT = 3589 / 30                                   # the scene's last frame + 1 (picture cut)
SIZE = int(os.environ.get("SIZE", 46)); BOTTOM = int(os.environ.get("BOTTOM", 1000))
F = ImageFont.truetype(os.path.expanduser("~/Library/Fonts/Inter-Bold.otf"), SIZE)
SCR = [  # (text lines, first word start, last word end)
    (["And they want to make a video"], 84.00, 85.98),
    (["of their entire family", "or a gathering."], 86.20, 88.98),
    (["They want it for everyone", "to fit into frame"], 89.24, 92.58),
    (["in tight spaces,"], 92.66, 93.80),
    (["and that is the sole reason", "why this awful camera,"], 93.94, 97.68),
    (["1x camera, is default."], 97.96, 99.62),
    (["Because for tourists", "or for family gatherings,"], 99.76, 103.52),
    (["the priority was", "to fit everyone into frame."], 103.66, 107.10),
    (["The sacrifice is geometry"], 107.34, 109.76),
    (["and everything is distorted,"], 109.98, 111.42),
    (["but, you know, even your aunt", "and grandpa and everyone"], 111.64, 115.12),
    (["will fit into frame."], 115.32, 116.34),
    (["So that was the priority", "for regular users."], 116.52, 119.54),
]
EV = []
for i, (lines, a, b) in enumerate(SCR):
    nxt = SCR[i + 1][1] if i + 1 < len(SCR) else CUT
    s = a - 0.05; e = min(b + 0.30, nxt - 0.12)
    if i == len(SCR) - 1: e = CUT                # ends with the scene
    for c in (94.5, 97.5, 99.9, 102.9, 103.4, 112.5, 115.5):   # picture cuts (crops): an edge 1-6 frames off snaps onto the cut
        if 0 < abs(e - c) <= 6 / FPS: e = c
        if 0 < abs(s - c) <= 6 / FPS and s > c: s = c
    EV.append((lines, s, e))
def text_im(t):
    bb = F.getbbox(t); im = Image.new("RGBA", (bb[2] + 20, SIZE * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 0), t, font=F, fill=I.WHITE + (255,)); return im
IMS = [[text_im(t) for t in ev[0]] for ev in EV]
def block(k):
    ims = IMS[k]; gb = [I.glyph_box(im) for im in ims]
    gap = 0.34 * SIZE; hs = [g[3] - g[1] for g in gb]
    # line height from cap height so a comma / descender doesn't push lines apart
    cap = 0.73 * SIZE; total = cap * len(ims) + gap * (len(ims) - 1)
    y = BOTTOM - total; out = []
    for im, g in zip(ims, gb):
        out.append((im, int(960 - (g[0] + g[2]) / 2), int(y - g[1]))); y += cap + gap
    x0 = min(x + I.glyph_box(im)[0] for im, x, _ in out); x1 = max(x + I.glyph_box(im)[2] for im, x, _ in out)
    return out, (x0, BOTTOM - total, x1, BOTTOM)
BL = [block(k) for k in range(len(EV))]
def draw(frame_bgr, t):
    for k, (lines, s, e) in enumerate(EV):
        if s <= t < e:
            a = min(1, (t - s) / 0.12, (e - t) / 0.12) if k < len(EV) - 1 else min(1, (t - s) / 0.12)
            can = Image.fromarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
            out, (x0, y0, x1, y1) = BL[k]
            lay = Image.new("RGBA", can.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
            # v32: the user - a black background behind the text (one rounded box per line, the lines touching)
            PX, PY = int(0.40 * SIZE), int(0.24 * SIZE); cap_ = 0.73 * SIZE; gap_ = 0.34 * SIZE
            for j, (im, x, y) in enumerate(out):
                g = I.glyph_box(im); top = y + g[1] - (0 if True else 0)
                ctop = BOTTOM - (cap_ * len(out) + gap_ * (len(out) - 1)) + j * (cap_ + gap_)
                yt = ctop - PY - (gap_ / 2 - PY if j > 0 else 0) * 0; yb = ctop + cap_ + PY + (0.2 * SIZE)
                if j > 0: yt = prev_b
                dr.rounded_rectangle((x + g[0] - PX, yt, x + g[2] + PX, yb), radius=int(0.18 * SIZE), fill=(0, 0, 0, 215))
                prev_b = yb
            for im, x, y in out: lay.alpha_composite(im, (x, y))
            if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
            can.alpha_composite(lay)
            return cv2.cvtColor(np.asarray(can.convert("RGB")), cv2.COLOR_RGB2BGR)
    return frame_bgr
if __name__ == "__main__":
    src = sys.argv[1]; A, B = int(84.0 * FPS), 3588
    cap = cv2.VideoCapture(src)
    if os.environ.get("MOCK"):
        for t in [float(x) for x in os.environ["MOCK"].split(",")]:
            cap.set(1, int(round(t * FPS))); f = cap.read()[1]
            cv2.imwrite(f"mock_{t:.2f}.jpg", cv2.resize(draw(f, t), (960, 540)), [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    cap.set(1, A)
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
                           "-i", "-", "-c:v", "h264_videotoolbox", "-q:v", "85", "-pix_fmt", "yuv420p", "caps31.mp4"], stdin=subprocess.PIPE)
    for n in range(A, B + 1): ff.stdin.write(draw(cap.read()[1], n / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    with open("caps_edges.txt", "w") as fo:
        for _, s, e in EV: fo.write(f"{s:.3f}\n{e:.3f}\n")
    print("caps31 done", A, B)
