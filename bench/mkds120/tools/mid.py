# mid.py course..: real pictures equal to the original's? in-between ones inside what their neighbours show (7x7 around)?  worst ones saved
from pix import *
from PIL import Image
def env(x,f,r=3):
    y=x
    for ax in(0,1):
        y=f.reduce([np.roll(y,k,ax) for k in range(-r,r+1)])
    return y
MODE=os.environ.get("VER","120"); T0=float(os.environ.get("T0","5")); T1=float(os.environ.get("T1","41")); N=int(os.environ.get("N","16"))
def go(c):
    w=[(x,x+.05) for x in np.linspace(T0,T1,N)]
    t0,a=clip(c,"original",w); t1,b=clip(c,MODE,[(x-.03,y+.02) for x,y in w])
    ok=n=0; out=[]; still=0
    for i in range(len(t0)-1):
        if t0[i+1]-t0[i]>.02: continue
        f=lambda im:[j for j in np.nonzero(abs(t1-t0[i])<.03)[0] if (b[j][:192]==im[:192]).all()]
        A=f(a[i]); B=f(a[i+1]); n+=1; ok+=bool(A and B)
        if not(A and B) or (a[i][:192]==a[i+1][:192]).all(): continue
        j=B[0]-1
        if j in A: still+=1; continue
        lo=np.minimum(env(a[i],np.minimum),env(a[i+1],np.minimum)); hi=np.maximum(env(a[i],np.maximum),env(a[i+1],np.maximum)); m=b[j]
        d=np.maximum(np.maximum(lo-m,m-hi),0).max(-1); out.append(((d[:192]>48).sum(),(d[192:]>48).sum(),round(float(t0[i]),3),np.concatenate([a[i],m,a[i+1],np.repeat(np.minimum(d*3,255)[...,None],3,2)],1)))
    out.sort(key=lambda x:-x[0]); s=[x[:3] for x in out]
    for k,x in enumerate(out[:2]): Image.fromarray(x[3].astype(np.uint8)).save(S+f"mid_{c}_{k}.png")
    return f"{c:14} pairs {n}, both real pictures as the original {ok}, no picture in between {still}; strange pixels (of 49152) mean {np.mean([x[0] for x in s] or [0]):.0f}, worst {s[:4]}; map mean {np.mean([x[1] for x in s] or [0]):.0f}"
if __name__=="__main__":
    for l in each(go,sys.argv[1:],3): print(l)
