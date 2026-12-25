import sys,os
S=os.environ['S'];R=[l.split() for l in open(f'{S}/r/{sys.argv[1]}.log') if l.startswith('R ')]
a,b=float(sys.argv[2]),float(sys.argv[3]); L=[(float(q[1]),int(q[2])!=int(p[2]),p[4]!=q[4],q[6]!='0',q[7]!='0') for p,q in zip(R,R[1:]) if a<=float(q[1])<b]
for i in range(0,len(L),120): 
    print('%.2f'%L[i][0]); [print('  ',n,''.join('#' if x[k] else '.' for x in L[i:i+120])) for n,k in(('step',1),('top ',3),('bot ',4))]
