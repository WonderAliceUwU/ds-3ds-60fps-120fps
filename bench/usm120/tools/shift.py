import exact; from exact import *
NS=[58,60,62,64,100,101,102,103]; exact.G0=g0('chinatown')
with T(3) as p: R=list(p.map(one,[('walk',n,None,'1','1') for n in NS]+[('walk',n,'out/new.txt','4','0') for n in NS]+[('walk',n,None,'4','1') for n in NS]))
a,b=0x28E000//4,0x298C00//4; O,X,Y=R[:8],R[8:16],R[16:]
for i,n in enumerate(NS): print(n,'new vs original at steps',[(m,int((O[j][a:b]!=X[i][a:b]).sum())) for j,m in enumerate(NS) if abs(m-n)<4],'orig x4 vs x1',int((O[i][a:b]!=Y[i][a:b]).sum()))
s=0x021475C0
for i,n in enumerate(NS[:4]):
  for t,r in (('orig',O[i]),('new',X[i])):
    q=(int(r[(s-0x2000000)//4])-0x2000000)//4; print(n,t,'streamer',[f'{int(v):X}' for v in r[q:q+22]])
