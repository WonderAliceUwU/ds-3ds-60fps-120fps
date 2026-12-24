import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds'); e.load_state('games/usm/states/1.dst'); e.run(3)
R=e.read
for lst in (0x23c2ebc,0x23c2ed4):
    n=R(lst+0xc)
    print('list',hex(lst))
    while n!=lst+8:
        o=R(n); v=R(o); print(' ',hex(o),'vt',hex(v),' '.join(f'{R(v+4*i):08X}' for i in range(8))); n=R(n+4)
