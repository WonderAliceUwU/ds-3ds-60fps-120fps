from wm import *
D=0x20e3800; O=D+0x680; m=M(0,4,'main','new.txt'); last=None; F=[]
while m.t<5:
    m.f('A' if .3<=m.t<.4 else 0)
    for g in (0,1):
        b=O+g*0xa00; c=m.r(b); nw=m.r(b+4)
        for i in range(min(c,32)):
            w,s,tk=[m.r(b+0x10+12*i+4*j) for j in range(3)]
            if s>>16 and (g,i,s,w)!=last:
                last=(g,i,s,w); sh=np.frombuffer(bytes(m.ram[m.r(b+12)-0x2000000:][:0x400]),'<u2').reshape(128,4)[w&255]
                print('%.3f'%m.t,'screen',g,'entry',w&255,'n',w>>8,'step',hex(s),'nodes',m.r(b+8),'oam',int(sh[1])&511,int(sh[0])&255); F.append(m.scr())
sheet(F[:10],S+'/o/diag.png',10)
from PIL import Image; q=Image.open(S+'/o/diag.png'); q.resize((q.width//2,q.height//2)).save(S+'/o/diag.png')
