"""half.py state seed steps: pictures in between that look unlike both neighbours"""
from cmp import *
z=sys.argv[1];seed=int(sys.argv[2]);N=int(sys.argv[3])
r=random.Random(seed); m=M(0,4,state=z,codes=C); exec_on(AT);L.wm_cb(C_.cast(snap,C_.c_void_p));HIT[1]=0
P=[]; bad=[[],[]]; f=[]
def lum(q): 
    return ((q>>16&255)+(q>>8&255)*2+(q&255)).astype(np.int32)
for i in range(N):
    if i%20==0:key=rk(r,0)
    h=HIT[0];g=[]
    while HIT[0]==h: m.f(key,touch=TT());g.append(m.scr())
    L.wm_evclr()
    if len(g)==2 and i>5:   # g[0] = real(i-1), g[1] = half(i)
        if len(P)==2:
            A,H=P; B=g[0]; la,lh,lb=lum(A),lum(H),lum(B)
            for s in (0,1):
                # pixels of the half that are far from the range of the 5x33 neighbourhood in A and B would be slow; use row/col profile
                dab=np.abs(la[s]-lb[s]).sum()/1e5; da=np.abs(la[s]-lh[s]).sum()/1e5; db=np.abs(lb[s]-lh[s]).sum()/1e5
                bad[s].append((max(da,db)/(dab+2),i,round(dab,1),round(da,1),round(db,1),A[s].copy(),H[s].copy(),B[s].copy()))
        P=g
    else: P=g if len(g)==2 else []
for s in (0,1):
    b=sorted(bad[s],key=lambda b:-b[0]); q=[x[0] for x in b]
    print(z,"screen",s,"median %.2f"%np.median(q),"worst",[(round(float(x[0]),2),)+x[1:5] for x in b[:4]])
    ims=[]
    for x in b[:2]: ims+=[np.stack([x[5],x[5]]),np.stack([x[6],x[6]]),np.stack([x[7],x[7]])]
    from PIL import Image
    w=Image.new("RGB",(260*3,196*3))
    for k_,x in enumerate(b[:3]):
        for c in range(3):
            a=x[5+c]; w.paste(Image.fromarray(np.stack([a>>16&255,a>>8&255,a&255],-1).astype("u1")),(c*260,k_*196))
    w.save(f"half_{z}_{s}.png")
