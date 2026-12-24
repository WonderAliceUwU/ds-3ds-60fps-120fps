import json,subprocess,sys,os,re
from concurrent.futures import ThreadPoolExecutor
b=json.load(open('games/fof120/tests/punch_time.json')); os.makedirs('out/fof120/t/sh',exist_ok=True)
import shutil
def one(a):
    v,k=a; d=f'games/fof120/tests/_{v}{k}.json'; j=dict(b); j['inputs']=[[x[0]+k,x[1],x[2]] for x in b['inputs']]; json.dump(j,open(d,'w'))
    r=subprocess.run(['../ds-60fps/.venv/bin/python','tools/test.py',d],capture_output=True,text=True).stdout; os.remove(d)
    m=re.search(r'ehp\s+(-?\d+)\s+(-?\d+)',r); s=re.search(r'patch ([\d.]+)',r); return (k,int(m[1])>>12,int(m[2])>>12,s[1])
for v,f in (('new','new.txt'),):
    shutil.copy('out/fof120/t/'+f,'games/fof120/codes.txt')
    with ThreadPoolExecutor(4) as e: print(v,'(shift, original hp, patch hp, steps/s)',list(e.map(one,[(v,k) for k in (0,1,2,3,4,5,7,9)])))
shutil.copy('out/fof120/t/new.txt','games/fof120/codes.txt')
