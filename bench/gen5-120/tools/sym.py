from ab import *
import subprocess,re
def sym(n):
    sys.path[:0]=[B+"/tools",B+"/games/black/notes"]
    from asm import assemble
    a=open(B+f"/games/{G}/caves/addr.s").read()+".equ LOOPEND,0x023DE900\n"+open(B+"/games/black/caves/menu.s").read()+open(B+"/games/black/caves/jnt.s").read()
    return [v for _,v in assemble(0x023CC000,a+"\n.word "+", ".join(n)+"\n")[-len(n):]]
N_=["m_calc","layer","oam_calc","oc_all","oam_one","oc_sent","m_mid","m_end","t_second"]
