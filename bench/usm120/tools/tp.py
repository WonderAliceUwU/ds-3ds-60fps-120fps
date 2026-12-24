import sys; sys.path.insert(0,'out'); from act import *
def go(c):
    tag='tp'+('n' if c else 'o'); mo=f'{h.OUT}/{tag}.mem'; h.host(tag,4.5,'--state-in',h.OUT+'/thug0.mln','--gkeys','4:800:114,60:40:30','--mem','23385b0:d0,2258f70:30','--memout',mo,codes=c,arm9='4' if c else '2')
    D=np.fromfile(mo,dtype=[('t','<u4'),('g','<u4'),('q','<u4'),('T','<i4',52),('m','<i4',12)]); g=D['g'].astype(int)-int(D['g'][0]); X=D['T']; P=np.array([X[r,10+12*(1-(X[r,35]&1))+9:][:3] for r in range(len(X))])
    print(tag,'position',[(int(g[k]),P[k].tolist()) for k in [0]+[k for k in range(1,len(g)) if (P[k]!=P[k-1]).any()]][:14]); print('  root',[(int(g[k]),int(D['m'][k,11])) for k in range(len(g)) if g[k] in (60,96,102,106,110,114,118,122,240,260)][::2])
go(None); go('out/new.txt')
