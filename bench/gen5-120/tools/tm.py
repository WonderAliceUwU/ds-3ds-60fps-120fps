from ab import *
import subprocess,re
c=codefile(); 
def sym(n):
    sys.path[:0]=[B+"/tools",B+"/games/black/notes"]
    from asm import assemble
    a=open(B+f"/games/{G}/caves/addr.s").read()+".equ LOOPEND,0x023DE900\n"+open(B+"/games/black/caves/menu.s").read()
    return [v for _,v in assemble(0x023CC000,a+"\n.word "+", ".join(n)+"\n")[-len(n):]]
N=["m_calc","layer","oam_calc","oc_all","oam_one","oc_sent","m_mid","m_end","t_second"]
A=sym(N); nm=dict(zip(A,N))
if __name__!="__main__": sys.exit
m=M(2,int(sys.argv[1]),sys.argv[2],c); m.f(n=20)
exec_on(*A); exec_on(0x020051A0,0x020051A4)
m.f(n=4)
for e in m.events():
    if e['pc'] in nm or e['pc']<0x02300000: print(nm.get(int(e['pc']),hex(int(e['pc']))),int(e['line']))
