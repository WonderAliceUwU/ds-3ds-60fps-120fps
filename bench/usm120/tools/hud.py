import sys; sys.path.insert(0,'out'); from io_ import *
from concurrent.futures import ThreadPoolExecutor as T
from pos import xy
def go(a):
    st,sd,c=a; return a,rec(f'hu{st}{sd}{c[4]}',20,'--state-in',h.state(st),'--keys',h.random_keys(sd,20),arm9='0',codes=c,shots=np.arange(1,20,1.6))
L=[(s,i,c) for i,s in enumerate(('chinatown','park','football','suburb'),1) for c in ('out/old.txt','out/new.txt')]
with T(4) as p: R={a:d for a,d in p.map(go,L)}
for st,i,c in L[::2]:
    o,n=R[(st,i,c)]['oam'],R[(st,i,'out/new.txt')]['oam']; sheet(f'hu{st}{i}n','out/usm/hud_%s.png'%st,12,.45)
    for f in glob.glob(f'{h.OUT}/hu{st}{i}*.ppm'): os.remove(f)
    m=min(len(o),len(n)); X,Y=xy(o[:m]);U,V=xy(n[:m]); on=(((o[:m,:,0]>>8&3)!=2)&((n[:m,:,0]>>8&3)!=2)&(o[:m,:,1]==n[:m,:,1])&((o[:m,:,0]&255)!=192))
    d=np.maximum(abs(X-U),abs(Y-V))*on; mv=(o[1:m]!=o[:m-1]).any((1,2)).sum()
    print(st,'refreshes',m,'oam changes old',mv,'new',(n[1:m]!=n[:m-1]).any((1,2)).sum(),'diff hist',np.bincount(d.max(1).clip(0,20)).tolist(),'worst entries',[(int(k),int((d[:,k]>1).sum())) for k in np.argsort(-(d>1).sum(0))[:4]])
print('----')
for st,i,c in L[::2]:
    o,n=R[(st,i,c)]['oam'],R[(st,i,'out/new.txt')]['oam']; m=min(len(o),len(n)); X,Y=xy(o[:m]);U,V=xy(n[:m]); on=(((o[:m,:,0]>>8&3)!=2)&((n[:m,:,0]>>8&3)!=2)&(o[:m,:,1]==n[:m,:,1])&((o[:m,:,0]&255)!=192)); d=np.maximum(abs(X-U),abs(Y-V))*on
    last=-99; cnt=0
    for t in np.nonzero(d.max(1)>2)[0]:
        if t-last>60 and cnt<4:
            k=int(d[t].argmax()); r=range(t-4,min(t+14,m)); cnt+=1
            print(st,t,'e',k,'\n  old',' '.join(f'{X[a,k]},{Y[a,k]}' for a in r),'\n  new',' '.join(f'{U[a,k]},{V[a,k]}' for a in r)); last=t
