exec(open("sra/st.py").read())
m=SM(); seq=["START","A","A","TOUCH","A"]; ims=[]
while m.t<21:
    k_=seq[int(m.t*1.25)%5]; on=m.t*1.25%1<.15
    m.f(k_ if on and k_!="TOUCH" else 0,touch=(128,96) if on and k_=="TOUCH" else None)
ssave(m,"map")
n=0
while m.t<75:
    ph=m.t*1.25%1; j=int(m.t*1.25)%3
    if m.t<30: key="DOWN" if j==1 and ph<.15 else ("A" if j==2 and ph<.15 else 0)
    else: key="RIGHT" + ("+A" if m.t%1.7<.4 else "")
    m.f(key)
    if m.t>=21+n*2.3: ims.append(m.scr()); n+=1
    if n and abs(m.t-34)<.009: ssave(m,"s1")
sheet(ims,"sra/a2.png",8); ssave(m,"s1b")
