# ramf.py orig new : words (bytes, halves too) whose total travel is >1.6x (or <0.6x) the original's over the same VBlanks
import numpy as np,sys
R=[]
for t in sys.argv[1:3]:
    z=np.load(f'out/wide/ram_{t}.npz'); R.append(dict(zip(z['a'].tolist(),z['d'].T)))
O,N=R; n=0
for a in sorted(set(O)&set(N)):
    if 0x2b0000<=a<0x2c0000 or 0x426000<=a<0x430000: continue
    x,y=O[a].copy(),N[a].copy(); out=None
    with np.errstate(all='ignore'):
        fx,fy=x.view('<f4').astype(float),y.view('<f4').astype(float)
    V=[('b%d'%k,(x>>8*k&255).astype(int),(y>>8*k&255).astype(int),256) for k in range(4)]+[('h%d'%k,(x>>16*k&65535).astype(int),(y>>16*k&65535).astype(int),65536) for k in range(2)]
    if np.isfinite(fx).all() and np.isfinite(fy).all() and 1e-3<abs(fx).max()<1e4 and 1e-3<abs(fy).max()<1e4: V=[('f',fx,fy,0)]
    for nm,p,q,m in V:
        dp,dq=np.diff(p),np.diff(q)
        if m: dp=(dp+m//2)%m-m//2; dq=(dq+m//2)%m-m//2
        # a counter: moves one way nearly always, by small steps
        up=lambda d:(d>0).sum(); mv=lambda d:(d!=0).sum()
        if mv(dp)<6 or mv(dq)<6: continue
        if max(up(dp),mv(dp)-up(dp))<.8*mv(dp) or max(up(dq),mv(dq)-up(dq))<.8*mv(dq): continue
        if m and np.median(abs(dp[dp!=0]))>m/16: continue
        r=np.median(abs(dq[dq!=0]))*mv(dq)/(np.median(abs(dp[dp!=0]))*mv(dp))
        if r>1.6 or r<.6: print(hex(a),nm,'x%.2f'%r,np.round(p[:14],2).tolist(),np.round(q[:14],2).tolist()); n+=1; break
print(len(O),len(N),'common',len(set(O)&set(N)),'off',n)
