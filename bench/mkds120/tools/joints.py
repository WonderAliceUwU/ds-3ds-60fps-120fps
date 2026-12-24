import sys;sys.path.insert(0,'tools')
from wm import *; from collections import Counter,defaultdict
st=sys.argv[1]; m=M('mkds120',2,4,st,True); m.f(n=10); exec_on(0x0203A378,0x02015284,0x02014C5C)
D=defaultdict(Counter); last={}; cur=None; half=False; step=0; draws={}
for i in range(40*120):
    m.f(['A','A+RIGHT','A+R+RIGHT','A+LEFT','A+R+LEFT','A'][i//80%6])
    for e in events():
        pc=int(e['pc'])
        if pc==0x0203A378: step+=1
        elif pc==0x02015284: cur=(int(e['r1']),int(e['r0'])); 
        else:
            f=int(e['r2']); h=int(e['lr'])!=0x020152B0; d=draws.setdefault((cur,step),[]); 
            if not d or d[-1]!=(h,f): d.append((h,f))
R=defaultdict(Counter)
for (c,s),d in draws.items():
    p=draws.get((c,s-1)); 
    if not p: R[c]['first step']+=1; continue
    x,y=p[-1][1],d[-1][1]
    if len({f for h,f in d if not h and f==f})>1 : R[c]['several']+=1
    elif x==y: R[c]['still']+=1
    elif any(h for h,f in d): R[c]['half']+=1
    else: R[c][f'moved, whole {(y-x)/4096:.0f}']+=1
sh=sum(m.r(0x021D9C58+16*k+12)==0x80000000 for k in range(64)); us=sum(m.r(0x021D9C58+16*k)!=0 for k in range(64))
print(st,'lines used',us,'shared',sh,'; '.join(f'{c[0]:X}/{m.rh(c[1]+4)} {dict(v)}' for c,v in R.items()))
