# geom.py: polygons of every picture, by the geometry engine
import sys,os,numpy as np
sys.path.insert(0,"games/mkds120/notes"); from scenes import *
S="<temp>"; GH=S+"geo/bf/host"; ENV={"NULL3D":"1","LLVM_PROFILE_FILE":"/dev/null"}
P=np.dtype([("tex","<u4"),("pal","<u4"),("attr","<u4"),("nv","<u4"),("x","<f4"),("y","<f4"),("w","<f4"),("x0","<f4"),("y0","<f4"),("x1","<f4"),("y1","<f4")])
def geom(tag,st,kf,v,a,b,codes=None,extra=()):
    f=f"{S}gm_{os.getpid()}_{tag}_{v.replace(' ','').replace(',','')}.raw"
    host(v,b+.05,"--state-in",st,"--keysfile",kf,"--geom",f"{a}:{b}","--geomout",f,*extra,binary=GH,codes=codes,env=ENV)
    d=open(f,"rb").read(); os.remove(f); o=0; r=[]
    while o<len(d):
        t,s,n=np.frombuffer(d,"<f8",3,o); o+=24; n=int(n); r.append((t,int(s),np.frombuffer(d,P,n,o))); o+=n*P.itemsize
    return r
