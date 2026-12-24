# nav.py from to "UP:40 A:5 -:60 t100,50:5 ..."  original at x1; picture after each release; saves state "to" at the end
from ab import *
f,t,q=sys.argv[1:4]; f=f if os.path.exists(S+"/stb/%s/%s.mln"%(G,f)) else S+"/../%s120/%s.mln"%(G,f)
m=M(1,1,f); ims=[m.scr()]
for w in q.split():
    k_,n=(w.split(":")+["5"])[:2]; tc=None
    if k_[0]=="t" : tc=tuple(int(v) for v in k_[1:].split(",")); k_="-"
    m.f(0 if k_=="-" else k_,tc,int(n))
    if k_=="-" and not tc: ims.append(m.scr())
    elif len(w.split(":"))<2 or int(n)<=8: m.f(n=50); ims.append(m.scr())
ims.append(m.scr()); m.save(t); sheet(ims[-int(os.environ.get("LAST","8")):],"nav_%s.png"%G,8)
