exec(open("sra/t2.py").read().split("if __name__")[0]); st=sys.argv[1]; I=int(sys.argv[2]); N=I+3
h={}; o,ro=run(st,None); p,rp=run(st,CO,4,h); d=o[I]!=p[I]
print("keys",keys(SEED)[I-6:I+1]); print([(s,np.flatnonzero(d[s].any(1))[[0,-1]],np.flatnonzero(d[s].any(0))[[0,-1]],int(d[s].sum())) for s in(0,1) if d[s].any()])
g=np.flatnonzero(ro[I].view("<u4")!=rp[I].view("<u4"))*4+0x2000000; g=[int(x) for x in g if 0x2133000<=x<0x2380000 and not 0x213d600<=x<0x214f000]
print(len(g),[(hex(x),hex(int(ro[I].view("<u4")[(x-0x2000000)//4])),hex(int(rp[I].view("<u4")[(x-0x2000000)//4]))) for x in g[:int(sys.argv[3])]])
v=d*0xffffff; sheet([o[I],p[I],v.astype("<u4"),h[I]],"sra/trip.png",4)
