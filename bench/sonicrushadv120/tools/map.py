exec(open("sra/st.py").read())
m=SM(); seq=["START","A","A","TOUCH","A"]
while m.t<21:
    k_=seq[int(m.t*1.25)%5]; on=m.t*1.25%1<.15
    m.f(k_ if on and k_!="TOUCH" else 0,touch=(128,96) if on and k_=="TOUCH" else None)
ssave(m,"map")
