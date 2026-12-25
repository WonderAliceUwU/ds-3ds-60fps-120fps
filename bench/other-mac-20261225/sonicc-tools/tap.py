import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
S=os.environ['S']; st,secs,x,y,t0,t1,dt=sys.argv[1:8]; x,y=int(x),int(y); t0,t1,dt=float(t0),float(t1),float(dt); extra=sys.argv[8] if len(sys.argv)>8 else ''
ts=[round(t0+i*dt,4) for i in range(int(round((t1-t0)/dt))+1)]
def one(a):
    m,t=a; k='%.4f:%x:.05'%(t,0x80000000|x<<8|y)+(','+extra if extra else '')
    c=[S+'/hb/host2','roms/Sonic Chronicles - The Dark Brotherhood.nds','--secs',secs,'--state-in',f'{S}/{st}.st','--watch','0223CC40','--keys',k]
    if m=='p': c+=['--codes','games/sonicc/codes.txt']
    e=dict(os.environ,REFRESH='2' if m=='p' else '1',ARM9X={'o':'1','x':'2','p':'0'}[m])
    v=[q.split() for q in subprocess.run(c,env=e,capture_output=True,text=True).stdout.splitlines() if q.startswith('W ')]
    return m,t,[int(v[0][3])]+[int(b[3]) for a,b in zip(v,v[1:]) if a[3]!=b[3]]
with ThreadPoolExecutor(5) as ex: R=list(ex.map(one,[(m,t) for m in 'oxp' for t in ts]))
for m in 'oxp':
    print({'o':'60x1','x':'60x2','p':'120p'}[m],' '.join('%.3f=%s'%(t,'/'.join(map(str,h))) for mm,t,h in R if mm==m))
