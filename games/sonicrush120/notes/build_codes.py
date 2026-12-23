"""Build the Sonic Rush 120 fps codes from caves/*.s and the patch sites below.

    .venv/bin/python games/sonicrush120/notes/build_codes.py            # writes codes.txt here and in games/sonicrush120wide
    .venv/bin/python games/sonicrush120/notes/build_codes.py --check    # compare with both codes.txt, write nothing
    .venv/bin/python games/sonicrush120/notes/build_codes.py --labels   # addresses of the caves

The caves live in the main RAM that the game leaves free: its overlays end at 0x0236ACA0 and it takes nothing
from the rest of the main arena, up to 0x023E0000. The ARM7 program is loaded at 0x02380000-0x023A6F24.
Each patched place has its own guard: its code or the one after it must be the game's (the main program is
packed until start-up unpacks it, and the stages are an overlay that shares its memory with the menus).
"""
import os
import re
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

BASE, DATA, STREAMA, END = 0x023B0000, 0x023B2600, 0x023B4000, 0x023DF000
MAIN = (0x02000B24, 0xE92D4FF0)     # first word of the main loop's function
STAGE = (0x022C5C80, 0xE92D4010)    # first word of the stages' overlay (the menus' is shorter: the end of this one stays)
FIELDS = """MAGIC HZ REC REC3 FIRST DOWN VALID MIX SV SWAPREQ SWAPV SENT INHALF CUR PREV WP WEND PAR SPRCUR SPRPREV
BESTX BESTY OLDFLAGS OLDWATER WOBJ WLINE LINEPTR _1 CAMP _2 _3 _4 CAMD _5 _6 _7 PEAK BEGIN TICK MENU SCENE BLEND MOVED BESTMOVE""".split()
SYM = {"DATA": DATA, **{n: i * 4 for i, n in enumerate(FIELDS)},
       "MARGIN": 48, "MAXSEG": 120, "MAXDL": 1024, "STRDL": 0x400, "STRWORDS": 0x1400, "MAXWORDS": 0x4000, "MAXSPR": 255,
       "DLMARK": 0xFE, "OLD": DATA + 0x100, "SAVE": DATA + 0x140, "ENTRYMOVE": DATA + 0x200, "SLOTS": DATA + 0x400,
       "REALOAM": DATA + 0x900, "LINETAB": DATA + 0x1100, "MAPS": DATA + 0x1900, "NODES": DATA + 0x1940, "STREAMA": STREAMA}
SYM["STREAMB"] = STREAMA + SYM["STRWORDS"] + SYM["MAXWORDS"] * 4
SYM["SPRTAB"] = SYM["STREAMB"] + SYM["STRWORDS"] + SYM["MAXWORDS"] * 4
BUFEND = SYM["SPRTAB"] + 0x4000
FILES = [("frame.s", "120 pictures a second: the picture in between, and the display's rate"),
         ("stream.s", "The 3D: written down during the logic, sent half way and then as it is"),
         ("places.s", "Backgrounds, sprites and water line half way")]
MAINSITES = [
    (0x02000B5C, "bl {INPUT}", assemble(0x02000B5C, "bl 0x020105D0")[0][1]),
    (0x02000BA4, "bl {STEP}", 0xEB00DC2D), (0x02000BD0, "bl {RESET}", 0xEB00BE58),
    (0x02000BEC, "bl {OAM}", 0xEB00D786), (0x02000BF4, "bl {OAM}", 0xEB00D784),
    (0x02000C30, "bl {SWAP}", 0xE5801000), (0x02000C48, "bl {PRESENT}", 0xFAFFFD0A),
    (0x0203022C, "bl {LATER}", assemble(0x0203022C, "bl 0x02036F94")[0][1]), (0x0203024C, "bl {SOUND}", 0xEBFFAC53),
    (0x02025268, "b {OPN}", 0xE92D4070), (0x02025364, "b {SENDDL}", 0xE92D4030),
    (0x020315E0, "b {MODEL}", 0xE92D4070),
    (0x02032D2C, "b {DRAW_A}", 0xE92D4FF0), (0x02032480, "b {DRAW_B}", 0xE92D4FF0),
    (0x0206B244, "b {DRAW_C}", 0xE92D4FF0), (0x0206AA38, "b {DRAW_D}", 0xE92D4FF0),
    (0x02036BFC, "b {ENTRY}", 0xE92D4000)]
MAINSITES += [(a, "bl {%s}" % f, w) for f, w, places in (
    ("W_R2", 0xE5812000, (0x02023A10, 0x02023B60, 0x02023BAC, 0x02023DA4, 0x02023E98, 0x02023EE4)),
    ("W_R0", 0xE5810000, (0x02023A14, 0x02023A18, 0x02023DA8, 0x02023DAC)),
    ("W_R3", 0xE5813000, (0x02023B3C, 0x02023B88, 0x02023E74, 0x02023EC0))) for a in places]
