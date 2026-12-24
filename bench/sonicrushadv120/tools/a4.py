exec(open("sra/st.py").read())
import collections
m=SM(sys.argv[1]); N=20
def top(n,lo,hi,off=0,k_=12,keys="RIGHT"):
    L.wm_evclr(); mem_on(lo,hi,1); m.f(keys,n=N); mem_off(); ev=m.events()
    c=collections.Counter((hex(e["pc"]),hex(e["lr"]),hex(e["addr"]-lo) if off else "") for e in ev)
    for a,v in c.most_common(k_): print(n,round(v/N,1),*a)
top("gx",0x04000400,0x04000600,1,40)
A,B=m.r(0x211212c),m.r(0x2112130)
top("oamA",A,A+0xc88); top("oamB",B,B+0xc88)
top("bgA",0x213d2c0,0x213d31c,1,20); top("bgB",0x213d264,0x213d2c0,1,20)
print("bgA",[hex(m.r(0x213d2c0+4*i)) for i in range(23)]); print("bgB",[hex(m.r(0x213d264+4*i)) for i in range(23)])
top("tabs",0x231b340,0x231b940,0,6)
print("sys",[hex(m.r(0x213d19c+4*i)) for i in range(24)])
for b in(0x04000000,0x04001000): print("DISPCNT",hex(m.r(b)),[hex(m.rh(b+8+2*i)) for i in range(4)])
