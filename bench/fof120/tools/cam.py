import sys,collections; from wm import *
m=M(1,1,'main'); m.f(0,n=30); m.f('A',n=6); m.f(0,n=60)
A=m.ram.view('<u4').copy()
c=[0x2000000+4*i for i in np.where(A==0x021017E4)[0]]; print('camera objects',[hex(x) for x in c])
# words that change every step smoothly while the camera flies
snaps=[]
for i in range(8): m.f(0,n=3); snaps.append(m.ram.view('<i4').copy())
s=np.stack(snaps).astype('i8'); d=np.diff(s,axis=0); ok=(d!=0).all(0)&(np.abs(d).max(0)<0x40000)
dd=np.abs(np.diff(d,axis=0)).max(0); idx=np.where(ok&(dd<np.abs(d).max(0)//2+40))[0]; print(len(idx))
for i in idx[:120]: print(hex(0x2000000+4*i),s[:,i].tolist())
