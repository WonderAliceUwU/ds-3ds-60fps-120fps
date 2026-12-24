"""Build the Mario Kart DS 120 fps codes from caves/*.s and the patch sites below.

    .venv/bin/python games/mkds120/notes/build_codes.py            # writes games/mkds120/codes.txt
    .venv/bin/python games/mkds120/notes/build_codes.py --check    # compare with codes.txt, write nothing
    .venv/bin/python games/mkds120/notes/build_codes.py --labels   # addresses of the caves

The caves live behind overlay 1, which is in RAM from power-on until Nintendo WFC replaces it with overlays 0
and 3 (these use the same memory). GUARD is overlay 1's first word: with it the codes go in, without it the two
patched instructions get their original words back.
"""
import os
import re
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

BASE, DATA, END = 0x021D0600, 0x021D1800, 0x021DA300
GUARD = (0x021804C0, 0xB089B530)
SYM = {"DATA": DATA, "STEP": 0, "SV": 4, "HZ": 8, "RACING": 12, "KEEP": 0x10, "CAMMODE": 0x24C,
       "BUF": DATA + 0x100, "CAMSZ": 8 + 34 * 4, "DRVSZ": 8 + 59 * 4, "MOBJMAX": 8 + 65 * 4, "ITEMSZ": 8 + 24 * 4,
       "MOBJROOM": 0x3000, "PARTROOM": 120 * 16 + 450 * 20, "CUT": 0x40000}
SYM["BUFMOBJ"] = SYM["BUF"] + SYM["CAMSZ"] + 8 * SYM["DRVSZ"]
SYM["BUFITEM"] = SYM["BUFMOBJ"] + SYM["MOBJROOM"]
SYM["BUFPART"] = SYM["BUFITEM"] + 80 * SYM["ITEMSZ"]
SYM["BUFEND"] = SYM["BUFPART"] + SYM["PARTROOM"]
SYM["ANMT"] = SYM["BUFEND"]                                 # caves/anim.s: 64 lines of 16 bytes
SYM["DATAEND"] = SYM["ANMT"] + 64 * 16
# Second block: the menus (caves/menu.s) and their buffers, between overlay 1 and where overlay 2 would end.
BASE2, END2 = 0x021CA440, 0x021D04E0
MAXW = 1500
SYM.update({"REC": 0xF0, "HUDDONE": 0xF4, "TWO": 0xE8, "OLDCAM": 0xEC, "SIDED": 0xF8, "HALF": 0xFC, "UPCAM": 0x0217AC98, "SENT": 0xA500, "MAGIC": 0x4D4B0001, "DLMARK": 0xD1000000, "MAXW": MAXW})
for i, n in enumerate("INIT M120 HALFON REAL3D COK POK WP WEND PEND CUR PREV COAM POAM CVEL PVEL OAMOK VOFF STAND S0 RACE2 MAPOK SLM SLV TOPM TOPV".split()):
    SYM[n] = 4 * i
