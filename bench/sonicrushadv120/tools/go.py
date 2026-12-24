import sys,os; sys.path.insert(0,os.getcwd()); os.environ["WM"]=os.getcwd()+"/hw/b/libwm.dylib"
import wm; from wm import *
wm.ROM=os.getcwd()+"/sra/sra.nds"; m=M(1,4,sav=None); i=0; n=0
seq=["START","A","A","TOUCH","A"]
while m.t<150:
    k_=seq[int(m.t*1.25)%5]; on=m.t*1.25%1<.15
    m.f(k_ if on and k_!="TOUCH" else 0,touch=(128,96) if on and k_=="TOUCH" else None)
    if m.t>=n*10: m.shot("sra/s%02d.png"%n); print(n,round(m.t),"dispA %08x B %08x pow %04x"%(m.r(0x04000000),m.r(0x04001000),m.rh(0x04000304)),flush=True); n+=1
