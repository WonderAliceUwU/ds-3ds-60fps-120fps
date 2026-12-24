import sys; sys.path.insert(0,'out'); from act import *
L=[tuple(map(int,x.split(':'))) for x in sys.argv[2].split(',')]; pre=sys.argv[1]; out=sys.argv[3]; SEC=float(sys.argv[4]) if len(sys.argv)>4 else 24
def go(a):
    s,i=a; tag=f'g{out}{s}_{i}'; h.host(tag,SEC,'--state-in',f'{h.OUT}/{pre}{s}.mln','--keys',rk(100+i,SEC,.75),'--shot',','.join(f'{x:.2f}' for x in np.arange(1.5,SEC,(SEC-1.5)/12)),'--dump',f'{SEC-.1:.1f}','--state-out',f'{h.OUT}/{out}{s*10+i}.mln',arm9='2')
    f=glob.glob(f'{h.OUT}/{tag}_*.ram')[0]; M=open(f,'rb').read(); os.remove(f); sheet(tag,f'out/usm/{tag}.png',12,.5); return a,actors(M),tag
R=[]
with T(4) as p:
    for a,r,t in p.map(go,L): print(a[0]*10+a[1],[(x[3],x[4]) for x in r]); R.append(t)
Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/{t}.png'))[:96] for t in R])).save('out/usm/fd.png')
