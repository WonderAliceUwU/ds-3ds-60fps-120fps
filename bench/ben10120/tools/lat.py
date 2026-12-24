# lat.py STATE KEY|x,y: ms from a press to the first picture that differs, by phase of the press (frames), original x1, x4 and 120
from exact import *
st=sys.argv[1]; a=sys.argv[2]; T_=tuple(int(x) for x in a.split(",")) if "," in a else None; q=0 if T_ else k(a)
for R,A,co in((1,1,None),(1,4,None),(2,4,CO)):
    o=[]
    for ph in range(6):
        ims=[]
        for press in(0,1):
            m=M(R,A,state=st,codes=co); m.f(0,n=20*R+ph); l=[]
            for i in range(10*R): m.f(q if press else 0,T_ if press else None); l.append(m.scr())
            ims.append(l)
        d=[i for i in range(10*R) if (ims[0][i]!=ims[1][i]).any()]
        o.append(round((d[0]+1)*1000/60/R,1) if d else None)
    print(st,a,"R",R,"x",A,o,"mean",round(np.mean([x for x in o if x]),1) if any(o) else None)
