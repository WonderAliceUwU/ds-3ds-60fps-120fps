import os,sys
from collections import Counter
S=os.environ['S']; f=sys.argv[1]; a,b=float(sys.argv[2]),float(sys.argv[3])
R=[l.split() for l in open(f'{S}/r/{f}.log') if l.startswith('B ') and a<=float(l.split()[1])<b]
for q in range(2,len(R[0])):
    ch=[y[q]!=x[q] for x,y in zip(R,R[1:])]; idx=[i for i,c in enumerate(ch) if c]; n=Counter(y[q].split(':')[0] for y in R).most_common(1)
    print(f,'box',q-2,'polys',n,'changes/s %.1f'%(sum(ch)/(b-a)),'gaps',dict(Counter(j-i for i,j in zip(idx,idx[1:])).most_common(6)),''.join('#' if c else '.' for c in ch[:70]))
