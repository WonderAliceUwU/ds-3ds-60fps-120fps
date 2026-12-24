from tour import *
c=S+"/%s_all.txt"%G; o=S+"/%s_old.txt"%G
st,seq=SC["bag"]; _,a=run(st,seq,2,o,1,0); m,b=run(st,seq,2,c,1,0); sb=set(y[1].tobytes()+y[0].tobytes() for y in b)
for i,(x,y) in enumerate(zip(a,b)):
    for s in(0,1):
        d=x[s]!=y[s]
        if d.any(): print(G,i,s,int(d.sum()),"present elsewhere",(x[1].tobytes()+x[0].tobytes()) in sb, "mean",x[s].view(np.uint8).mean().round(1),y[s].view(np.uint8).mean().round(1))
