# pg.py: particle polygons of every picture
import sys,os,numpy as np
from geom import *
P2=np.dtype(P.descr+[("r","<i4"),("g","<i4"),("b","<i4"),("s","<i4"),("t","<i4"),("x2","<i4"),("y2","<i4"),("w0","<i4")])
def name_(c): return c if c in list(MODES)+["ghost","replay"] else "gp "+c
def textures(c):
    f=f"{S}pt_{c}"
    if not os.path.exists(f+"_000.1.ram"): host("original",.2,"--state-in",state(name_(c)),"--dump",".1","--out",f,binary=GH,env=ENV)
    m=np.fromfile(f+"_000.1.ram","u1"); W=lambda a:int(np.frombuffer(m[a&0x3FFFFF:][:4].tobytes(),"<u4")[0]); T={}
    for k,s in enumerate((0x217B024,0x217B02C,0x217B01C)):
        q=W(s)
        if not q: continue
        n=W(q+0x30)>>16; b=W(q+0x2C)
        for i in range(n):
            e=b+20*i; u=W(e+12)
            tp=W(e+4)>>3|(u&15)<<26|(u>>4&15)<<20|(u>>8&15)<<23|(u>>12&3)<<16|(u>>14&3)<<18|(u>>16&1)<<29|0x40000000
            T[tp]=(k,i)
    return T
def pg(c,tag,v,a,b,codes=None):
    f=f"{S}pg_{os.getpid()}_{c}{tag}_{v.replace(' ','').replace(',','')}_{os.path.basename(codes or 'x')}.raw"
    host(v,b+.05,"--state-in",state(name_(c)),"--keysfile",f"{S}keys_{c}{tag}.txt","--geom",f"{a}:{b}","--geomout",f,binary=GH,codes=codes,env={**ENV,"GEOMC":"1"})
    d=open(f,"rb").read(); os.remove(f); o=0; r=[]
    while o<len(d):
        t,s,n=np.frombuffer(d,"<f8",3,o); o+=24; n=int(n); r.append((t,int(s),np.frombuffer(d,P2,n,o))); o+=n*P2.itemsize
    return r
