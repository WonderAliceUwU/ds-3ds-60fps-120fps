import sys; from wm import *
st,secs=sys.argv[1],float(sys.argv[2]); res=[]
for c in (None,'new.txt'):
    m=M(0 if c else 1,4 if c else 1,st,c); p=m.scr(); ims=[];t0=2;row=[];n=[0,0];hz=0;f=0
    while m.t<secs:
        m.f(0); q=m.scr(); n=[n[i]+int((q[i]!=p[i]).any()) for i in (0,1)]; p=q; f+=1; hz+=m.now==2
        if m.t>=t0: ims.append(q); row.append('%d/%d%s'%(n[0]//2,n[1]//2,'h' if hz>f/2 else '')); n=[0,0];hz=f=0; t0+=2
    print(c,' '.join(row)); res.append(ims)
k=min(map(len,res)); sheet(res[0][:k]+res[1][:k],S+'/o/idle_%s.png'%st,k)
from PIL import Image; q=Image.open(S+'/o/idle_%s.png'%st); q.resize((q.width*3//10,q.height*3//10)).save(S+'/o/idle_%s.png'%st)
