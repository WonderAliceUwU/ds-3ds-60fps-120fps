import sys
sys.argv=["x","town","4","370"]; exec(open("mk.py").read().split("sm=lambda")[0])
m=M(1,2,"town","heap.txt"); h=[]
for n,(ks,t) in enumerate(K):
    l=m.r(0x217116C); c=0
    while m.r(0x217116C)==l and c<30: m.f(ks,t); c+=1
    b=m.ram.tobytes()
    for e in("ascii","utf-16le"):
        i=b.find("enter_from_downtown".encode(e)); 
        if i>=0 and (e,i) not in h: h.append((e,i)); print(n,c,e,hex(0x2000000+i),b[i-40:i+60])
    if c>=30: m.save("pre") ; print("load at",n); break
