import glob,struct,sys,re
O="<repo>/out/plat/"
base={}
for l in open(O+"map.txt"):
    q=re.findall(r"(ov\d+|arm9).*?(0x)?0?([0-9A-Fa-f]{7,8})",l)
    if q: base.setdefault(q[0][0],int(q[0][2],16))
if len(sys.argv)<2: print(open(O+"map.txt").read()[:600]); sys.exit()
T={int(a,16) for a in sys.argv[1:]}
for f in sorted(glob.glob(O+"*.bin")):
    n=f.split("/")[-1][:-4]; b=open(f,"rb").read(); B=base.get(n)
    if B is None: print("?",n); continue
    h=struct.unpack("<%dH"%(len(b)//2),b[:len(b)//2*2])
    for i in range(len(h)-1):
        if h[i]>>11==30 and h[i+1]>>11 in(29,31):
            o=((h[i]&0x7ff)<<12|(h[i+1]&0x7ff)<<1); o-=(1<<23) if o&(1<<22) else 0
            a=B+2*i+4+o
            if h[i+1]>>11==29: a&=~3
            if a in T: print("%08X"%a,n,"%08X"%(B+2*i))
    w=struct.unpack("<%dI"%(len(b)//4),b[:len(b)//4*4])
    for i,x in enumerate(w):
        if x&~1 in T: print("%08X"%(x&~1),n,"lit %08X"%(B+4*i))
        if x>>24 in(0xEB,0xEA,0xFA,0xFB):
            o=(x&0xffffff); o-=(1<<24) if o>>23 else 0
            a=B+4*i+8+4*o
            if a in T: print("%08X"%a,n,"arm %08X"%(B+4*i))
