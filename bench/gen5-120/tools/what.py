from tour import *
import collections
io=[0x04000040,0x04000044,0x04000048,0x0400004A,0x04000050,0x04000052,0x0400006C,0x0400106C,0x04001040,0x04001044,0x04001048,0x04001050,0x04001052]
def go(n):
    st,seq=SC[n]; m=M(1,4,st); prev=None; c=collections.Counter(); br=[]
    ex=collections.defaultdict(list)
    for keys,touch,steps in seq:
        for _ in range(steps):
            m.f(keys,touch); r=np.zeros(35,"<i4"); L.wm_regs2d(m.p,r.ctypes.data)
            cur=dict(scr=m.scr().tobytes(),reg=r.copy(),oam=m.oam.copy(),pal=m.pal.tobytes(),mb=(m.rh(0x0400006C),m.rh(0x0400106C)),bl=(m.rh(0x04000050),m.rh(0x04000052),m.rh(0x04001050),m.rh(0x04001052)))
            if prev and cur['scr']!=prev['scr']:
                t=[]
                d=cur['reg']-prev['reg']
                if d.any(): t.append('scroll' if any(d[k] for e in(0,17) for k in range(5,17) if e+k<34) else 'dispcnt')
                pos=(cur['oam'].view('<u2').reshape(256,4)[:,:2]!=prev['oam'].view('<u2').reshape(256,4)[:,:2]).any()
                if pos: t.append('oampos')
                if (cur['oam'].view('<u2').reshape(256,4)[:,3]!=prev['oam'].view('<u2').reshape(256,4)[:,3]).any(): t.append('oamrot')
                for k_ in ('pal','mb','bl'):
                    if cur[k_]!=prev[k_]: t.append(k_)
                if 'mb' in t: br.append(cur['mb'])
                if not t: t=['tiles/3D']
                c['+'.join(t)]+=1
            prev=cur
    print(n,dict(c.most_common(9)),"\n   mb",[(hex(a)[2:],hex(b)[2:]) for a,b in br[:22]],flush=True)
for n in sys.argv[1:]: go(n)
