"""run1.py state "keys": with the codes at 120: is it alive, pictures different per screen, ticks, late ones"""
import sys; from el import *
D=0x023B2000;F="MAGIC HZ TICK SHOWT STEPT HALF HALFDONE GO WHICH CUR CURN PREV PREVN PREVEND LOOK END BEGIN PEAK USEDOK".split()
C_=S+"/repo/games/lyoko120/codes.txt"
def go(s,sc,codes=True,R=2,A=4,sheetn=None):
    m=M(R,A,s,C_ if codes else None); m.f(0,None,8); m.events()
    exec_off();exec_on(0x0202ECA4,0x020564A4); p=m.scr();ch=[];ims=[];gx=[]
    for it in sc.split():
        k_,_,c=it.partition("*");t=None;ks=0
        if "," in k_: t=tuple(map(int,k_.split(",")))
        elif k_!="_": ks=k_
        for _ in range(int(c or 1)):
            m.f(ks,t);q=m.scr();ch.append([(q[i]!=p[i]).any() for i in(0,1)]);p=q;ims.append(q)
    e=m.events();exec_off();st=e[e['pc']==0x0202ECA4];re_=e[e['pc']==0x020564A4]
    import collections
    c=np.array(ch).astype(int)
    print(s,sc,'disp',m.now,'frames',len(c),'steps',len(st),dict(collections.Counter(st['r1'].tolist())),'renders',len(re_),'new up',c[:,0].sum(),'low',c[:,1].sum(),'lines step->1st draw', np.unique((re_['line'].astype(int)-0)%263)[[0,-1]] if len(re_) else '')
    if codes: print('   ',{n:hex(m.r(D+4*i)) for i,n in enumerate(F)})
    return m,ims,c
if __name__=="__main__":
    for a in sys.argv[1:]:
        s,_,sc=a.partition(":"); go(s,sc)
