"""v24: the family's entrance - grandpa's line in an old voice, the aunt's short whispered reply, two short kids' laughs.
Replaces the walla (the user: 'galama ljudi je besmislena'). Track starts at 83.0 s of the edit, 37 s, stereo 48 k."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; T0 = 83.0; L = int(37 * SR)
out = np.zeros((L, 2), np.float32)
def load(f):
    sr, a = wavfile.read(f); a = a.astype(np.float32)
    if a.dtype != np.float32 or np.abs(a).max() > 2: a = a / 32768.0
    return a if a.ndim == 1 else a.mean(1)
def rms_db(x):
    x = x[np.abs(x) > 1e-3]; return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
room = butter(2, [140, 6500], "bp", fs=SR, output="sos")      # a little further away, in the room, not in the mic
def put(x, at, level_db, p, fi=0.01, fo=0.10, peak=False):
    x = sosfilt(room, x)
    k = np.ones(len(x)); a = int(fi * SR); b = int(fo * SR); k[:a] = np.linspace(0, 1, a); k[-b:] = np.linspace(1, 0, b); x = x * k
    cur = 20 * np.log10(np.abs(x).max() + 1e-9) if peak else rms_db(x)
    x *= 10 ** ((level_db - cur) / 20)
    pk = 20 * np.log10(np.abs(x).max() + 1e-9); thr = 10 ** (-15 / 20)   # peak limiter (5 ms look, 80 ms release) - level stays, peaks <= -15 dB
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    env = uniform_filter1d(maximum_filter1d(np.abs(x), int(0.005 * SR)), int(0.08 * SR))
    env = np.maximum(env, maximum_filter1d(np.abs(x), int(0.005 * SR)))
    x = x * np.minimum(1, thr / (env + 1e-9))
    print(round(at, 2), 'peak', round(pk, 1), '->', round(20 * np.log10(np.abs(x).max() + 1e-9), 1), 'rms', round(rms_db(x), 1))
    x = x + 0.18 * np.concatenate([np.zeros(int(0.023 * SR)), x[:-int(0.023 * SR)]])   # short room reflection
    g = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * np.sqrt(2)
    i = int((at - T0) * SR); out[i:i + len(x)] += x[:, None] * g
g = load("grandpa_A.wav")[: int(4.45 * SR)]
put(g, 87.35, -28.5, 0.45)                                   # right after the door opens, from the doorway (right)
a = load("aunt_A.wav")[int(0.18 * SR): int(2.55 * SR)]
put(a, 91.75, -30.5, 0.25)                                   # short whispered reply as they pass the desk
put(load("m_boy02.wav"), 102.50, -23, 0.10, peak=True)        # kids' laugh 1
gl = load("m_girl.wav"); put(gl[int(4.75 * SR):int(5.55 * SR)], 103.60, -24, -0.05, peak=True)   # kids' laugh 2
wavfile.write("dialog_track.wav", SR, out.astype(np.float32))
print("peak dB", round(20 * np.log10(np.abs(out).max()), 1))
