import exact
from exact import *
c,z,seed,lo,hi=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); a=int(sys.argv[6])
exact.D=globals()['D']=DATA_OF(c); X=np.arange(16,240,4);Y=np.arange(16,176,4)
m=M(0,a,state=z,codes=c); r=random.Random(seed); Q=[]
for i in range(hi+2):
    if i%40==0: key=rk(r,0)
    m.f(key); rg=np.zeros(35,"<i4"); L.wm_regs2d(m.p,rg.ctypes.data)
    Q.append(dict(rg=rg,g=[ground(m,rg,e) for e in(0,1)],vb=m.r(0x027FFC3C),sv=m.r(D+32),mix=m.r(D+28),val=m.r(D+24),d=[s32(m.r(D+4*(FI('CAMD')+q))) for q in range(4)],cam=[(s32(m.r(0x0236AAD8+0x64*e+4))/256,s32(m.r(0x0236AAD8+0x64*e+8))/256) for e in(0,1)],fl=m.r(0x0236AAD8+0xC8),bl=m.r(0x0236AAD8+0x24)))
def tiles(q,e,dx,dy):
    r=q["rg"][17*e:17*e+17]; px=X+dx+(int(r[13])>>8); py=Y+dy+(int(r[15])>>8)
    return q["g"][e][0][np.ix_((py>>3)&63,(px>>3)&63)].astype(int)*64+(py&7)[:,None]*8+(px&7)[None,:]
for e in(0,1):
    for j in range(lo,hi+1):
        h,A=Q[j],Q[j-1]; T=tiles(A,e,0,0); best=max(((int((tiles(h,e,-dx,-dy)==T).sum()),-abs(dx)-abs(dy),dx,dy) for dx in range(-26,27) for dy in range(-9,10)))
        kind="half" if h["vb"]==h["sv"]-1 else "real"
        print("e",e,j,kind,"mix",h["mix"],h["val"],"camd",h["d"][2*e:2*e+2],"cam %.1f %.1f"%h["cam"][e],"fl",hex(h["fl"]),"ground moved",best[2:],"match",best[0],"kinds",len(np.unique(T)))
