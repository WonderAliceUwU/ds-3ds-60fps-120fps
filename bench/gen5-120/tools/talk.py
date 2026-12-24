# where does the talk differ: the original at x4 against 120, per picture, first missing ones
from ab import *
c=S+"/%s_all.txt"%G; p=S+"/../%s120/%s.mln"%(G,sys.argv[1])
seq=[("A",None,4),(0,None,140),("A",None,4),(0,None,140)]
_,a=run(p,seq,4,None,1,0); m,b=run(p,seq,4,c,2,0); sb=set(z[0].tobytes() for z in b); o=[]
for i,z in enumerate(a):
    if z[0].tobytes() in sb: continue
    js=range(max(0,2*i-8),min(len(b),2*i+9)); d=[int((z[0]!=b[j][0]).sum()) for j in js]; j=js[int(np.argmin(d))]; ys,xs=np.nonzero(z[0]!=b[j][0]); o.append((i,j-2*i,min(d),int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())))
print(len(o),o[:8],o[len(o)//2:len(o)//2+5])
