"""m3.py state codes "{sec:(key,dur)}" from to : new pictures per second and mean change per screen, 0.5 s slices; polys"""
import sys; from wm import *
def run(st,codes,ks,secs):
    m=M(0 if codes else 1,4 if codes else 1,st,codes); p=m.scr(); rows=[];hz=[]
    while m.t<secs:
        k=0
        for t,(key,d) in ks.items():
            if t<=m.t<t+d: k=key
        m.f(k); q=m.scr(); rows.append((m.t,(q[0]!=p[0]).sum(),(q[1]!=p[1]).sum(),m.now)); p=q
    return np.array(rows,float)
if __name__=='__main__':
    st=sys.argv[1]; ks=eval(sys.argv[3]); secs=float(sys.argv[4])
    for c in [None]+sys.argv[2].split(','):
        a=run(st,c,ks,secs); print(c or 'original')
        for j,n in((1,'up '),(2,'low')): print('  ',n,' '.join('%3d'%(2*(a[(a[:,0]>=t)&(a[:,0]<t+.5),j]>0).sum()) for t in np.arange(0,secs,.5)))
        print('   hz2',' '.join('%3d'%(100*(a[(a[:,0]>=t)&(a[:,0]<t+.5),3]==2).mean()) for t in np.arange(0,secs,.5)))
