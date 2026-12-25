import sys,os
S=os.environ['S'];n=sys.argv[1];b=float(sys.argv[2]); T={}
for m in 'oxp':
    R=[l.split() for l in open(f'{S}/r/{n}{m}.log') if l.startswith('R ')]
    for a,c in zip(R,R[1:]):
        q=T.setdefault(int(float(c[1])/b),{}).setdefault(m,[0,0,0]); q[0]+=int(c[2])-int(a[2]); q[1]+=c[6]!='0' ; q[2]+=c[7]!='0'
print(n,'steps/top/bottom per s: orig | x2 | patch')
for k in sorted(T): print('%5.1f'%(k*b),' | '.join('%4d%4d%4d'%tuple(x/b for x in T[k].get(m,[0,0,0])) for m in 'oxp'))
