from wm import *
import collections
S_=0x02133CB8
C_=S+"/repo/games/sm3120/codes.txt"
def seq(sc,n):
    """'frame:keys:len' or 'frame:@x,y:len' in 60ths; returns [(keys,touch)]*n"""
    o=[(0,None)]*n
    for p in sc.split():
        a,b,c=p.split(":"); a,c=int(a),int(c)
        for i in range(a,min(n,a+c)):
            kk,tt=o[i]
            if b[0]=='@': tt=tuple(map(int,b[1:].split(',')))
            else: kk|=k(b)
            o[i]=(kk,tt)
    return o
def regs2d(m):
    g=np.zeros(80,'<i4'); L.wm_regs2d(m.p,g.ctypes.data); return g.copy()
