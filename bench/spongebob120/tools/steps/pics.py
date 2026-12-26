# pics.py keys state...: pictures of the codes against the original's of the same moment: how different (% of the pixels), and how many
# 1/60 s apart the most alike one is, in stretches of 1 s. "own": how much the original changes in 1/30 s
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *
def run(st,new,keys):
    mm=load(st,new); P=[]
    for k in keys.split():
        a,n=k.split("*")
        for _ in range(int(n)): mm.f(0 if a=="0" else a,n=mm.fr); P.append((np.concatenate(list(mm.screens()))[::2,::2]>>8&255).astype("i2").copy())
    return P
if __name__=="__main__":
    for st in sys.argv[2:]:
        a,b=run(st,0,sys.argv[1]),run(st,1,sys.argv[1]); d=lambda x,y: float((abs(x-y)>16).mean()*100); r=[]
        for i in range(30,len(b)-16,60):
            e=[(d(a[j],b[i]),abs(j-i),j-i) for j in range(max(0,i-15),i+16)]; m=min(e); r.append(f"{m[0]:.1f}@{m[2]:+d}")
        print(st.ljust(24),"own",round(float(np.mean([d(a[i],a[i+2]) for i in range(30,len(a)-2,10)])),1),*r,flush=True)
