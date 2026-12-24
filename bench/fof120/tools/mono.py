"""mono.py: between two steps of the original that appear in the new run, does each picture move away from the first and towards the second?
also sprite places and brightness step by step"""
import sys; from wm import *; from steps import pics,px
st=sys.argv[1]; ks=eval(sys.argv[3]); secs=float(sys.argv[4])
A=pics(st,None,ks,secs);B=pics(st,sys.argv[2],ks,secs)
for j,n in enumerate(('up ','low')):
    b=[(t,px(x)) for t,x in B[j]]; idx=[]; i0=0
    for t,x in A[j]:
        x=px(x)
        for i in range(i0,min(i0+20,len(b))):
            if (b[i][1]==x).all(): idx.append(i); i0=i+1; break
    seg=back=0; W=[]; cnt=[]
    for a,c in zip(idx,idx[1:]):
        if not 1<c-a<=9: continue
        seg+=1; cnt.append(c-a); d=[np.abs(b[i][1]-b[c][1]).mean() for i in range(a,c+1)]
        for q in range(len(d)-1):
            if d[q+1]>d[q]*1.08+.02: back+=1; W.append((round(b[a][0],2),[round(v,2) for v in d])); break
    print(st,n,'steps found',len(idx),'of',len(A[j]),'smooth segments',seg,'pictures per step',np.bincount(cnt).tolist() if cnt else 0,'going back',back,W[:4])
