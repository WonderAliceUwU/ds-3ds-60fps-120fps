import sys,collections; from own import *
for c in sys.argv[1:]:
    o=O(f"{S}d_{c}.ram"); g=collections.defaultdict(lambda:[0,0,0,set()])
    for l in open(f"{S}d_{c}.txt"):
        f=l.split()
        if f[0]!="R": continue
        a=int(f[1],16); 
        if a>=0x23e0000 or a<0x2000000: continue
        seen,ch=int(f[4]),int(f[5])
        if ch<seen*.05 or ch<5: continue
        t,off=o(a); k=(t.split('/')[0] if t else "-",off&~3 if t and t!="spl" else (f[2] if t is None else 0))
        e=g[k]; e[0]+=1; e[1]=max(e[1],seen); e[2]=max(e[2],ch); e[3].add((f[2],f[3])) 
        if not t: e.append(a) if len(e)<7 else 0
    print("==",c)
    for k,e in sorted(g.items(),key=str): print(k[0],k[1] if isinstance(k[1],str) else f"+{k[1]:X}",e[0],e[1],e[2],sorted(e[3])[:2],[f"{x:X}" for x in e[4:]])
