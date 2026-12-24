from wm import *
import sys
m=M(1,1); m.load(sys.argv[1]); m.f(sys.argv[2],n=30)
A=[0x0204027c,0x02023210,0x02040a74,0x02040ce4,0x0200a50c,0x02023938,0x020408b8,0x020232b0,0x020180b0,0x0204b6dc,0x02040980,0x020235c8,0x01ffab54,0x01ffab14,0x0201811c,0x0200d12c,0x02013460,0x020409bc,0x02011b34,0x020e5ddc,0x0202d194,0x0200f640,0x0204a054,0x020e3758,0x020e240a]
exec_on(*A); m.f(sys.argv[2],n=2); e=m.events(); last=None;n=0
for x in e:
    if x['pc']==0x2040a74: n+=1
    if n==1:
        kk=(hex(x['pc']),hex(x['lr'])); 
        if kk!=last: print(x['line'],*kk,hex(x['r0'])); last=kk
