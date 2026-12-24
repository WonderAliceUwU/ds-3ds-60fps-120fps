import sys; sys.path[:0]=["<temp>","games/mkds120/notes"]
from pix import *
def go(v):
    c="figure8"; f=S+f"lat_{v[:3]}{len(v)}.raw"; r=[]
    def run(k,name):
        host(v,9.6+.12,"--state-in",state("gp "+c),"--clip","9.55:9.72","--clipout",f+name,k=k); a=np.fromfile(f+name,D); os.remove(f+name); return a["t"],a["p"][:,:192]
    t,b=run("6 A 5","b")
    for i in range(8):
        p=9.6+i*.0021; t2,x=run(f"6 A 5, {p:.4f} RIGHT .2",f"{i}"); d=np.nonzero((x!=b).any((1,2)))[0]; per=1/120 if v!="original" else 1/60
        r.append(round((t[d[0]]-p)*1e3,1) if len(d) else None)
    return v,r
for v,r in each(go,["original","120","120 x2"],3): print(v,"ms from key to the start of the first picture that shows it",r,"mean",round(np.mean(r),1))
