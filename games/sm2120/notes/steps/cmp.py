"""Heap of the original against the 120 steps version at the end of the same steps, by the function that wrote each word.

    python cmp.py STATE "keys script" 60,130    (or "#seed" for random play).  SHOW=n words of each, ALL=1 for every step
Needs a disassembly of the game to name the functions: DIS=<folder with all.txt> (address: word text).
"""
from lib import *
HERE=os.path.dirname(os.path.abspath(__file__))
def run(st,seq,A,steps,hook=None,arm9=None):
    m=machine(st,A,arm9); out={}; W={}; lo,hi=0x157CC0>>2,0x3C0000>>2; v=m.ram.view("<u4")
    if hook: mem_on(0x2157CC0,0x23C0000)
    def each(k,m):
        if k in steps: out[k]=v[lo:hi].copy()
        if hook:
            e=events(); W.update(zip((e['addr']&0xFFFFFFFC).tolist(),zip(e['pc'].tolist(),e['lr'].tolist())))
    play(m,A,seq,max(steps),each); m.W=W
    return out,m
DRAW="01FFC5FC 01FFC6A4 01FFD64C 01FFD008 01FFD984 01FFCF44 02020D84 0203A66C 0205645C 02057FC4 0205803C 0201EBF4 01FFC584 01FFC5B4 02038130 02038DAC 0203A2FC 0203A3C8 0205B08C 0205B304 0205B41C 0205B534 0205BAE4 0205BC54 0205BB8C 0205BBEC 0205BC9C 0205AD18 0205C31C 0205C3AC 0205C4A8 0205C504 0205C600 0205C63C 0205C6F4 0205C844 0205C854 0205CA14 0205E55C 0205E5F4 0205E614 0205EE38 0205EAB4".split()
if __name__=="__main__":
    import importlib.util
    os.chdir(os.environ["DIS"]); av=sys.argv; sys.argv=["x"]
    sp=importlib.util.spec_from_file_location("g",HERE+"/groups.py");g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g); sys.argv=av
    os.chdir(ROOT)
    fc={}
    def fn(pc):
        if pc not in fc:
            k=f"{pc:08X}"; fc[pc]=(g.fn(k) if k in g.idx else k) or k
        return fc[pc]
    st,scr=sys.argv[1:3]; steps=[int(x) for x in sys.argv[3].split(",")]
    seq=chance(int(scr[1:]),max(steps)+5) if scr[0]=="#" else script(scr)
    o,mo=run(st,seq,False,steps,True); p,mp=run(st,seq,True,steps)
    mo.shot("out/sm2120/o.png"); mp.shot("out/sm2120/p.png")
    from collections import defaultdict
    N=int(os.environ.get("SHOW","4"))
    for k in steps:
        if k not in o or k not in p: continue
        d=np.nonzero(o[k]!=p[k])[0]; by=defaultdict(list)
        for i in d:
            a=0x2157CC0+4*int(i); pc,lr=mo.W.get(a,(0,0)); by[fn(pc) if pc else "-"].append((a,int(o[k][i]),int(p[k][i]),pc,lr))
        dr=sum(len(v) for f,v in by.items() if f in DRAW)
        print(f"== step {k}: {len(d)} differ, {dr} of drawing")
        if k!=steps[-1] and not os.environ.get("ALL"): continue
        for f,v in sorted(by.items()):
            if f not in DRAW and f!='-': print("  ",f,len(v)," ".join(f"{a:X}:{x:X}/{y:X}@{pc:X}<{lr:X}" for a,x,y,pc,lr in v[:N]))
