# states saved with the codes on: the codes at 60 Hz (= the original) above, at 120 below
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *; from PIL import Image
rgb=lambda p:np.stack([(p>>s&255) for s in(16,8,0)],-1).astype("u1")
def loadu(st,new,arm9=4):
    if SIX: return load(st,new,arm9)
    mm=M("spongebob120",refresh=2 if new else 1,arm9=arm9,sav="",state=st,codes=CODES); who.m=mm; mm.fr=2 if new else 1; mm.f(0,n=8*mm.fr); return mm
if __name__=="__main__":
    st,keys=sys.argv[1],sys.argv[2].split(); step=int(sys.argv[3]); o=Image.new("RGB",(8*258,4*194))
    for new in (0,1):
        mm=loadu(st,new); t=0; j=0
        for k in keys:
            a,n=k.split("*")
            for _ in range(int(n)):
                if "," in a: mm.f(0,touch=tuple(map(int,a.split(","))),n=mm.fr)
                else: mm.f(0 if a=="0" else a,n=mm.fr)
                t+=1
                if t%step==0 and j<8:
                    p=mm.screens()
                    for q in (0,1): o.paste(Image.fromarray(rgb(p[q])),(j*258,new*388+q*194))
                    j+=1
        print(new,"now",mm.now,"D",mm.r(0x23DFC80))
    o.save(f"out/sb/us_{st}.png")
