import sys; sys.path[:0]=['tools','games/ssd120/notes']
from play_stats import *; from wm import *; import multiprocessing as mp
"""jump (B) at step 20, air hit at a, second at b..: what happens on landing; sweep of b, in the original by whole steps, with the codes too"""
def one(q):
    patch,a,b,key,w=q
    m=M("ssd120",refresh=1+patch,arm9=4,state=ROOT+f'/out/ssd120/st/{w}.mln',codes=ROOT+'/games/ssd120/codes.txt' if patch else None); m.f(0,n=80 if patch else 40); hooks_off(); exec_on(CHARACTER)
    first=m.r(COUNTER); hero=None; tr=[]; last=-1
    K=lambda i: keys('B') if 20<=i<22 else keys('DOWN+Y') if a<=i<a+2 else keys('UP+Y') if a+6<=i<a+8 else keys('RIGHT') if b+4<=i<b+24 else 0
    while (i:=m.r(COUNTER)-first)<110:
        m.f(K(i))
        for e in events():
            if hero is None and name(m,m.r(int(e['r0'])))=='Spidey': hero=int(e['r0'])
        if hero and i!=last:
            last=i; f=m.r(hero+0x13C); tr.append((i,signed(m.r(hero+0x5c))/4096,signed(m.r(hero+0x60))/4096,name(m,m.r(f+0xF4))[4:9]+f'{m.r(f+0x14C)&0xffff}',m.r(f+0x1a0)))
    y0=tr[0][2]; seq=[]; 
    for t in tr:
        if t[0]<20: continue
        lab=t[3]+('' if t[2]>y0+.01 else 'g')
        if not seq or seq[-1][0]!=lab or t[4]<seq[-1][2]: seq.append([lab,t[0],t[4]])
        seq[-1][2]=t[4]
    return q,' '.join(f'{s[0]}@{s[1]}' for s in seq)+f'  x {tr[-1][1]-tr[0][1]:.1f}'
if __name__=='__main__':
    w=sys.argv[1]; key=sys.argv[2]; a=int(sys.argv[3])
    J=[(p,a,b,key,w) for b in (60,) for a in range(int(sys.argv[4]),int(sys.argv[5])) for p in (0,1)]
    with mp.get_context('spawn').Pool(6) as P:
        for q,r in P.imap(one,J): print('codes' if q[0] else 'orig ',q[1],r)
