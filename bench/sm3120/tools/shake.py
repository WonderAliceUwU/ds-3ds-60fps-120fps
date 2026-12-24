"""shake.py state script n : half pictures: every sprite against the next real picture, and against the others.
Uses only what the hardware shows (OAM) plus the keys of the game's lists. Prints:
 moved     sprites that move between the two real pictures (same key, same row of the text or same part)
 off       of those, the ones not within 1 pixel of the middle in the half picture
 split     groups (same engine, same movement between the real pictures) whose sprites do not all move alike in the half picture"""
from lib import *
import sys
H=0x023D4C10; OK=0x023D54C0; OP=0x023D58C0
w=lambda v,n:(v+n//2)%n-n//2
def run(st,sc,n,codes=C_,verb=True):
    m=M(0,4,None if st=='-' else st,codes); m.f(0,None,8); s=seq(sc,n); F=[]; 
    for i,(q,t) in enumerate(s):
        t1=m.t+1/59.82610
        while m.t<t1-1e-4:
            m.f(q,t); F.append((i,m.r(H+16),m.r(H+20),m.oam.view('<u2').reshape(2,128,4).copy(),m.ram[OK-0x02000000:OK-0x02000000+0x400].view('<u4').reshape(2,128).copy(),(m.r(H+8),m.r(H+12),m.ram[OP-0x02000000:OP-0x02000000+0x400].view('<i2').reshape(2,128,2).copy()),m.r(0x02134C74)&255))
    c=collections.Counter(); bad=[]; sp=[]; mvs=collections.Counter()
    for i in range(2,len(F)-2):
        if F[i][1]==F[i-1][1]: continue
        # i = half. real before i-1, real after i+1. keys of the before = OLDKEY before this step's copy
        A,B,Z=F[i-1][3],F[i][3],F[i+1][3]; j=i-1
        while j>0 and F[j][2]==F[i][2]: j-=1
        kA,nA=F[j][4],F[j][5]; kZ,nZ=F[i][4],F[i][5]
        for e in(0,1):
            G=collections.defaultdict(collections.Counter)
            for a in range(min(nA[e],128)):
                if (B[e,a,0]&0x300)==0x200: c['hidden']+=1; continue
                h=(w(int(B[e,a,1]&511)-int(A[e,a,1]&511),512),w(int(B[e,a,0]&255)-int(A[e,a,0]&255),256))
                cand=[(w(int(Z[e,z,1]&511)-int(A[e,a,1]&511),512),w(int(Z[e,z,0]&255)-int(A[e,a,0]&255),256)) for z in range(min(nZ[e],128)) if kZ[e,z]==kA[e,a] and Z[e,z,0]>>14==A[e,a,0]>>14 and Z[e,z,1]>>14==A[e,a,1]>>14]
                if not int(kA[e,a])&0x800000 and not A[e,a,0]&0x100:
                    cand=[(int(nZ[2][e,z,0])-int(nA[2][e,a,0]),int(nZ[2][e,z,1])-int(nA[2][e,a,1])) for z in range(nZ[e]) if (int(kZ[e,z])^int(kA[e,a]))&0xffffff==0]
                if not cand: c['gone']+=1; c['gone moved']+=h!=(0,0); continue
                if len(cand)>1: c['several']+=1
                d=min(cand,key=lambda x:abs(x[0]-2*h[0])+abs(x[1]-2*h[1]))
                G[d][h]+=1
                if d!=(0,0):
                    c['moved']+=1; mvs[max(abs(d[0]),abs(d[1]))//8*8]+=1
                    if abs(2*h[0]-d[0])>1 or abs(2*h[1]-d[1])>1: c['off']+=1; bad.append((F[i][0],i,e,a,d,h))
                elif h!=(0,0): c['still but moved']+=1; bad.append(('still',F[i][0],i,e,a,d,h))
            for d,x in G.items():
                if len(x)>1: c['split']+=1; sp.append((F[i][0],e,d,dict(x)))
    c['halves']=F[-1][1]-F[0][1]; c['steps']=F[-1][2]-F[0][2]
    print(st,sc[:50],dict(c)); print('   size of the moves',sorted(mvs.items())); 
    if bad: print('   off',bad[:4])
    if sp: print('   split',sp[:4])
if __name__=="__main__": run(sys.argv[1],sys.argv[2],int(sys.argv[3]))
