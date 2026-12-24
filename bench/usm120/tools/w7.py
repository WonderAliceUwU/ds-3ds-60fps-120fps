import sys; sys.path.insert(0,'out'); from act import *
def go(s):
    tag=f'st{s}'; ts=np.arange(3.5,9,.33)
    h.host(tag,9.3,'--state-in',h.OUT+'/lev8.mln','--keys',rk(s,26,.92),'--shot',','.join(f'{t:.2f}' for t in ts),arm9='2'); sheet(tag,f'out/usm/{tag}.png',17,.45); return tag
def st(s,t):
    h.host(f'mk{s}{t}',t,'--state-in',h.OUT+'/lev8.mln','--keys',rk(s,26,.92),'--state-out',f'{h.OUT}/st{s}_{int(t*10)}.mln','--dump',','.join(f'{t-.3+.0061*i:.3f}' for i in range(12)),arm9='2')
    best=[]
    for f in glob.glob(f'{h.OUT}/mk{s}{t}_*.ram'):
        M=open(f,'rb').read(); os.remove(f); best=max(best,actors(M),key=len)
    return s,t,[(a[2],a[3],a[4]) for a in best]
with T(4) as p:
    a=p.map(go,[202,203,204]); b=p.map(lambda x:st(*x),[(202,4.6),(202,5.6),(202,6.6),(202,7.6)]); a=list(a); [print(*x) for x in b]
Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/{t}.png'))[:86] for t in a])).save('out/usm/st.png')
