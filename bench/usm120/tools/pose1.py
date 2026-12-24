import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds'); e.load_state('games/usm/states/1.dst')
seen={}
R=e.read
row=[]
def h(m):
    r=m.regs(); s=r['r10']; sb=r['r9']; p=R(sb)
    if p: row.append((s,p,R(p+4) ,R(p),R(p+8),R(p+0xc),R(p+0x10),R(p+0x14),r['r14']))
e.on_exec(0x1fff448,h)
w={}
def wr(m):
    r=m.regs(); w[(hex(r['r15']),hex(r['r14']))]=w.get((hex(r['r15']),hex(r['r14'])),0)+1
e.run(3); insts=sorted({x[0] for x in row}); print([hex(i) for i in insts])
hero=insts[0]
for i in insts:
    e.on_write(i,wr);e.on_write(i+0x14,wr)
row.clear()
for f in range(16):
    e.run(1,[(0,9,'RIGHT')])
    print(f,[(hex(a)[4:],hex(b),hex(c),d,g,hex(k),l,hex(n)) for a,b,c,d,g,k,l,n,_ in row]); row.clear()
print(w)
i=insts[0]
for j in range(0,0xf4,4): print(hex(j),hex(R(i+j)),end='; ')
