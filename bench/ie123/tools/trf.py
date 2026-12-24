import os,struct,sys
sys.path.insert(0,'.'); sys.path.insert(0,'../../tools')
import build_mod as B, compact, bisect
files,f=B.romfs_files(B.ROM)
for n,name in ((1,'ina_main1.cro'),(2,'ina_main2.cro')):
    C=compact.load(n); o,s=files['/cro/'+name]; f.seek(o); a=f.read(s); b=open(B.TRANSLATION+'/cro/'+name,'rb').read()
    d=[C.BASE+i for i in range(0,len(a)-3,4) if a[i:i+4]!=b[i:i+4]]
    fr=C.free_blocks(); reg=sorted({(x[2],x[3]) for x in fr})
    in_=lambda t:next(((l,h) for l,h in reg if l<=t<h),None)
    A={in_(x) for x in d}-{None}
    T=set()
    for x in d:
        w=struct.unpack_from('<I',b,x-C.BASE)[0]; k,t=C.kind(x,w)
        if k in('b','blx') and C.TLO<=x<C.THI:
            r=in_(t)
            if r and t!=r[0] and not r[0]<=x<r[1]: T.add((hex(x),hex(t),hex(r[0])))
        if C.TLO<=w<C.THI and not C.TLO<=x<C.THI and in_(w) and in_(w)[0]!=w: T.add(('ptr',hex(x),hex(w)))
    print(name,'text words',sum(C.TLO<=x<C.THI for x in d),'regions with free',len(reg),'touched',sorted(hex(x[0]) for x in A),'jumped into',T)
