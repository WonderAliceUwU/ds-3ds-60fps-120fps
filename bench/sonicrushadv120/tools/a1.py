exec(open("sra/st.py").read())
m=SM(); seq=["START","A","A","TOUCH","A"]
while m.t<45:
    k_=seq[int(m.t*1.25)%5]; on=m.t*1.25%1<.15
    m.f(k_ if on and k_!="TOUCH" else 0,touch=(128,96) if on and k_=="TOUCH" else None)
ssave(m,"tut"); L.wm_evclr()
mem_on(0x04000540,0x04000544,2); mem_on(0x04000304,0x04000306,2); m.f(n=3)
for e in m.events(): print(*(hex(int(x)) for x in e))
mem_off(); print("pc",[hex(int(x)) for x in m.regs()[:16]])
