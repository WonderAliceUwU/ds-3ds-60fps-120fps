import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.environ["DIS"])
al=[l.rstrip("\n") for l in open("all.txt")]; idx={l[:8]:i for i,l in enumerate(al)}
for a in sys.argv[1:]:
    a,_,n=a.partition(":"); i=idx[a]; k=0; print("==",a)
    out=[]
    while k<int(n or 160):
        t=al[i][19:]; t=re.sub(r"\[pc, #?0x[0-9a-f]+\] ; =","=",t); t=re.sub(r"\[pc, #?\w+\] ; =","=",t)
        out.append(al[i][4:8]+" "+t.replace(", ",","))
        k+=1; i+=1
        if t.startswith("bx lr") and not n: break
    for j in range(0,len(out),8): print("; ".join((x if k==0 else x[5:]) for k,x in enumerate(out[j:j+8])))
