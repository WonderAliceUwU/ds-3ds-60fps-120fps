import sys; sys.path.insert(0,"<repo>/tools"); sys.path.insert(0,"sra")
import d,ndspy.rom,rom as R
if not __import__("os").path.exists("sra/rush"): 
    import os; os.makedirs("sra/rush")
    for n,a,b in R.blobs(ndspy.rom.NintendoDSRom.fromFile("<repo>/roms/Sonic Rush.nds")): open(f"sra/rush/{n}.bin","wb").write(b)
import struct
def word(a,ov=None):
    if a>=0x22c5c80: x,o=open(f"sra/rush/{ov or 'ov000'}.bin","rb").read(),a-0x22c5c80
    else: x,o=open("sra/rush/arm9.bin","rb").read(),a-0x2000000
    return struct.unpack_from("<I",x,o)[0]
d.word=word
for x in sys.argv[1:]:
    p=x.split(","); d.dis(int(p[0],16),int(p[1]) if len(p)>1 else None); print()
