import struct,glob,os
S="../../spongebob120/"
d=open(S+"arm9.bin","rb").read()
def ad(o): 
    return 0x1ff8000+o-0xfa500 if o>=0xfa500 else 0x2000000+o
for o in range(0,len(d)-3,4):
    v=struct.unpack_from("<I",d,o)[0]
    if 0x4000400<=v<0x4000700 and v&3==0: print(hex(ad(o)),hex(v),end='  ')
print()
for f in sorted(glob.glob(S+"ov*.bin")):
    d=open(f,"rb").read()
    for o in range(0,len(d)-3,4):
        v=struct.unpack_from("<I",d,o)[0]
        if 0x4000400<=v<0x4000700: print(f[-9:],hex(0x2177d00+o),hex(v))
