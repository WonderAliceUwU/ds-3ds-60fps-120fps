"""save.py codes: the game saves between missions. The 512 bytes written by the original and by the codes, then power-on with the codes and that save"""
from cmpa import *
import msg
F=sys.argv[1]
def sram(m,name):
    f='out/bfny120/st/tmp_'+name+'.mln'; m.save('tmp_'+name); d=open(f,'rb').read(); os.remove(f); i=0x10
    while d[i:i+4]!=b'NDCS': i+=int.from_bytes(d[i+4:i+8],'little')
    n=int.from_bytes(d[i+28:i+32],'little'); return d[i+32:i+32+n]
R=[]
for A in (0,1):
    n=1+A; m=M('bfny120',n,4,'p0_1',msg.codes(F if A else None)); a=sram(m,'s'); m.f(n=60*n); msg.post(m,1,4); w=0
    for i in range(2400):
        m.f(KEY[('A','RIGHT','A','B')[i//40%4]] if i%40<6 else 0,None,n=n)
        if i%120==119 and sram(m,'s')!=a: break
    b=sram(m,'s'); R.append(b); print('codes' if A else 'original','mission',m.r(0x021614F4),'after',i,'steps; saved bytes changed',sum(x!=y for x,y in zip(a,b)),flush=True)
print('both saves equal' if R[0]==R[1] else f'saves differ in {sum(x!=y for x,y in zip(*R))} bytes at {[hex(i) for i,(x,y) in enumerate(zip(*R)) if x!=y][:12]}')
open('out/bfny120/t.sav','wb').write(R[1]); del m
m=M('bfny120',2,4,None,F,sav='out/bfny120/t.sav'); P=[]
for i,(k,t) in enumerate(script('_*480 START*12 _*228 A*12 _*228 START*12 _*228 '+'A*9 _*51 '*22)):
    m.f(k,t,n=2)
    if i%100==0: P.append(m.screens())
print('power-on with the save: mission',m.r(0x021614F4),'mode',m.r(0x023D9004)); P.append(m.screens()); wm.sheet(P,'out/bfny120/save.png',9,1)
