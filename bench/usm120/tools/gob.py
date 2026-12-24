import sys,struct,zlib; sys.path.insert(0,'out'); from fs import R,files
from collections import Counter
a,b=files['vvobj2/generated/gob/main.gfc']; G=R[a:b]; a,b=files['vvobj2/generated/gob/main.gob']; D=R[a:b]
print([hex(x) for x in struct.unpack_from('>8I',G,0)]); m,ds,nb,nf=struct.unpack_from('>4I',G,0); print(nb,nf,len(D),len(G))
p=16; B=[struct.unpack_from('>4I',G,p+16*i) for i in range(nb)]; print(B[:4],Counter(chr(x[3]&255) for x in B))
p+=16*nb; print(len(G)-p,nb*4+nf*12); p+=4*nb if (len(G)-p)>=nb*4+nf*12 else 0
F=[struct.unpack_from('>3I',G,p+12*i) for i in range(nf)]; print(F[:4])
import os
out={}; 
for crc,size,blk in F:
    s=b''; 
    if size==0: continue
    while blk!=0x7fff and len(s)<size+1 and blk<nb:
        sz,of,nx,t=B[blk]; d=D[of:of+sz]; t=t>>24
        s+= zlib.decompressobj(-15).decompress(d[2:]) if t==0x7a else d
        blk=nx
    out[crc]=s
    if len(s)!=size: print('size?',hex(crc),len(s),size)
print(Counter(chr(x[3]>>24) for x in B), len(out), sum(map(len,out.values())))
import pickle; pickle.dump(out,open('out/gob.pkl','wb'))
M=open('out/a1.bin','rb').read()
k=M[0x21bcc8c+0x4000-0x2000000:][:64]; k2=M[0x222d84c-0x2000000:][:60]
for c,s in out.items():
    i=s.find(k); j=s.find(k2)
    if i>=0 or j>=0: print(hex(c),len(s),hex(i),hex(j),s[:64].hex())
