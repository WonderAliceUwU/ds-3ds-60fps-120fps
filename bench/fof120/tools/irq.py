# who calls the copies of the VBlank, and with what conditions; stack of 020907EC and of a frame of the menu in the 120 codes
import sys; from wm import *
m=M(1,1,'main'); m.f(0,n=30); exec_on(0x020907EC,0x02097420,0x020870F8,0x0206AFA0,0x02090C04); m.f(0,n=3); e=m.events(); exec_off()
for x in e: print(hex(x['pc']),hex(x['lr']),'line',x['line'],hex(x['r0']),hex(x['r1']),m.st(int(x['sp']),16)[:8])
