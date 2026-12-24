import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds'); e.load_state('games/usm/states/1.dst')
def o(m):
    r=m.regs(); v=m.read(r['r0']); print('state obj',hex(r['r0']),'vt',hex(v),[hex(m.read(v+4*i)) for i in range(8)])
e.on_exec(0x1ffd8a0,o)
for a in (0x21475c0,0x21475c4,0x21475c8,0x21475bc,0x214824c):
    p=e.read(a); v=e.read(p) if 0x2000000<p<0x2400000 else 0
    print(hex(a),hex(p),hex(v),[hex(e.read(v+4*i)) for i in range(6)] if 0x2000000<v<0x2400000 else '')
e.run(2)
