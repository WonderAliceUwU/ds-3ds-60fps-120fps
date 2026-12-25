# ps.py LOG [bin] : per time bin: steps, 3D draws, geometry, images any / top / bottom
import sys,os
S=os.environ['S'];b=float(sys.argv[2]) if len(sys.argv)>2 else 1
R=[l.split() for l in open(f'{S}/r/{sys.argv[1]}.log') if l.startswith('R ')]; B={}
for a,c in zip(R,R[1:]):
    q=B.setdefault(int(float(c[1])/b),[0]*6); q[0]+=int(c[2])-int(a[2]); q[1]+=a[3]!=c[3]; q[2]+=a[4]!=c[4]; q[3]+=c[6]!='0' or c[7]!='0'; q[4]+=c[6]!='0'; q[5]+=c[7]!='0'
print(sys.argv[1],'t: steps draws geom images top bottom (/s)')
for k in sorted(B): print('%5.1f:'%(k*b),*['%4d'%(x/b) for x in B[k]])
