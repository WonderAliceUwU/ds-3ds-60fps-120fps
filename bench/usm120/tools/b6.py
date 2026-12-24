import sys; sys.path.insert(0,'out'); from io_ import *
from b2j import J
from concurrent.futures import ThreadPoolExecutor as T
A=sys.argv[1] if len(sys.argv)>1 else '0'
def go(n):
    s,sec,k=J[n]; t0=5 if n=='opt' else 0
    return n,rec('n'+n,sec,*(['--state-in',h.state(s)] if s else []),'--keys',k,arm9=A,codes='out/new.txt',io0=t0,shots=np.arange(t0+.3,sec,(sec-t0)/24))
if __name__=='__main__':
  with T(3) as p:
   for n,d in p.map(go,J):
    print('####',n); sheet('n'+n,f'out/usm/n_{n}.png',12,.45); np.save(f'out/{n}.npy',d)
    for s in np.arange(d['t'][0]//1e6,d['t'][-1]/1e6,1):
        x=d[(d['t']>=s*1e6)&(d['t']<(s+1)*1e6)]
        ch=(x['oam'][1:]!=x['oam'][:-1]).any((1,2)).sum(); print(f"{s:.0f}: n{len(x)} oam {ch} vb {x['vc'][-1]-x['vc'][0]}",end=' | ')
    print()
  Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/n_{n}.png')) for n in J])).save('out/usm/n.png')
