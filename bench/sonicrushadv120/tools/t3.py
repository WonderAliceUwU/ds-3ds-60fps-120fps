exec(open("sra/t2.py").read().split("if __name__")[0]); N=60
h={}; o,ro=run("s1b",None); p,rp=run("s1b",CO,4,h)
for sh in range(-3,4): print(sh,[int((o[i]!=p[i+sh]).sum()) for i in range(30,42)],"half",[int((o[i]!=h[i+sh]).sum()) for i in range(30,42)])
d=(o[40]!=p[40]); print([ (s,np.flatnonzero(d[s].any(1))[[0,-1]],np.flatnonzero(d[s].any(0))[[0,-1]],d[s].sum()) for s in(0,1) if d[s].any()])
sheet([o[40],p[40],h[40]],"sra/trip.png",3)
