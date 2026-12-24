import re,collections,sys
al=[l.rstrip("\n") for l in open("all.txt")]
idx={l[:8]:i for i,l in enumerate(al)}
def fn(pc):
    i=idx[pc]
    while i>0:
        t=al[i][19:]
        if t.startswith("push") and "lr" in t: return al[i][:8]
        if t.startswith("bx lr") and al[i][:8]!=pc: return al[i+1][:8]
        i-=1
if __name__=="__main__":
    g=collections.OrderedDict()
    for f in sys.argv[1:]:
        for l in open(f):
            m=re.match(r"(\w{8}) w *(\d+) ch *(\d+) n *(\d+) (\w+) (.*)\|(.*)",l)
            if m and m[1] in idx: 
                q=g.setdefault(fn(m[1]),{}); q[m[1]]=(al[idx[m[1]]][19:],int(m[3]),m[5])
    print(len(g))
    for k in sorted(g): print(k, len(g[k]), " ".join(f"{p[-4:]}:{re.sub(r'^str','',v[0]).strip().replace(' ','')}({v[1]})" for p,v in list(g[k].items())[:7]))
