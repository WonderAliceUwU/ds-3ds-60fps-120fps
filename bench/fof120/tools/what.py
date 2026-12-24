"""what.py state "{frame:key}" frames : what changes in every new picture of the original, one line each"""
import sys; from wm import *
R=np.zeros(44,'<i4'); PB=np.zeros((2048,5),'<i4')
def snap(m):
    L.wm_regs2d(m.p,R.ctypes.data); n=L.wm_polys(m.p,PB.ctypes.data,2048)
    return dict(reg=R.astype('i8'),pol=PB[:n].astype('i8'),oam=m.oam.view('<u2').reshape(2,128,4).copy(),pal=m.pal.copy(),vr=[m.vram(b).copy() for b in range(9)],br=(m.rh(0x0400006C),m.rh(0x0400106C),m.rh(0x04000050),m.rh(0x04000054),m.rh(0x04001054),m.rh(0x04000304)),scr=m.scr())
def diff(a,b):
    o=[]
    for e in(0,1):
        s=17*e; n='AB'[e]
        if a['reg'][s]!=b['reg'][s]: o.append(f"{n}disp {a['reg'][s]&0xffffffff:X}>{b['reg'][s]&0xffffffff:X}")
        for i in range(4):
            for q,k in((1,'c'),(5,'x'),(9,'y')):
                if a['reg'][s+q+i]!=b['reg'][s+q+i]: o.append(f"{n}bg{i}{k} {a['reg'][s+q+i]}>{b['reg'][s+q+i]}")
        for i in range(4):
            if a['reg'][s+13+i]!=b['reg'][s+13+i]: o.append(f"{n}aff{i} {a['reg'][s+13+i]}>{b['reg'][s+13+i]}")
        x,y=a['oam'][e],b['oam'][e]; vis=lambda t:((t[0]>>8)&3)!=2
        mv=[];ti=0;ap=0
        for i in range(128):
            if not vis(x[i]) and not vis(y[i]): continue
            if vis(x[i])!=vis(y[i]): ap+=1; continue
            d=(((int(y[i][1])-int(x[i][1])+256)&511)-256,((int(y[i][0])-int(x[i][0])+128)&255)-128)
            if d!=(0,0): mv.append(d)
            if x[i][2]!=y[i][2]: ti+=1
        if mv: o.append(f"{n}obj moved {len(mv)} {sorted(set(mv))[:4]}")
        if ti: o.append(f"{n}obj tiles {ti}")
        if ap: o.append(f"{n}obj on/off {ap}")
        if (x[:,3]!=y[:,3]).any(): o.append(f"{n}obj affine {int((x[:,3]!=y[:,3]).sum())}")
        c=(a['pal'][e*0x400:(e+1)*0x400]!=b['pal'][e*0x400:(e+1)*0x400]).sum()
        if c: o.append(f"{n}pal {c}")
    if len(a['pol'])!=len(b['pol']): o.append(f"3D n {len(a['pol'])}>{len(b['pol'])}")
    else:
        d=np.abs(a['pol'][:,3:]-b['pol'][:,3:]).max(1)/16
        if (d>0).any(): o.append(f"3D moved {int((d>0).sum())}/{len(d)} max {d.max():.1f}")
    if a['br']!=b['br']: o.append(f"bright {[hex(v) for v in a['br']]}>{[hex(v) for v in b['br']]}")
    for i in range(9):
        c=(a['vr'][i]!=b['vr'][i]).sum()
        if c: o.append(f"vram{'ABCDEFGHI'[i]} {c}")
    p=[(a['scr'][j]!=b['scr'][j]).sum() for j in(0,1)]; o.append(f"| px {p[0]} {p[1]}")
    return o,any(p)
if __name__=='__main__':
    st=sys.argv[1]; ks=eval(sys.argv[2]); n=int(sys.argv[3]); m=M(1,1,st); a=snap(m); last=None;c=0;ims=[]
    ev=int(sys.argv[4]) if len(sys.argv)>4 else 0
    print(st,'poweron swap',hex(a['br'][5]),'disp',hex(a['reg'][0]&0xffffffff),hex(a['reg'][17]&0xffffffff))
    for i in range(n):
        m.f(ks.get(i,ks.get(i-1,0))); b=snap(m); o,p=diff(a,b); a=b
        if len(o)>1 or p: print(i,'; '.join(o))
        if ev and i%ev==0: ims.append(m.scr())
    if ims: sheet(ims,f'{S}/o/what.png',10)
