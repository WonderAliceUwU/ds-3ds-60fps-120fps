import sys; sys.path.insert(0,'out'); from io_ import *
import struct,zlib,capstone
NT={0:1,1:4,2:16,3:64}
TS=[ (8,8),(16,16),(32,32),(64,64),(16,8),(32,8),(32,16),(64,32),(8,16),(8,32),(16,32),(32,64)]
def frames(tag,st,keys,t,secs):
    h.host(tag,secs,'--state-in',h.state(st),*(['--keys',keys] if keys else []),'--dump',t,codes='out/new.txt',arm9='0')
    f=glob.glob(f'{h.OUT}/{tag}_*.ram')[0]; M=open(f,'rb').read()[:0x400000]; os.remove(f); return M
W=lambda M,a:struct.unpack_from('<I',M,a-0x2000000)[0]
seen=set()
for tag,st,k,t,s in (('a1','slots','','3',3.2),('a2','levels','','1',1.2),('a3','suburb','1:8:.15','3',3.2)):
    M=frames(tag,st,k,t,s); open(f'out/{tag}.bin','wb').write(M)
    c=W(M,0x20A3064); n=W(M,0x20A3060); print('##',tag,n)
    for i in range(n):
        o=W(M,c+64*i)
        if not 0x2156000<o<0x23c0000 or W(M,o)!=0x20f8e84: continue
        a=W(M,o+0x14)
        if a in seen: continue
        seen.add(a); st_=W(M,a); base=W(M,st_+4); sq=W(M,a+4); hd=[hex(W(M,a+4*q)) for q in range(6)]
        # length unknown: until next anim's seq
        nx=[W(M,a+24*j+4) for j in range(-6,7) if j and 0<W(M,a+24*j+4)-sq<4000]; L=min([(x-sq)//2 for x in nx]+[80])
        idx=struct.unpack_from(f'<{L}H',M,sq-0x2000000); out=[]
        for q in idx:
            p=base+q*0x2c
            if not 0x2100000<p<0x23c0000: break
            x,y,w,hh=struct.unpack_from('<hhhh',M,p+8-0x2000000); np_=M[p+16-0x2000000]; pp=W(M,p); td=W(M,p+4)
            P=[struct.unpack_from('<hhBB',M,pp-0x2000000+6*j) for j in range(np_)] if pp else []
            out.append((q,x,y,w,hh,np_,hex(td)))
        print(hex(o),'idx',W(M,o+0x18),'mode',W(M,o+0x28),hd,L); print('  ',out[:14])
