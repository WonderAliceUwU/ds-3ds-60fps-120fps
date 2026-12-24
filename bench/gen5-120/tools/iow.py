# who writes the rotation/zoom registers of both engines (original): per scene, call sites and lines
import sys; A=sys.argv[1:]; sys.argv[1:]=[]
from tour import *
import collections
try:
    from scn import SC2; SC.update(SC2)
except ImportError: pass
SC.setdefault("pre",("prebat",[("LEFT",None,60),(0,None,700)]+touch(128,80,60)+touch(60,40,400)))
for n in A:
    st,seq=SC[n]; m=M(1,4,st); C_=collections.Counter(); ex={}
    m.f(); mem_on(0x04000020,0x04000040); mem_on(0x04001020,0x04001040); t=0; L.wm_evclr()
    for k_,tc,s in seq:
        for _ in range(s):
            m.f(k_,tc); t+=1
            for e in m.events():
                k=(hex(e['pc']),hex(e['lr']),"sub" if e['addr']&0x1000 else "main",e['addr']>>4&1); C_[k]+=1; ex.setdefault(k,[]).append((t,int(e['line']),hex(e['addr']),hex(e['val'])))
    mem_off(); print(G,n)
    for k,v in C_.most_common(12): print("  ",k,v,"steps",len({x[0] for x in ex[k]}),ex[k][:2],ex[k][-1:])
