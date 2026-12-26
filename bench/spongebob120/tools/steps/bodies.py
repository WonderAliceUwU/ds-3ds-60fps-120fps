# all physics bodies: height through time with no buttons, original and 120
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *
def run(st,new,keys):
    mm=load(st,new); W=set(); cb=CALLBACK(lambda pc,r:W.add(r[0])); wm.exec_on(0x2083C6C); L.wm_cb(C.cast(cb,C.c_void_p)); mm.f(0,n=8*mm.fr); wm.hooks_off(); wm.events(); B=[]
    for w in sorted(W):
        b=mm.r(w+0xC); n=0
        while b and n<200: B.append(b); b=mm.r(b+0x9C); n+=1
    H=[]
    for k in keys.split():
        a,n=k.split("*")
        for i in range(int(n)):
            mm.f(0 if a=="0" else a,n=mm.fr)
            if i%30==0: H.append([(sg(mm.r(mm.r(b+16)))/65536,sg(mm.r(mm.r(b+16)+4))/65536) for b in B])
    return B,np.array(H)
if __name__=="__main__":
    for st in sys.argv[2:]:
        (B0,a),(B1,b)=run(st,0,sys.argv[1]),run(st,1,sys.argv[1]); print(st,len(B0),len(B1),B0==B1)
        if B0!=B1: continue
        for i,x in enumerate(B0):
            ra,rb=np.ptp(a[:,i],axis=0),np.ptp(b[:,i],axis=0)
            if np.abs(a[:,i]-b[:,i]).max()>.15: print("  ",hex(x),"n",i,"30 y",*np.round(a[::2,i,1],2),"| 120 y",*np.round(b[::2,i,1],2))
