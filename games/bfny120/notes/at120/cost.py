"""cost.py codes arm9 state [seed]: scanlines each half takes (worst of late), pictures left out and whether the buttons were waited for"""
from cmpa import *
F,x,st=sys.argv[1],int(sys.argv[2]),sys.argv[3]; D=0x023D9000
m=M('bfny120',2,x,st,F); m.f(n=60); miss=0; W=[0,0]; last=m.r(D+0xE4); U=[];ev=[]
pl=chance(int(sys.argv[4]),240) if len(sys.argv)>4 else script("RIGHT*40 A*10 LEFT*30 Y*10 RIGHT+B*30")*2
i=0
for k,t in pl:
    for _ in range(2):
        m.f(k,t); q=m.r(D+0xE4); u=(m.r(D+0x100),m.r(D+0x104)); U.append(u)
        if q>last: miss+=1; ev.append((i,u,'late' if m.r(D+0xE0) else ''))
        last=q; i+=1
U=np.array(U); print(st,f'x{x}: pictures {i}, left out {miss}; used half median {np.median(U[:,0]):.0f} max {U[:,0].max()}, whole median {np.median(U[:,1]):.0f} max {U[:,1].max()}; waited {np.mean(U[:,0]<=156):.2f} {np.mean(U[:,1]<=156):.2f}; sending {m.r(D+0xEC)}',ev[:8])
