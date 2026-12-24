import sys; sys.path.insert(0,'out'); from io_ import *
import subprocess
A=sys.argv[1]; st,k=(('slots','') if sys.argv[2]=='s' else ('levels',''))
def go(codes,ref=None):
    d=rec('fi',2.6,'--state-in',h.state(st),*(['--keys',k] if k else []),arm9=A,codes=codes,refresh=ref,io0=1.5,shots=[1.6+i/119.65 for i in range(12)]); return d
d=go('out/new.txt'); o=d['oam'][:,:128]
f=sorted(glob.glob(f'{h.OUT}/fi_*.ppm')); 
c=[]
for i in range(0,24):
    e=o[i]; x=(e[:,0]>>16&511).astype(int); x=np.where(x>300,x-512,x); y=(e[:,0]&255).astype(int); c.append((x[-1],))
print(len(d),'oam changes',(o[1:]!=o[:-1]).any((1,2)).sum(),(d['oam'][1:,128:]!=d['oam'][:-1,128:]).any((1,2)).sum())
