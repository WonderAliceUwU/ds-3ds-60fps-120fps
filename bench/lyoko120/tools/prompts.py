"""prompts.py : the same touches and presses, at 60 and with the codes, short ones and at odd moments; are the screens at the end the same?"""
from same import *
import random
def do(R,s,c,acts,seed,A=4):
    rd=random.Random(seed); m=M(R,A,s,c); m.f(0,None,5*R)
    for a in acts:
        if a[0]=='tap': 
            n=a[2] if len(a)>2 else 2        # in 1/60 s
            x=n*R if R==1 else max(2,n*R-rd.randint(0,1)); key,t=(a[1],None) if isinstance(a[1],str) else (0,a[1])
            m.f(key,t,x); m.f(0,None,14*R+(rd.randint(0,1) if R>1 else 0))
        elif a[0]=='drag':
            (x0,y0),(x1,y1),n=a[1:]
            m.f(0,(x0,y0),3*R)
            for i in range(n*R): m.f(0,(x0+(x1-x0)*(i+1)//(n*R),y0+(y1-y0)*(i+1)//(n*R)))
            m.f(0,(x1,y1),3*R); m.f(0,None,12*R)
        else: m.f(0,None,a[1]*R)
    e=[]
    for _ in range(40*R if R==1 else 40): m.f(); e.append(m.scr())
    return e
keys={'Q':(27,125),'W':(47,125),'E':(66,125),'A':(38,143),'S':(57,143),'Z':(46,161),'X':(65,161),'P':(203,125)}
T={'t1':[('tap',keys[q],n) for q,n in zip('WAXSEZPQ',(2,1,2,1,3,1,2,1))],
 'a6':[('tap','DOWN',1),('tap','UP',1),('tap','DOWN',2),('tap','DOWN',1),('tap','UP',2)],
 'a6 ':[('tap',(205,165-32),1)],
 't13':[('tap',(170-5,95),1),('tap',(75,112),1),('tap',(218,39),1),('w',50)],
 'hk':[('drag',(23,33),(110,85),12),('tap','A',1),('drag',(235,33),(128,100),8),('drag',(23,63),(100,90),5)],
 'hk ':[('tap',(23,33),1),('w',5),('tap',(110,85),1)],
 't2':[('tap','A',1),('w',60),('tap','A',1),('w',60),('tap',(220,48),1),('w',40)],
 't14':[('tap',(150,100),1),('w',60),('tap',(202-0,22),1),('w',60)]}
names=(sys.argv[1:] or list(T)) if __name__=="__main__" else []
for n in names:
    s=n.strip(); st=M(1,4,s); st.f(0,None,30); base=st.scr()
    o=do(1,s,None,T[n],0); r=[]
    for seed in range(3):
        p=do(2,s,C_,T[n],seed)
        r.append(any((a==b).all() for a in p for b in o)); 
    print(repr(n),'end changed from start',bool((o[-1]!=base).any()),'same end as original',r)
    sheet([o[-1],p[-1]],f'o/pr_{n.strip()}{len(n)-len(s)}.png')
