import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds');R=e.read
import collections
for st in '1234':
    e.load_state(f'games/usm/states/{st}.dst'); e.run(3)
    h=[R(0x213cee8+4*i) for i in range(5)]
    print(st,[hex(x) for x in h]); 
    for x in h:
        if 0x2000000<x<0x23f0000: print('   ',hex(x),[hex(R(x+4*j)) for j in range(16)])