MAINSITES += [(a, "bl {BLOCK}", assemble(a, "bl 0x02008348")[0][1]) for a in (
    0x02023B40, 0x02023B50, 0x02023B68, 0x02023B8C, 0x02023B9C, 0x02023BB4, 0x02023BC8,
    0x02023E78, 0x02023E88, 0x02023EA0, 0x02023EC4, 0x02023ED4, 0x02023EEC, 0x02023F00)]
STAGESITES = [
    (0x0233B6E0, "bl {MAPX}", 0xE0811442), (0x0233B72C, "bl {MAPY}", 0xE0830440),
    (0x0233B8E4, "bl {MAPTILE}", 0xE2012007), (0x0233B8E8, "mov r0, r0", 0xE2001007),
    (0x02326744, "b {TRAIL}", 0xE92D4FF0), (0x02326944, "bl {T_ATTR}", 0xE5801000),
    (0x023269BC, "bl {T_BEGIN}", 0xE5812000), (0x023269E8, "bl {T_COLOR}", 0xE5801000),
    (0x02326A48, "bl {T_XY}", 0xE5850000), (0x02326A50, "bl {T_Z}", 0xE5854000),
    (0x02326A60, "bl {T_END}", 0xE5804000)]

MENUS = (0x022C5C80, 0x20001C01)    # first word of the menus' overlay
MENUSITES = [
    (0x022EDE0C, "b {TRAIL2}", 0xE92D4FF0), (0x022EDFA0, "bl {T_ATTR}", 0xE5801000),
    (0x022EE010, "bl {T_BEGIN}", 0xE5812000), (0x022EE03C, "bl {T_COLOR}", 0xE5831000),
    (0x022EE098, "bl {T_XY3}", 0xE5853000), (0x022EE0A0, "bl {T_Z}", 0xE5854000),
    (0x022EE0B4, "bl {T_END}", 0xE5804000),
    (0x022E2BB8, ".word {BLENDAT}", 0x04000050)]     # address in the map's code: transparency, see BLENDS


# Widescreen: codes of their own (see caves/wide.s), in games/sonicrush120wide. They rewrite three words of the 120 ones, so
# they go in a folder that comes after (WideMelon applies the codes in the order of the list)
WIDE, WDATA = 0x023DF010, 0x023DF000
WIDESITES = [
    (0x02000BE4, "bl {W_STEP}"), (0x02032CDC, "bl {W_HUDX1}"), (0x02032428, "b {W_HUDX2}"),
    # sprites are drawn if they reach the picture: 43 pixels more at each side. The four functions that draw them
    (0x02032E74, "cmn r1, #43"), (0x02032E8C, "cmp r1, #300"), (0x02033064, "cmn r0, #43"), (0x0203306C, "cmp r8, #300"),
    (0x020329FC, "cmn r0, #0x2B000"), (0x02032A04, "cmp r5, #0x12C000"),
    (0x0206B618, "cmn r0, #43"), (0x0206B620, "cmp fp, #300"), (0x0206B044, "cmn r0, #43"), (0x0206B04C, "cmp r5, #300")]
WIDESTAGESITES = [
    (0x0233B6D4, "bl {W_FROM1}"), (0x0233B8C0, "bl {W_FROM2}"), (0x0233B904, "bl {W_COLS1}"), (0x0233B998, "bl {W_COLS2}"),
    (0x0233B7E8, "bl {W_BLOCK}"),
    (0x0233CAA8, "mvn fp, #0x5f"), (0x0233CB30, "cmp sb, #300"),  # zone 2: the water's surface, a row of sprites 64 wide
    # rings are made when they are 16 pixels out of view, and put back at the same distance: 43 more
    (0x0236AA7C, ".word 59"), (0x0235BED8, "movne r2, #59"),
    (0x0233B724, "mvnmi fp, #0"), (0x0233B7C8, "mov r0, r0")]     # the map can begin one block before the level, and end after it

# With the 120 codes: their place half way of the ground also takes a map that begins one block before the level.
# (label, instruction after it, the one that replaces it.) Each is written only if the 120 codes are there.
WIDE120 = [("MAPHALF", "bxmi lr", "mov r0, r0"), ("MAPTILE", "cmp r4, #0", "cmn r4, #64"), ("MAPTILE", "cmpge r5, #0", "cmnge r5, #64")]


