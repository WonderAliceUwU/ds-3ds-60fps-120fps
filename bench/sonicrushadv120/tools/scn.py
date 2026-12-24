# who loads overlays: watch overlay memory while going from map into a stage; callers' chain
exec(open("sra/st.py").read())
sys.path.insert(0,"sra"); import d
m=SM("map",1,4); m.t=0
def press(key,t):
    e=m.t+.1
    while m.t<e: m.f(key)
    e=m.t+t
    while m.t<e: m.f(0)
mem_on(0x2152960,0x2152964,1); mem_on(0x2139300,0x2139400,1)
L.wm_evclr(); press("A",3); press("START",1.5)
for e in m.events()[:80]: print(hex(e["pc"]),hex(e["lr"]),hex(e["addr"]),hex(e["val"]),"sp",hex(e["sp"]),"r",hex(e["r0"]),hex(e["r1"]))
