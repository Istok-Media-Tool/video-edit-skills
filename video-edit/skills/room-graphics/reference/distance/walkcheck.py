src=open("family5.py").read().split('if __name__ == "__main__":')[0]; exec(src)
import numpy as np, cv2
SOFAP=np.int32([(1476,758),(1705,752),(1800,585),(1920,560),(1920,1080),(1690,1080),(1478,885)])
leafy=lambda x: 729 + (x-1345)*(696-729)/(1532-1345)
bad=[]; mind={}; mins={}
for n in range(2583,2810):
    t=n/FPS
    for w in PEOPLE:
        pos,*_=feet_at(w,t)
        for side in (-1,1):
            fx,fy=to_img(pos[side])
            if fx > 1640: continue
            if 1345<=fx<=1520:
                mind[w]=min(mind.get(w,99), fy-leafy(fx))
                if fy < leafy(fx)+5: bad.append((round(t,2),w,"vrata",int(fx),int(fy),int(leafy(fx))))
            d=cv2.pointPolygonTest(SOFAP,(float(fx),float(fy)),True); mins[w]=max(mins.get(w,-99),d)
            if d > -4: bad.append((round(t,2),w,"krevet",int(fx),int(fy)))
print("problema:",len(bad)); [print(b) for b in bad[::4]]
print("razmak od vrata (px, min):", {k:round(float(v),1) for k,v in mind.items()})
print("razmak od kreveta (px, min):", {k:round(float(-v),1) for k,v in mins.items()})
for w in PEOPLE:
    st=plan_steps(w); first=[s for s in st if s[1] < WALKS[w][1][0]+0.01]; print(w,"stize",round(max(s[1] for s in first),2),"sledeci",WALKS[w][1][0])
