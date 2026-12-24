"""play.py in out "script" [every]: run a script from a state (- = power on). Script: items KEYS*frames, tx,ty*frames, _*frames. Sheet in o/out.png, state st/out"""
import sys,os; from wm import *
i,o,sc=sys.argv[1:4]; ev=int(sys.argv[4]) if len(sys.argv)>4 else 60
DLG=lambda p:(p&0xffffff)==0x71a2c3
R=int(os.environ.get("R","1"));A=int(os.environ.get("A","1"))
m=M(R,A,None if i=="-" else i,os.environ.get("CODES")); ims=[];n=0
for it in sc.split():
    if it=="T":                                  # talk: A until the dialogue box is gone for 50 frames
        gone=0;j=0
        while gone<50 and j<6000:
            m.f("A" if j%40<4 and gone<4 else 0);n+=1;j+=1
            if n%ev==0: ims.append(m.scr())
            p=int(m.scr()[0][185,10]); r_,g_,b_=p>>16&255,p>>8&255,p&255
            gone=0 if DLG(p) else gone+1
        continue
    k_,_,c=it.partition("*"); c=int(c or 1); t=None;ks=0
    if "," in k_: t=tuple(map(int,k_.split(",")))
    elif k_!="_": ks=k_
    for _ in range(c):
        m.f(ks,t); n+=1
        if n%ev==0: ims.append(m.scr())
if ims:
    sheet(ims,f"{S}/o/{o}.png",10)
    from PIL import Image
    q=Image.open(f"{S}/o/{o}.png");z=float(os.environ.get("Z","0.6"));q.resize((int(q.width*z),int(q.height*z))).save(f"{S}/o/{o}.png")
m.save(o); print("frames",n,"pc",hex(m.regs()[15]),"disp",m.now)
