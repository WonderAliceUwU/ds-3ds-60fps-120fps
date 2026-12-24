import sys; sys.path.insert(0,'out'); from act import *
def hits(a,b,every=13): return ','.join(f'{t}:1:5' for t in range(a,b,every))
P='4:800:114,60:40:30'
B={'L1':P+',120:20:14,'+hits(140,560),'L2':P+',110:20:26,'+hits(200,560),'L3':P+',200:20:20,'+hits(224,560),'S':'4:20:20,40:800:101,80:40:20,120:10:20,'+hits(145,560)}
def go(a):
    n,c,x=a; tag=f'be{n}{c[-7:-4] if c else "o"}'; st='street' if n=='S' else 'thug0'
    h.host(tag,9.6,'--state-in',f'{h.OUT}/{st}.mln','--gkeys',B[n],'--shot',','.join(f'{t:.2f}' for t in np.arange(1,9.5,.45)),'--dump',','.join(f'{9.3+.0061*i:.3f}' for i in range(12)),codes=c,arm9=x)
    sheet(tag,f'out/usm/{tag}.png',19,.42); best=[]
    for f in glob.glob(f'{h.OUT}/{tag}_*.ram'):
        M=open(f,'rb').read(); os.remove(f); best=max(best,actors(M),key=len)
    return tag,[(q[3],q[4][0]) for q in best if q[4][0]>0]
if __name__=='__main__':
    J=[(n,c,x) for n in B for c,x in ((None,'2'),('out/new.txt','4'))]
    with T(4) as p: r=list(p.map(go,J))
    for q in r: print(*q)
    Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/{t}.png'))[:80] for t,_ in r])).save('out/usm/beat.png')
