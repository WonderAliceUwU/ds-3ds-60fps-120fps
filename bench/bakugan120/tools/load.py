from wm import *
import sys
# load.py state seconds: lines from the start of a step to its wait (the logic)
st,sec=sys.argv[1],int(sys.argv[2]); m=M(2,4,st,CODES); exec_on(0x2020ab4,0x2021350,0x2021128); out=[]; s0=None
for i in range(sec*120):
    s=i//2; q=(s//60)%6; f=s%60; k_=0;t=None
    if q in(0,3,4): k_=1 if f<10 else 0
    elif q==1: t=(238,48) if f<10 else None
    elif q==5 and f<16: t=(128,max(165-f*8,5))
    m.f(k_,t); ty=m.r(0x020C1B08)&255
    for x in m.events():
        T=i*263+int(x['line'])
        if int(x['pc'])==0x2020ab4: s0=T
        elif s0 is not None: out.append((T-s0,ty)); s0=None
for ty in(0,1,2):
    v=np.array([x[0] for x in out if x[1]==ty])
    if len(v)>20: print(st,'type',ty,'steps',len(v),'lines: median %d p90 %d p99 %d; over 120: %d, over 263: %d'%(np.median(v),np.percentile(v,90),np.percentile(v,99),(v>120).sum(),(v>263).sum()))
