"""btw.py TAG [scr]: whole frames vs the originals; halfway frames nearer to both neighbours than these are to each other?"""
import sys,numpy as np
R="<repo>/out/usm/"
s=sys.argv[2] if len(sys.argv)>2 else ''
z=np.load(R+sys.argv[1]+'.npz')
def ch(a): return np.stack([(a>>16)&255,(a>>8)&255,a&255],-1).astype('i2')
o,x=ch(z['o'+s]),ch(z['x'+s])
def d(a,b): return int((np.abs(a-b).max(-1)>0).sum())
m=lambda a,b: float(np.abs(a-b).mean())
par=min((0,1),key=lambda p:sum(min(d(f,g) for g in o[::1]) for f in x[p::2][5:12]))
w=x[par::2]; whole=[]
for i,f in enumerate(w):
    c=[(d(f,o[j]),j) for j in range(max(0,i-6),min(len(o),i+7))]; whole.append(min(c))
print('whole frames: exact',sum(q[0]==0 for q in whole),'of',len(whole),'worst px',max(q[0] for q in whole),'offsets',sorted({q[1]-i for i,q in enumerate(whole)}))
for i,q in enumerate(whole):
    if q[0]:
        y,X=np.nonzero(np.abs(w[i]-o[q[1]]).max(-1)); print('  ',i,q,'box',X.min(),y.min(),X.max(),y.max(),end=';') if i%6==0 else None
print()
bad=[];rs=[]
for i in range(par+1,len(x)-1,2):
    a,h,b=x[i-1],x[i],x[i+1]; ab=m(a,b); ah=m(a,h); hb=m(h,b); rs.append((ah+hb)/2/max(ab,1e-6))
    if ab>0.05 and max(ah,hb)>1.02*ab: bad.append((i,round(ab,2),round(ah,2),round(hb,2)))
print('halfway frames',len(rs),'mean distance to neighbours / distance between them',round(float(np.mean(rs)),2),'suspicious',len(bad),bad[:14])
print([(i,)+q for i,q in enumerate(whole) if q[0]>0])
