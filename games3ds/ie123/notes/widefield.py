"""Overworld in 16:9 (bottom screen, IE1 and IE2), bench. Two ways, same picture:

    widefield.py core <state> <tag> <0|1> "<script>" <frame,frame,...> [--new3ds]   the emulator widens (wide-field core)
    widefield.py game <state> <tag> <K> "<script>" <frame,frame,...> [--new3ds]     the game does: aspect x K (1.3333 = 16:9;
                                                                                    2.5 shows what is further out)
Pictures of the bottom screen (320x240, to be shown at 16:9) and of both in out/wide/. `core` needs WIDE_CORE = path of the
libretro core built from azahar-rf-framegen's branch wide-field, WIDE_REV = its commit (states carry it) and `field = bottom`
in load/mods/<title id>/widescreen.txt, which this writes. The heap's md5 at the end: the same with and without = same logic.
"""
import hashlib
import lzma
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hook import PAD, assemble, branch  # noqa: E402
from hz120 import steps  # noqa: E402
from ie import OUT, ROM, ROOT, make_emu  # noqa: E402
from emu3ds import OPTIONS, Emu3DS  # noqa: E402

FN, K = 0x1FE4A4, 0x42F780          # code.bin: setPerspective(camera, fovy s0, aspect s1, near s2, far s3); free bss
DIR = os.path.join(ROOT, "out", "wide")


def install(e, k):
    """Multiply the aspect by a float in bss. (Uses the padding the 60/120 mod also uses: bench only, no mod.)"""
    for a, w in assemble(PAD, f"""
        ldr ip, =0x{K:X}
        vldr s4, [ip]
        vmul.f32 s1, s1, s4
        push {{r4, lr}}
        b 0x{FN + 4:X}
        .ltorg""").items():
        e.write(a, w, 4)
    e.write(K, float(k))
    assert e.read(FN) == 0xE92D4010
    e.write(FN, branch(0xEA000000, FN, PAD), 4)


def bottom(e):
    from PIL import Image
    d, w, h, p = e.fb
    im = Image.frombuffer("RGBX", (w, h), d, "raw", "BGRX", p, 1).convert("RGB") if e.pixfmt == 1 else \
        Image.frombuffer("RGB", (w, h), d, "raw", "BGR;16", p, 1)
    return im.crop((40, 240, 360, 480))


def wide_core(state, tag, on, new3ds):
    save = os.path.join(DIR, "sv_" + tag, "save")
    mod = os.path.join(save, "Azahar", "load", "mods", "00040000000BB800")
    os.makedirs(mod, exist_ok=True)
    if not os.path.exists(os.path.join(save, "Azahar", "sdmc")):
        for d in ("nand", "sdmc", "sysdata"):
            subprocess.run(["cp", "-R", os.path.join(OUT, "save", "Azahar", d), os.path.join(save, "Azahar")], check=True)
    with open(os.path.join(mod, "widescreen.txt"), "w") as f:
        f.write("field = bottom\n" if on else "")
    e = Emu3DS(ROM, options=dict(OPTIONS, **({"citra_is_new_3ds": "New 3DS"} if new3ds else {})), savedir=save,
               core=os.path.abspath(os.environ["WIDE_CORE"]))
    e.run(1)
    src = state if os.path.exists(state) else state + ".xz"
    b = bytearray((lzma.open if src.endswith(".xz") else open)(src, "rb").read())
    i = b.find(b"CST\x1b")
    b[i + 12:i + 32] = bytes.fromhex(os.environ["WIDE_REV"])
    dst = os.path.join(DIR, "sv_" + tag, "in.st")
    with open(dst, "wb") as f:
        f.write(b)
    e.load_state(dst)
    return e


def main():
    how, state, tag, k, script, shots = sys.argv[1:7]
    new3ds = "--new3ds" in sys.argv
    if how == "core":
        e = wide_core(state, tag, k == "1", new3ds)
    else:
        e = make_emu(state, new3ds=new3ds)
        install(e, k)
    s, at = steps(script), [int(x) for x in shots.split(",")]
    for f in range(max(at) + 1):
        keys, e.touch = s[min(f, len(s) - 1)]
        e.step(keys)
        if f in at:
            bottom(e).save(os.path.join(DIR, f"{tag}_{f}.png"))
            e.screenshot(os.path.join(DIR, f"{tag}_{f}_both.png"))
    heap = b"".join(e.read_bytes(p, 0x1000) for p in range(0x08000000, 0x08A00000, 0x1000) if e.host(p))
    print(tag, "heap", hashlib.md5(heap).hexdigest())


if __name__ == "__main__":
    main()
