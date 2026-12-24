"""win.py ref a9 codes : tap 1 of the POW at every 1/60 s; prints the item's life and the result of each tap"""
import sys; from pow import *
cfg=(int(sys.argv[1]),int(sys.argv[2])); codes=sys.argv[3]; x=(128,46)
_,L0=follow(cfg,codes,'powA',[],7.6)
def life(L_,id_i):
    ids=[]; 
    for t,q in L_:
        for it in q:
            if it[0] not in ids: ids.append(it[0])
    i=ids[id_i]; born=[t for t,q in L_ if any(z[0]==i for z in q)][0]; dead=[t for t,q in L_ if any(z[0]==i and z[2] in(0,1) for z in q)]
    st=[z[2] for t,q in L_ for z in q if z[0]==i][-1]; return born,(dead or [None])[0],st
print(sys.argv[1:],'lives',[life(L_:=L0,k) for k in (0,1,2)],'end',L0[-1][0])
b,d,_=life(L0,1); R=[]; t=b-.1
while t<d+.05:
    m,l=follow(cfg,codes,'powA',[(t,x,.05)],d+.3); 
    try: q=life(l,1); R.append((round((t-b)*1000),q[2]))
    except Exception: R.append((round((t-b)*1000),9))
    t+=1/30
print(' '.join('%d:%d'%r for r in R))
