"""lk.py state "t:KEYS:dur ..." secs [every] [saveas]: sheet of pictures (original)"""
import sys; from wm import *
def keyfn(s):
    K=[]
    for x in s.split():
        a,b,c=x.split(":"); xy=tuple(int(v) for v in b.split(",")) if "," in b else None
        K.append((float(a),float(a)+float(c),0 if xy else k(b),xy))
    def g(t):
        m=0;xy=None
        for a,b,c,d in K:
            if a<=t<b: m|=c; xy=d or xy
        return m,xy
    return g
if __name__=="__main__":
    st,keys,secs=sys.argv[1:4]; ev=float(sys.argv[4]) if len(sys.argv)>4 else 1; g=keyfn(keys); m=M(1,4,st if st!="-" else None); ims=[]; nx=0
    while m.t<float(secs):
        m.f(*g(m.t))
        if m.t>=nx: ims.append(m.scr()); nx+=ev
    sheet(ims,"o/lk.png",8)
    if len(sys.argv)>5: m.save(S+f"/st/{sys.argv[5]}.mln")
