import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds');R=e.read
objs={}
def h(m):
    r=m.regs();o=r['r0'];objs.setdefault(o,[]).append([m.read(o+8+4*k,'s32') for k in range(12)]+[hex(m.read(o+4))])
e.on_exec(0x2083e48,h)
for st,keys in (('4',[(5,200,'RIGHT')]),('2',[])):
    e.load_state(f'games/usm/states/{st}.dst'); objs.clear(); e.run(40,keys)
    for o,v in objs.items():
        print(st,hex(o),len(v)); 
        for x in v[20:24]: print('   ',x)
