# flat.py state tag script shots : per VBlank, the flat pieces of the bottom screen (guest px, x0 y0 x1 y1, texture)
import sys,os
si,tag,scr,sh=sys.argv[1:5]; SH={int(x) for x in sh.split(',')}; sys.argv=['x','-*1','999999',tag,si]
src=open('out/wide/duo.py').read(); i=src.index("src=src.replace(\"if si"); exec("src=open('out/wide/cold.py').read()\n"+src[i:src.index("def on(")])
sys.path.insert(0,'out/wide'); import ov; ov.overlay(e)
from hz120 import steps
import re; log=open(f'out/wide/fl_{tag}.txt','w'); prev=None; D=f'out/wide/fl_{tag}.dd'
for f,(k,t) in enumerate(steps(scr)):
    open(D,'w').close(); os.environ['DUMPD']=D; e.touch=t; e.step(k); P=[]
    for l in open(D):
        m=re.match(r'hh (\d+) n (\d+) ok (\d) x (\S+) (\S+) y (\S+) (\S+) w (\S+) max \S+ tex (\d) (\S+) (\S+) f(\S+)',l)
        if not m or m[1]!='160': continue
        if m[3]=='1' and abs(float(m[8])-1)<1e-3: P.append('%.0f %.0f %.0f %.0f %s'%(160+160*float(m[4]),120-120*float(m[7]),160+160*float(m[5]),120-120*float(m[6]),m[11] if m[9]=='1' else '-'))
        elif m[3]=='0' and 'n ' in l and 'flat 0.75' in l and int(m[2])>6: P.append('BIG n%s %s %s'%(m[2],m[11],m[8]))
    pass
    if P and P!=prev: log.write(f'== {f}\n'+'\n'.join(P)+'\n'); prev=P
    if f in SH: e.screenshot(f'out/wide/fl_{tag}_{f}.png')
print(tag,'done')
