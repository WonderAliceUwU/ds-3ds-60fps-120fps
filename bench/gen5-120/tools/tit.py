from ab import *
c=codefile()
if len(sys.argv)>1:
    import subprocess
    c=S+"/%s_v1.txt"%G; open(c,"w").write("".join(subprocess.run(["git","show",f"daff213:games/{G}120{x}/codes.txt"],capture_output=True,text=True).stdout+"\n" for x in("","battle","menus")))
site,off=(0x0204A664,32) if G=="white2" else (0x02048ad0,32)
for x in (4,2):
    m=M(2,x,None,c); m.f(n=1300 if G=="black" else 2600); 
    for i in range(6):
        m.f("START",n=12); m.f(n=400); a=m.scr(); n=0
        r=[]
        def cb(pc,q): r.append([m.r(q[0]+off+4*i_) for i_ in range(9)])
        f=C.CFUNCTYPE(None,U,C.POINTER(U))(cb); exec_on(site); L.wm_cb(f); m.f(n=400); exec_off()
        if len(r)>300: break
    a=np.array(r,dtype=np.uint32).astype(np.int32).astype(int); m.shot("n_%s.png"%G)
    res=[]
    for p in(0,1):
        w=a[p::2]; h=a[p+1::2][:len(w)-1]; e=np.abs(h-(w[:-1]+w[1:])/2).max(1); res.append((float(e.max()),int((e>8).sum())))
    print(G,sys.argv[1:],"x",x,"start presses",i+1,"draws",len(a),"distance (max, how many over 8) per parity",res,flush=True)
    if len(sys.argv)<2 and x==4: m.save("title120")
