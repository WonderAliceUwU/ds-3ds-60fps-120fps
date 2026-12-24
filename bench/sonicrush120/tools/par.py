"""par.py state seed frames [codes]: backgrounds line by line. Lines of a real picture that are the last one's moved sideways
(clear best shift): the half must be between, never outside, and within 1 px of the middle"""
from wob import *
def shift(a,b,R=14):   # b[x]==a[x+s]; share of textured pixels
    t=np.zeros(256,bool); t[1:]=b[1:]!=b[:-1]; xs=np.nonzero(t)[0]
    if len(xs)<30: return None
    r=[]
    for s in range(-R,R+1):
        x=xs+s; g=(x>=0)&(x<256); r.append(((a[x[g]]==b[xs[g]]).mean(),s))
    r.sort(reverse=True); return r[0][1] if r[0][0]>.7 and r[1][0]<.45 else None
z,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); Q=play(z,seed,N,4,sys.argv[4] if len(sys.argv)>4 else "repo/games/sonicrush120/codes.txt")
n=bad=out=0; ex=[]
for j in range(4,len(Q)-2):
    if Q[j-1][2]!=Q[j-1][3]-1 or Q[j][4]!=2 or not Q[j-1][7]: continue
    for s in(0,1):
        A,H,B=Q[j-1][0][s],Q[j][0][s],Q[j+1][0][s]
        for y in range(4,192,8):
            r=shift(A[y],B[y])
            if not r: continue
            h=shift(H[y],B[y])
            if h is None: continue
            n+=1; b=abs(h-r/2)>1; bad+=b; o=not(min(0,r)<=h<=max(0,r)); out+=o
            if b and len(ex)<8: ex.append((j,s,y,r,h))
print(z,"lines",n,"over 1 px from the middle %.1f%%"%(100*bad/max(n,1)),"outside %.1f%%"%(100*out/max(n,1)),ex[:5])
