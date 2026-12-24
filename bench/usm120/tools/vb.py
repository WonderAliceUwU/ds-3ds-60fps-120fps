import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds');R=e.read
for st in '1234':
    e.load_state(f'games/usm/states/{st}.dst')
    n=R(0x2145c54); print(st,n,[hex(R(0x2145c34+4*i)) for i in range(n)],[hex(R(x)) for x in (0x21475bc,0x21475c0,0x21475c4,0x21475c8)])
