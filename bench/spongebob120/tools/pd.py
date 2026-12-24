import sys; sys.argv=["x","room","1","46"]; src=open("mk.py").read().split("sm=lambda")[0]; exec(src)
p=M(2,4,st,C); u=lambda r,a:int(r[a&0x3FFFFF:(a&0x3FFFFF)+4].view("<u4")[0]); pc=lambda a:np.stack([a>>x&31 for x in(0,5,10)],-1).astype(int)
for s,pp,ro in run(p,K,1):
    if s<41: continue
    q=u(ro,0x173574); n=u(ro,q+0x18BC); pal=palp.view("<u2") if 'palp' in dir() else None
    for i in range(n):
        a,b,c=(u(ro,q+0xBC+i*12+4*j) for j in range(3))
        if 0x5000000<=b<0x5001000:
            new=ro[a&0x3FFFFF:(a&0x3FFFFF)+c].view("<u2"); 
            if pal is not None:
                old=pal[(b&0x7FF)//2:][:c//2]; d=np.abs(pc(new)-pc(old)).max(1); print(s,hex(a),hex(b),c,"max change",d.max(),"over 5:",int((d>5).sum()),np.flatnonzero(d>5)[:8],[hex(x) for x in old[d>5][:4]],[hex(x) for x in new[d>5][:4]])
    palp=p.pal.copy()
