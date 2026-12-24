import sys,os; sys.path[:0]=['out','games/usm120/notes']
import same_state as S, w2, numpy as np
from concurrent.futures import ThreadPoolExecutor as T
h=S.h; st=os.environ.get('ST','thug'); VV=w2.V
def models(M): # bone areas of every model drawn: found as words equal to the original one step later
    pass
def main(vs,steps,vers):
    t=h.host('g'+str(os.getpid()),.05,'--state-in',h.state(st),'--watch',h.STEPS); first=int(next(l for l in t.splitlines() if l.startswith('W ')).split()[3])
    for v in vs:
        J=[(s+d,None,'4') for s in steps for d in (0,1)]+[(s,c,a) for c,a in vers for s in steps]
        J=list(dict.fromkeys(J))
        with T(int(os.environ.get('JOBS','2'))) as p: r=dict(zip(J,p.map(lambda j:S.heap(st,VV[v],first,*j),J)))
        for c,a in vers:
            o=[]
            for s in steps:
                n=r[(s,c,a)]; d=n!=r[(s,None,'4')]; late=d&(n!=r[(s+1,None,'4')]); o.append((int(d.sum()),int(late.sum())))
                if 0<late.sum()<40 and os.environ.get('WHERE'): print('     ',s,[hex(0x2160000+4*int(i)) for i in np.nonzero(late)[0]][:12])
            print(f'{st} {v:9s} {c[-7:]} x{a} steps {steps}: (differ, not explained by one step ahead)',o,flush=True)
if __name__=='__main__': main(sys.argv[1].split(','),[int(x) for x in sys.argv[2].split(',')],[tuple(x.split(':')) for x in sys.argv[3].split(',')])
