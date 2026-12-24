"""low.py: windows of 0.5 s where the original moves and the new one does not draw more"""
import sys; from wm import *; from m3 import run
R=[('main',"{.3:('UP',.1),.9:('A',.1),3.6:('DOWN',.1),4.3:('A',.1),6:('B',.1)}",8),
('main',"{.3:('RIGHT',.1),.9:('A',.1),5:('RIGHT',.1),5.6:('RIGHT',.1),6.3:('A',.1)}",8),
('main',"{.3:('RIGHT',.1),.8:('DOWN',.1),1.4:('A',.1),6.4:('A',.1),8:('DOWN',.1)}",10),
('main',"{.3:('RIGHT',.1),.9:('UP',.1),1.4:('A',.1),6:('DOWN',.1),6.6:('A',.1)}",9),
('extras',"{.3:('RIGHT',.1),.9:('A',.1),3.5:('RIGHT',.1),4.2:('A',.1)}",7),
('extras',"{.3:('RIGHT',.1),.7:('UP',.1),1.2:('A',.1),4:('RIGHT',.1),4.6:('A',.1)}",7),
('extras',"{.3:('A',.1),3:('RIGHT',.1),3.6:('A',.1)}",7),
('mini',"{.3:('RIGHT',.1),.8:('A',.1),3:('A',.1)}",7),
('title',"{.3:('A',.1),2:('A',.1),4:('A',.1),6:('A',.1)}",9),
('menu',"{.3:('A',.1),2:('RIGHT',.1),3:('A',.1)}",7),
('win',"{1:('A',.1),3:('A',.1),5:('A',.1)}",8)]
i=int(sys.argv[1]); st,k,s=R[i]; ks=eval(k)
a=run(st,None,ks,s); b=run(st,'new.txt',ks,s); print(i,st,k)
for j,n in((1,'up '),(2,'low')):
    f=lambda a:[2*int((a[(a[:,0]>=t)&(a[:,0]<t+.5),j]>0).sum()) for t in np.arange(0,s,.5)]
    print('  ',n,' '.join('%d/%d'%x for x in zip(f(a),f(b))))
# where it was at each second, new
m=M(0,4,st,'new.txt'); ims=[]; t0=1
while m.t<s:
    q=0
    for t,(key,d) in ks.items():
        if t<=m.t<t+d: q=key
    m.f(q)
    if m.t>=t0: ims.append(m.scr()); t0+=1
sheet(ims,S+'/o/low%d.png'%i,len(ims))
