"""exact.py state seed frames [arm9] [codes]: from registers, VRAM maps, OAM and polygons at the start of each picture.
ground: points of the screen whose level tile in the half-way picture is not the one half way (0 = perfect), BG2 and BG3
sprites: those that keep still in the level (or on the screen) in both real pictures: how far from the middle in the half
3D: polygons still in the level or on the screen in both real pictures: distance from where they should be, 1/16 px"""
exec(open("sra/st.py").read())
GD="<repo>/games/sonicrushadv120/"
D=0x023B2000; import re; FL=re.search(r'FIELDS = """(.*?)"""',open(GD+"notes/build_codes.py").read(),re.S)[1].split()
FI=FL.index; s32=lambda v:v-(v>>31<<32)
def rk(r,_): return k(r.choice(["RIGHT","RIGHT","RIGHT","RIGHT+A","RIGHT+B","RIGHT+R","RIGHT+X","LEFT","LEFT+A","DOWN","UP","A",""]))
import sys,random,os,collections
def ground(m,rg,e):
    r=rg[17*e:17*e+17]; o=[]
    for b in(0,1):
        c=int(r[3+b]); base=(0x06000000,0x06200000)[e]+((c>>8)&31)*0x800+((int(r[0])>>27&7)*0x10000 if e==0 else 0)
        v=np.zeros(4096,"<u2"); L.wm_bulk(m.p,base,v.ctypes.data,4096); o.append(v.reshape(64,64))
    return o
