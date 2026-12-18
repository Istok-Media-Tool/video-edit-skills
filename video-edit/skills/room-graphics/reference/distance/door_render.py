import subprocess, numpy as np, cv2
import family5 as F, door as D
DW0 = F.DOORWAY.copy()
import json
MD = json.load(open('m_door.json'))
N0, N1 = 2441, 2632
cap = cv2.VideoCapture("../../Distance_edit_v6.mp4"); cap.set(1, N0)
ff = subprocess.Popen(["ffmpeg","-nostdin","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","30","-i","-",
    "-c:v","h264_videotoolbox","-q:v","85","-pix_fmt","yuv420p","door19.mp4"], stdin=subprocess.PIPE)
for n in range(N0, N1 + 1):
    base = cap.read()[1]; t = n / F.FPS
    M = np.float32(MD[str(n)]) if n < 2511 else np.float32(F.ST[str(n)]["ref2stab"])
    dl = D.door_layer(t)
    if dl is not None:
        rgb, A, lal = dl
        rw = cv2.warpAffine(rgb, M, (F.W, F.H)); aw = cv2.warpAffine(A, M, (F.W, F.H))[..., None]
        base = np.clip(base * (1 - aw) + rw * aw, 0, 255).astype(np.uint8)
        F.DOORWAY = DW0 * (1 - lal)
    else: F.DOORWAY = DW0
    out = F.compose(n, base) if t >= 86.1 else base
    ff.stdin.write(np.ascontiguousarray(out).tobytes())
ff.stdin.close(); ff.wait(); print("ok")
