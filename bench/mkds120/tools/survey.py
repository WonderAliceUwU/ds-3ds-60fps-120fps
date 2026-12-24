# every course: animation frames changing per step; pairs written twice; writes during the drawing (after 0x02062284)
import sys;sys.path.insert(0,'tools');sys.path.insert(0,'/private/tmp/claude-501/s/956255350377/scratchpad')
from wm import *; from collections import Counter,defaultdict
st=sys.argv[1]; m=M('mkds120',1,4,st); m.f(n=300)
exec_on(0x02064628,0x02087E84,0x02015284,0x0201578C,0x2015BA8,0x02062284,0x0203A0DC)
step=0;dr=0;W=defaultdict(dict);K={};mul=Counter();ind=Counter();rd=Counter();D=defaultdict(Counter);fr=Counter()
for i in range(900):
    m.f(['A','A+RIGHT','A','A+LEFT'][i//40%4])
    for e in events():
        pc=int(e['pc'])
        if pc==0x0203A0DC: step+=1;dr=0
        elif pc==0x02062284: dr=1
        elif pc in(0x02064628,0x02087E84):
            o,v=int(e['r0']),int(e['r2']); K.setdefault(o,'?')
            w=W[o]
            if step in w and w[step]!=v: mul[o]+=1
            if dr: ind[o]+=1
            if step-1 in w: D[o][v-w[step-1]]+=1
            else: D[o]['new']+=1
            if v&0xfff: fr[o]+=1
            w[step]=v
        else:
            o=int(e['r1']); rd[o,{0x02015284:'JNT',0x0201578C:'SRT',0x2015BA8:'PAT'}[pc]]+=1
print(st,'steps',step)
for (o,n),c in sorted(rd.items(),key=lambda x:x[0][1]):
    r=m.r(o+8); print(f'  {n} {o:08X} frames {m.r(r+4)&0xffff} fl {m.r(r+8) if n=="JNT" else m.r(r+4)>>16&255:X} reads {c} multi {mul[o]} indraw {ind[o]} frac {fr[o]}',D[o].most_common(4))
