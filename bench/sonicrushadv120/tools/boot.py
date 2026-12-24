# from power-on with the codes on: rate asked by scene, alive
exec(open("sra/st.py").read())
CO="<repo>/games/sonicrushadv120/codes.txt"
m=SM(None,0,4,CO); seq=["START","A","A","TOUCH","A"]; o=[]
def go(t,f):
    e=m.t+t
    while m.t<e: f(); o.append(m.now)
def boot():
    k_=seq[int(m.t*1.25)%5]; on=m.t*1.25%1<.15
    m.f(k_ if on and k_!="TOUCH" else 0,touch=(128,96) if on and k_=="TOUCH" else None)
def press(key,t): go(.1,lambda:m.f(key)); go(t,lambda:m.f(0))
go(21,boot); print("menus: % at 120:",sum(x==2 for x in o)*100//len(o)); o.clear()
press("A",3); press("START",1.5)
for i in range(5): press("START",1)
press("A",.8); press("DOWN",.4); press("A",3); o.clear()
q=[None]; d=[0,0]
def play():
    m.f("RIGHT"+("+A" if m.t%1.7<.4 else "")); s=m.scr()
    if q[0] is not None: d[0]+=bool((s!=q[0]).any()); d[1]+=1
    q[0]=s
c0=m.r(0x213d1bc); t0=m.t; go(8,play); print("first act from power-on: % at 120",sum(x==2 for x in o)*100//len(o),"different pictures",d,"steps/s %.1f"%((m.r(0x213d1bc)-c0)/(m.t-t0)))
