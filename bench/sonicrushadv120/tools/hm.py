# outside the stages: is each picture in between made of what is before and after? odd = pixels that are in neither (moved things)
exec(open("sra/exact.py").read().split('if __name__')[0])
from numpy import array
def go(z,sd,N):
    m=SM(z,0,4,GD+"codes.txt"); r=random.Random(sd); P=[]
    for i in range(N):
        if i%48==0: key=r.choice(["A","B","UP","DOWN","LEFT","RIGHT","START",0]); 
        m.f(key if i%48<10 else 0); P.append((m.scr(),m.r(0x27ffc3c)==m.r(D+4*FI('SV'))-1 and m.r(D+4*FI('REC')) and m.now==2,m.sp if 0 else None))
    odd=[]; n=0
    for j in range(1,N-1):
        # the picture shown at the end of j is real if the flag says so; the one after it is in between
        if not P[j][1] or not P[j+2][1] if j+2<N else True: continue
        a,h,b=P[j][0],P[j+1][0],P[j+2][0]; n+=1
        ch=(a!=b); x=((h!=a)&(h!=b)); still=x&~ch
        odd.append((int(still.sum()),int(x.sum()),int(ch.sum()),j))
    still=[o for o in odd if o[0]>0 and o[2]==0]
    w=sorted(odd,key=lambda o:-(o[1]/(o[2]+200)))[:3]
    print(z,"seed",sd,"halves",n,"| nothing changed but the half is different:",len(still),still[:3],"| most out of place (still,odd,changed,frame)",w,flush=True)
go(sys.argv[1],int(sys.argv[2]),700)
