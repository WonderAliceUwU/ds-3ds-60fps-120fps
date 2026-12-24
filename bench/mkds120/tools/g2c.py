
import pickle,sys,numpy as np
S='<temp>/'
for st in sys.argv[1:]:
    o,n=[pickle.load(open(S+f'g2_{st}_{v}.pk','rb')) for v in('old','new')]; same=ch=0
    # parity of the half-way pictures: 0 = first of its step
    for k in sorted(o):
        a=np.array(o[k]);b=np.array(n.get(k,[[0]*8])) 
        if k[0] or len(a)<100: continue
        if a.shape==b.shape and (a==b).all(): same+=1; continue
        ch+=1
        print(st,f'{k[1]:08X} n{a[:,2].mean():.0f} dist {a[:,3].mean():.1f} seen {len(a)}/{len(b)}  off px median/mean/95%: {np.median(a[:,0]):.3f} {a[:,0].mean():.3f} {np.percentile(a[:,0],95):.2f} -> {np.median(b[:,0]):.3f} {b[:,0].mean():.3f} {np.percentile(b[:,0],95):.2f}  slide {np.nanmean(abs(a[:,4])):.1f},{np.nanmean(abs(a[:,6])):.1f}')
    print(st,'textures exactly as before',same,'changed',ch)
