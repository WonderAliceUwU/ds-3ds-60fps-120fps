from wm import *
import sys
def walk(m):
    p=m.r(0x2244bb8); o=[]
    while p and len(o)<200: o.append((p,m.r(p+8))); p=m.r(p+4)
    return o
if __name__=="__main__":
    m=M(1,1)
    for s in sys.argv[1:]:
        m.load(s); w=walk(m); print(s,len(w),"free",hex(sum(x[1] for x in w)),"last",[(hex(a),hex(a+n),hex(n)) for a,n in w[-3:]],"ncells")
        p=m.r(0x2244bbc); al=[]
        while p and len(al)<4000: al.append((p,m.r(p+8))); p=m.r(p+4)
        al.sort(); print("  top allocated",[(hex(a),hex(n)) for a,n in al[-4:]], len(al))
