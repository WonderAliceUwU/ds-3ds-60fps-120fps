import sys; sys.path.insert(0,'out'); from io_ import *
ts=np.arange(3,3.12,1/119.6)
h.host('rc',3.3,'--state-in',h.state('slots'),'--dump',','.join(f'{t:.4f}' for t in ts),codes='out/new.txt',arm9='0')
for f in sorted(glob.glob(f'{h.OUT}/rc_*.ram')):
    m=np.fromfile(f,'<i4')[:0x100000]; w=lambda a:int(m[(a-0x2000000)//4]); D=0x20A3000
    n=w(D+0x60); c=w(D+0x64); print(f[-12:-4],'steps',w(D+0x70),'n',n,'on',w(D+0x6c),'cnt',w(0x213d498),w(0x213d8a4),end=' ')
    for i in range(min(n,40)):
        r=m[(c+64*i-0x2000000)//4:][:16]
        print((hex(int(r[0])&0xffffffff),*(int(r[j]) for j in (2,3,6,7)),int(r[12])&255,int(r[12])>>8&255),end=' ')
    print(); os.remove(f)
