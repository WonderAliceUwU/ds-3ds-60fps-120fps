from tour import *
c=S+"/%s_all.txt"%G
for n in sys.argv[1:]:
    st,seq=SC[n]; m0,a=run(st,seq,warm=0); m1,b=run(st,seq,4,c,2,0); P=[]
    for s in (0,1):
        sb=set(x[s].tobytes() for x in b); out=[]; last=0
        for i in range(len(a)):
            if a[i][s].tobytes() in sb: continue
            js=[j for j in range(max(0,2*i-8),min(len(b),2*i+10))]
            d=[int((a[i][s]!=b[j][s]).sum()) for j in js]; j=js[int(np.argmin(d))]
            ys,xs=np.nonzero(a[i][s]!=b[j][s]); out.append((i,j-2*i,min(d),(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))))
        print(n,s,len(out),out[:6],out[len(out)//2:len(out)//2+4],out[-3:],flush=True)
