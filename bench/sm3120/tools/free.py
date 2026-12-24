"""free.py: does the original game touch 0x023D4000-0x023D7000 (the caves' place)? any access, no codes"""
from lib import *
import sys
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); m=M(1,2,None if st=='-' else st); m.f(0,None,2)
nz=int(np.count_nonzero(m.ram[0x3D4000:0x3D7000])); mem_on(0x023D4000,0x023D7000,3); c=0
for q,t in seq(sc,n): m.f(q,t); c+=len(m.events())
print(st,sc[:30],'not zero at start',nz,'at end',int(np.count_nonzero(m.ram[0x3D4000:0x3D7000])),'accesses',c)
