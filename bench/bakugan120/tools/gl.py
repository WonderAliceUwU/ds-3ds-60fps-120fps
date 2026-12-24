import subprocess,os,sys,numpy as np
S=os.path.dirname(os.path.abspath(__file__))+"/"; D=np.dtype([("t","<f8"),("s","<f8"),("p","<u4",(384,256))])
# gl.py state seconds: with OpenGL, the original at 60 against the codes: is every second picture one of the original's?
st,sec=sys.argv[1],float(sys.argv[2]); sc=os.environ.get("GLSCALE","1")
def run(codes,rf,a9,tag):
    keys=','.join(f'{0.5+i/59.8261:.4f}:{0x80000000|(128<<8)|max(165-i*8,5):X}:0.0167' for i in range(16)); f=f"{S}o/gl_{tag}_{st}.raw"
    e=dict(os.environ,REFRESH=str(rf),ARM9X=str(a9),TH2D="1")
    r=subprocess.run([S+"gl/b/host",S+"repo/roms/Bakugan - Battle Brawlers.nds","--secs",str(sec),"--save",S+"st/bk.sav","--state-in",f"{S}st/{st}.mln","--codes",codes,"--keys",keys,"--clip",f"0.1:{sec}","--clipout",f,"--shot",str(sec-.3),"--out",f"{S}o/gl_{tag}"],env=e,capture_output=True,text=True)
    a=np.fromfile(f,D); os.remove(f); p=a["p"]; er=[l for l in r.stderr.splitlines() if 'GL error' in l or 'abort' in l]; print(tag,len(a),'pictures',er[:2],r.stdout.splitlines()[-1][:120]); return a["t"],np.stack([p>>16&255,p>>8&255,p&255],-1).astype(np.int16)
to,o=run(S+"heap.txt",1,2,"orig"); tc,c=run(S+"repo/games/bakugan120/codes.txt",0,0,"c120")
for n,sl in(("upper",slice(0,192)),("lower",slice(192,384))):
    O=o[:,sl,:,1];X=c[:,sl,:,1]; new=sum((X[i]!=X[i-1]).any() for i in range(1,len(X))); best=[]
    for i in range(len(X)):
        j=int(np.argmin(np.abs(to-tc[i]))); best.append(min(float((np.abs(O[q]-X[i])>12).mean()) for q in range(max(0,j-6),min(len(O),j+7))))
    b=np.array(best); ev,od=b[::2],b[1::2]; r,h=(ev,od) if np.median(ev)<=np.median(od) else (od,ev)
    print(' ',n,'different pictures %d of %d'%(new,len(X)),'| real pictures: pixels unlike the original median %.3f%% p95 %.2f%%'%(100*np.median(r),100*np.percentile(r,95)),'| half-way median %.2f%% p95 %.2f%%'%(100*np.median(h),100*np.percentile(h,95)))
