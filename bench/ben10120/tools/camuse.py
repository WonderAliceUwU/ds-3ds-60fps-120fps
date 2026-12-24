import re,os,struct
b=open("out/ben10120/arm9.bin","rb").read(); import glob,bisect
F=sorted(int(os.path.basename(x)[:-2],16) for x in glob.glob("out/ben10ram/ghidra/fn/*.c"))
for lit in range(0x21d8b0c,0x21d8b28,4):
    i=-1;o=[]
    while 1:
        i=b.find(struct.pack("<I",lit),i+1)
        if i<0: break
        if i&3: continue
        a=0x2000000+i; f=F[bisect.bisect_right(F,a)-1]; o.append(f)
    o=sorted(set(o)); print(hex(lit),len(o),[hex(x) for x in o])
    for f in o:
        t=open(f"out/ben10ram/ghidra/fn/{f:08X}.c").read()
        if lit>=0x21d8b18: print("   ",hex(f),"lines",t.count("\n"),"vt40",len(re.findall(r"\+ 0x40\)\)",t)),"raw44",len(re.findall(r"\+ 0x44\)",t)),"callers",re.findall(r"called from:(.*)",t)[0][:80])
