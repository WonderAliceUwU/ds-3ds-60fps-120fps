import p4,re
from p4 import *
VER=os.environ.get("VER","120")
def one(j):
    x,ex=go(j); d={}
    for l in x.splitlines()[1:]:
        k,v=l.strip().split(": ",1); d[k]=v
    f=lambda k:(re.sub(r"n=(\d+) mean ([\d.]+) p95 ([\d.]+) max ([\d.]+)",r"\2/\3/\4 (\1)",d[k]) if k in d else "-")
    spark=" ".join(f"{t}:{f(f'tex{t} um0 new')}" for t in(44,45))
    dif={k:v for k,v in d.items() if "dif" in k or "gone" in k or "no H" in k or k=="unmatched"}
    return f"{j[0]+j[1]:22}{os.path.basename(j[4]):19} real=orig {d['real=orig'].split()[2]} | new sparks {spark} | smoke new {f('tex5 um0 new')} old {f('tex5 um0 mid')} | all new {f('new |H-R|')} | all old {f('mid err')} | polys H/R max {d['polygons in-between'].split()[-1]}/{d['polygons real'].split()[-1]} {dif}"
if __name__=="__main__":
    if VER!="120":
        r0=p4.run; p4.run=lambda c,t,v,*a:r0(c,t,VER if v=="120" else v,*a)
    a,b=map(float,sys.argv[1:3]); J=[(x.split("+")[0],"_"+x.split("+")[1] if "+" in x else "",a,b,c) for x in sys.argv[3:] for c in ([S+"v2_published.txt",CODES] if VER=="120" else [CODES])]
    for x in each(one,J,2): print(x)
