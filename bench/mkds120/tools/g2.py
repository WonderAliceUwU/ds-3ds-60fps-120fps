# geometry in the order the game sends it, with texture coordinates (glhost, GEOMC)
import sys,os,subprocess; sys.path.insert(0,"games/mkds120/notes")
import numpy as np, scenes as s
S='<temp>/'
os.environ['HOST']=s.HOST='out/wm120/glhost'
P=np.dtype([("tex","<u4"),("pal","<u4"),("attr","<u4"),("nv","<u4"),("x","<f4"),("y","<f4"),("w","<f4"),("v","<f4",4),("c","<i4",3),("s","<i4"),("t","<i4"),("v2","<i4",2),("w0","<i4")])
def geom(st,ver,k,a,b,x9=4):
    f=f"{S}gm_{os.getpid()}_{st}_{ver}.raw"
    v={'orig':'original','old':'120','new':'120'}[ver]
    s.host(v,b+.05,"--state-in",f"out/mkds120/st/{st}.mln","--geom",f"{a}:{b}","--geomout",f,k=k,codes=S+'old.txt' if ver=='old' else None,env={"GEOMC":"1"})
    d=open(f,"rb").read(); os.remove(f); o=0; r=[]
    while o<len(d):
        t,q,n=np.frombuffer(d,"<f8",3,o); o+=24; n=int(n); r.append((t,int(q),np.frombuffer(d,P,n,o))); o+=n*P.itemsize
    return r
DR="0 A 60, 7 R+RIGHT 1.3, 8.6 LEFT .5, 9.4 R+LEFT 1.3, 11 RIGHT .6, 12 R+RIGHT 1.2, 13.5 LEFT .8, 14.8 R+LEFT 1.5, 17 RIGHT .4, 18 LEFT .4, 19 RIGHT .3"
if __name__=='__main__':
    st,ver=sys.argv[1:3]; r=geom(st,ver,DR,6,21); G={}
    off={0:[],1:[]}
    for i in range(1,len(r)-1):
        A,M,N=(r[k][2] for k in(i-1,i,i+1)); p=0 if r[i-1][1]!=r[i][1] else 1
        for tx in np.unique(M["tex"]):
            a,h,z=(x[x["tex"]==tx] for x in(A,M,N))
            if not(len(a)==len(h)==len(z)) or (a["nv"]!=h["nv"]).any() or (z["nv"]!=h["nv"]).any(): continue
            e=np.hypot(h["x"]-(a["x"]+z["x"])/2,h["y"]-(a["y"]+z["y"])/2); mv=np.hypot(z["x"]-a["x"],z["y"]-a["y"])
            ds=lambda u:(z[u]-a[u]); hs=h["s"]-a["s"]; ht=h["t"]-a["t"]
            G.setdefault((p,int(tx)),[]).append((e.mean(),mv.mean(),len(h),h["w"].mean(),np.median(ds("s")),np.median(hs),np.median(ds("t")),np.median(ht)))
    import pickle; pickle.dump(G,open(f"{S}g2_{st}_{ver}.pk","wb"))
    print(st,ver,len(r))
