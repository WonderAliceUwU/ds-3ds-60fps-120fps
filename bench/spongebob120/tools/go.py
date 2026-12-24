"""go.py from-state|- to-state|- "script" [every]  script: items separated by space: KEYS*n, _*n (nothing), t:x,y*n ; sheet to o/go.png. prints changed pictures per 60"""
import sys; from wm import *
a,b,sc=sys.argv[1:4]; ev=int(sys.argv[4]) if len(sys.argv)>4 else 60; out=sys.argv[5] if len(sys.argv)>5 else "o/go.png"
m=M(1,int(__import__('os').environ.get("A9","2")),None if a=="-" else a,__import__("os").environ.get("CODES","heap.txt")); ims=[];n=0;ch=0;last=None;L=[]
for it in sc.split():
    it,_,c=it.partition("*"); c=int(c or 1); t=None;ks=0
    if it.startswith("t:"): t=tuple(map(int,it[2:].split(",")))
    elif it!="_": ks=k(it)
    for _ in range(c):
        m.f(ks,t); n+=1; s=m.scr()
        if last is not None: ch+=(s!=last).any()
        last=s
        if n%60==0: L.append(int(ch));ch=0
        if n%ev==0: ims.append(s)
print(n,L)
if b!="-": m.save(b)
sheet(ims,out,8)
