"""Build the installable Azahar mod of Pokemon Y v1.0 from p60.py.

  out/poky/mod/<TID>/exefs/code.ips + romfs/<name>.cro     patched modules, for the bench (never published)
  games3ds/poky/release/<TID>/exefs/code.ips               our hooks and caves
  games3ds/poky/release/<TID>/romfs_ext/<name>.cro.bps     patches that Azahar applies to the player's own files when it starts
Every site must hold its original word (p60.check), every cave must be zero, and every BPS is applied again and compared.

    .venv/bin/python games3ds/poky/notes/build_mod.py"""
import contextlib, io, os, shutil, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../..")
sys.path[:0] = [HERE, os.path.join(ROOT, "games3ds", "tools"), os.path.join(ROOT, "games3ds", "ie123", "notes"), os.path.join(ROOT, "games3ds", "ie123", "release")]
import ctr, p60  # noqa: E402
from make_release import bps_create  # noqa: E402
from make_mod import bps_apply  # noqa: E402
TID = "0004000000055E00"; OUT = os.path.join(ROOT, "out", "poky"); MOD = os.path.join(OUT, "mod", TID); REL = os.path.join(ROOT, "games3ds", "poky", "release", TID)

def fresh(d): shutil.rmtree(d, ignore_errors=True); os.makedirs(d)

def main():
    p60.check(); L = p60.layout()
    for d in (MOD + "/exefs", MOD + "/romfs", REL + "/exefs", REL + "/romfs_ext"): fresh(d)
    for m, ws in sorted(L.items()):
        path = os.path.join(OUT, "code.bin") if m == "code" else os.path.join(OUT, "cro", m + ".cro")
        src = open(path, "rb").read(); new = bytearray(src); base = 0x100000 if m == "code" else 0
        for a, w in ws.items():
            if any(lo <= a < hi for lo, hi in p60.GAP[m]): assert struct.unpack_from("<I", new, a - base)[0] == 0, (m, hex(a), "cave not empty")
            struct.pack_into("<I", new, a - base, w)
        if m == "code":
            tmp = os.path.join(OUT, "code.patched.bin"); open(tmp, "wb").write(new)
            with contextlib.redirect_stdout(io.StringIO()): ctr.ips(path, tmp, MOD + "/exefs/code.ips")
            os.remove(tmp); shutil.copy(MOD + "/exefs/code.ips", REL + "/exefs/code.ips"); print("code.ips", os.path.getsize(REL + "/exefs/code.ips"), "bytes")
        else:
            open(f"{MOD}/romfs/{m}.cro", "wb").write(new); b = bps_create(src, bytes(new)); assert bps_apply(src, b) == bytes(new), m
            open(f"{REL}/romfs_ext/{m}.cro.bps", "wb").write(b); print(f"{m}.cro.bps", len(b), "bytes, checked")

if __name__ == "__main__": main()
