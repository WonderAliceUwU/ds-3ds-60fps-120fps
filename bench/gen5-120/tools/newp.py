from tour import *
c=S+"/%s_all.txt"%G; st,seq=SC["main"]
def go(r,x,cd):
    m=M(r,x,st,cd); o=[]
    for k_,t,s in seq[:4]:
        for _ in range(s*r):
            m.f(k_,t); q=m.oam.view('<u2').reshape(-1,4); o.append(tuple((int(a&255),int(b&511)) for a,b,_c,_ in q[:128] if (a>>8&3)!=2 and (a&255)<192 and 180<(b&511)<220))
    return o
a=go(1,1,None); b=go(2,4,c)
for i in range(16,40): print(i,a[i][:3],"|",b[2*i][:3],b[2*i+1][:3])
