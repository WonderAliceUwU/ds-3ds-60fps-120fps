"""cmpa.py state "RIGHT*60 A*10" [n words]: whole steps, original against way A. First step where an object differs, field by field."""
import sys,os,ctypes
sys.path[:0]=['tools',os.path.dirname(os.path.abspath(__file__))]
import numpy as np, wm
from wm import *
from bench120 import script,chance
ST=0x02000DAC; CAMP=[0]
def noearly():
    # a copy of the codes where the player decides only in whole steps, to compare exactly
    import shutil
    sys.path.insert(0,'games/bfny120/notes')
    import build_codes as b
    d='out/bfny120/noearly'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(b.CAVES,d)
    t=open(d+'/play.s').read(); o='    ldr   r2, [r12, #KEYS_NEW - DATA]\n'; assert o in t
    q='    ldr   r12, =READ_PAD\n    blx   r12\n'; assert q in t     # X and Y come by the ARM7, later than the rest
    open(d+'/play.s','w').write(t.replace(o,'    mov r2, #0\n').replace(q,'')); b.CAVES=d
    f=d+'.txt'; open(f,'w').write(b.render()[0]); return f
def run(state,codes,plan,x=4,watch=None):
    m=M('bfny120',2 if codes else 1,x,state,codes or None)
    out=[];n=[0];cyc=[]
    def hook(pc,regs):
        if pc!=ST: return
        out.append(m.ram.copy().view('<u4')[:0xF3000].copy() if len(out)<len(plan) else None)
        k,t=plan[min(n[0],len(plan)-1)]
        L.wm_keys(m.p,k,*(t or(-1,-1))); n[0]+=1
    cb=CALLBACK(hook); exec_on(ST); L.wm_cb(ctypes.cast(cb,ctypes.c_void_p))
    f=0
    while n[0]<len(plan) and f<len(plan)*6:
        k,t=plan[min(max(n[0]-1,0),len(plan)-1)]
        m.f(k,t); f+=1; events()
    hooks_off()
    return m,out,f
def objs(r):
    """moving objects: groups"""
    w=lambda a: int(r[(a-0x02000000)//4]) if 0x02000000<=a<0x023CC000 else 0
    g=w(0x02171B74); o=[]
    for i in range(1,11):
        a=w(w(g+4*i)+4); n=w(a+0xC); p=w(a+4)
        o+=[w(p+4*j) for j in range(min(n,300))]
    return o,w
if __name__=='__main__':
    st=sys.argv[1]; s=sys.argv[2]
    plan=[(0,None)]*8+(chance(int(s),int(sys.argv[3])) if s.isdigit() else script(s))
    m,a,fa=run(st,False,plan); del m
    m,b,fb=run(st,noearly(),plan)
    CAMP[0]=m.r(0x023D9094); n=min(len(a),len(b)); print('steps',len(a),len(b),'pictures',fa,fb,'mode',m.r(0x023D9004),'late',m.r(0x023D9030)-m.r(0x023D9008))
    shown=0
    for i in range(n):
        if a[i] is None or b[i] is None: break
        oa,wa=objs(a[i]); ob,wb=objs(b[i]); bad=[]
        if len(oa)!=len(ob): print(i,'objects',len(oa),len(ob)); shown+=5
        for x in oa:
            d=[]
            for q in range(0x1C,0x2C0,4):
                u,v=wa(x+q),wb(x+q)
                if u!=v: d.append(f'+{q:X} {u:X}/{v:X}')
            p=wa(x+0xA4)
            if p and wa(p)==0x0215E330:
                for q in range(0x10,0x34,4):
                    u,v=wa(p+q),wb(p+q)
                    if u!=v and q not in(0x1c,): d.append(f'v+{q:X} {u:X}/{v:X}')
            if d: bad.append(f'  {x:08X} vt {wa(x):08X} '+' '.join(d[:9]))
        c=int(CAMP[0]); d=[]
        for lo,hi in ((0x0215FCD8,0x0215FD60),(c+0x1CC,c+0xB88)):
            d+=[f'{q-(c if lo!=0x0215FCD8 else 0):X} {wa(q):X}/{wb(q):X}' for q in range(lo,hi,4) if wa(q)!=wb(q)] if c else []
        if d: bad.append('  CAM '+' '.join(d[:12]))
        if bad:
            print('step',i,len(bad)); print('\n'.join(bad[:4])); shown+=1
            if shown>=(int(sys.argv[-1]) if len(sys.argv)>3 and not s.isdigit() else 4): break
