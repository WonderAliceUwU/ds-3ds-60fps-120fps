# jn.py RAM RES [f0 f1] : translation/scale tracks of a JNT0 animation, only nodes with big jumps (all=1)
import struct,sys
d=open(sys.argv[1],'rb').read(); r=int(sys.argv[2],16)&0x3fffff
u=lambda a:struct.unpack_from('<I',d,a)[0]; h=lambda a:struct.unpack_from('<h',d,a)[0]
def res(r):
    nf,nn=struct.unpack_from('<HH',d,r+4); out={}
    for n in range(nn):
        p=r+struct.unpack_from('<H',d,r+0x14+2*n)[0]; t=u(p); p+=4; T={}
        def track(p,two):
            i,o=u(p),u(p+4); st=[1,2,4,4][i>>30]; li=(i>>16)&0x1fff; sz=2 if i&0x20000000 else 4; v=[]
            for f in range(nf):
                if f>li and st>1: k=li//st+(f-li)
                else: k=f//st
                a=r+o+k*sz*(2 if two else 1); v.append((h(a) if sz==2 else struct.unpack_from('<i',d,a)[0])/4096)
            return v,st
        if t&1: continue
        if not t&6:
            for k,b in(('tx',8),('ty',16),('tz',32)):
                if t&b: p+=4
                else: T[k]=track(p,0); p+=8
        if not t&0xC0:
            if t&0x100: p+=4
            else: T['rot']=(None,u(p),u(p+4)); p+=8
        if not t&0x600:
            for k,b in(('sx',0x800),('sy',0x1000),('sz',0x2000)):
                if t&b: p+=8
                else: T[k]=track(p,1); p+=8
        out[n]=(t,T)
    return nf,out
if __name__=='__main__':
    nf,o=res(r); print('frames',nf)
    for n,(t,T) in o.items():
        for k,v in T.items():
            if v[0] is None: continue
            v,st=v; j=max(abs(a-b) for a,b in zip(v,v[1:]+v[:1]))
            if j>.3: print(n,'%X'%t,k,'step',st,'jump %.2f'%j,' '.join('%.2f'%x for x in v))
