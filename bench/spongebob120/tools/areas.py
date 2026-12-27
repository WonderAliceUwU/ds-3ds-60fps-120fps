import sys,random,os; sys.path.insert(0,"tools"); import numpy as np
from wm import M
from PIL import Image
for n in [x.split(":")[0] for x in sys.argv[1:]]:
    if n in("MuscleBeach","SulphurFields"): continue
    r=random.Random(7); m=M("spongebob120",refresh=0,arm9=0,sav="",state="lv"+n,codes="games/spongebob120/codes.txt"); A=[];ph=[];k=0;nx=0
    a0=m.screens(); wh=0; x2=0
    while m.t<7:
        if m.t>=nx: k=r.choice(["UP","DOWN","LEFT","RIGHT","UP+LEFT","UP+RIGHT","RIGHT+B","LEFT+B","UP+B","DOWN+B","A","_"]); nx=m.t+r.uniform(.2,.9)
        m.f(k); d=m.ram[0x3C5000:0x3C504C].view("<u4"); s=m.screens()[0]; A.append(s.copy()); ph.append(int(d[1])-int(d[3])); x2+=m.now==2
    rgb=lambda p:np.stack([(p>>s&255) for s in(16,8,0)],-1).astype(int)
    S=[rgb(p).reshape(24,8,32,8,3).mean((1,3)) for p in A]; R=[i for i,x in enumerate(ph) if x==1]; W=[]; full=0
    for a,b in zip(R,R[1:]):
        if b-a==4: full+=1
        if b-a>8: continue
        for i in range(a+1,b):
            e=np.minimum(np.abs(S[i]-S[a]),np.abs(S[i]-S[b])).mean(-1)-np.abs(S[a]-S[b]).mean(-1); c=int((e>14).sum())
            if c>=4: W.append((c*float(e.max()),i,a,b))
    W.sort(reverse=True); u=len(set(p.tobytes() for p in A))
    print(f"{n}: x2 {x2}/{len(A)} pictures, different {u/7:.0f}/s, steps {len(R)}, flagged {len(W)}",flush=True)
    o=Image.new("RGB",(5*258,194)); 
    if W: q=[A[j] for j in (W[0][2],W[0][1]-1,W[0][1],W[0][1]+1,W[0][3])]
    else: q=[a0[0],A[len(A)//4],A[len(A)//2],A[3*len(A)//4],A[-1]]
    for j,p in enumerate(q): o.paste(Image.fromarray(rgb(p).astype("u1")),(j*258,0))
    o.save(f"out/sb/ar_{n}.png")
