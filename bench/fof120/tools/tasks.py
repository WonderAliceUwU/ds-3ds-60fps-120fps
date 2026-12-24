import sys; from wm import *
def tasks(m):
    p=m.r(0x0210E1C8); o=[]
    while p and len(o)<80: o.append((p,m.r(p),m.r(m.r(p)+8),m.r(p+0xc),m.r(p+0x10),m.r(p+0x18),m.r(p+0x24)&0xff)); p=m.r(p+8)
    return o
if __name__=='__main__':
    for st in sys.argv[1:]:
        m=M(1,1,st); m.f(0,n=6); a=tasks(m); m.f(0,n=60); b={x[0]:x for x in tasks(m)}
        print(st); print('\n'.join('%08X vt %08X upd %08X prio %4X per %6d dis %d runs/s %d'%(x[0],x[1],x[2],x[3],x[5],x[6],b[x[0]][4]-x[4] if x[0] in b else -1) for x in a))
