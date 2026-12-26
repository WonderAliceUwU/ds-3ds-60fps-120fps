import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *
def blocks(r,h):
    a=h+8+r(h+8); fr=[];us=[]
    while 1:
        w=r(a)
        if w==0: break
        if w>>31: s=w&0x3FFFFFFF; us.append((s,a)); a+=s
        else:
            s=0
            while 0<r(a+s)<1<<31: s+=r(a+s)
            fr.append((s,a)); a+=s
        if a>0x2400000 or s<4: raise SystemExit(f"bad {a:x} {w:x}")
    return fr,us,a
def walk(mm,h=0x21847c0):
    m=mm.ram.view("<u4"); r=lambda a:int(m[(a-0x2000000)>>2])
    fr,us,a=blocks(r,h); ch=[]; c=r(h)
    while c!=h and c: ch.append(blocks(r,c)); c=r(c)
    return fr,us,a,ch
def info(mm):
    fr,us,a,ch=walk(mm); K=lambda l:sum(x[0] for x in l)>>10
    return f"free {K(fr)}K in {len(fr)}, biggest {max(fr or [(0,0)])[0]/1024:.1f}K, used {K(us)}K in {len(us)}, end {a:x}; {len(ch)} small arenas with {sum(K(c[0]) for c in ch)}K free"
if __name__=="__main__":
    for st in sys.argv[1:]:
       try:
         mm=M("spongebob120",refresh=1,arm9=4,sav="",state=st,codes=None); print(st.ljust(18),info(mm))
       except (SystemExit,IndexError) as e: print(st,"?",e)
