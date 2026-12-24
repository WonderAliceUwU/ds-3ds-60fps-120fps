import numpy as np,collections
o,p=np.load("sra/t6.npy",allow_pickle=True)
a=o[1]; b=[s for s in p if len(s)<1800 and s and s[0][3]==133][0]
for n,q in(("orig",a),("ours",b)):
    print(n,collections.Counter((hex(x[0]),hex(x[2])) for x in q).most_common(14))
A=[x[1] for x in a if x[0]<0x4000440]; B=[x[1] for x in b if x[0]<0x4000440]
# A must be a subsequence of B (display lists go by DMA in the original)
j=0; miss=[]
for i,v in enumerate(A):
    try: j=B.index(v,j)+1
    except ValueError: miss.append((i,hex(v)))
print(len(A),len(B),"missing",miss[:20])
print("orig head",[(hex(x[0])[-3:],hex(x[1])) for x in a[:60]]); print("ours head",[(hex(x[0])[-3:],hex(x[1])) for x in b[:60]])
print("-----")
f=lambda q:[x[1] for x in q if x[0]<0x4000440]
for ai in(1,2):
    A=f(o[ai])
    for bi,b in enumerate(p):
        B=f(b)
        if len(b)<100: continue
        j=0; miss=[]
        for i,v in enumerate(A):
            try: j=B.index(v,j)+1
            except ValueError: miss.append((i,hex(v)))
        print("orig",ai,"ours seg",bi,len(b),"missing",len(miss),miss[:6])
