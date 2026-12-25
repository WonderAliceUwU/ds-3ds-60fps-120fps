"""control: two saves of the original at other moments; the save made with the codes, loaded by the original from a cold boot"""
from go import *
fz=open(SAV,"rb").read(); X="<work>/"
def sram(m): m.save(X+"x.mln"); b=open(X+"x.mln","rb").read(); os.remove(X+"x.mln"); return b
def loc(b):                                                # the cartridge's own memory: where the whole file is, nearly equal
    best=(0,0)
    for o in range(0,len(fz)-4096,4096):
        s=fz[o:o+256]
        if len(set(s))<60: continue
        i=-1
        while (i:=b.find(s,i+1))>=0:
            at=i-o
            if at>=0 and at+len(fz)<=len(b):
                n=sum(b[at+q:at+q+256]==fz[q:q+256] for q in range(0,len(fz),256)); best=max(best,(n,at))
    assert best[0]>1900,best; return best[1]
def save(cf,c,d):
    m=M(*cf,"save",c); g=keyfn(" ".join(f"{d+.6+.9*i:.1f}:A:.1" for i in range(8))); m.f(n=4*cf[0]); at=loc(sram(m)); m0=sram(m)[at:at+len(fz)]
    while m.t<16: m.f(*g(m.t))
    r=sram(m)[at:at+len(fz)]; print('cartridge at',hex(at),'same as the file before',m0==fz,'blocks of 4K written',sum(r[i:i+4096]!=fz[i:i+4096] for i in range(0,len(fz),4096))); return r
o=save((1,4),None,0); o2=save((1,4),None,.3); c=save((2,4),CODES,0); df=lambda a,b:sum(x!=y for x,y in zip(a,b))
print("original against original, other moment:",df(o,o2),"original against codes",df(o,c))
ims=[]
print('where',[hex(i) for i in range(0,len(fz),256) if o[i:i+256]!=c[i:i+256]][:40])
for n,b in (("orig",o),("codes",c)):
    open(X+n+".sav","wb").write(b); m=M(1,4,None,None,X+n+".sav"); g=keyfn(" ".join(f"{4+i*1.0:.1f}:A:.1" for i in range(22)))
    while m.t<27: m.f(*g(m.t))
    m.f(n=120); print(n,"loaded: in the field",hex(m.r(FS+0x6C)) if FS else 0,"player at",[hex(m.r(0x22a2050+q)) for q in (0x70,0x74,0x78)]); ims.append(m.scr())
sheet(ims,"o/sv2.png",2)
