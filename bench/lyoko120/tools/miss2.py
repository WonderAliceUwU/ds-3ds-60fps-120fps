from half import *
s,sc,out=sys.argv[1:4]
m,o,_=run(1,4,s,sc,None,0); m2,p,_=run(2,4,s,sc,C_,0); sh=[];n=0
for i in range(6,len(o)-4):
    d=sorted((int((o[i]!=p[j]).sum()),j) for j in range(2*i-6,min(len(p),2*i+6)))
    if d[0][0]:
        n+=1; e=(o[i]!=p[d[0][1]]); q,y,x=np.nonzero(e)
        if n%5==1: print(s,i,d[0],'screen',set(q.tolist()),'box',x.min(),y.min(),x.max(),y.max(),flush=True)
        if len(sh)<6:
            z=o[i].copy(); z[e]=0xff00ff; sh+=[o[i],p[d[0][1]],z]
print(s,n); sheet(sh,f'o/miss_{out}.png',6)
