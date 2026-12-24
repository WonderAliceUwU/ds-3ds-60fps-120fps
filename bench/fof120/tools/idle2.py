import sys; from wm import *
st,ks,secs,out=sys.argv[1],eval(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; res=[]
for c in (None,'new.txt'):
    m=M(0 if c else 1,4 if c else 1,st,c); p=m.scr(); ims=[];t0=1;row=[];n=[0,0];hz=0;f=0
    while m.t<secs:
        k=0
        for t,(key,d) in ks.items():
            if t<=m.t<t+d: k=key
        m.f(k); q=m.scr(); n=[n[i]+int((q[i]!=p[i]).any()) for i in (0,1)]; p=q; f+=1; hz+=m.now==2
        if m.t>=t0: ims.append(q); row.append('%d/%d%s'%(n[0],n[1],'h' if hz>f/2 else '')); n=[0,0];hz=f=0; t0+=1
    print(c,' '.join(row)); res.append(ims)
k=min(map(len,res)); sheet(res[0][:k]+res[1][:k],S+'/o/'+out,k)
from PIL import Image; q=Image.open(S+'/o/'+out); q.resize((q.width*3//10,q.height*3//10)).save(S+'/o/'+out)
