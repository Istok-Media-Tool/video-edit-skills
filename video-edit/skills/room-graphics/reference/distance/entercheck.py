src=open("family5.py").read().split('if __name__ == "__main__":')[0]; exec(src)
import numpy as np
pair={}; ovl={}
for n in range(int(86.1*FPS), int(93.6*FPS)):
    t=n/FPS; P={}; X={}
    for w in PEOPLE:
        if t < APPEAR[w]: continue
        pos,*_=feet_at(w,t); c=(pos[-1]+pos[1])/2; rb=to_img(c)
        if rb[0] > 1700: continue                       # still deep in the corridor, unseen
        P[w]=c; X[w]=rb
    ws=list(P)
    for i,a in enumerate(ws):
        for b in ws[i+1:]:
            d=float(np.hypot(*(P[a]-P[b]))); k=a+"-"+b
            if d<pair.get(k,(9,0))[0]: pair[k]=(round(d,2),round(t,2))
            # screen overlap of the two bodies (width ~0.45 m each at their depth)
            wa=0.45*ppm(X[a][1]); wb=0.45*ppm(X[b][1]); ov=(wa+wb)/2-abs(X[a][0]-X[b][0])
            if ov>0: ovl[k]=ovl.get(k,0)+1
print("najmanji razmak (m, t):", pair)
print("frejmova preklapanja na ekranu:", ovl)
