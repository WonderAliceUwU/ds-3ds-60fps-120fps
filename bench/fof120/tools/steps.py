"""steps.py state codes "{sec:(key,dur)}" secs : every new picture of the original must appear among the new ones, in order and on time"""
import sys; from wm import *
def pics(st,codes,ks,secs):
    m=M(0 if codes else 1,4 if codes else 1,st,codes); out=[[],[]]; p=[None,None]
    while m.t<secs:
        k=0
        for t,(key,d) in ks.items():
            if t<=m.t<t+d: k=key
        m.f(k); q=m.scr()
        for j in (0,1):
            if p[j] is None or (q[j]!=p[j]).any(): out[j].append((m.t,q[j].copy())); p[j]=q[j].copy()
    return out
def px(a): return a[::2,::2].astype(int) if a.ndim==3 else np.stack([(a[::2,::2]>>s)&255 for s in (0,8,16)],-1).astype(int)
if __name__=='__main__':
    st=sys.argv[1]; ks=eval(sys.argv[3]); secs=float(sys.argv[4]); A=pics(st,None,ks,secs); B=pics(st,sys.argv[2],ks,secs)
    for j,n in enumerate(('up ','low')):
        b=[(t,px(x)) for t,x in B[j]]; lag=[];er=[];bad=[]
        for t,x in A[j]:
            x=px(x); c=[(np.abs(x-y).mean(),u-t) for u,y in b if -.12<u-t<.25]
            if not c: bad.append((round(t,2),'none')); continue
            e,l=min(c); er.append(e); lag.append(l)
            if e>1.5: bad.append((round(t,2),round(e,1)))
        if er: print(st,n,'orig',len(A[j]),'new',len(B[j]),'err median %.2f max %.2f'%(np.median(er),max(er)),'exact %d%%'%(100*np.mean(np.array(er)==0)),'lag ms %.0f..%.0f med %.0f'%(1000*min(lag),1000*max(lag),1000*np.median(lag)),'bad',bad[:14])
