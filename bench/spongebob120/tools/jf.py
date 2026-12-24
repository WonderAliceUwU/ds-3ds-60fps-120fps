import sys; src=open("mk.py").read().split("sm=lambda")[0]; sys.argv=["x","lvJellyfishFields","31","60"]; exec(src)
A9=[4,4,2]; ms=[M(1,4,st,"heap.txt"),M(2,4,st,C),M(1,2,st,"heap.txt")]
for (s,po,ro),(_,pp,rp),(_,pq,rq) in zip(run(ms[0],K,0),run(ms[1],K,1),run(ms[2],K,0)):
    if not 22<=s<=31: continue
    def dd(a,b):
        d=a.view("<u4")!=b.view("<u4"); d[0x3C0000//4:0x3E0000//4]=0; return d
    x,y=dd(ro,rp),dd(ro,rq)
    print(s,"frames",len(po),len(pp),len(pq),"patch: words",int(x.sum()),"px",int((po[0]!=pp[0]).sum()),"| orig x2: words",int(y.sum()),"px",int((po[0]!=pq[0]).sum()),"D",[int(v) for v in rp[D:D+72].view('<u4')][3:18],K[s])
    if s in(26,27,28): 
        z=x&~y; print("   only patch:",[(hex(a),n,hex(int(ro[a-0x2000000:a-0x2000000+4].view('<u4')[0])),hex(int(rp[a-0x2000000:a-0x2000000+4].view('<u4')[0]))) for a,b,n in groups(z)[:26]])
