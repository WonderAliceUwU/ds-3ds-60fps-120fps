from wm import *
import sys,collections
# icon.py : icons of the city's map against each layer, in every picture: jumps of (icon - layer) from one picture to the next
orig=len(sys.argv)>1; m=M(1,2,'h_city','heap.txt') if orig else M(2,4,'h_city',CODES); mem_on(0x04001010,0x0400101C); cur={}; A=[]; n=200 if orig else 400
for i in range(n):
    s=i if orig else i//2; m.f(0,(60,60) if s<40 else (200,150) if s<120 else (20,150)); 
    for x in m.events(): cur[int(x['addr'])]=int(x['val'])
    o=m.oam[0x400:0x800].view('<u2').reshape(-1,4); A.append((dict(cur),{int(q[2]):(int(q[1])&511,int(q[0])&255) for q in o if (int(q[0])>>8&3)!=2 and int(q[0])&255<192}))
s9=lambda v:(v+256)%512-256
for a in(0x04001010,0x04001014,0x04001018):
    r=collections.defaultdict(list)
    for i in range(6,len(A)):
        (c0,o0),(c1,o1)=A[i-1],A[i]
        d=s9(c1[a]-c0[a])
        for t in o1:
            if t in o0 and abs(s9(o1[t][0]-o0[t][0]))<30: r[t].append((s9(o1[t][0]-o0[t][0]),d))
    for t,v in r.items():
        mv=[x for x in v if x[0]]; 
        if len(mv)<20: continue
        q=[x[0]+x[1] for x in v]; c=collections.Counter(q)
        if a==0x04001010 and t%8==0: print('orig' if orig else 'codes',hex(a),'icon tile',hex(t),'moves',len(mv),'icon+layer step',dict(c))
