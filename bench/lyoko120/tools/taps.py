"""taps.py : letters typed with short touches at the keyboard: how many get lost or come twice. Counts by the name's length on RAM"""
from prompts import *
def name(m,want):
    b=m.ram.tobytes(); return b
L_='WAXSEZPQ'
def test(R,c,n,seed,delay=None):
    rd=random.Random(seed); m=M(R,4,'t1',c); m.f(0,None,30*R+rd.randint(0,3))
    s=''
    for i in range(7):
        q=rd.choice(L_); s+=q; m.f(0,keys[q],n); m.f(0,None,rd.randint(9*R,13*R))
    m.f(0,None,10*R); b=m.ram.tobytes(); w=('Q'+s)
    ok=w.encode() in b or w.encode('utf-16le') in b
    if not ok: # which prefix-like string is there
        return 0
    return 1
if __name__=="__main__":
    R,n=int(sys.argv[1]),int(sys.argv[2]); r=[test(R,C_ if R==2 else None,n,s) for s in range(10)]
    print('R',R,'touch of',n,'refreshes: names right',sum(r),'of',len(r))
