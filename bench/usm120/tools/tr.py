"""trace of function entries in one step"""
import sys;sys.path.insert(0,'tools')
from ds import Emu
st=sys.argv[1]; keys=sys.argv[2]; pre=int(sys.argv[3])
e=Emu('roms/Ultimate Spiderman.nds'); e.load_state(st)
fs=[int(l.split('\t')[0],16) for l in open('out/gh2/g/functions.tsv').read().splitlines()[1:]]
fs=[f for f in fs if f%4==0 and (f>=0x2000800 or f<0x2000000)]
e.run(pre,[(0,999,keys)])
log=[]
sp0=None
for f in fs:
    def h(m,f=f):
        r=m.mem.register_arm9; log.append((f,r[14],r[13]))
    e.on_exec(f,h)
e.run(2,[(0,999,keys)])
# from one sync to the next
ix=[i for i,l in enumerate(log) if l[0]==0x205ca8c]
print(len(log),ix)
seg=log[ix[0]:ix[1]+1]
st=[];
with open(sys.argv[4],'w') as o:
    for f,lr,sp in seg:
        while st and st[-1]<=sp: st.pop()
        o.write('  '*len(st)+f'{f:08X} lr={lr:08X}\n'); st.append(sp)
