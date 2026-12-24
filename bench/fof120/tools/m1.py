"""which part of each screen changes per picture, in a state: original and 120"""
import sys,numpy as np; from wm import *
def go(st,ver,secs=2,keys=0):
    r,a,c={'o':(1,1,None),'120':(0,4,S+'/repo/games/fof120/codes.txt')}[ver]
    m=M(r,a,st,c); 
    for _ in range(40): m.f(0)
    p=m.scr();out=[];hz=0
    for i in range(int(secs*60*(2 if ver=='120' else 1))):
        m.f(keys);q=m.scr();out.append([(q[j]!=p[j]).mean()*100 for j in(0,1)]);hz+=m.now==2;p=q
    o=np.array(out);return ' '.join('%s %5.1f/s (%4.1f%%)'%(n,(o[:,j]>0).sum()/secs,o[:,j].mean()) for j,n in((0,'up'),(1,'low')))+' hz2 %d%%'%(100*hz/len(out)),m
if __name__=='__main__':
    for st in sys.argv[1:]:
        for v in('o','120'):
            s,m=go(st,v);print('%-8s %-4s %s'%(st,v,s));
            if v=='120':m.shot(f'{S}/o/{st}.png')
