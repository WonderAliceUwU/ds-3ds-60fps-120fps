"""Build the Bakugan Battle Brawlers 120 fps codes from caves/*.s and the patch sites below.

    .venv/bin/python games/bakugan120/notes/build_codes.py            # writes games/bakugan120/codes.txt
    .venv/bin/python games/bakugan120/notes/build_codes.py --check    # compare with codes.txt, write nothing
    .venv/bin/python games/bakugan120/notes/build_codes.py --labels   # addresses of the caves

The game leaves no main RAM free: it gives all of it to its heap, made again in every scene. Two codes make that heap
end RES bytes sooner; the caves and buffers live there. Everything else waits until the heap has really been made that
way: the arena's start (0x023FFDA0) is then BASE. A saved state from before the codes plays as the original until the
next scene.
"""
import os
import re
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

TOP, RES = 0x02396A60, 0x18000
BASE = TOP - RES
DATA = BASE + 0x2400
STREAMA = DATA + 0x1C00
MAIN = (0x02020A48, 0xE92D4FF0)     # first word of the main loop's function
HEAP = (0x023FFDA0, BASE)           # the heap ends where the caves start
READY = (DATA, 0x424B3132)          # STEP has cleared the fields: until then they hold what the game left there
FIELDS = """MAGIC HZ PHASE HREADY REC REC3 SWAPREQ SWAPV VALID SENT MIX CUR PREV WP WEND MODE
CAM _1 _2 _3 _4 _5 _6 _7 _8 _9 _10 _11 TURNSUM TURNKIND DUAL NEXT SCR LAYOBJ LAYOLD TURNN SHOWN LONG""".split()
SYM = {"DATA": DATA, **{n: i * 4 for i, n in enumerate(FIELDS)},
       "CUT": 0x20000, "MAXSEG": 250, "MAXDL": 256, "STRDL": 0x800, "STRPROJ": 0xC00, "STRWORDS": 0xC40, "MAXWORDS": 0x2200,
       "DLMARK": 0xFE, "PROJ": 0x100, "PROJSRC": 0x0221137C, "OLDOAM": DATA + 0x180, "HALFOAM": DATA + 0x1180, "TURNS": DATA + 0x1980,
       "STREAMA": STREAMA}
SYM["STREAMB"] = STREAMA + SYM["STRWORDS"] + SYM["MAXWORDS"] * 4
BUFEND = SYM["STREAMB"] + SYM["STRWORDS"] + SYM["MAXWORDS"] * 4
FILES = [("frame.s", "120 pictures a second: the picture in between, and the display's rate"),
         ("stream.s", "The 3D: written down during the logic, sent half way and then as it is"),
         ("sprites.s", "Sprites half way")]
HEAPSITES = [(0x02021CC4, f"sub r5, r0, #{RES}", 0xE1A05000), (0x02021D90, f"sub r4, r0, #{RES}", 0xE1A04000)]
BL = lambda a, to: assemble(a, f"bl {to:#x}")[0][1]
FIRST = [(0x02020AB4, "bl {STEP}", BL(0x02020AB4, 0x02025390))]
SITES = [(0x020253A4, "bl {VB}", 0xE59F50E4), (0x0202683C, "bl {SWAP}", 0xE5801000),
         (0x02021128, "bl {PRESENT}", BL(0x02021128, 0x0203DC10)),
         (0x020211B8, "bl {RESET}", BL(0x020211B8, 0x02007300)), (0x02021224, "bl {RESET}", BL(0x02021224, 0x02007300)),
         (0x02026C94, "bl {FLIP}", BL(0x02026C94, 0x02026890)), (0x020290C0, "b {BOX}", 0xE92D4018),
         (0x02029174, "b {MODEL}", 0xE92D4070), (0x02021350, "bl {PRESENT}", BL(0x02021350, 0x0203DC10))]  # this one last
