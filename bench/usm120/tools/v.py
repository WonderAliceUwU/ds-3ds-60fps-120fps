import sys; sys.path.insert(0,'out')
from g import host
from concurrent.futures import ThreadPoolExecutor as T
C="<repo>/out/c.txt"
sh=lambda a,b,n:",".join(f"{a+(b-a)*i/(n-1):.2f}" for i in range(n))
P=lambda t0,n,k="1",d=0.35,l=.1:",".join(f"{t0+d*i:.2f}:{k}:{l}" for i in range(n))
KV="0.3:10:29,"+P(0.7,22,"2",1.3,0.2)+","+P(1.0,22,"2",1.3,0.2)+","+P(3,50,"1",.5)
KS="0.3:10:59,"+P(0.7,37,"2",1.6,0.2)+","+P(1.1,37,"2",1.6,1.0)+","+P(8,40,"1",1.1)
J=[("v0","L2",30,KV,sh(1,29.5,24),dict()),("v1","L2",30,KV,sh(1,29.5,24),dict(r="0",a="4",codes=C)),
("s0","L1",60,KS,sh(1,59.5,32),dict()),("s1","L1",60,KS,sh(1,59.5,32),dict(r="0",a="4",codes=C))]
def f(j): return j[0],host(*[j[0],j[2],j[3],j[4]],**{**j[5],"in":j[1]})
with T(4) as p:
    for n,t in p.map(f,J): print(n,[l for l in t.splitlines() if l.startswith('t ')])
from PIL import Image
for q in 'vs':
    a,b=Image.open(f'out/usm/{q}0.png'),Image.open(f'out/usm/{q}1.png'); S=Image.new('RGB',(a.width,a.height+b.height)); S.paste(a,(0,0));S.paste(b,(0,a.height)); S.save(f'out/usm/{q}.png')
