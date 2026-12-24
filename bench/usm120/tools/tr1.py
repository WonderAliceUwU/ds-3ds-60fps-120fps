import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds'); e.load_state('games/usm/states/1.dst'); e.run(3)
R=e.read
def vt(o): v=R(o); return hex(o),hex(v),[f'{R(v+4*i):08X}' for i in range(12)]
g=0x21b2744
print(vt(g+4),hex(R(g+0x20)),hex(R(g+0x24)))
for x in(R(g+0x20),R(g+0x24)):
    if x: print(vt(x))
