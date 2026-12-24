exec(open("sra/st.py").read())
m=SM("map"); m.t=0; ims=[]; n=0
def press(key,t):
    e=m.t+.1
    while m.t<e: m.f(key)
    e=m.t+t
    while m.t<e: m.f(0)
press("A",3); press("START",1.5)
for i in range(5): press("START",1)
ims.append(m.scr())
press("A",.8); press("DOWN",.4); ims.append(m.scr()); press("A",3); ims.append(m.scr()); ssave(m,"s1"); m.t=0
while m.t<16:
    m.f("RIGHT" + ("+A" if m.t%1.7<.4 else ""))
    if m.t>=n*1: ims.append(m.scr()); n+=1
    if abs(m.t-5)<.009: ssave(m,"s1b")
sheet(ims,"sra/a2.png",8)
