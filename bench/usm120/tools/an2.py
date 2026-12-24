import struct,sys
sys.path.insert(0,'tools'); import capstone
M=open('out/an.bin','rb').read(); W=lambda a:struct.unpack_from('<I',M,a-0x2000000)[0]
c=W(0x20A3064)
for i in range(12):
    r=c+64*i; o=W(r)
    if not 0x2156000<o<0x2400000: continue
    print(hex(o),'cnt',M[r+16-0x2000000],M[r+80-0x2000000],M[r+18-0x2000000],M[r+82-0x2000000],[hex(W(o+4*k)) for k in range(24)])
o=W(c)
vt=W(o); print('vt',[hex(W(vt+4*k)) for k in range(16)])
a=W(o+0x14); print('anim',[hex(W(a+4*k)) for k in range(12)]); fr=W(a+4); set_=W(a); print('set',[hex(W(set_+4*k)) for k in range(12)])
idx=struct.unpack_from('<24H',M,fr-0x2000000); print('seq',idx)
base=W(set_+4)
for q in sorted(set(idx))[:6]:
    p=base+q*0x2c; n=M[p+16-0x2000000]; print(q,[hex(W(p+4*k)) for k in range(11)]); pp=W(p); print([struct.unpack_from('<hhBB',M,pp-0x2000000+6*k) for k in range(min(n,14))])
