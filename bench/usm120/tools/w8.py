import sys; sys.path.insert(0,'out'); from act import *
def wk(seed,n):
    r=random.Random(seed); t=4; k=[]
    while t<n:
        x=r.random()
        if x<.3: k.append(f"{t}:{r.choice(['10','10','20'])}:{r.randint(8,30)}"); t+=32
        if r.random()<.3: k.append(f'{t}:2:{r.randint(3,14)}'); t+=r.randint(3,16)
        d=r.randint(50,90); k.append(f'{t}:800:{d+25}'); k.append(f"{t+d}:{r.choice(['40','40','40','20','80','10'])}:20")
        if r.random()<.5: k.append(f"{t+d+r.randint(0,8)}:{r.choice(['1','2','800','400'])}:6")
        t+=d+30
        if r.random()<.5:
            for _ in range(3): k.append(f'{t}:1:5'); t+=11
    return ','.join(k)
if __name__=='__main__':
    def mk(t): h.host(f'mk{t}',t,'--state-in',h.OUT+'/lev8.mln','--keys',rk(203,26,.92),'--state-out',f'{h.OUT}/str{int(t*10)}.mln',arm9='2')
    J=[(s,i) for s in ('str55','str70') for i in range(6)]
    def go(a):
        s,i=a; tag=f'wk{s}{i}'; h.host(tag,7,'--state-in',f'{h.OUT}/{s}.mln','--gkeys',wk(i,420),'--shot',','.join(f'{t:.2f}' for t in np.arange(1,7,.33)),arm9='2'); sheet(tag,f'out/usm/{tag}.png',19,.42); return tag
    with T(4) as p: list(p.map(mk,(5.5,7.0))); r=list(p.map(go,J))
    Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/{t}.png'))[:80] for t in r])).save('out/usm/wk.png')