# Sites in the ITCM: codes cannot write there, the table PATCHES does it from the game.
ITCMSITES = [(0x01FF93D8, "b {OPN}", 0xE92D4070), (0x01FF9328, "b {SENDDL}", 0xE92D4038), (0x01FFC7EC, "bl {SKIN}", 0xE59F1060)]
ITCMSITES += [(a, "bl {%s}" % f, w) for f, w, places in (
    ("W_R2", 0xE5812000, (0x01FFBC5C, 0x01FFBD50, 0x01FFBD98, 0x01FFBEE0, 0x01FFC02C, 0x01FFC074)),
    ("W_R0", 0xE5810000, (0x01FFBC60, 0x01FFBC64, 0x01FFBEE4, 0x01FFBEE8)),
    ("W_R3", 0xE5813000, (0x01FFBD2C, 0x01FFBD74, 0x01FFC008, 0x01FFC050))) for a in places]
ITCMSITES += [(a, "bl {BLOCK}", BL(a, 0x01FF9528)) for a in (
    0x01FFBD30, 0x01FFBD40, 0x01FFBD58, 0x01FFBD78, 0x01FFBD88, 0x01FFBDA0, 0x01FFBDB0,
    0x01FFC00C, 0x01FFC01C, 0x01FFC034, 0x01FFC054, 0x01FFC064, 0x01FFC07C, 0x01FFC08C)]


def build():
    src = "".join(f".equ {k}, {v:#x}\n" for k, v in SYM.items())
    names = []
    for n, _ in FILES:
        text = re.sub("@.*", "", open(os.path.join(ROOT, "games/bakugan120/caves", n)).read())
        src += f"\nMARK_{n[:-2]}:\n{text}\n    .align 2\n"
        names += [f"MARK_{n[:-2]}"] + re.findall(r"^([A-Z][A-Z0-9_]*):", text, re.M)
        names += re.findall(r"^    (?:WORDOUT) (\w+)", text, re.M)
    names += ["PATCHES", "CODEEND"]
    src += f"PATCHES:\n    .space {len(ITCMSITES) * 12 + 12}\n" + "CODEEND:\n" + "".join(f"    .word {n}\n" for n in names)
    words = assemble(BASE, src)
    c = dict(zip(names, (v for _, v in words[-len(names):])))
    n = len(words) - len(names)
    table = [w for a, text, w in ITCMSITES for w in (a, w, assemble(a, text.format(**{k: hex(v) for k, v in c.items()}))[0][1])]
    at = c["PATCHES"]
    words = [(k, table[(k - at) // 4] if at <= k < at + len(table) * 4 else v) for k, v in words[:n]]
    if c["CODEEND"] > DATA or DATA + 0x1B80 > STREAMA or BUFEND > TOP:
        raise SystemExit(f"does not fit: code to {c['CODEEND']:08X}, data to {BUFEND:08X}")
    marks = [c[f"MARK_{n[:-2]}"] for n, _ in FILES] + [c["CODEEND"]]
    out = ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
           "# Generated by games/bakugan120/notes/build_codes.py from games/bakugan120/caves/*.s: edit those and rerun."]
    guard = lambda g: f"5{g[0]:07X} {g[1]:08X}"

    def group(g, code):
        for i in range(0, len(code), 16):                      # 18 lines with the guard: one part of the XML
            out.extend([guard(g)] + code[i:i + 16] + ["D2000000 00000000"])
    lines = lambda sites: [f"{a:08X} {assemble(a, t.format(**{k: hex(v) for k, v in c.items()}))[0][1]:08X}" for a, t, _ in sites]
    out += ["", "## The heap ends sooner, to make room for the code below"]
    group(MAIN, lines(HEAPSITES))
    for (n, title), a, b in zip(FILES, marks, marks[1:]):
        out += ["", f"## {title} (caves/{n})"]
        group(HEAP, [f"{k:08X} {v:08X}" for k, v in words if a <= k < b])
    out += ["", "## Calls to the code above"]
    group(HEAP, lines(FIRST))
    group(READY, lines(SITES))
    return "\n".join(out) + "\n", c


if __name__ == "__main__":
    txt, labels = build()
    path = os.path.join(ROOT, "games/bakugan120/codes.txt")
    if "--labels" in sys.argv:
        print("\n".join(f"{v:08X} {k}" for k, v in labels.items()))
    elif "--check" in sys.argv:
        same = open(path).read() == txt
        print("identical" if same else "DIFFERENT")
        sys.exit(not same)
    else:
        open(path, "w").write(txt)
        print(f"{sum(l[:1] not in '#' and bool(l) for l in txt.splitlines())} lines; code to {labels['CODEEND']:08X}, data to {BUFEND:08X}")