# Words of the game that hold the address of a background's place or a window's edge, in what the menus use. From a
# search of the whole program and overlay 1; left out: the start of a scene, the race and G3X_Reset.
TABLE = """2027F60 2027F64 2028054 202A8E8 202A8F0 202A904 202A908 202BB14 202BB18 202BB4C 202BB50 202BB58 202BB5C 202CD94
202CD98 202CDB4 202CDBC 202CDCC 202CDD0 202F728 202F73C 202F740 2030334 2030338 2030ACC 2030AE0 2030AE4 2032208 2032228
203222C 2032234 2032238 2034310 2034314 203432C 2034334 2034344 2034348 20354C0 20354C4 20354DC 20354E4 20354F4 20354F8
2035D70 20AB9CC 2111B8C 2111B90 211465C 2114660 2114664 211740C 2118E5C 2118E60 211A7B4 211E514 211E518 21267FC 2126804
2127988 2128454 21289DC 212AF98 212B1FC 21322C4 214A5EC 2180B9C 2180C48 21857C8 2193320 2193CE4 2193CEC 2195778 2195780
2195784 2197B30 21988F0 21988F4 219A0C0 219B54C 219B550 219C7E8 219E6B0 219E6B4 219EAB0 219F90C 219F910 21A11A0 21A1934
21A1938 21A27E8 21A27F4 21A2820 21A29F4 21A2A08 21A4CC8 21A4CCC 21A4CD0 21A4F40 21A4F44 21A4F48 21A5118 21A511C"""
TABLE = [int(x, 16) for x in TABLE.split()]
VALUES = {0x2027F60: 0x1040, 0x2027F64: 0x1044, 0x2028054: 0x101C, 0x202A8E8: 0x10, 0x202A8F0: 0x101C, 0x202A904: 0x1040, 0x202A908: 0x1044, 0x202BB14: 0x10, 0x202BB18: 0x14, 0x202BB4C: 0x40, 0x202BB50: 0x44, 0x202BB58: 0x42, 0x202BB5C: 0x46, 0x202CD94: 0x10, 0x202CD98: 0x101C, 0x202CDB4: 0x40, 0x202CDBC: 0x44, 0x202CDCC: 0x1040, 0x202CDD0: 0x1044, 0x202F728: 0x101C, 0x202F73C: 0x1040, 0x202F740: 0x1044, 0x2030334: 0x1040, 0x2030338: 0x1044, 0x2030ACC: 0x101C, 0x2030AE0: 0x1040, 0x2030AE4: 0x1044, 0x2032208: 0x14, 0x2032228: 0x40, 0x203222C: 0x44, 0x2032234: 0x42, 0x2032238: 0x46, 0x2034310: 0x10, 0x2034314: 0x101C, 0x203432C: 0x40, 0x2034334: 0x44, 0x2034344: 0x1040, 0x2034348: 0x1044, 0x20354C0: 0x10, 0x20354C4: 0x101C, 0x20354DC: 0x40, 0x20354E4: 0x44, 0x20354F4: 0x1040, 0x20354F8: 0x1044, 0x2035D70: 0x101C, 0x20AB9CC: 0x1018, 0x2111B8C: 0x10, 0x2111B90: 0x14, 0x211465C: 0x10, 0x2114660: 0x14, 0x2114664: 0x101C, 0x211740C: 0x10, 0x2118E5C: 0x10, 0x2118E60: 0x101C, 0x211A7B4: 0x101C, 0x211E514: 0x10, 0x211E518: 0x101C, 0x21267FC: 0x18, 0x2126804: 0x1010, 0x2127988: 0x1010, 0x2128454: 0x1018, 0x21289DC: 0x101C, 0x212AF98: 0x14, 0x212B1FC: 0x1010, 0x21322C4: 0x18, 0x214A5EC: 0x10}   # what the main program's had, +0x04000000
FILES = [("frame.s", "120 pictures a second in races: the picture in between, and the display's rate"),
         ("interp.s", "What is drawn half way between two steps"),
         ("anim.s", "Animations half way: joints and sliding textures")]
SITES = [(0x02015284, "b {JOINT}", 0xE591C000), (0x0201578C, "b {SLIDE}", 0xE591C000),
         (0x0203A378, "bl {RENDER}", 0xEB009FC1), (0x02037A40, "b {START}", 0xE92D4010)]


MENUFILE = ("menu.s", "Menus: the picture in between")
SITES += [(0x0214A348, "b {EVY1}", 0xE3510000), (0x0214A390, "b {EVY2}", 0xE52DE004), (0x0214A3E8, "b {EVY3}", 0xE3520000),
          (0x0203A37C, "bl {HUD1}", 0xEB01D128), (0x0203A380, "bl {HUD2}", 0xFA01E075),
          (0x02175584, ".word {CALLB}", 0)]


def asm(base, files, syms, tail=""):
    src = "".join(f".equ {k}, {v:#x}\n" for k, v in syms.items())
    names = []
    for n, _ in files:
        text = re.sub("@.*", "", open(os.path.join(ROOT, "games/mkds120/caves", n)).read())
        src += f"\nMARK_{n[:-2]}:\n{text}\n    .align 2\n"
        names += [f"MARK_{n[:-2]}"] + re.findall(r"^([A-Z][A-Z0-9_]*):", text, re.M)
    names += ["CODEEND"]
    src += tail + "CODEEND:\n" + "".join(f"    .word {n}\n" for n in names)
    words = assemble(base, src)
    return words[:-len(names)], dict(zip(names, (v for _, v in words[-len(names):])))


def branch(at, to, link):
    return (0xEB if link else 0xEA) << 24 | to - at - 8 >> 2 & 0xFFFFFF


