import sys,os,time,numpy as np
si,tag=sys.argv[1:3]; new=os.environ['NEWW']=='1'; sys.argv=['x','-*1','999999',tag,si]
src=open('out/wide/duo.py').read(); i=src.index("src=src.replace(\"if si"); exec("src=open('out/wide/cold.py').read()\n"+src[i:src.index("def on(")])
sys.path.insert(0,'out/wide'); import ov; os.environ.get('NATIVE') or ov.overlay(e)
from hz120 import steps
b=0xABBCF0 if e.read(0xABBCF0) in(0xE2800010,0xE2800040) else 0xAF1A34
e.write(b,0xE2800040 if new else 0xE2800010,4); e.write(b+4,0xE3500E18 if new else 0xE3500E12,4)
r=[]
for f,(k,t) in enumerate(steps("LEFT*200,RIGHT*400,-*20,X*6,-*200")):
    e.touch=None; t0=time.perf_counter(); e.step(k); r.append((time.perf_counter()-t0)*1e3)
w,m=np.array(r[30:600]),np.array(r[680:]); print(tag,'walk mean %.2f p95 %.2f ms | menu mean %.2f p95 %.2f'%(w.mean(),np.percentile(w,95),m.mean(),np.percentile(m,95)))
