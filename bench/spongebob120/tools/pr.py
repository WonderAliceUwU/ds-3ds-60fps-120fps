"""pr.py state seed from to: mean brightness of each screen, every picture; words of the largest piece"""
import sys; a0,a1=int(sys.argv[3]),int(sys.argv[4]); sys.argv[3]=str(a1); src=open("mk.py").read().split("sm=lambda")[0]; exec(src)
p=M(2,4,st,C)
for s,pp,rp in run(p,K[:a1],1):
    if s>=a0: print(s,[[round(float((x[q]&0xFF).mean()),1) for x in pp] for q in (0,1)])
print([int(x) for x in p.ram[D:D+72].view("<u4")])
