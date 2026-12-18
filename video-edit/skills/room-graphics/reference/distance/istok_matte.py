"""v18: Istok's matte frame by frame. Per camera segment (shots.json, frames inside one segment don't move) a clean
plate of the room is built in the segment's own pixels (median of the frames where he isn't), so the room matches to
the pixel; whatever differs from it is Istok. Final alpha = (person masks minus pixels that match the room, except his
core) + (difference pieces attached to him, or mostly-skin pieces = a detached hand). Writes am/NNNN.png."""
import cv2, numpy as np, json, os, sys
W, H = 1920, 1080
ST = json.load(open("track.json")); segs = json.load(open("shots.json"))
GP = cv2.imread("cleanplate.png"); GC = cv2.imread("plate_conf.png", 0)
cap = cv2.VideoCapture("../../Distance_edit_v6.mp4")
Y0, Y1, X0, X1 = 60, 760, 560, 1460                      # work region (frame coords)
def skin(b): return cv2.inRange(cv2.cvtColor(b, cv2.COLOR_BGR2YCrCb), (40, 136, 78), (255, 182, 130)) > 0
def cm(n): return cv2.imread(f"cm/{n - 2580 + 1:04d}.png", 0)
E1 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
stats = []
for a, b in segs:
    frames, masks = [], []
    cap.set(1, a)
    for n in range(a, b + 1):
        f = cap.read()[1]; frames.append(f)
        m = cv2.dilate((cm(n) > 60).astype(np.uint8), E1) > 0
        masks.append(m)
    F = np.array([f[Y0:Y1, X0:X1] for f in frames]).astype(np.float32)
    Mk = np.array([m[Y0:Y1, X0:X1] for m in masks])
    F[Mk] = np.nan
    with np.errstate(all="ignore"):
        P = np.nanmedian(F, 0)
    free = (~Mk).sum(0)
    # pixels he never left in this segment: global plate, aligned to this segment by ECC on the free pixels
    Mg = np.float32(ST[str((a + b) // 2)]["ref2stab"])
    gp = cv2.warpAffine(GP, Mg, (W, H))[Y0:Y1, X0:X1]
    ok = (free >= max(3, 0.25 * (b - a + 1)))
    try:
        src = cv2.cvtColor(gp, cv2.COLOR_BGR2GRAY).astype(np.float32); dst = cv2.cvtColor(np.nan_to_num(P).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        wm = np.eye(2, 3, dtype=np.float32)
        _, wm = cv2.findTransformECC(dst, src, wm, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), (ok * 255).astype(np.uint8), 5)
        gp = cv2.warpAffine(gp, wm, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    except cv2.error:
        pass
    P = np.where(ok[..., None], np.nan_to_num(P), gp).astype(np.uint8)
    cv2.imwrite(f"plates/{a}.png", P)
    for k, n in enumerate(range(a, b + 1)):
        f = frames[k]; fr = f[Y0:Y1, X0:X1]
        d = np.abs(fr.astype(np.int16) - P.astype(np.int16)).max(2)
        c = cm(n)[Y0:Y1, X0:X1] > 128
        sk = skin(fr)
        dm = (d > 26).astype(np.uint8)
        dm = cv2.morphologyEx(dm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        dm = cv2.morphologyEx(dm, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        core = cv2.erode(c.astype(np.uint8), E1) > 0
        nl, lab, st, _ = cv2.connectedComponentsWithStats(dm)
        att = np.zeros(nl, bool); att[np.unique(lab[cv2.dilate(c.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0 & (dm > 0)])] = True
        skf = np.bincount(lab.ravel(), weights=sk.ravel().astype(np.float64), minlength=nl) / np.maximum(1, st[:, 4])
        keep = (st[:, 4] >= 120) & (att | ((skf >= 0.35) & (st[:, 4] >= 300))); keep[0] = False
        alpha = core | (c & (d > 14)) | keep[lab]
        alpha = cv2.morphologyEx(alpha.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        out = np.zeros((H, W), np.uint8); full_cm = cm(n)
        out[:] = full_cm                                   # outside the work region: the old mask
        out[Y0:Y1, X0:X1] = cv2.GaussianBlur(alpha.astype(np.float32) * 255, (0, 0), 0.7).astype(np.uint8)
        cv2.imwrite(f"am/{n - 2580 + 1:04d}.png", out)
        stats.append((n, int(alpha.sum())))
    print("seg", a, b, flush=True)
json.dump(stats, open("am_stats.json", "w"))
