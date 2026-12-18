src=open("family5.py").read().split('if __name__ == "__main__":')[0]; exec(src)
import numpy as np
leafy=lambda x: 729 + (x-1345)*(696-729)/(1532-1345)
mind={}; gone={}; pair={}
for n in range(int(115.4*FPS), S1+1):
    t=n/FPS; P={}
    for w in PEOPLE:
        pos,*_=feet_at(w,t); rb=to_img((pos[-1]+pos[1])/2); P[w]=(pos[-1]+pos[1])/2
        if w not in gone and rb[1] < wall_y(rb[0])+4: gone[w]=round(t,2)
        for side in (-1,1):
            fx,fy=to_img(pos[side])
            if 1345<=fx<=1520 and w not in gone: mind[w]=min(mind.get(w,99), fy-leafy(fx))
    ws=[w for w in PEOPLE if w not in gone]
    for i,a in enumerate(ws):
        for b in ws[i+1:]:
            d=float(np.hypot(*(P[a]-P[b]))); k=a+"-"+b
            if d<pair.get(k,(9,0))[0]: pair[k]=(round(d,2),round(t,2))
print("izasli (s):", gone, "kraj scene", round(S1/FPS,2))
print("razmak od vrata px:", {k:round(float(v),1) for k,v in mind.items()})
print("najmanji razmak parova m:", {k:v for k,v in pair.items() if v[0]<0.6})
