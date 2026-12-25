"""owreg.py i n states...: 5 s walking about: the codes of before against now, picture by picture; path too"""
from go import *
K="0.3:DOWN:.8 1.2:LEFT+B:.8 2.1:UP:.8 3:RIGHT+B:.8 4:DOWN:.8"
i0,n=int(sys.argv[1]),int(sys.argv[2])
for j,f in enumerate(sys.argv[3:]):
    if j%n!=i0: continue
    try: a,_,_=run((2,4),f,K,5,S+"/c0.txt"); b,_,_=run((2,4),f,K,5,CODES); o,_,_=run((1,4),f,K,5,None)
    except AssertionError: continue
    d=sum(bool((x[3]!=y[3]).any()) for x,y in zip(a,b)); p=max([max(abs(u-v) for u,v in zip(x[1][:3],y[1][:3])) for x,y in zip(a,b)]); e=max(abs(u-v) for u,v in zip(b[-1][1][:3],o[-1][1][:3]))
    print(os.path.basename(f),"pictures old!=new",d,"path differs by %.2f"%p,"end against the original %.2f"%e,"in event %.0f%%"%(100*np.mean([x[4] for x in b])),flush=True)
