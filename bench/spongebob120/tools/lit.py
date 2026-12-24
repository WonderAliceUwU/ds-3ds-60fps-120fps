import sys,struct
d=open("../../spongebob120/arm9.bin","rb").read()
def ad(o): return 0x1ff8000+o-0xfa500 if o>=0xfa500 else 0x2000000+o
for t in sys.argv[1:]:
    v=int(t,16)
    lits=[o for o in range(0,len(d)-3,4) if struct.unpack_from("<I",d,o)[0]==v]
    calls=[]
    for o in range(0,len(d)-3,4):
        w=struct.unpack_from("<I",d,o)[0]
        if (w>>25&7)==5:
            off=(w&0xffffff); off-=(off&0x800000)<<1
            if ad(o)+8+off*4==v and (w>>28)<15: calls.append(hex(ad(o))+('' if w>>24&1 else 'b'))
    print(t,'lit',[hex(ad(o)) for o in lits],'call',calls)
