import re,struct
from collections import Counter
d=open('roms/Sonic Chronicles - The Dark Brotherhood.nds','rb').read()
def lz(d,p):
    n=int.from_bytes(d[p+1:p+4],'little'); p+=4; o=bytearray()
    while len(o)<n:
        f=d[p]; p+=1
        for b in range(8):
            if len(o)>=n: break
            if f<<b&0x80:
                x=d[p]<<8|d[p+1]; p+=2; q=(x&0xfff)+1
                for _ in range((x>>12)+3): o.append(o[-q])
            else: o.append(d[p]); p+=1
    return bytes(o)
R=d
i=0;C=Counter();rot=Counter();pos=Counter();sc=Counter();dur=Counter();ty=Counter();mv=set();allf=set();ro=[]
for m in re.finditer(b'RNAN',R):
    rb=m.start(); d=lz(R,rb-5); b=0
    if d[b+4:b+6]!=b'\xff\xfe': continue
    k=b+16; assert d[k:k+4]==b'KNBA'
    ns,nf=struct.unpack_from('<HH',d,k+8); os_,of,oc=struct.unpack_from('<III',d,k+12); base=k+8
    for s in range(ns):
        n,lp,t,mode,o=struct.unpack_from('<HHIII',d,base+os_+16*s); e=t&0xffff; ty[(e,t>>16,mode)]+=1
        F=[]
        for f in range(n):
            co,du,_=struct.unpack_from('<IHH',d,base+of+o+8*f); dur[du]+=1; p=base+oc+co
            if e==0: F.append((struct.unpack_from('<H',d,p)[0],0,4096,4096,0,0))
            elif e==1: x=struct.unpack_from('<HHiihh',d,p); F.append(x)
            else: x=struct.unpack_from('<HHhh',d,p); F.append((x[0],0,4096,4096,x[2],x[3]))
        for a,c in zip(F,F[1:]+(F[lp:lp+1] if mode==2 else [])):
            if a[0]!=c[0]: C['other cell']+=1; continue
            q=False
            r=(c[1]-a[1]+0x8000)%0x10000-0x8000
            if r: rot[round(r*360/65536)]+=1; q=True
            if a[2:4]!=c[2:4]: sc[round(max(abs(a[2]-c[2]),abs(a[3]-c[3]))/4096,2)]+=1; q=True
            if a[4:]!=c[4:]: pos[max(abs(a[4]-c[4]),abs(a[5]-c[5]))]+=1; q=True
            C['moves' if q else 'same']+=1
            if q: mv.add((hex(rb),s))
print('types (element,kind,playmode)',ty);print(C);print('rot',rot);print('scale',sorted(sc.items()));print('pos',sorted(pos.items()));print('durations',dur.most_common(12));print(len(mv),'sequences with movement of',sum(ty.values()),sorted(mv)[:20])
