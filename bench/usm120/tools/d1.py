import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds')
print(e.e.backup.import_file('out/usm/w.sav',512) )
e.e.reset()
L={'1':['LEFT','LEFT'],'2':['LEFT','LEFT','LEFT'],'3':['LEFT'],'4':[]}[sys.argv[1]]
K=[(28,'A'),(31,'A')]+[(34+1.5*i,k) for i,k in enumerate(L)]+[(34+1.5*len(L)+d,'A') for d in (0,3.5,5.5,7.5,9.5,11.5)]
inp=[(int(t*60),10,k) for t,k in K]
import time;t=time.time()
for i in range(8):
    e.run(400,[(a-i*400,b,k) for a,b,k in inp]); e.screenshot(f'out/usm/d{sys.argv[1]}_{i}.png')
print(time.time()-t); e.save_state('games/usm/states/'+sys.argv[1]+'.dst')
