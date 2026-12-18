"""Istok's arms frame by frame (MediaPipe pose + hands) on the v6 frames 2580..3588 -> hands.json (frame coords)"""
import cv2, numpy as np, json, mediapipe as mp
X0, Y0, X1, Y1, S = 560, 60, 1460, 760, 1.6
pose = mp.solutions.pose.Pose(static_image_mode=False, model_complexity=2, min_detection_confidence=0.3, min_tracking_confidence=0.3)
hands = mp.solutions.hands.Hands(static_image_mode=True, max_num_hands=2, min_detection_confidence=0.2, model_complexity=1)
cap = cv2.VideoCapture("../../Distance_edit_v6.mp4"); cap.set(1, 2580); out = {}
for n in range(2580, 3589):
    b = cap.read()[1]; up = cv2.resize(b[Y0:Y1, X0:X1], None, fx=S, fy=S); rgb = cv2.cvtColor(up, cv2.COLOR_BGR2RGB)
    h, w = up.shape[:2]; P = lambda p: [X0 + p.x * w / S, Y0 + p.y * h / S]
    rec = {}
    r = pose.process(rgb)
    if r.pose_landmarks:
        L = r.pose_landmarks.landmark
        for name, i in (("ls", 11), ("rs", 12), ("le", 13), ("re", 14), ("lw", 15), ("rw", 16)):
            rec[name] = P(L[i]) + [L[i].visibility]
    r = hands.process(rgb); rec["hands"] = []
    if r.multi_hand_landmarks:
        for lm in r.multi_hand_landmarks: rec["hands"].append([P(p) for p in lm.landmark])
    out[n] = rec
    if n % 100 == 0: print(n, len(rec["hands"]), flush=True)
json.dump(out, open("hands.json", "w"))
print("done")
