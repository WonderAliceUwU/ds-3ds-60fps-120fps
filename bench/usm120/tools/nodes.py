import sys;sys.path.insert(0,'tools')
from ds import Emu
import collections
e=Emu('roms/Ultimate Spiderman.nds'); 
for st,keys in (('1',[(5,150,'RIGHT'),(60,10,'B'),(100,8,'Y'),(160,8,'Y'),(175,8,'B'),(183,60,'B')]),('2',[(5,100,'RIGHT'),(120,8,'Y'),(150,8,'B')]),('3',[(5,100,'RIGHT'),(150,8,'B')]),('4',[(5,200,'RIGHT'),(40,8,'B'),(60,8,'Y')])):
    e.load_state(f'games/usm/states/{st}.dst')
    C=collections.Counter();U=collections.defaultdict(set)
    def h(m):
        r=m.regs(); k=(m.read(r['r8']+8),hex(m.read(r['r0'])),hex(r['r2'])); C[k]+=1; U[k].add(r['r0'])
    e.on_exec(0x1fff280,h)
    N=e.run(240,keys)
    e.on_exec(0x1fff280,None)
    print('state',st)
    for k,v in sorted(C.items()): print('  list',*k,'calls',v,'objs',len(U[k]))
    e.screenshot(f'out/usm/n{st}.png')
