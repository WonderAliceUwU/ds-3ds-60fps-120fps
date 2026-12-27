# pull a leg down with the stylus, as in the minigame; pictures of both screens
import sys; sys.path.insert(0,"out/sb"); from us import *
import PIL.Image as I
def play(new,N=90,every=6,first=0,st="ub4",hook=None):
    mm=loadu(st,new); P=[]
    if hook: hook(mm)
    for i in range(N*4):                    # i: 1/120
        t=i/4                               # in 1/30
        if new==0 and i%2: continue
        c=t%45; touch=None
        if 4<=c<24: touch=(60,int(50+min(c-4,12)*7)) if int(t/45)%2==0 else (200,int(50+min(c-4,12)*7))
        mm.f(0,touch=touch,n=1)
        if i%(4*every)==0 and t>=first: a=np.concatenate(list(mm.screens())); P.append(np.stack([a>>k&255 for k in (16,8,0)],-1).astype("u1"))
    return mm,P
if __name__=="__main__":
    new=int(sys.argv[1]); mm,P=play(new,int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])); c=8
    W=I.new("RGB",(258*c,386*((len(P)+c-1)//c)))
    for i,p in enumerate(P): W.paste(I.fromarray(p),(258*(i%c),386*(i//c)))
    W.save(f"out/sb/milk{new}.png")
