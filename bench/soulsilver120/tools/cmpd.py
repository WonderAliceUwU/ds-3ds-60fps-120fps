"""cmpd.py platfile:ADDR ssfile:ADDR n: side by side"""
import sys,io,contextlib; from ds_ import dis
def g(game,x,n):
    f,a=x.split(":") if ":" in x else ("arm9",x); s=io.StringIO()
    with contextlib.redirect_stdout(s): dis(game,f,int(a,16),n,len(sys.argv)>4)
    return s.getvalue().splitlines()
n=int(sys.argv[3]); 
for a,b in zip(g("plat",sys.argv[1],n),g("soulsilver",sys.argv[2],n)): print(("  " if a[9:].strip()==b[9:].strip() else "* ")+a.ljust(58)+b)
