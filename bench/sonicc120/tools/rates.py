"""rates.py state[@skip] secs "taps" : pace of every RAM word, original against 120 (and 60 fast). Lists words whose summed movement a second is about double"""
import sys; from play import *
a=sys.argv; s,t=(a[1].split('@')+['0.1'])[:2]; secs=float(a[2]); ev=eval(a[3]) if len(a)>3 else []
def go(cfg,codes):
    m=M(*cfg,s,codes); run(m,ev,float(t)); p=m.ram.view('<i4').copy(); T=np.zeros(p.shape,'f8'); N=np.zeros(p.shape,'i4'); S_=np.zeros(p.shape,'i8')
    n=int(secs*59.826); k0=0
    for i in range(n):
        t0=m.t
        while m.t<t0+1/59.9: m.f(0)
        q=m.ram.view('<i4').copy(); d=q.astype('i8')-p; b=np.abs(d)<100000; T+=np.where(b,np.abs(d),0); S_+=np.where(b,d,0); N+=d!=0; p=q
    return T,N,S_
A=go((1,1),'vx.txt'); B=go((0,4),'new.txt')
c=(A[1]>=3)&(np.abs(A[2])==A[0])&(np.abs(B[2])==B[0])&(A[0]>2)
r=np.where(c,B[0]/np.maximum(A[0],1),1)
I=np.nonzero(c&((r>1.35)|(r<.7)))[0]
print(a[1],'steady words',int(c.sum()),'off pace',len(I))
for i in I[:40]: print(hex(0x2000000+4*int(i)),'orig %d in %d'%(A[2][i],A[1][i]),'120 %d in %d'%(B[2][i],B[1][i]),'x%.2f'%r[i])
