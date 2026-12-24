import sys; sys.path.insert(0,'out'); from act import *
frm=sys.argv[1].split(','); out=sys.argv[2]; SEC=float(sys.argv[3]); n=int(sys.argv[4]); RT=float(sys.argv[5]) if len(sys.argv)>5 else .8
def go(a):
    s,i=a; src=h.state(s) if s in h.STATES else f'{h.OUT}/{s}.mln'; tag=f'f3{out}{s}_{i}'
    h.host(tag,SEC,'--state-in',src,'--keys',rk(200+i,SEC,RT),'--shot',','.join(f'{x:.2f}' for x in np.arange(SEC/12,SEC,SEC/12.1)),'--dump',f'{SEC-.1:.1f}','--state-out',f'{h.OUT}/{out}_{s}_{i}.mln',arm9='2')
    f=glob.glob(f'{h.OUT}/{tag}_*.ram')[0]; M=open(f,'rb').read(); os.remove(f); sheet(tag,f'out/usm/{tag}.png',12,.5); return a,actors(M),tag
R=[]
with T(4) as p:
    for a,r,t in p.map(go,[(s,i) for s in frm for i in range(n)]): print(a,[(x[3],x[4]) for x in r]); R.append(t)
Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/{t}.png'))[:96] for t in R])).save('out/usm/fd.png')
