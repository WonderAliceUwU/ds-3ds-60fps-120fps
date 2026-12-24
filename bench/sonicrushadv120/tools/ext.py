import sys; sys.path.insert(0,"<repo>/tools")
import ndspy.rom, rom as R, struct
B=ndspy.rom.NintendoDSRom.fromFile("sra/sra.nds")
for n,a,d in R.blobs(B): open(f"sra/bin/{n}.bin","wb").write(d); print(n,hex(a),hex(a+len(d)),len(d))
for i,o in B.loadArm9Overlays().items(): print(i,hex(o.ramAddress),hex(o.ramSize),"bss",hex(o.bssSize))
print("arm7",hex(B.arm7RamAddress),hex(len(B.arm7)),"entry",hex(B.arm9EntryAddress)); m=B.loadArm9(); print([(hex(s.ramAddress),hex(len(s.data)),hex(s.bssSize)) for s in m.sections])
