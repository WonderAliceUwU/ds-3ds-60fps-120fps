# how often a thread comes back right between the end of a division and reading it; and reads that were wrong
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *; import random
st,seed,codes=sys.argv[1],int(sys.argv[2]),sys.argv[3]; new=codes!="orig"
mm=M("spongebob120",refresh=FR if new else 1,arm9=int(sys.argv[4]),sav="",state="n6"+st if SIX and new else st,codes=codes if new else "bench/spongebob120/tools/heap.txt"); fr=FR if new else 1
arg=[None]; bad=[0,0]
def sg64(a): return a-(1<<32) if a>>31 else a
def f(pc,r):
    if pc==0x208e480: arg[0]=(sg64(r[0]),sg64(r[1]))
    elif arg[0] and arg[0][1]:
        n,d=arg[0]; q=abs(n<<16)//abs(d); q=-q if (n<0)!=(d<0) else q; bad[1]+=1
        if (q&0xffffffff)!=r[0]: bad[0]+=1
wm.exec_on(0x208e480,0x208e4cc); cb=CALLBACK(f); L.wm_cb(C.cast(cb,C.c_void_p)); R=random.Random(seed)
for i in range(20*60):
    if i%20==0: k=R.choice(["RIGHT","LEFT","RIGHT+B","LEFT+B","_","UP","DOWN","B"])
    mm.f(k,n=fr)
wm.hooks_off(); wm.events(); print(st,seed,codes[-12:],"x"+sys.argv[4],"wrong divisions",bad[0],"of",bad[1])
