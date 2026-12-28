"""The hero step by step in fixed scenes of the first level, original against the codes: python traj.py run jumpH swing fight"""
from lib import *
SC={"run":("street","_*5 RIGHT*180"),"jumpT":("street","_*5 B*4 _*100"),"jumpH":("street","_*5 B*40 _*90"),"runjump":("street","_*5 RIGHT*20 RIGHT+B*30 RIGHT*100"),
"swing":("street","_*20 RIGHT*82 RIGHT+B*6 RIGHT*24 RIGHT+B*60 RIGHT*150"),"leftwall":("street","_*20 LEFT*200 LEFT+B*20 LEFT*60"),
"fight":("thugs","_*10 RIGHT*30 _*5 A*8 _*17 A*8 _*17 A*8 _*40 X*8 _*40 A*8 _*60"),"web":("thugs","_*10 Y*30 _*20 Y+UP*30 _*40 A*20 _*20 X*30 _*60")}
H=0x223A168
def tr(st,seq,A,n):
    m=machine(st,A); out=[]; s=lambda v:v-(1<<32) if v>>31 else v
    def each(k,m):
        g=lambda a:s(m.r(a)); out.append([g(H+0x298),g(H+0x29c),g(H+0x388),g(H+0x2f4),g(0x21581B0)]+[g(a+o) for a in EN for o in (0x298,0x29c,0x280)])
    play(m,A,seq,n,each); return np.array(out)
EN=[int(x,16) for x in os.environ.get("EN","").split(",") if x]
if __name__=="__main__":
    for nme in sys.argv[1:]:
        st,scr=SC[nme]; seq=script(scr); n=len(seq)
        o=tr(st,seq,False,n);p=tr(st,seq,True,n)
        k=min(len(o),len(p));o,p=o[:k],p[:k]
        dx,dy=abs(o[:,0]-p[:,0]),abs(o[:,1]-p[:,1])
        ss=lambda a:[(int(i),int(a[i,2])) for i in range(1,len(a)) if a[i,2]!=a[i-1,2]]
        print(nme,"steps",k,"dx max",dx.max(),"at",dx.argmax(),"range",np.ptp(o[:,0]),"| dy max",dy.max(),"at",dy.argmax(),"range",np.ptp(o[:,1]),"| end",o[-1,:2],p[-1,:2],"top",o[:,1].min(),p[:,1].min(),"ticks",o[-1,4]-o[0,4],p[-1,4]-p[0,4])
        print("  states o",ss(o)[:22]);print("  states p",ss(p)[:22],flush=True)
