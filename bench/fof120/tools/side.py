"""side.py state codes keys from to step out : original (top) and new at the same instants"""
import sys; from wm import *
st,co=sys.argv[1:3]; ks=eval(sys.argv[3]); a,b,s=map(float,sys.argv[4:7]); L=[[],[]]
for n,c in enumerate((None,co)):
    m=M(0 if c else 1,4 if c else 1,st,c); t0=a
    while m.t<b:
        k=0
        for t,(key,d) in ks.items():
            if t<=m.t<t+d: k=key
        m.f(k)
        if m.t>=t0: L[n].append(m.scr()); t0+=s
n=min(map(len,L)); sheet(L[0][:n]+L[1][:n],S+'/o/'+sys.argv[7],n)
from PIL import Image; q=Image.open(S+'/o/'+sys.argv[7]); q.resize((q.width*2//5,q.height*2//5)).save(S+'/o/'+sys.argv[7])
