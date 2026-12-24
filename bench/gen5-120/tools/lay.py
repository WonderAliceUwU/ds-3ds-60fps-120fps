from tour import *
c=S+"/%s_all.txt"%G
def go(n,i0,i1,ref,s=1):
    st,seq=SC[n]; m=M(ref,4,st,c if ref==2 else None); i=0
    for k_,t,q in seq:
        for _ in range(q):
            for h in range(ref):
                m.f(k_,t)
                if i0<=i<i1:
                    r=np.zeros(35,"<i4"); L.wm_regs2d(m.p,r.ctypes.data); r=r[17*s:17*s+17]; o=m.oam.view('<u2').reshape(2,128,4)[s]
                    v=[(j,int(x[1]&511),int(x[0]&255)) for j,x in enumerate(o) if (x[0]>>8&3)!=2]
                    print(i,h,"scr",[(int(r[5+q_])&511,int(r[9+q_])&511) for q_ in range(4)],"spr",len(v),v[:7])
            i+=1
            if i>=i1: return
if __name__=="__main__": go(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]) if len(sys.argv)>5 else 1)
