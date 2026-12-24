from half import *
def tri(s,sc,j,q):
    m=M(2,4,s,C_); m.f(0,None,4); p=[]
    for ks,t in seq(s,sc):
        for i in range(2):
            m.f(ks,t); p.append(m.scr())
            if len(p)>j+1: return [p[j-1],p[j],p[j+1]],q
Q="_*10 UP*30 UP+B*8 A*6 _*10 Y*6 UP+RIGHT*20 X*8 LEFT*20 START*4 _*30 START*4 _*20"
A6="_*10 DOWN*6 _*20 DOWN*6 _*20 A*4 _*60"
T=[('t2',"_*10 A*4 _*50",55,0),('t14',"LEFT*60 START*4 _*50",131,0),('lv',Q,169,0),('a6',A6,131,1),('a6',A6,230,0),('y103',"_*150",69,1)]
out=[]
for a in T:
    r,q=tri(*a); f=(r[0][q]==r[2][q])&(r[1][q]!=r[0][q]); out+=[np.stack([x[q],x[q]]) for x in r]; z=r[1][q].copy(); z[f]=0xff00ff; out.append(np.stack([z,z]))
from PIL import Image
W=Image.new('RGB',(258*8,194*3))
for i,a in enumerate(out):
    a=a[0]; W.paste(Image.fromarray(np.stack([a>>16&255,a>>8&255,a&255],-1).astype("u1")),(i%8*258,i//8*194))
W.save('o/trio.png')
