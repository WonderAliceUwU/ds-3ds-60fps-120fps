from wm import *
import sys,zlib
def rate(m,t=2):
    T=0;d=0;p=0
    while T<t: m.f(); T+=1/60/m.now; h=zlib.crc32(m.scr()[0].tobytes()); d+=h!=p; p=h
    return round(d/t),m.now
m=M(0,0,'h_t2',CODES); m.f(n=300); m.save('rs120'); print('before',rate(m)); n=M(0,0,'rs120',CODES); print('loaded in a new session',rate(n))
# memory of the caves full of rubbish, state from before the codes
m=M(0,0,'throw'); R=np.random.RandomState(3); a=m.ram[0x37EA60:0x396A60]; a[:]=R.randint(0,256,a.size,dtype='u1'); m.codes(CODES); 
for i in range(1500): m.f(1 if i%60<8 else 0)
print('old state, rubbish: runs, now',m.now,fld(m,'HZ'))
