from wm import *
import zlib,sys
def rate(m,n=120):
    p=0;c=[0];k_=0
    @C.CFUNCTYPE(None,C.c_uint32,P)
    def cb(pc,r): c[0]+=1
    exec_off(); exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P)); hz=[]
    for i in range(n):
        m.f(); h=zlib.crc32(m.scr()[0].tobytes()); k_+=h!=p; p=h; hz.append(m.now)
    t=sum(1/60/h for h in hz); L.wm_cb(None); return 'now %d steps/s %.0f pictures/s %.0f'%(m.now,c[0]/t,k_/t)
q=sys.argv[1]
if q=='a':
    for r,a in((1,1),(1,2),(2,1),(2,2),(2,4)): m=M(r,a,'h_t2',CODES); m.f(n=40); print('display',r,'ARM9 x%d'%a,rate(m))
else:
    m=M(0,0,'h_t2',CODES); m.f(n=60); m.save('c_mid'); m=M(0,0,None,CODES); m.load('c_mid'); print('state saved at 120, loaded in a new session:',rate(m))
    m=M(0,0,'throw',CODES); print('state from before the codes:',rate(m), 'arena %08X'%m.r(0x023FFDA0))
    for i in range(16): m.f(0,(128,165-i*8))
    ok=False
    for s in range(40):
        m.f(n=60)
        if m.r(0x023FFDA0)==0x237ea60: ok=True;break
    m.f(n=600); print('  after the next scene (%d s):'%s,ok,rate(m))
