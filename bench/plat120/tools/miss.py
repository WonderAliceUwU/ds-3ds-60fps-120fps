"""miss.py state keys secs t : original picture at t, nearest one of the codes, difference"""
import sys; tt=float(sys.argv[4]); sys.argv=sys.argv[:4]
exec(open("cmp.py").read().split('if __name__')[0])
i=min(range(len(O)),key=lambda i:abs(O[i][0]-tt)); a=O[i][1]
c=[(int((P[q][1]!=a).sum()),q) for q in range(len(P)) if abs(P[q][0]-tt)<.15]; b=min(c); d=np.where(P[b[1]][1]!=a,0xffffff,0).astype("u4")
ys=np.argwhere(P[b[1]][1]!=a); print(b,"phase",P[b[1]][4]-P[b[1]][5],"box",ys.min(0) if len(ys) else "",ys.max(0) if len(ys) else ""); sheet([a,P[b[1]][1],d]+[P[q][1] for q in range(b[1]-2,b[1]+3)],"o/miss.png",8)
