# where the ARM9 idles, who swaps buffers, who writes scroll registers, OAM DMA
from wm import *
import sys, collections
m=M(1,1); m.load(sys.argv[1]); keys=sys.argv[2]
m.f(keys,n=30)
mem_on(0x04000000,0x04000060,1); mem_on(0x04000540,0x04000544,1); mem_on(0x040000B0,0x040000E0,1); mem_on(0x04000304,0x04000308,1); mem_on(0x04000600,0x04000604,1); mem_on(0x04000060,0x04000070,1); mem_on(0x04001000,0x04001070,1); mem_on(0x04000440,0x04000444,1)
m.f(keys); e=m.events(); e2=[]
for x in e: print(f"{x['line']:3d} pc {x['pc']:08x} lr {x['lr']:08x} {x['addr']:08x} = {x['val']:08x} k{x['kind']}")
