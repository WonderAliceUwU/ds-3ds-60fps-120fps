from wm import *
import sys
# cmp.py state script steps [arm9]: memory step by step, original (x1, 60 Hz, same shorter heap) against the codes.
# The input of step i is the same in both. Compared at 0x02020AB4 (start of a turn of the main loop).
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); fast=int(sys.argv[4]) if len(sys.argv)>4 else 4
SCR={'none':lambda i:(0,None),
 'throw':lambda i:(0,(128,max(165-(i-20)*8,5)) if 20<=i<36 else None),
 'curve':lambda i:(0,(128+(i-20)*3,max(165-(i-20)*7,5)) if 20<=i<40 else (128+int(60*np.sin(i/20)),130) if i>150 and i%90<60 else None),
 'slow':lambda i:(0,(128,max(165-(i-20)*3,5)) if 20<=i<60 else (60,130) if i>200 and i%100<50 else None),
 'aim':lambda i:('LEFT' if i<40 else 'RIGHT' if i<60 else 0,(128,max(165-(i-90)*9,5)) if 90<=i<106 else None),
 'A':lambda i:('A' if i%60<8 else 0,None)}
inp=SCR[sc]
def run(codes,refresh,arm9):
    m=M(refresh,arm9,st,codes); step=[0]; snaps=[]; fr=[]
    @C.CFUNCTYPE(None,C.c_uint32,P)
    def cb(pc,r):
        if step[0]<n: snaps.append(m.ram[:0x37E000].copy())
        step[0]+=1
    exec_off(); exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P)); k=0
    while step[0]<n and k<n*4:
        late=codes==CODES and fld(m,"HZ")==2 and step[0]>0  # the codes read one refresh after the step starts
        kk,t=inp(step[0]-late); m.f(kk,t); k+=1
    L.wm_cb(None); exec_off(); return snaps,k,m
if __name__=="__main__":
    base=int(sys.argv[5]) if len(sys.argv)>5 else 1
    a,ka,_=run('heap.txt',1,base); b,kb,m=run(CODES,2,fast) if fast<9 else run('heap.txt',1,fast-8)
    print(st,sc,'steps',len(a),len(b),'frames',ka,kb)
    N=min(len(a),len(b)); cnt={}
    for i in range(N):
        d=np.nonzero(a[i].view('<u4')!=b[i].view('<u4'))[0]
        for x in d: cnt.setdefault(int(x)*4+0x2000000,[]).append(i)
    print('words that differ ever',len(cnt)); 
    g=[]; 
    for x in sorted(cnt):
        if g and x-g[-1][1]<=16: g[-1][1]=x; g[-1][2]+=1; g[-1][3]=min(g[-1][3],cnt[x][0]); g[-1][4]=max(g[-1][4],len(cnt[x]))
        else: g.append([x,x,1,cnt[x][0],len(cnt[x])])
    for q in sorted(g,key=lambda q:-q[2])[:int(sys.argv[6]) if len(sys.argv)>6 else 14]: 
        i=q[3]+min(3,N-q[3]-1); o=(q[0]-0x2000000)
        print('%08X-%08X words %d first step %d in %d steps'%tuple(q), a[i][o:o+8].tobytes().hex(), b[i][o:o+8].tobytes().hex())
