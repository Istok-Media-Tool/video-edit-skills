import numpy as np, json
from scipy.io import wavfile
SR=48000; rng=np.random.default_rng(7)
ons={"walk01_m.wav":[0.65,1.13,1.61,2.04,2.55,2.96,3.39,3.79,4.29,4.71,5.17,5.57,6.02,6.42,6.89,7.29,7.78,8.21],
     "walk02_m.wav":[0.62,1.17,1.7,2.18,3.21,3.7,4.23,4.75,5.76,6.74,7.21,8.15,8.63,9.2,9.65,10.21]}
pool=[]
for fn,ts in ons.items():
    sr,x=wavfile.read(fn)
    for t in ts:
        a=int((t-0.015)*SR); s=x[a:a+int(0.30*SR)].astype(np.float64).copy()
        pk=np.argmax(np.abs(s)); s/=np.abs(s).max()
        f=int(0.06*SR); s[-f:]*=np.linspace(1,0,f)**2; s[:48]*=np.linspace(0,1,48)
        pool.append((s,pk))
def pitch(s,st):
    r=2**(st/12); n=int(len(s)/r); return np.interp(np.arange(n)*r,np.arange(len(s)),s)
st=json.load(open("../g1/steps_dump.json"))
T0=83.0; L=int(37*SR); out=np.zeros((L,2))
cfg={"dad":(0,-1.0),"grandpa":(0,-2.0),"aunt":(0,1.5),"girl":(-5,4.0),"kid":(-5,4.5)}
cnt=0
for who,steps in st.items():
    gdb,semi=cfg[who]
    for t,long,B in steps:
        if not (t <= 93.6 or (112.3 < t < 115.0 and who in ('aunt', 'girl', 'kid'))): continue   # v25: also the small moves at 112-115 s
        s,pk=pool[rng.integers(len(pool))]; s=pitch(s,semi+rng.uniform(-0.4,0.4)); pk=int(pk/2**(semi/12))
        y=B[1]; d=np.clip((y-640)/(990-640),0,1)          # far (door) .. near the camera
        g=10**((gdb-9+9*d+rng.uniform(-1.5,1.5)-5)/20)   # v25: +10 dB, the user couldn't hear them
        pan=np.clip((B[0]-960)/960,-1,1)*0.55; th=(pan+1)*np.pi/4
        i=int((t-T0)*SR)-pk+int(rng.uniform(-0.006,0.006)*SR)
        if i<0 or i+len(s)>L: continue
        out[i:i+len(s),0]+=s*g*np.cos(th); out[i:i+len(s),1]+=s*g*np.sin(th); cnt+=1
print(cnt,"steps, peak dBFS",20*np.log10(np.abs(out).max()))
pk=np.abs(out).max(); lim=10**(-9/20)
if pk>lim: out*=lim/pk
print("after limit", 20*np.log10(np.abs(out).max()))
wavfile.write("steps_track2.wav",SR,out.astype(np.float32))
