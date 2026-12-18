"""ref (95.0 s) -> frame similarity, fitted ONLY on the room behind/around the desk (the plane the family stands in):
speaker, the foreground phone + tripod, the monitor/chair on the left and the label area are masked out, so
parallax of the near objects no longer makes the fit jump. ORB + RANSAC, then refined with LK flow on a grid."""
import cv2, numpy as np, json
V2 = "../../Distance_edit_v2.mp4"; FPS = 30; S0, S1 = 2511, 3588
cap = cv2.VideoCapture(V2); cap.set(1, int(95.0 * FPS)); ref = cv2.cvtColor(cap.read()[1], cv2.COLOR_BGR2GRAY)
H, W = ref.shape
M0 = np.full((H, W), 255, np.uint8)
for x0, y0, x1, y1 in [(800, 230, 1110, 800), (540, 470, 960, 1080), (150, 300, 640, 1080), (0, 900, 1920, 1080)]:
    M0[y0:y1, x0:x1] = 0
orb = cv2.ORB_create(5000); kr, dr = orb.detectAndCompute(ref, M0); bf = cv2.BFMatcher(cv2.NORM_HAMMING)
pts = cv2.goodFeaturesToTrack(ref, 1500, 0.01, 12, mask=M0)
out = {}; cap.set(1, S0)
for n in range(S0, S1 + 1):
    f = cv2.cvtColor(cap.read()[1], cv2.COLOR_BGR2GRAY); k, d = orb.detectAndCompute(f, None)
    m = [a for a, b in bf.knnMatch(dr, d, k=2) if a.distance < 0.75 * b.distance]
    M, inl = cv2.estimateAffinePartial2D(np.float32([kr[x.queryIdx].pt for x in m]), np.float32([k[x.trainIdx].pt for x in m]),
                                         method=cv2.RANSAC, ransacReprojThreshold=2.0)
    # refine: warp ref features with M, LK-track them into the frame, refit
    p0 = cv2.transform(pts, M)
    p1, st, _ = cv2.calcOpticalFlowPyrLK(cv2.warpAffine(ref, M, (W, H)), f, p0, None, winSize=(31, 31), maxLevel=3)
    good = st[:, 0] == 1
    M2, inl2 = cv2.estimateAffinePartial2D(pts[good], p1[good], method=cv2.RANSAC, ransacReprojThreshold=1.0)
    out[n] = [M2.tolist(), int(inl2.sum())]
    if n % 100 == 0: print(n, int(inl.sum()), int(inl2.sum()), flush=True)
json.dump(out, open("align2.json", "w"))