SZ={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
def sprites(o):
    w=o.view("<u2").reshape(2,128,4); R=[]
    for e in(0,1):
        q=[]
        for a0,a1,a2,_ in w[e]:
            a0,a1,a2=int(a0),int(a1),int(a2)
            if a0>>8&3==2: continue
            y=a0&255; y-=256*(y>=192); x=a1&511; x-=512*(x>=256)
            q.append((x,y,a2&0xFFF,a0>>14,a1>>14,a2>>12))
        R.append(q)
    return R
def play(z,seed,N,a,codes,keys=None):
    m=SM(z,0,a,codes); r=random.Random(seed); o=[]
    for i in range(N):
        if keys: key=keys(i)
        elif i%40==0: key=rk(r,0)
        m.f(key); rg=np.zeros(35,"<i4"); L.wm_regs2d(m.p,rg.ctypes.data)
        po=np.zeros((2048,5),"<i4"); n=L.wm_polys(m.p,po.ctypes.data,2048)
        o.append(dict(rg=rg,g=[ground(m,rg,e) for e in(0,1)],sp=sprites(m.oam),po=po[:n].copy(),vb=m.r(0x027FFC3C),sv=m.r(D+4*FI('SV')),mix=m.r(D+4*FI('MIX')),now=m.now,d=[s32(m.r(D+4*(FI('CAMD')+i))) for i in range(4)]))
    return o
def half(d): return (d+1)>>1
def analyse(Q):
    G=[[],[]]; S_=[[],[]]; T=[[],[]]; tot=0; sk=0
    for j in range(3,len(Q)-1):
        h,a,b=Q[j],Q[j-1],Q[j+1]            # end of frame j: the half-way picture has just been put in place
        if h["now"]!=2 or a["now"]!=2 or h["vb"]!=h["sv"]-1: continue
        tot+=1
        if not h["mix"]: sk+=1; continue
        for e in (0,1):
            d=h["d"][2*e:2*e+2]; hx,hy=half(d[0]),half(d[1])
            rh,rb,ra=(q["rg"][17*e:17*e+17] for q in(h,b,a))
            if (rh[13:17]==ra[13:17]).all() and all((h['g'][e][q_]==a['g'][e][q_]).all() for q_ in(0,1)): continue   # the picture before again: this step had none in between
            if (int(rh[0])&7)==5 and (d[0] or d[1]):
                for k_ in(0,1):
                    if not int(rh[0])>>(10+k_)&1 or int(rh[3+k_])>>14!=2 : continue
                    X=np.arange(0,256,4);Y=np.arange(0,192,4); e_=0
                    def tile(q,r,x,y):
                        px=x+(int(r[13+k_])>>8); py=y+(int(r[15+k_])>>8); g=(px>=0)&(px<512); gg=(py>=0)&(py<512)
                        t=q["g"][e][k_][np.ix_((py>>3)&63,(px>>3)&63)].astype(int)*64+((py&7)[:,None]*8+(px&7)[None,:]); t[~gg,:]=-1;t[:,~g]=-1; return t
                    H=tile(h,rh,X,Y); 
                    B=tile(b,rb,X-hx,Y-hy); A=tile(a,ra,X+d[0]-hx,Y+d[1]-hy)
                    gx=(X-hx>=0)&(X-hx<256);gy=(Y-hy>=0)&(Y-hy<192); mb=gy[:,None]&gx[None,:]
                    gx=(X+d[0]-hx>=0)&(X+d[0]-hx<256);gy=(Y+d[1]-hy>=0)&(Y+d[1]-hy<192); ma=gy[:,None]&gx[None,:]
                    both=mb&ma; okreal=(A==B)&both         # the level itself did not change
                    if both.sum()<50 or okreal.sum()<both.sum()*.5: continue
                    bad=((H!=B)&(H!=A)&(ma|mb)).sum(); G[e].append((j,int(bad),int((ma|mb).sum()),tuple(d),k_,(lambda q:(int(X[q[1].min()]),int(X[q[1].max()]),int(Y[q[0].min()]),int(Y[q[0].max()])) if len(q[0]) else 0)(np.nonzero((H!=B)&(H!=A)&(ma|mb))),int(rh[13+k_])>>8,int(rb[13+k_])>>8))
            # sprites: same picture and size in both real ones, unique, moved exactly as the level or not at all
            cn=[collections.defaultdict(list) for _ in range(3)]
            for c,q in zip(cn,(a,h,b)):
                for x,y,*t in q["sp"][e]: c[tuple(t)].append((x,y))
            for t in cn[2]:
                if len(cn[0][t])==len(cn[1][t])==len(cn[2][t])==1:
                    (ax,ay),(x,y),(bx,by)=cn[0][t][0],cn[1][t][0],cn[2][t][0]; mv=(bx-ax,by-ay)
                    if max(map(abs,mv))>64: continue
                    if mv==(-d[0],-d[1]): w=(bx+hx,by+hy); kind="level"
                    elif mv==(0,0): w=(bx,by); kind="screen"
                    else: w=((ax+bx)/2,(ay+by)/2); kind="own"
                    er=max(abs(x-w[0]),abs(y-w[1])); S_[e].append((j,kind,er,mv,tuple(d),t))
        # 3D: polygons one to one
        if len(a["po"])==len(b["po"])==len(h["po"]) and len(b["po"]):
            pa,ph,pb=(q["po"][:,:].copy() for q in(a,h,b)); same=(pa[:,:3]==pb[:,:3]).all(1)&(pa[:,:3]==ph[:,:3]).all(1)
            e=0 if h["rg"][0]>>3&1 else 0; d=h["d"][0:2]; sc=256
            mv=(pb[:,3:]-pa[:,3:])/sc; er=(ph[:,3:]-(pa[:,3:]+pb[:,3:])/2)/sc
            for i in np.nonzero(same)[0]:
                if np.abs(mv[i]).max()<64: T[0].append((j,float(np.abs(er[i]).max()),tuple(mv[i].round(2)),tuple(d),tuple(er[i].round(2)),int(i)))
    return G,S_,T,tot,sk
if __name__=="__main__":
    z,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a=int(sys.argv[4]) if len(sys.argv)>4 else 4
    c=sys.argv[5] if len(sys.argv)>5 else GD+"codes.txt"
    G,S_,T,tot,sk=analyse(play(z,seed,N,a,c)); t=[f"halves {tot} not mixed {sk}"]
    for e in(0,1):
        if G[e]: t.append(f"ground{e}: {len(G[e])} bad {sum(x[1]>0 for x in G[e])*100//len(G[e])}%")
    for kd,lim in(("level",0),("screen",0),("own",.5)):
        q=[x for e in(0,1) for x in S_[e] if x[1]==kd]
        if q: t.append(f"spr {kd}: {len(q)} off {sum(x[2]>lim for x in q)} max {max(x[2] for x in q)}")
    if T[0]: t.append(f"3D {len(T[0])} off>.3px {sum(x[1]>.3 for x in T[0])} >1 {sum(x[1]>1 for x in T[0])}")
    print(z,"  ".join(t))
    v=os.environ.get("V")
    if v:
        q={"g":[x for e in(0,1) for x in G[e] if x[1]],"s":[x for e in(0,1) for x in S_[e] if x[2]>(.5 if x[1]=="own" else 0)],"t":[x for x in T[0] if x[1]>.3]}[v]
        for x in q[:30]: print("  ",x)
