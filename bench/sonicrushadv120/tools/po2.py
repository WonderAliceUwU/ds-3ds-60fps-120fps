# 3D of the pictures in between, polygons paired by what they are (texture, palette, corners), only groups with the same count and
# whose members keep their order; a pair counts only if a lone member, or the whole group moved alike
exec(open("sra/exact.py").read().split('if __name__')[0])
def go(z,sd,N):
    Q=play(z,sd,N,4,GD+"codes.txt"); n=0; bad=[]; lone=0; lb=[]; hv=0; mvd=0; near=0; nn=0
    for j in range(3,N-1):
        h,a,b=Q[j],Q[j-1],Q[j+1]
        if h["now"]!=2 or a["now"]!=2 or h["vb"]!=h["sv"]-1 or not h["mix"] or not len(h["po"]): continue
        hv+=1; g=[collections.defaultdict(list) for _ in range(3)]
        for c,q in zip(g,(a,h,b)):
            for p in q["po"]: c[tuple(p[:3].tolist())].append(p[3:]/256)
        for t in g[2]:
            A,H,B=(np.array(c[t]) if t in c else np.zeros((0,2)) for c in g)
            if len(A)==len(H)==len(B)==1:
                mv=np.abs(B-A).max()
                if mv<64: lone+=1; mvd+=mv>.5; e=float(np.abs(H-(A+B)/2).max()); 
                if mv<64 and e>.3: lb.append((round(e,2),round(float(mv),2),j,[hex(x&0xffffffff) for x in t]))
            # any count: each corner group of the half must lie at the middle of some real pair that is close together
            elif len(A) and len(B):
                M=(A[:,None]+B[None])/2; ok=np.abs(A[:,None]-B[None]).max(2)<12
                if not ok.any(): continue
                M=M[ok]; d=np.abs(H[:,None]-M[None]).max(2).min(1); nn+=len(H); near+=int((d>.3).sum())
    print(z,"seed",sd,"halves",hv,"| lone polygons",lone,"moving",int(mvd),"off>.3",len(lb),sorted(lb,reverse=True)[:3],"| in groups",nn,"off>.3",near,flush=True)
go(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
