"""test codes with a letter box: post(m, kind, code, arg) sends a message of the game (01FFD124) from the level's step"""
import sys,os
sys.path[:0]=['tools']
B=0x023DFF00; FLAG=0x023DFFC0
def bl(a,t,c=0xEB): return (c<<24)|((t-a-8)>>2)&0xFFFFFF
W=[0xE92D4001,0xE59F0020,0xE5901000,0xE3510000,0x0A000003,0xE3A01000,0xE4801004,bl(B+0x1C,0x01FFD124),0xE1A00000,0xE8BD4001,bl(B+0x28,0x0208BD20,0xEA),FLAG]
# ldr r0,[pc,#0x20]: pc = B+4+8, +0x20 = B+0x2C
def codes(A=None):
    out=f'out/bfny120/msg_{"A" if A else "o"}.txt'; t=open(A).read() if A else ''
    t+='\n52028E44 023CC000\n'+''.join(f'{B+4*i:08X} {w:08X}\n' for i,w in enumerate(W))+f'02052ACC {bl(0x02052ACC,B):08X}\nD2000000 00000000\n'
    open(out,'w').write(t); return out
def post(m,k,c,a=0):
    for i,v in enumerate((1,k,c,a)):
        if i: m.w(FLAG+4*i,v)
    m.w(FLAG,1)
