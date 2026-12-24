from wm import *
import sys,collections
# at which half does each step's swap land; line and phase of: step start, present, swap
m=M(2,4,sys.argv[1],CODES); m.f(n=20); A={0x2020ab4:'step',0x2021350:'wait'}; exec_on(*A); mem_on(0x4000540,0x4000544); fr=0; out=[]
for i in range(int(sys.argv[2])):
    m.f(); e=m.events()
    out.append(' '.join((A.get(int(x['pc']),'swap') if int(x['addr'])!=0x4000540 else 'swap')+'@%d'%x['line'] for x in e))
for k,v in collections.Counter(out).most_common(14): print(v,k)