def build():
    # the two blocks name each other: once to get the addresses, once more with them
    table = "TABLE:\n" + "".join(f"    .word {a:#x}\n" for a in TABLE) + "TABLEEND:\nMENUEND: .word MAGIC\n"
    c2 = {k: BASE2 for k in "MENU MENUEND RECSTOP RACE2D CODEEND FIRST BIG COPYW".split()}
    for _ in range(3):
        words, c = asm(BASE, FILES, {**SYM, "MENU": c2["MENU"], "MENUEND": c2["CODEEND"] - 4, "RECSTOP": c2["RECSTOP"], "RACE2D": c2["RACE2D"]})
        d2 = c2["CODEEND"] + 15 & ~15
        m = {"DATA2": d2, "SHADOW": d2 + 0x70, "LASTR": d2 + 0x70 + 144, "LATE": d2 + 0x70 + 288, "VELR": d2 + 0x70 + 432,
             "FADEV": d2 + 0x70 + 576, "USED": d2 + 0x70 + 592, "MAPREG": d2 + 0x70 + 720, "OAMA": d2 + 0x70 + 752}
        m["STREAMA"] = m["OAMA"] + 0x1800
        m["STREAMB"] = m["STREAMA"] + 4 * MAXW
        m["END3"] = m["STREAMB"] + 4 * MAXW
        m.update(RW_FIRST=branch(0x01FF9128, c2["FIRST"], 1), RW_BIG=branch(0x01FF9190, c2["BIG"], 1), RW_COPY=branch(0x0214D044, c2["COPYW"], 0))
        words2, c2 = asm(BASE2, [MENUFILE], {**SYM, **m}, table)
    if c["CODEEND"] > DATA or SYM["DATAEND"] > END or m["END3"] > END2:
        raise SystemExit(f"does not fit: code to {c['CODEEND']:08X}, data to {SYM['DATAEND']:08X}, menus to {m['END3']:08X} of {END2:08X}")
    marks = [c[f"MARK_{n[:-2]}"] for n, _ in FILES] + [c["CODEEND"]]
    out = ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
           "# Generated by games/mkds120/notes/build_codes.py from games/mkds120/caves/*.s: edit those and rerun."]
    g = lambda t: f"{t}{GUARD[0]:07X} {GUARD[1]:08X}"

    def part(lines):                                       # 18 lines with the guard: one part of the XML
        for i in range(0, len(lines), 16):
            out.extend([g(5)] + lines[i:i + 16] + ["D2000000 00000000"])
    for (n, title), a, b in zip(FILES, marks, marks[1:]):
        out += ["", f"## {title} (caves/{n})"]
        part([f"{k:08X} {v:08X}" for k, v in words if a <= k < b])
    out += ["", f"## {MENUFILE[1]} (caves/{MENUFILE[0]})"]
    part([f"{k:08X} {v:08X}" for k, v in words2])
    c.update(c2)
    out += ["", "## Calls to the code above (and the game's own words back in Nintendo WFC)"]
    part([f"{a:08X} {assemble(a, t.format(**{k: hex(v) for k, v in c.items()}))[0][1]:08X}" for a, t, _ in SITES])
    back = [f"{0x10000000 | a + 2 * h:08X} {o >> 16 * h & 0xFFFF:08X}" for a, _, o in SITES for h in (0, 1)]
    back += [f"{a:08X} {v:08X}" for a, v in [(a, 0x04000000 | v) for a, v in VALUES.items()] + [(m["DATA2"], 0)]]
    for i in range(0, len(back), 16):
        out += [g(6)] + back[i:i + 16] + ["D2000000 00000000"]
    c["MENUDATA"], c["MENUDATAEND"] = m["DATA2"], m["END3"]
    return "\n".join(out) + "\n", c


if __name__ == "__main__":
    txt, labels = build()
    path = os.path.join(ROOT, "games/mkds120/codes.txt")
    if "--labels" in sys.argv:
        print("\n".join(f"{v:08X} {k}" for k, v in labels.items()))
    elif "--check" in sys.argv:
        same = open(path).read() == txt
        print("identical" if same else "DIFFERENT")
        sys.exit(not same)
    else:
        open(path, "w").write(txt)
        print(f"{sum(l[:1] not in '#' and bool(l) for l in txt.splitlines())} lines; code to {labels['CODEEND']:08X}, data to {SYM['DATAEND']:08X}; menus to {labels['MENUDATAEND']:08X}")
