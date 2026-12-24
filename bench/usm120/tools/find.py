import sys; sys.path.insert(0,'out'); from act import *
S=[(s,i) for s in ('suburb',) for i in range(1,9)]
def go(a):
    s,i=a; tag=f'fd{s}{i}'; h.host(tag,33,'--state-in',h.state(s),'--keys',rk(i,33),'--shot',','.join(f'{x:.2f}' for x in np.arange(5,33,2.5)),'--dump','32.9','--state-out',f'{h.OUT}/fd{i}.mln',arm9='2')
    f=glob.glob(f'{h.OUT}/{tag}_*.ram')[0]; M=open(f,'rb').read(); os.remove(f); sheet(tag,f'out/usm/fd{i}.png',12,.5); return i,actors(M)
with T(4) as p:
    for r in p.map(go,S): print(r)
Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/fd{i}.png'))[:96] for i in range(1,9)])).save('out/usm/fd.png')
