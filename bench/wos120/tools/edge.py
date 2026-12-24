"""edge.py: comics: in every in-between picture, is each row near the borders one of the values of the pictures around it (moved up to 3 px)?"""
from lib import *
import sys
m=M(0,4,sys.argv[1],C_); F=[]
for i in range(int(sys.argv[2])*2): m.f(); F.append(m.scr()[0])
c=collections.Counter(); ex=[]
for i in range(8,len(F)-4):
    a,b,d=F[i-1],F[i],F[i+1]; s=(a==d)&(b!=a); x=np.nonzero(s)[1]
    for n,sl in (('left 3',x<3),('right 3',x>252),('rest',(x>=3)&(x<=252))): c[n]+=int(sl.sum())
    # border pixels that exist in neither neighbour within 3 px
    for nm,col in (('L',0),('L',1),('R',254),('R',255)):
        near=np.zeros(192,bool)
        for f in (a,d):
            for k_ in range(max(0,col-3),min(256,col+4)): near|=f[:,k_]==b[:,col]
        bad=int((~near).sum()); c['odd '+nm+str(col)]+=bad
        if bad>40: ex.append((i,nm,col,bad))
print(dict(c),'pictures',len(F),ex[:10])
