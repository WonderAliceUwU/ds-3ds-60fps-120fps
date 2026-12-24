# Black: step at which each letter page ends and number of steps with new letters, original x1 against 120 x4
from ab import *
codefile()
def ends(p,seq0,h,cd,rf,x,box):
    y0,y1=box; E=[];N=[];curve=[]
    for w in range(60,64):
        m,a=run(p,[(0,None,w)]+seq0+[("A",None,h),(0,None,150)],x,cd,rf,0); a=a[(w+sum(s[2] for s in seq0))*rf:]
        q=[z[0][y0:y1,8:236].copy() for z in a]; ch=[i/rf for i in range(1,len(q)) if ((q[i]!=q[i-1]).sum()>3)]
        ch=[c_ for c_ in ch if c_>2]; E.append(max([c_ for c_ in ch if c_<140],default=0)); N.append(len(ch))
    return E,N
for nm,p,box in (("street",S+"/../black120/outside.mln",(152,184)),("clerk","shopt",(152,184)),("PC","pct",(152,184))):
    for h in (3,6,12):
        for t,cd,rf,x in (("orig",None,1,1),("120 ",S+"/black_all.txt",2,4),("120x2",S+"/black_all.txt",2,2)):
            e,n=ends(p,[],h,cd,rf,x,box); print(nm,"hold",h,t,"ends",e,"mean %.1f"%np.mean(e),"steps with letters",n,flush=True)
m,a=run(S+"/../black120/outside.mln",[(0,None,60),("A",None,6),(0,None,150)],1,None,1,0); sheet(a[60::20],"see.png",11)
