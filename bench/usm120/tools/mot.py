import sys; sys.path.insert(0,'out'); from spr import *
from PIL import Image
def frame(s,b,w,anim,q,W=640,H=640):
    """RGB + alpha around the object's place, centre W/2,H/2"""
    pal=np.frombuffer(s,'<u2',256,anim[2]-b); f=struct.unpack_from('<11I',s,w[1]-b+44*q); n=s[w[1]-b+44*q+16]; mode=s[anim[6]+20]
    I=np.zeros((H,W,4),np.float32)
    if not f[0] or not n: return I
    t=f[1]-b
    for j in reversed(range(n)):
        pass
    off=t
    for j in range(n):
        x,y,z,pl=struct.unpack_from('<hhBB',s,f[0]-b+6*j); ww,hh=TS[z&15] if (z&15)<12 else (8,8)
        k=ww*hh//(1 if mode==2 else 2); raw=np.frombuffer(s,'u1',k,off); off+=k
        if mode!=2: raw=np.stack([raw&15,raw>>4],1).ravel()
        T=raw.reshape(hh//8,ww//8,8,8).transpose(0,2,1,3).reshape(hh,ww); idx=T.astype(int)+(0 if mode==2 else 0)
        c=pal[(idx+(0 if mode==2 else 16*((pl-1)&15)))&255]; rgb=np.stack([c&31,c>>5&31,c>>10&31],-1)*8.
        X,Y=x+W//2,y+H//2
        if 0<=X and X+ww<=W and 0<=Y and Y+hh<=H:
            a=(T!=0); R=I[Y:Y+hh,X:X+ww]; m=a&(R[...,3]==0); R[m]=np.concatenate([rgb,np.full(rgb.shape[:2]+(1,),255.)],-1)[m]
    return I
def anims():
    done=set()
    for c,(s,b,w) in S.items():
        for i in range(w[3]):
            o=w[2]-b+24*i; a=list(struct.unpack_from('<6I',s,o))+[o]; n=s[o+21]
            if n<3: continue
            q=struct.unpack_from(f'<{n}H',s,a[1]-b); key=(n,a[3],a[4],s[o+20])
            yield c,i,s,b,w,a,n,q,key
if __name__=='__main__':
    seen={}
    for c,i,s,b,w,a,n,q,key in anims():
        seen.setdefault(key,[]).append((c,i))
        if len(seen[key])>1: continue
        F=[frame(s,b,w,a,k) for k in q[:40]]
        pick=np.linspace(0,len(F)-1,8).astype(int); Image.fromarray(np.hstack([F[p][200:440,190:450,:3] for p in pick]).astype('u1')).resize((1040,120)).save(f'out/usm/an_{len(seen)}.png')
        print(len(seen),hex(c),i,'frames',n,[hex(x) for x in key[1:]],'bbox',[struct.unpack_from('<4h',s,w[1]-b+44*k+8) for k in q[:4]])
    for k,v in enumerate(seen.items()): print(k+1,len(v[1]))
    n=len(seen); Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/an_{k+1}.png')) for k in range(n)])).save('out/usm/an.png')
