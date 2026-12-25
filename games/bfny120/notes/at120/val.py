"""val.py state script lo hi ADDR[>off...]... : words in steps lo..hi, original | way A"""
from cmpa import *
KN=lambda k:'+'.join(n for n,v in KEY.items() if k&v)
st,s,lo,hi=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
plan=[(0,None)]*8+([(k&~8,None) for k,t in chance(int(s),hi+2)] if s.isdigit() else script(s))
def val(r,e):
    w=lambda a: int(r[(a-0x02000000)//4]) if 0x02000000<=a<0x023CC000 else 0
    p=e.split('>'); v=w(int(p[0],16))
    for q in p[1:]: v=w(v+int(q,16))
    return v
R=[]
for c in (None,1):
    m,a,_=run(st,c and noearly(),plan); R.append(a); del m
for i in range(lo,hi+1): print(i,KN(plan[i-1][0]),' '.join(f'{val(R[0][i],e):X}'+('' if val(R[0][i],e)==val(R[1][i],e) else f'/{val(R[1][i],e):X}') for e in sys.argv[5:]))
