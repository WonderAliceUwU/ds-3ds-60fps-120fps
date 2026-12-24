# original from power-on: what draws 3D, by time, and how often pictures change
from ab import *
import collections
m=M(1,4); m.f(n=440); exec_on(0x02047964,0x02047a60); 
for w in range(28):
    ch=[0,0]; p=m.scr(); ims=None; 
    for i in range(120):
        m.f(); q=m.scr(); ch[0]+=(p[0]!=q[0]).any(); ch[1]+=(p[1]!=q[1]).any(); p=q
    c=collections.Counter((hex(int(e['pc']))[-4:],hex(int(e['lr']))) for e in m.events())
    print(w,440+120*(w+1),"changes",ch,c.most_common(5))
