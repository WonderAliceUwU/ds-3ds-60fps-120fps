"""rate.py state script n : UI pace, original against 120: changes of palette, sprites (tile, place), registers a second, and brightness"""
from lib import *
import sys
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
for tag,m in (('orig',M(1,4,st)),('c120',M(0,4,st,C_))):
    for a,b in [(0x0400006C,0x0400006E),(0x0400106C,0x0400106E),(0x04000010,0x04000020),(0x04001010,0x04001020)]: mem_on(a,b,1)
    c=collections.Counter(); P=None; L_={}; br=[]; t0=m.t
    for i,(q,t) in enumerate(seq(sc,n)):
        t1=m.t+1/59.8261
        while m.t<t1-1e-4:
            m.f(q,t)
            for x in m.events():
                a,v=int(x['addr']),int(x['val'])
                if L_.get(a)!=v: c[hex(a)]+=1; (a&0xfff==0x6c) and br.append((round((m.t-t0)*59.826,1),v&31))
                L_[a]=v
            o=m.oam.view('<u2').reshape(2,128,4).copy(); p=m.pal.view('<u2').reshape(4,256).copy()
            if P is not None:
                for e in(0,1):
                    c[f'tile{e}']+=(o[e,:,2]!=P[0][e,:,2]).any(); c[f'place{e}']+=(o[e,:,:2]!=P[0][e,:,:2]).any()
                for z in range(4): c[f'pal{z}']+=(p[z]!=P[1][z]).any()
            P=(o,p)
    mem_off(); print(tag,st,n,{k_:int(v) for k_,v in sorted(c.items()) if v}); print('   bright',br[:20])
