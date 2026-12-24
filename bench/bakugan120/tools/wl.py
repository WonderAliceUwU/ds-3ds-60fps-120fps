from wm import *
import sys,zlib
F=int(open('wmflag').read(),16); m=M(0,0,'h_t2',CODES); m.f(n=200); st=[0]
@C.CFUNCTYPE(None,C.c_uint32,P)
def cb(pc,r): st[0]+=1
exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P))
for v in(0,1,1,0,0):
    m.ram[(F-0x2000000):(F-0x2000000)+2]=np.frombuffer(bytes([v,0]),'u1'); T=0; n=0; s=st[0]; p=0; d=0
    while T<1: m.f(); T+=1/60/m.now; n+=1; h=zlib.crc32(m.scr().tobytes()); d+=h!=p; p=h
    print('wireless',v,'refreshes',n,'steps',st[0]-s,'different',d,'HZ',fld(m,'HZ'),'reg',m.r(0x04FFFA80))
