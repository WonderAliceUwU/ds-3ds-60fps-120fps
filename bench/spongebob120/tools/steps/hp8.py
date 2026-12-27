# hp8.py codes out state...: the health panel with 5 and 8 bubbles, in a wide picture
# A: room that the codes left free until the heap got it back; choose another place before running this again
import sys; sys.path.insert(0,"out/sb"); from us import *
import PIL.Image as I
def bl(a,t): return 0xEB000000|((t-a-8)>>2&0xFFFFFF)
codes,out=sys.argv[1:3]; rows=[]
for st in sys.argv[3:]:
    for mx,cur in ((3,3),(5,5),(8,6),(8,8)):
        mm=M("spongebob120",refresh=2,arm9=4,sav="",state=st,codes=codes); mm.wide(342); mm.f(0,n=30)
        A=0x23DF800; W=[0xE92D500F,0xE1A00000,0xE3A01000|mx,0xE3A02000|cur,0xE3A0300A,0xE24DD008,0xE3A0C00A,0xE58DC000,0,0xE28DD008,0xE8BD500F,0]
        W[8]=bl(A+32,0x204BBB8); W[11]=0xEA000000|((0x204B534-(A+44)-8)>>2&0xFFFFFF)
        old=mm.r(0x204BE64)
        for i,w in enumerate(W): mm.w(A+4*i,w)
        mm.w(0x204BE64,bl(0x204BE64,A)); mm.f(0,n=4); mm.w(0x204BE64,old); mm.f(0,n=40)
        l,r=mm.side(0); a=np.concatenate([l,mm.screens()[0],r],1); a=np.stack([a>>s&255 for s in (16,8,0)],-1)
        rows.append(np.pad(a[:44],((0,0),((342-a.shape[1])//2,)*2,(0,0))).astype("u1"))
I.fromarray(np.concatenate(rows)).resize((rows[0].shape[1]*2,44*2*len(rows))).save(out); print(st,rows[0].shape)
