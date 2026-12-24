import sys,re,struct,collections,difflib
sys.path.insert(0,"<repo>/tools")
import ndspy.rom, rom as R
import numpy as np
A=ndspy.rom.NintendoDSRom.fromFile("<repo>/roms/Sonic Rush.nds"); B=ndspy.rom.NintendoDSRom.fromFile("sra/sra.nds")
def norm(w):
    if (w>>25)&7==5: return w&0xFF000000
    if w&0x0F7F0000==0x051F0000: return w&0xFFFFF000
    return w
def loose(w):  # what it does, without registers or numbers
    c=(w>>25)&7
    if c==5: return w>>24
    if c==4: return w>>20
    return (w>>20)<<1|((w>>4&9)==9 and c==0)
def funcs(rom):
    o=[]
    for name,ram,d in R.blobs(rom):
        n=len(d)//4; w=np.frombuffer(d[:n*4],"<u4"); st=[i for i in range(n) if (int(w[i])&0xFFFF4000)==0xE92D4000 or (int(w[i])==0xE92D0008|0)]
        for a,b in zip(st,st[1:]+[n]):
            b=min(b,a+1500); x=[int(v) for v in w[a:b]]
            # stop after the last return
            e=max([k for k,v in enumerate(x) if v in(0xE12FFF1E,) or (v&0xFFFF8000)==0xE8BD8000] or [len(x)-1]); x=x[:e+1]
            o.append((name,ram+4*a,x))
    return o
FA,FB=funcs(A),funcs(B)
for n,r in((("Rush"),A),("Adventure",B)): bl=R.blobs(r); print(n,r.idCode.decode(),"arm9",hex(r.arm9RamAddress),len(bl[0][2]),"overlays",len(bl)-1,"code",sum(len(b[2]) for b in bl))
ex=collections.defaultdict(list); lo=collections.defaultdict(list)
for f in FB: ex[tuple(map(norm,f[2]))].append(f); lo[tuple(map(loose,f[2]))].append(f)
for ov in(0,1):
    S=[f for f in FA if (f[0]!="arm9")==bool(ov) and len(f[2])>=12]; T=sum(len(f[2]) for f in S)
    print("overlays" if ov else "main","functions",len(S),"identical %.0f%% of code"%(100*sum(len(f[2]) for f in S if tuple(map(norm,f[2])) in ex)/T),"same shape %.0f%%"%(100*sum(len(f[2]) for f in S if tuple(map(loose,f[2])) in lo)/T))
# hooked places
src=open("<repo>/games/sonicrush120/notes/build_codes.py").read()
stage=0x022C5C80
idx=[(f,tuple(map(loose,f[2])),collections.Counter(map(loose,f[2]))) for f in FB if len(f[2])>=6]
G={"main":r"MAINSITES = \[(.*?)\]\n(?=MAINSITES)","stage":r"STAGESITES = \[(.*?)\]\n","menus":r"MENUSITES = \[(.*?)\]  ","wide":r"WIDESITES = \[(.*?)\]\n","widestage":r"WIDESTAGESITES = \[(.*?)\]  "}
extra=[0x02023A10,0x02023B40,0x02023E98,0x02338728]
seen=set()
for g,p in G.items():
    ad=[int(x,16) for x in re.findall(r"\((0x02[0-9A-F]{6}), ",re.search(p,src,re.S).group(1))]+(extra if g=="main" else [])
    for a in ad:
        c=[f for f in FA if f[1]<=a<f[1]+4*len(f[2])]
        if g in("main","wide"): c=[f for f in c if f[0]=="arm9"] or c
        for f in c:
            if (f[0],f[1]) in seen: continue
            seen.add((f[0],f[1])); k=tuple(map(loose,f[2])); C=collections.Counter(k); n=len(k)
            if tuple(map(norm,f[2])) in ex: q=ex[tuple(map(norm,f[2]))][0]; print(g,f[0],hex(f[1]),n,"IDENTICAL",q[0],hex(q[1])); continue
            cand=sorted(idx,key=lambda t:-2*sum((C&t[2]).values())/(n+len(t[1])))[:12]
            best=max(((difflib.SequenceMatcher(None,k,t[1],autojunk=False).ratio(),t[0][0],hex(t[0][1]),len(t[1])) for t in cand))
            print(g,f[0],hex(f[1]),n,"best %.2f"%best[0],*best[1:])
