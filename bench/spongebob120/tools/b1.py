import sys; from wm import *
# same real-time input with frame target 2 and 1: pictures side by side, changed counts
st=sys.argv[1]; ims=[]
KEYS=[("",30),("LEFT",60),("UP",60),("",10),("A",6),("",60),("B",6),("",60),("RIGHT",60),("",40)]
R=[]
for tgt in (2,1):
    m=M(1,int(sys.argv[2]) if len(sys.argv)>2 else 2,st); L=[];ch=0;last=None;n0=0
    a=m.r(0x2171164)
    m.w(0x2171164,(a&0xffff0000)|tgt); to=m.r(0x2170f18)
    dts=[];n=0
    for ks,c in KEYS:
        for i in range(c):
            m.f(ks); n+=1; s=m.scr(); ch+=last is not None and (s!=last).any(); last=s; dts.append(m.r(to+0x20))
            if n%28==0: L.append(s)
    print(tgt,ch,n,set(dts),dts[100:110]); R.append(L)
ims=[x for p in range(0,len(R[0]),8) for q in R for x in (q[p:p+8]+[np.zeros_like(R[0][0])]*(8-len(q[p:p+8])))]
sheet(ims,"o/b1.png",8)
