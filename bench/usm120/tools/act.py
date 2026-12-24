import sys; sys.path.insert(0,'out'); from io_ import *
import struct,random
from concurrent.futures import ThreadPoolExecutor as T
def actors(M):
    W=lambda a:struct.unpack_from('<I',M,a-0x2000000)[0] if 0x2000000<=a<0x2400000 else 0
    out=[]; rm=W(0x21475C8)
    if not 0x2000000<rm<0x2400000: return out
    dt=M[0x400000:0x404000]; R=lambda a:struct.unpack_from('<I',dt,a-0x23C0000)[0] if 0x23C0000<=a<0x23C4000 else W(a)
    ls=R(rm)
    for l in range(7):
        L=R(rm+4*0) if False else R(ls+4*l)
        n=R(L+0xC); ar=R(L+4)
        if n>300: continue
        for i in range(n):
            nd=R(ar+4*i); f=R(R(nd)+0x14)
            if f==0x1FFC9F8:
                I=R(nd+0xBC); k=R(I+0x8C); m=[struct.unpack('<i',struct.pack('<I',R(I+0x28+0x30*(1-(k&1))+4*q)))[0] for q in range(12)]
                out.append((l,hex(nd),hex(I),hex(R(I+0xCC)),m[9:12]))
    return out
def rk(seed,n,right=.8):
    r=random.Random(seed); t=.3; k=[]
    while t<n:
        d=r.uniform(.8,3); k.append(f"{t:.2f}:{'10' if r.random()<right else r.choice(['20','40','50'])}:{d:.2f}"); t+=d
    t=.5
    while t<n:
        b=r.choice(['2','2','2','1','800']); d=r.choice([.1,.1,.2,.7,1.1]) if b=='2' else .1; k.append(f'{t:.2f}:{b}:{d}'); t+=d+r.uniform(.05,.5)
    return ','.join(k)
