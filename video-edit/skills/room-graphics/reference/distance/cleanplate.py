"""clean plate of the room behind Istok (ref coords, region X0:X1, Y0:Y1): median over the span of pixels not covered by his matte"""
import cv2, numpy as np, json, os
ST = json.load(open("track.json")); X0, X1, Y0, Y1 = 640, 1360, 150, 720
cap = cv2.VideoCapture("../../Distance_edit_v6.mp4"); stack = []
for n in range(2580, 3589, 7):
    cap.set(1, n); b = cap.read()[1]
    m = cv2.imread(f"cm/{n - 2580 + 1:04d}.png", 0)
    if b is None or m is None: continue
    INV = cv2.invertAffineTransform(np.float32(ST[str(n)]["ref2stab"]))
    br = cv2.warpAffine(b, INV, (1920, 1080), flags=cv2.INTER_LINEAR)[Y0:Y1, X0:X1].astype(np.float32)
    mr = cv2.warpAffine(cv2.dilate(m, np.ones((15, 15), np.uint8)), INV, (1920, 1080))[Y0:Y1, X0:X1] > 40
    br[mr] = np.nan; stack.append(br)
S = np.array(stack); print(S.shape)
C = (~np.isnan(S).any(3)).mean(0); conf = np.zeros((1080, 1920), np.uint8); conf[Y0:Y1, X0:X1] = (C > 0.35) * 255; cv2.imwrite("plate_conf.png", conf)
P = np.nanmedian(S, 0); miss = np.isnan(P).any(2); print("never seen px", miss.sum())
P = np.nan_to_num(P).astype(np.uint8)
P = cv2.inpaint(P, miss.astype(np.uint8), 5, cv2.INPAINT_TELEA)
full = cv2.imread("ref.png"); full[Y0:Y1, X0:X1] = P; cv2.imwrite("cleanplate.png", full)
cv2.imwrite("review/cleanplate_crop.jpg", P)
