from wm import *
import sys
def free(m):
    try:
        info=m.r(m.r(0x02006560)); h=m.r(0x020D4300); d=m.r(info+16)+h*12; p=m.r(d+4); t=big=n=0
        while 0x02000000<=p<0x02400000 and n<4000: s=m.r(p+8); t+=s; big=max(big,s); p=m.r(p+4); n+=1
        return t,big,m.r(d)
    except Exception as e: return None
def go(z,script,n):
    m=M(0,0,z,CODES); mn=(1<<30,0); bg=1<<30; r=np.random.RandomState(3)
    for i in range(n):
        q=(i//60)%6; j=i%60; k_=1 if q in(0,3,5) and j<12 else 0; t=(238,48) if q==1 and j<12 else (128,165-(j//2)*8) if q in(2,4) and j<32 else None
        m.f(k_,t)
        if i%15==0:
            f=free(m)
            if f and f[2]: 
                if f[0]<mn[0]: mn=(f[0],i,f[1])
                bg=min(bg,f[1])
    print(z,n,'least free %d KB (at %d), smallest largest block %d KB of %d KB'%(mn[0]>>10,mn[1],bg>>10,f[2]>>10))
go(sys.argv[1],0,int(sys.argv[2]))
