import sys; src=open("mk.py").read().split("sm=lambda")[0]; exec(src)
m=M(2,4,st,C); U=[]
for s,pp,ro in run(m,K,1):
    q=ro[D:D+88].view('<u4'); U.append((int(q[9]-0),int(q[8]),int(q[16]),int(q[17])))
print(sys.argv[1:],"used,cost,waited,peak",U[40:75]); a=np.array([u[0] for u in U]); print("used p50 p90 max",np.percentile(a,[50,90]),a.max())
