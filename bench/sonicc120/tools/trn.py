"""trn.py state codes from to taps : per step, does each screen change? 1/0 strings, original (x4@60) and 120"""
import sys; from play import *
a=sys.argv; f,t1=float(a[3]),float(a[4]); ev=eval(a[5])
for nm,c in (('orig',(1,1,a[1],None)),('120',(0,4,a[1],a[2]))):
    m=M(*c); p=[None]; o=['','']
    def cb(m,t):
        s=m.scr()
        if f<=t<t1 and p[0] is not None:
            for k in (0,1): n=int((s[k]!=p[0][k]).sum()); o[k]+='.' if n==0 else '1' if n<3000 else 'X'
        p[0]=s
    run(m,ev,t1,cb); print(a[1],nm,'top   ',o[0]); print(a[1],nm,'bottom',o[1])
