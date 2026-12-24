# tr.py state-or-file secs keys a b : who writes the display's registers, from where
from pg import *
from collections import Counter
def trace(stn,k,a,b,v="original",codes=None):
    f=S+"tr.bin"; host(v,b+.05,"--state-in",stn if os.path.exists(stn) else state(stn),"--trace",f"{a}:{b}","--traceout",f,k=k,binary=S+"tr/b/host",codes=codes)
    r=np.fromfile(f,"<u4").reshape(-1,6); os.remove(f); return r
if __name__=="__main__":
    r=trace(sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])); n=len(np.unique(r[:,0])); C={}
    for fr,vs,a,v,pc,lr in r:
        k=a>>24; r_=hex(a) if k==4 and not 0x400<=(a&0xffff)<0x5d0 else {4:"3D",5:"pal%d"%(a>>10&1),6:"vram%x"%(a>>20&15),7:"oam%d"%(a>>10&1)}[k]
        c=C.setdefault((r_,hex(pc),hex(lr)),[0,set(),set()]); c[0]+=1; c[1].add(int(vs&0xffff)); c[2].add(int(v))
    print(n,"frames")
    for k,c in sorted(C.items(),key=lambda x:(x[0][0],-x[1][0])): print(*k,"per frame",round(c[0]/n,2),"lines",min(c[1]),max(c[1]),"values",len(c[2]),[hex(x) for x in sorted(c[2])[:3]])
