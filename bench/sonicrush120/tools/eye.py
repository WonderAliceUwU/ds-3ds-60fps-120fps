"""eye.py codes state seed: ARM9 on automatic; how far the ground really moves from one picture to the next, against half the step.
Ground's place in the picture = found by comparing the ground's tiles on screen (scroll + map in VRAM) with the last picture"""
import exact
from exact import *
c,z,seed=sys.argv[1:4]; exact.D=globals()['D']=DATA_OF(c)
Q=play(z,int(seed),700,0,c); X=np.arange(16,240,4);Y=np.arange(16,176,4)
def tiles(q,e,dx,dy):
    r=q["rg"][17*e:17*e+17]; px=X+dx+(int(r[13])>>8); py=Y+dy+(int(r[15])>>8)
    return q["g"][e][0][np.ix_((py>>3)&63,(px>>3)&63)].astype(int)*64+(py&7)[:,None]*8+(px&7)[None,:]
from collections import Counter
C=Counter(); back=0; tot=0; mag=[]
for e in(0,1):
    for j in range(4,len(Q)-1):
        h,a,b=Q[j],Q[j-1],Q[j+1]
        if h["now"]!=2 or a["now"]!=2 or h["vb"]!=h["sv"]-1: continue
        if (int(h["rg"][17*e])&7)!=5: continue
        d=h["d"][2*e:2*e+2]
        if max(map(abs,d))<1 or max(map(abs,d))>24: continue
        A=tiles(a,e,0,0); best=None
        H=[(int((tiles(h,e,-dx,-dy)==A).sum()),-abs(2*dx-d[0])-abs(2*dy-d[1]),dx,dy) for dx in range(-26,27) for dy in ([0] if d[1]==0 else range(-26,27))]
        n,_,dx,dy=max(H)
        if n<A.size*.3: C["?"]+=1; continue
        tot+=1; off=max(abs(dx-d[0]/2),abs(dy-d[1]/2)); mag.append(off); back+=(dx*d[0]<0 or dy*d[1]<0)
mag=np.array(mag); print(c.split("/")[-1][:10],z,"moving steps",tot,"not found",C["?"],"in between off by >1 px: %.0f%%"%(100*(mag>1).mean()),"mean of those %.1f px"%(mag[mag>1].mean() if (mag>1).any() else 0),"going backwards: %.0f%%"%(100*back/max(tot,1)))
