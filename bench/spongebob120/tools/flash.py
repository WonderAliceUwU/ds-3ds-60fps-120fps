from wm import *
import sys
# flash.py state seconds stroke [orig]: a picture unlike both of its neighbours while those are alike: something shown for one refresh
st,sec,v=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); orig=len(sys.argv)>4
m=M(1,2,st,'heap.txt') if orig else M(0,0,st,CODES); Q=[]; n=0; bad=[]; T=0; i=0; new=[0,0]; ims=[]; dual=[0,0,0]
sm=lambda a:np.stack([(a>>s&255).reshape(-1,48,4,64,4).mean((2,4)) for s in(16,8,0)],-1)
while T<sec:
    q=int(T/1.0)%6; f=(T%1.0)*60; k_=0;t=None
    if q in(0,3,4): k_=1 if f<10 else 0
    elif q==1: t=(238,48) if f<10 else None
    elif q==5 and f<16: t=(128,max(165-int(f)*v,5))
    m.f(k_,t); T+=1/60/m.now; i+=1; a=m.scr(); Q.append((a,sm(a&0xF8F8F8),T,m.r(0x20C1B08)&255,0 if orig else fld(m,'DUAL')))
    if len(Q)>1:
        d=(Q[-1][0]!=Q[-2][0]).any((1,2)); new[0]+=d[0]; new[1]+=d[1]
        if Q[-1][4]: dual[2]+=1; dual[0]+=d[0]; dual[1]+=d[1]
    if len(Q)>4: Q.pop(0)
    if len(Q)>=3:
        x,y,z=Q[-3][1],Q[-2][1],Q[-1][1]
        for s in(0,1):
            xz=np.abs(x[s]-z[s]).mean(); e=min(np.abs(y[s]-x[s]).mean(),np.abs(y[s]-z[s]).mean())
            if e>2 and e>1.6*xz: bad.append((round(Q[-2][2],2),s,round(float(e),1),round(float(xz),1),'type',Q[-3][3],Q[-2][3],Q[-1][3])); ims+= [q[0] for q in Q[-3:]] if len(ims)<48 else []
print(sys.argv[1:],"pictures",i,"different",[int(x) for x in new],"two-screen part",[int(x) for x in dual],"flashes",len(bad)); [print("    ",b) for b in bad[:12]]
if ims: sheet(ims,f'o/fl_{st}{v}{"o" if orig else ""}.png',9)
