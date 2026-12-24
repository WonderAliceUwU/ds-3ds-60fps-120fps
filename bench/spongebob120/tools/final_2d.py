from wm import *
from t import run,script,C,D
import sys
# 2D: sprites and layers of the pictures in between against the real ones around them (off the path = shaking)
st=sys.argv[1]; K=script(sys.argv[2]); m=M(2,4,st,C); seq=[]
g=lambda i:K[min(i,len(K)-1)]; LIM=0x17116C; prev=m.r(0x217116C); s=0; j=0; buf=np.zeros(64,'<i4')
while s<len(K):
    m.f(*g(s)); L.wm_regs2d(m.p,buf.ctypes.data); seq.append((s,j,m.oam.view('<u2').reshape(2,128,4).copy(),buf.copy())); j+=1
    l=m.r(0x217116C)
    if l!=prev: s+=1; j=0; prev=l
rows=[i for i in range(4,len(seq)-4) if seq[i][1]==0 and seq[i+4][1]==0 and seq[i][0]>6]
bad=0;n=0;mov=0;w=[];lb=0;lm=0
w9=lambda v,b:((v+b//2)%b)-b//2
for i in rows:
    a,b=seq[i],seq[i+4]
    for e in (0,1):
        A,B=a[2][e],b[2][e]; same=((A[:,2]&0x3FF)==(B[:,2]&0x3FF))&((A[:,0]>>8)==(B[:,0]>>8))&(((A[:,0]>>8)&3)!=2)
        for h in (1,2,3):
            X=seq[i+h][2][e]
            for c,b9 in ((0,256),(1,512)):
                p=lambda Q:(Q[:,c]&(b9-1)).astype(int)
                full=w9(p(B)-p(A),b9); got=w9(p(X)-p(A),b9); ok=same&((X[:,2]&0x3FF)==(A[:,2]&0x3FF))&(abs(full)<48)
                off=np.abs(got-full*h/4)*ok; n+=int(ok.sum()); mov+=int((ok&(full!=0)).sum()); bad+=int((off>1.01).sum())
                for q in np.flatnonzero(off>1.01)[:2]: w.append((a[0],h,e,int(q),int(full[q]),int(got[q])))
        for q in range(8):
            o=e*21+5+q if 0 else e*17+5+q
            fa,fb=int(a[3][o]),int(b[3][o]); f=fb-fa
            for h in (1,2,3):
                x=int(seq[i+h][3][o])-fa
                if abs(f)<48: lm+=f!=0; lb+=abs(x-f*h/4)>1.01
print(st,"steps",len(rows),"sprite coordinates",n,"moving",mov,"off the path",bad,w[:6],"| layer offsets moving",lm,"off",lb)
