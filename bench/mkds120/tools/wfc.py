import sys;sys.path.insert(0,'tools')
from bench120 import *
class A: arm9=2;codes=None;secs=60
g=Game('mkds120'); seq=chance(1,8400); ims=[]
m=machine(g,False,'menu',A)
for i,y in enumerate(play(m,seq[:57*60])): pass
m.save('prewfc')
for on in(False,True):
    m=machine(g,on,'prewfc',A); st=None;n=0;last=None; r=m.cfg[0]
    for i,y in enumerate(play(m,seq[57*60:106*60]+[(0,None)]*900)):
        if st is None and m.r(0x021804C0)==0x68014802: st=i/r/60
        q=y.screens()
        if st: n+=last is not None and (q!=last).any()
        last=q
    print('codes' if on else 'orig','WFC loaded at',st,'refresh',m.now,'new pictures since',n,'sites',[hex(m.r(a)) for a in(0x02015284,0x0201578C,0x0203A378,0x02037A40)],'pc',hex(int(m.regs()[15]))); ims.append(m.screens())
sheet(ims,'<temp>/wfc.png',2)
