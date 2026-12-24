# menu: ms from a key or a touch to the first picture that shows it; and sound
from pix import *
M=S+"m_class.mln"; T=lambda t:f"{t:.4f}:{0x80000000|180<<8|93:x}:.1"; K=lambda t:f"{t:.4f}:80:.1"
def go(j):
    v,kind=j; f=S+f"ml_{v[:3]}{len(v)}{kind}.raw"; r=[]
    def run(k,n):
        host(v,1.75,"--state-in",M,"--clip","1.45:1.70","--clipout",f+n,*(["--keys",k] if k else [])); a=np.fromfile(f+n,D); os.remove(f+n); return a["t"],a["p"]
    t,b=run("","b"); same=[]
    for i in range(8):
        p=1.5+i*.0021; t2,x=run((T if kind=="touch" else K)(p),f"{i}"); n=min(len(b),len(x)); d=np.nonzero((x[:n]!=b[:n]).any((1,2)))[0]; r.append(round((t[d[0]]-p)*1e3,1) if len(d) else None)
    q=[z for z in r if z is not None]; return v,kind,r,"mean",round(np.mean(q),1) if q else None
def snd(v):
    f=S+f"snd_{v[:3]}{len(v)}.pcm"; host(v,16,"--state-in",M,"--wav",f,k="2 A .1, 5 RIGHT .1, 6 DOWN .1, 7 LEFT .1, 8 A .1, 11 RIGHT .1, 13 A .1"); a=np.fromfile(f,"<i2").reshape(-1,2).astype(float); os.remove(f); return a
for x in each(go,[(v,k) for v in("original","120","120 x2") for k in("key","touch")],3): print(*x,flush=True)
a,b,c=each(snd,["original","120","original x1"],3)
def env(x): n=len(x)//1000; return np.sqrt((x[:n*1000].reshape(n,-1)**2).mean(1))
for n,y in(("120",b),("original x1",c)):
    p,q=env(a),env(y); m=min(len(p),len(q)); print("sound original vs",n,"samples",len(a),len(y),"loudness correlation",round(np.corrcoef(p[:m],q[:m])[0,1],4),"rms",round(p.mean()),round(q.mean()))
