# GL=scale glk.py scene...: the same run drawn by software and by OpenGL (refresh 1 original, 2 codes)
# do they change at the same pictures? how unlike are they? and original pictures missing from the 120 run, both in OpenGL
from tour import *
import wm
c=codefile(); GLS=os.environ["GL"]
B=S+"/../%s120/"%G
SC.update(title=("title",[(0,None,260)]),bat=("bat",[(0,None,60)]+touch(128,80,60)+touch(60,40,400)),
 walk=(B+"outside.mln",[("DOWN",None,50),("LEFT",None,50),("UP",None,50),("RIGHT",None,50)]))
def go(st,seq,cd,rf,gl):
    os.environ["GL"]=GLS if gl else "0"; return run(st,seq,4,cd,rf,0)[1]
def rgb(z): return np.stack([z>>16&255,z>>8&255,z&255]).astype(int)
def main(names):
  for n in names:
    st,seq=SC[n]; s120="title120" if n=="title" else st
    a=go(st,seq,None,1,1); sw=go(s120,seq,c,2,0); g=go(s120,seq,c,2,1)
    for s in(0,1):
        A=[z[s].tobytes() for z in a]; X=[z[s].tobytes() for z in sw]; Y=[z[s].tobytes() for z in g]
        cx=[p!=q for p,q in zip(X,X[1:])]; cy=[p!=q for p,q in zip(Y,Y[1:])]
        only=[i for i,(p,q) in enumerate(zip(cx,cy)) if p!=q]
        df=[int((np.abs(rgb(sw[i][s])-rgb(g[i][s])).max(0)>12).sum()) for i in range(0,len(g),7)]
        sy=set(Y); black=sum(1 for i in range(1,len(g)-1) if (g[i][s]&0xffffff).max()==0 and (sw[i][s]&0xffffff).max()!=0)
        print(f"{n} scr{s}: changes orig {sum(p!=q for p,q in zip(A,A[1:]))}/{len(A)} | 120 software {sum(cx)} OpenGL {sum(cy)} of {len(cx)}, one changes and the other not {len(only)} {only[:4]} | pixels unlike software median {int(np.median(df))} max {max(df)} at {7*int(np.argmax(df))} | original pictures missing (OpenGL) {sum(p not in sy for p in A)} | black only in OpenGL {black}",flush=True)
    sheet(g[::max(1,len(g)//12)],"gl_%s_%s.png"%(G,n),12)
if __name__=="__main__": main(sys.argv[1:])
