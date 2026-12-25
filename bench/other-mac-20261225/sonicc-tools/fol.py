import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
S=os.environ['S']; st,secs,f0=sys.argv[1:4]; lags=[float(x) for x in sys.argv[4].split(',')]
def one(a):
    m,l=a
    c=[S+'/hb/host2','roms/Sonic Chronicles - The Dark Brotherhood.nds','--secs',secs,'--state-in',f'{S}/{st}.st','--watch','0223CC40','--out',f'{S}/r/fw{m}{l}','--shot',','.join('%.2f'%(i*.1) for i in range(5,int(float(secs)*10)))]
    if m=='p': c+=['--codes','games/sonicc/codes.txt']
    e=dict(os.environ,REFRESH='2' if m=='p' else '1',ARM9X={'o':'1','x':'2','p':'0'}[m],FCOL='103069',FT0=f0)
    if l>=0: e['FOLLOW']=str(l)
    else: e.update(FOLLOW='0',FT0='99')
    o=subprocess.run(c,env=e,capture_output=True,text=True).stdout.splitlines()
    v=[x.split() for x in o if x.startswith('W ')]; hp=[v[0][3]]+[f'{b[1]}:{b[3]}' for a,b in zip(v,v[1:]) if a[3]!=b[3]]
    return m,l,' '.join(x[7:] for x in o if x.startswith('CIRCLE')),hp
with ThreadPoolExecutor(5) as ex:
    for m,l,c,h in ex.map(one,[(m,l) for l in lags for m in 'oxp']): print({'o':'60x1','x':'60x2','p':'120p'}[m],'lag',l,'|',c,'| HP',*h)
