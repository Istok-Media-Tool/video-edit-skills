import subprocess, cv2
src = open("family5.py").read().split('if __name__ == "__main__":')[0]; exec(src)
import os; A = int(os.environ["A"]); B = int(os.environ["B"]); OUT = os.environ["OUT"]; cap = cv2.VideoCapture("../../Distance_edit_v6.mp4"); cap.set(1, A)
ff = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
                       "-i", "-", "-c:v", "h264_videotoolbox", "-q:v", "85", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for n in range(A, B + 1): ff.stdin.write(compose(n, cap.read()[1]).tobytes())
ff.stdin.close(); ff.wait(); print(OUT, "done", A, B)
