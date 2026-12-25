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
R=d; buf=bytearray()
for m in re.finditer(b'BTA0',R):
    q=m.start()
    if R[q-5]==0x10:
        try: buf+=lz(R,q-5)
        except IndexError: pass
    elif R[q+4:q+6]==b'\xff\xfe': buf+=R[q:q+int.from_bytes(R[q+8:q+12],'little')]
    buf+=bytes(-len(buf)%4)
d=bytes(buf)
def track(r,f,v,nf,neutral=0):
    if f&0x20000000: return [struct.unpack('<i',struct.pack('<I',v))[0]]*nf
    st=[1,2,4,4][f>>30]; last=f&0xffff; o=[]
    g=(lambda k:struct.unpack_from('<h',d,r+v+2*k)[0]) if f&0x10000000 else (lambda k:struct.unpack_from('<i',d,r+v+4*k)[0])
    for n in range(nf):
        if st==1: o.append(g(n))
        elif n>last: o.append(g(last//st+(n-last)))
        else: a,b=g(n//st),g(n//st+(1 if n%st else 0)); o.append((a*(st-n%st)+b*(n%st))//st)
    return o
C=Counter();dl=Counter();wr=Counter();sc=Counter();rt=Counter();fl=Counter();nfs=Counter();big=[];seen=set()
for m in re.finditer(b'M\0AT',d):
    r=m.start(); nf,flag,mode=struct.unpack_from('<HBB',d,r+4)
    if b'SRT0' not in d[max(0,r-0x100):r]: continue
    n=d[r+9]; oe=struct.unpack_from('<H',d,r+14)[0]; us=struct.unpack_from('<H',d,r+8+oe)[0]
    if us!=0x28: C['odd']+=1; continue
    C['files']+=1; fl[flag]+=1; nfs[nf]+=1
    for e in range(n):
        p=r+8+oe+4+e*us; P=struct.unpack_from('<10I',d,p)
        try: T=[track(r,P[6],P[7],nf),track(r,P[8],P[9],nf)]; Z=[track(r,P[0],P[1],nf),track(r,P[2],P[3],nf)]
        except struct.error: C['bad']+=1; continue
        rt['const' if P[4]&0x20000000 else 'turns']+=1
        for t in T:
            for a,b in zip(t,t[1:]):
                if a!=b: dl[round(abs(a-b)/4096,1)]+=1
                if abs(a-b)>1200: big.append((round((b-a)/4096,3),hex(r),nf))
            if len(set(t))>1: wr[round((t[0]-t[-1])/4096,2)]+=1; C['moving tracks']+=1
        for t in Z:
            for a,b in zip(t,t[1:]):
                if a!=b: sc[round(abs(a-b)/4096,1)]+=1
print(C,'flags',fl,'len',nfs.most_common(12));print('move per frame',sorted(dl.items()));print('last->first',sorted(wr.items()));print('scale',sorted(sc.items()),'rot',rt);print(len(big),big[:16])
print('--- jumps alone vs part of a movement, by size; and tracks with jumps alone')
H={};tr={}
seen=set()
for m in re.finditer(b'M\0AT',d):
    r=m.start(); nf,flag,mode=struct.unpack_from('<HBB',d,r+4)
    if b'SRT0' not in d[max(0,r-0x100):r]: continue
    oe=struct.unpack_from('<H',d,r+14)[0]
    if struct.unpack_from('<H',d,r+8+oe)[0]!=0x28: continue
    for e in range(d[r+9]):
        p=r+8+oe+4+e*0x28; P=struct.unpack_from('<10I',d,p)
        for nm,i in(('s',6),('t',8),('sc',0),('sc',2)):
            t=track(r,P[i],P[i+1],nf); D=[b-a for a,b in zip(t,t[1:])]
            key=(nm,tuple(t))
            if key in seen or not any(D): continue
            seen.add(key)
            for k,x in enumerate(D):
                if not x: continue
                nb=max([abs(y) for y in D[max(0,k-1):k]+D[k+1:k+2]]+[0]); b=next(q for q in(.02,.05,.1,.15,.25,.5,1,9e9) if abs(x)/4096<=q)
                g=H.setdefault((nm[0:2],b),[0,0]); al=nb<abs(x)*.25; g[0 if al else 1]+=1
                if al and abs(x)>200: tr.setdefault((nm,nf,hex(r)),[]).append((k,round(x/4096,2)))
for k in sorted(H): print(k,H[k])
for k,v in list(tr.items())[:30]: print(k,v[:6])
