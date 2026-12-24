import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
A=[("title","5:A:6",80),("walk","10:START:6 60:DOWN:6 80:DOWN:6 100:DOWN:6 120:A:6 200:B:6 260:START:6",320),
("walk","10:START:6 60:@236,172:6 140:DOWN:6 170:DOWN:6 200:A:6",300),("walk","10:START:6 60:@82,172:6 120:@185,172:6 200:DOWN:6",260),
("title","5:DOWN:6 25:DOWN:6 45:A:6 120:DOWN:6 140:DOWN:6 160:DOWN:6 180:A:6",700),("title","5:DOWN:6 25:DOWN:6 45:A:6 120:A:6 200:DOWN:6 240:RIGHT:6 300:A:6",400),
("title","5:DOWN:6 25:DOWN:6 45:A:6 120:DOWN:6 140:A:6 220:A:6",2400),("-","",1650)]
os.environ["SAV"]="st/s.sav"
def r(a): return subprocess.run(["./py",sys.argv[1],a[0],a[1],str(a[2])],capture_output=True,text=True)
with ThreadPoolExecutor(3) as p:
    for x in p.map(r,A): print(x.stdout+x.stderr[-600:],end='')
