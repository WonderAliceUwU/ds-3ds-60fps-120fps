"""menus: contact sheet, registers, polygons, sprites that change, per 50 ms step in the original"""
import sys; from wm import *
R=np.zeros(44,'<u4'); PB=np.zeros((2048,5),'<i4')
def info(m):
    L.wm_regs2d(m.p,R.ctypes.data); n=L.wm_polys(m.p,PB.ctypes.data,2048); o=m.oam.view('<u2').reshape(2,128,4)
    vis=[(((o[e,:,0]>>8)&3)!=2).sum() for e in(0,1)]
    return 'DISP %08X %08X bg %s | %s  polys %d obj %d/%d'%(int(R[0]),int(R[21]),[(int(R[5+i]),int(R[9+i])) for i in range(4)],[(int(R[26+i]),int(R[30+i])) for i in range(4)],n,*vis)
if __name__=='__main__':
    st=sys.argv[1]; ks=eval(sys.argv[2]) if len(sys.argv)>2 else {}; n=int(sys.argv[3]) if len(sys.argv)>3 else 120; ev=int(sys.argv[4]) if len(sys.argv)>4 else 10
    m=M(1,1,st); ims=[]
    for i in range(n):
        m.f(ks.get(i,ks.get(i-1,0)))
        if i%ev==ev-1: ims.append(m.scr()); print(i,info(m))
    sheet(ims,f'{S}/o/m2.png',12)
