"""Write release/<title id>/exefs/code.ips; with an argument also install it in that bench save folder.   make_release.py [savedir]"""
import os, sys
ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, ROOT + "/games3ds/ultramoon/src")
import build
TID = "00040000001B5100"
ips = b"PATCH"
for a, d in build.build():
    o = a - 0x100000; assert o != 0x454F46 and len(d) < 65536
    ips += o.to_bytes(3, "big") + len(d).to_bytes(2, "big") + d
ips += b"EOF"
for base in [ROOT + "/games3ds/ultramoon/release/"] + [ROOT + "/out/um/" + s + "/Azahar/load/mods/" for s in sys.argv[1:]]:
    p = base + TID + "/exefs/"; os.makedirs(p, exist_ok=True); open(p + "code.ips", "wb").write(ips)
print("code.ips", len(ips), "bytes")
