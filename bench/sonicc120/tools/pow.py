"""pow.py ref a9 codes state "taps" secs : follows the POW items: (t, type, status) changes"""
import sys; from play import *
def items(m):
    o=[]; n=m.r(0x21ac784); g=0
    while 0x2000000<=n<0x2400000 and g<8:
        it=m.r(n+8); g+=1
        if 0x2000000<=it<0x2400000: o.append((it&0xffffff,m.r(it+8),m.r(it+4),m.r(it+0x34),m.r(it+0x44),m.r(it+0x48),m.r(it+0x4c),m.r(it+0x38)))
        n=m.r(n+NX)
    return o
NX=int(__import__('os').environ.get('NX','4'))
def follow(cfg,codes,state,ev,secs,quiet=False):
    m=M(*cfg,state,None if codes=='-' else codes); L_=[]; p=[None]
    def cb(m,t):
        q=items(m)
        if q!=p[0]: L_.append((round(t,3),q)); p[0]=q
    run(m,ev,secs,cb); return m,L_
if __name__=='__main__':
    a=sys.argv; m,l=follow((int(a[1]),int(a[2])),a[3],a[4],eval(a[5]),float(a[6]))
    print([hex(m.r(x)) for x in (0x21a57e8,0x21a57e4)])
    for x in l: print(x)
