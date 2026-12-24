# pc.py: every particle in every picture: original (O), real (R) and half-way (H) of the 120 version
import threading; from pg import *; from path import rec
PS=(0x217B024,0x217B02C,0x217B01C)
def pools(c):
    textures(c); m=np.fromfile(f"{S}pt_{c}_000.1.ram","u1"); W=lambda a:int(np.frombuffer(m[a&0x3FFFFF:][:4].tobytes(),"<u4")[0]); r=[]
    for s in PS:
        q=W(s)
        if not q: continue
        E=set();Q=set()
        for L in(4,0x10):
            e=W(q+L)
            while e:
                E.add(e)
                for k in(8,0x14):
                    p=W(e+k)
                    while p: Q.add(p);p=W(p)
                e=W(e)
        p=W(q+0x1C)
        while p: Q.add(p);p=W(p)
        r.append((q,min(E),max(E)+0x9C,min(Q),max(Q)+0x44,W(q+0x2C)))
    return r
def run(c,tag,v,a,b,codes=None):
    P0=pools(c); f=f"{S}pc_{os.getpid()}_{threading.get_ident()}_{c}{tag}_{v.replace(' ','')}_{os.path.basename(codes or 'x')}"
    rg=[(q,0x4C) for q,*_ in P0]+[(x,y-x) for _,x,y,_,_,_ in P0]+[(x,y-x) for _,_,_,x,y,_ in P0]
    host(v,b+.05,"--state-in",state(name_(c)),"--keysfile",f"{S}keys_{c}{tag}.txt","--geom",f"{a}:{b}","--geomout",f+".g","--log",f+".l","--ranges","*217AA34+4:4,"+",".join(f"{x:x}:{n:x}" for x,n in rg),binary=GH,codes=codes,env={**ENV,"GEOMC":"1"})
    d=open(f+".g","rb").read(); os.remove(f+".g"); o=0; g={}
    while o<len(d):
        t,s,n=np.frombuffer(d,"<f8",3,o); o+=24; n=int(n); g[round(float(t),5)]=(int(s),np.frombuffer(d,P2,n,o)); o+=n*P2.itemsize
    r=rec(f+".l",[4]+[n for _,n in rg]); os.remove(f+".l"); out=[]
    T=textures(c); PG=np.array(list(T))
    for x in r:
        t=round(float(x["t"]),5)
        if t not in g: continue
        B=[(a_,x[f"r{i+1}"].tobytes()) for i,(a_,n) in enumerate(rg)]
        def W(p,F=np.dtype("<u4")):
            for a_,m in B:
                if a_<=p<a_+len(m): return int(np.frombuffer(m,"<i4",1,p-a_)[0])
            return 0
        L=[]
        for k,(q,*_ ) in enumerate(P0):
            e=W(q+4); fwd=1
            es=[]
            while e: es.append(e); e=W(e)
            if W(q+0x38)>>24&1: es=es[::-1]
            for e in es:
                for ch in(8,0x14):
                    p=W(e+ch)
                    while p:
                        z=W(p+0x2C); L.append(dict(a=p,k=k,e=e,ch=ch,life=W(p+0x24)&0xffff,age=W(p+0x24)>>16&0xffff,tx=z&255,al=(z>>21&31),pid=z>>26&63,pos=np.array([W(p+8+4*i) for i in range(3)])/4096,ba=np.array([W(p+0x38+4*i) for i in range(3)])/4096,ep=np.array([W(e+0x28+4*i) for i in range(3)])/4096,um=W(e+0x80)>>16&7,siz=W(p+0x30)/4096,res=W(e+0x20))); p=W(p)
        s,p=g[t]; m=np.isin(p["tex"],PG); out.append((t,s,p,p[m],L))
    return out,T