def wide():
    text = re.sub("@.*", "", open(os.path.join(ROOT, "games/sonicrush120/caves/wide.s")).read())
    names = re.findall(r"^([A-Z][A-Z0-9_]*):", text, re.M) + ["WEND"]
    words = assemble(WIDE, f".equ WDATA, {WDATA:#x}\n{text}\n    .ltorg\n    .align 2\nWEND:\n" + "".join(f"    .word {n}\n" for n in names))
    c = dict(zip(names, (v for _, v in words[-len(names):])))
    if c["WEND"] > 0x023E0000 or BUFEND > WDATA:
        raise SystemExit("the widescreen code does not fit")
    return [(k, v) for k, v in words if k < c["WEND"]], c


def build():
    src = "".join(f".equ {k}, {v:#x}\n" for k, v in SYM.items())
    names = []
    for n, _ in FILES:
        text = re.sub("@.*", "", open(os.path.join(ROOT, "games/sonicrush120/caves", n)).read())
        src += f"\nMARK_{n[:-2]}:\n{text}\n    .align 2\n"
        names += [f"MARK_{n[:-2]}"] + re.findall(r"^([A-Z][A-Z0-9_]*):", text, re.M)
        names += re.findall(r"^    (?:WORDOUT|PORT|DRAW) (\w+)", text, re.M)
    names.append("CODEEND")
    src += "CODEEND:\n" + "".join(f"    .word {n}\n" for n in names)
    words = assemble(BASE, src)
    c = dict(zip(names, (v for _, v in words[-len(names):])))
    if c["CODEEND"] > DATA or DATA + 0x19C0 > STREAMA or BUFEND > END:
        raise SystemExit(f"does not fit: code to {c['CODEEND']:08X}, data to {BUFEND:08X}")
    c["BLENDAT"] = DATA + SYM["BLEND"]
    marks = [c[f"MARK_{n[:-2]}"] for n, _ in FILES] + [c["CODEEND"]]
    out = ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
           "# Generated by games/sonicrush120/notes/build_codes.py from games/sonicrush120/caves/*.s: edit those and rerun."]
    guard = lambda g: f"5{g[0]:07X} {g[1]:08X}"

    def group(g, code):
        for i in range(0, len(code), 16):                      # 18 lines with the guard: one part of the XML
            out.extend([guard(g)] + code[i:i + 16] + ["D2000000 00000000"])
    for (n, title), a, b in zip(FILES, marks, marks[1:]):
        out += ["", f"## {title} (caves/{n})"]
        group(MAIN, [f"{k:08X} {v:08X}" for k, v in words if a <= k < b])
    for g, sites, title in ((MAIN, MAINSITES, "Calls to the code above"),
                            (STAGE, STAGESITES, "Calls to the code above from the stages (the ground's map and the ribbon behind Sonic)"),
                            (MENUS, MENUSITES, "The same ribbon in the menus' overlay")):
        out += ["", f"## {title}"]
        group(g, [f"{a:08X} {assemble(a, t.format(**{k: hex(v) for k, v in c.items()}))[0][1]:08X}" for a, t, _ in sites])
    words120 = words
    main = "\n".join(out) + "\n"
    words, w = wide()
    out[2:] = ["", "## Widescreen acts. Needs widescreen on in WideMelon 120 (sonicrush120/caves/wide.s)"]
    group(MAIN, [f"{k:08X} {v:08X}" for k, v in words])
    for g, sites in ((MAIN, WIDESITES), (STAGE, WIDESTAGESITES)):
        group(g, [f"{a:08X} {assemble(a, t.format(**{k: hex(v) for k, v in w.items()}))[0][1]:08X}" for a, t in sites])
    for label, old, new in WIDE120:
        old, new = assemble(0, old)[0][1], assemble(0, new)[0][1]
        a = min(k for k, v in words120 if k >= c[label] and v == old)
        out += [f"5{a:07X} {old:08X}", f"{a:08X} {new:08X}", "D2000000 00000000"]
    return main, "\n".join(out) + "\n", {**c, **w}


if __name__ == "__main__":
    main, extra, labels = build()
    files = [(os.path.join(ROOT, "games", g, "codes.txt"), t) for g, t in (("sonicrush120", main), ("sonicrush120wide", extra))]
    if "--labels" in sys.argv:
        print("\n".join(f"{v:08X} {k}" for k, v in labels.items()))
    elif "--check" in sys.argv:
        same = all(open(path).read() == t for path, t in files)
        print("identical" if same else "DIFFERENT")
        sys.exit(not same)
    else:
        for path, t in files:
            open(path, "w").write(t)
            print(f"{sum(l[:1] not in '#' and bool(l) for l in t.splitlines())} lines in {os.path.relpath(path, ROOT)}")
        print(f"code to {labels['CODEEND']:08X}, data to {BUFEND:08X}")
