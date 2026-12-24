import numpy as np,sys
D=np.dtype([("t","<f8"),("s","<f8"),("p","<u4",(384,256))])
for st in sys.argv[1:]:
    o,c=[np.fromfile(f"o/g_{st}.{x}",D) for x in ("orig","c120")]
    G=lambda a:(a["p"]>>8&255).astype(np.int16); O,X=G(o),G(c); miss=[]
    for i in range(1,len(O)):
        if (O[i]!=O[i-1]).any() and .4<o["t"][i]<3.7:
            j=np.nonzero(abs(c["t"]-o["t"][i])<.07)[0]; miss.append(min(float((abs(X[q]-O[i])>12).mean()) for q in j))
    new=sum((X[i]!=X[i-1]).any() for i in range(1,len(X))); newo=sum((O[i]!=O[i-1]).any() for i in range(1,len(O)))
    print(st,"OpenGL pictures",len(O),len(X),"different",newo,new,"| the original's pictures: worst nearest %.3f%% median %.3f%%"%(100*max(miss or [0]),100*np.median(miss or [0])))
