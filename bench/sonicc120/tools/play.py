"""play.py from to refresh arm9 secs step "script" : script = [(t,keys or (x,y),dur)...]; sheet every step s; '-' = boot. codes: env CODES"""
import sys,os; from wm import *
def run(m,ev,secs,cb=None):
    t0=m.t
    while m.t-t0<secs:
        t=m.t-t0; k=0; tc=None
        for a,w,d in ev:
            if a<=t<a+d:
                if isinstance(w,tuple): tc=w
                else: k=w
        m.f(k,tc)
        if cb: cb(m,m.t-t0)
if __name__=='__main__':
    a=sys.argv; m=M(int(a[3]),int(a[4]),None if a[1]=='-' else a[1],os.environ.get('CODES') or None)
    secs=float(a[5]); step=float(a[6]); ev=eval(a[7]) if len(a)>7 else []; ims=[]; nx=[step]
    def cb(m,t):
        if t>=nx[0]: ims.append(m.scr()); nx[0]+=step
    run(m,ev,secs,cb)
    if a[2]!='-': m.save(a[2])
    sheet(ims,S+'/o/p.png',int(os.environ.get('COLS','10')))
    from PIL import Image; q=Image.open(S+'/o/p.png'); q.resize((q.width//2,q.height//2)).save(S+'/o/p.png'); print(len(ims),'every',step)
