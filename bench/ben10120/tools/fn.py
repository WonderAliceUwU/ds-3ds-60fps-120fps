# decompiled functions without the lazy-singleton clutter, literals resolved
import sys,re,os,struct
D=os.environ.get("G","out/ben10ram")
if not os.path.exists(D+"/ghidra/fn"): D="out/ben10120"
b=open("out/ben10120/arm9.bin","rb").read()
def lit(m):
    a=int(m.group(1),16)-0x2000000
    if 0<=a<len(b)-4: return "L%x"%struct.unpack("<I",b[a:a+4])[0]
    return m.group(0)
for a in sys.argv[1:]:
    p=f"{D}/ghidra/fn/{a.upper().zfill(8)}.c"
    if not os.path.exists(p): print("no",a); continue
    L=[l.rstrip()[:190] for l in open(p) if l.strip() and not re.match(r"^ +[\w *]+ \*?\w*(Var|Stack|local)_?\w*( ?\[\w+\])?;$",l)]
    o=[];i=0
    while i<len(L):
        if re.search(r"if \(\((\(uint\))?\*DAT_\w+ & 1\) == 0\) \{$",L[i]):
            ind=len(L[i])-len(L[i].lstrip()); 
            j=i+1
            while not (L[j].startswith(" "*ind+"}")): j+=1
            if L[j].strip()=="}": i=j+1; continue
        o.append(L[i]); i+=1
    print(re.sub(r"DAT_([0-9a-f]{8})",lit,"\n".join(o)))
