from tour import *
st,seq=SC["bag"]; _,q=run(st,seq,2,None,1,0); _,a=run(st,seq,2,S+"/%s_old.txt"%G,1,0); m,b=run(st,seq,2,S+"/%s_all.txt"%G,1,0)
f=lambda x,y:[i for i in range(len(x)) if any((x[i][s]!=y[i][s]).any() for s in(0,1))]
print(G,"original/overworld",f(q,a),"original/with menus",f(q,b),"overworld/with menus",f(a,b))
i=314; d=q[i][1]!=b[i][1]; print(np.argwhere(d)[:6].tolist() if d.any() else "", )
