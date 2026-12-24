"""cave.py state... : original (x1 60 and x4) : anything in 0x023DB000-0x023DBFFF written/read by the game, or not zero, in 25 s with taps"""
import sys; from play import *
T=[(.6+.7*i,((170,58),(128,40),(100,50),(128,176),(156,50),(128,88),(128,164),(30,180))[i%8],.12) for i in range(40)]
for s in sys.argv[1:]:
    m=M(1,4,None if s=='-' else s,'vx.txt'); a=0x3db000
    z=bytes(m.ram[a:a+0x1000]); own={i for i in range(0x1000) if z[i]}
    mem_on(0x23db000,0x23dc000); L.wm_evclr(); W={}
    def cb(m,t):
        for x in m.events():
            q=int(x['addr'])
            if q: W[hex(q),hex(x['pc'])]=W.get((hex(q),hex(x['pc'])),0)+1
    run(m,T if s!='-' else [(3+.9*i,(128,176),.12) for i in range(60)],25 if s!='-' else 60,cb); mem_off()
    y=bytes(m.ram[a:a+0x1000]); nz=[i for i in range(0x1000) if y[i]]
    print(s,"touches",len(W),list(W.items())[:4],'nonzero',len(nz),[hex(i) for i in nz[:4]])
