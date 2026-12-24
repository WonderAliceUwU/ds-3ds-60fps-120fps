from tour import *
import collections
# values given by VBlank-work callers of the setter, per scene, with overlay-relative code
def ovof(m,pc):
    b=bytes(m.ram[(pc&~1)-0x02000000-16:(pc&~1)-0x02000000+16]); r=[]
    for l in open(S+"/../%s/map.txt"%G):
        n,a=l.split()[:2]; a=int(a,16)
        if n.startswith("ov"):
            f=S+"/../%s/%s"%(G,n); o=(pc&~1)-16-a
            if 0<=o<os.path.getsize(f):
                with open(f,"rb") as h: h.seek(o); 
                h=open(f,"rb"); h.seek(o)
                if h.read(32)==b: r.append(n)
    return r
if __name__=="__main__":
  for n in sys.argv[1:]:
      st,seq=SC[n]; m=M(1,4,st); vals=collections.defaultdict(list); ov={}; step=[0]
      def cb(pc,r):
          sts=[m.sp(r[13]+4*i) for i in range(160)]
          if 0x0200523B in sts or 0x02005237 in sts:
              k_=(r[14],r[0]); vals[k_].append((step[0],r[2] if r[2]<0x80000000 else r[2]-2**32, r[1]));  ov.setdefault(r[14],ovof(m,r[14]))
      cbf=C.CFUNCTYPE(None,U,C.POINTER(U))(cb); exec_on(0x02040618); L.wm_cb(cbf)
      for k_,t,s in seq:
          for _ in range(s): m.f(k_,t); step[0]+=1
      exec_off(); print("==",n)
      for (lr,i),v in vals.items():
          print(hex(lr),ov[lr],"layer",i,"n",len(v),"distinct",len(set(x[1] for x in v)),[x[1] for x in v][::max(1,len(v)//24)][:26])
