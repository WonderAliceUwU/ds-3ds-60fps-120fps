"""Build the Friend or Foe codes from caves/*.s and the patch sites below.

    .venv/bin/python games/fof/notes/build_codes.py 2           # 60 fps  -> games/fof/codes.txt
    .venv/bin/python games/fof/notes/build_codes.py 4           # 120 fps -> games/fof120/codes.txt
    .venv/bin/python games/fof/notes/build_codes.py 2 --check   # compare with codes.txt, write nothing

F = the rate factor: 2 = 60 fps, 4 = 120 fps. The original logic steps 20 times a second, so there are
P = 3F/2 steps per original step. Every rate-dependent number comes from F here; the caves get them as
assembler symbols. Sites name the cave's label: addresses are never written by hand.
"""
import os
import re
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

F = int(sys.argv[1])
P = 3 * F // 2                                   # steps per logic tick (original step)
FPS = 30 * F
BASE, DATA = 0x020E2400, 0x020E3800              # code, then data (never emitted): see GAME.md
READY = DATA + 0xF8                              # caves/data.s: 1 once TKM has cleared the data
SYMBOLS = {"F": F, "P": P, "SHARE": 65536 // P + 1}
EYE = 0xA4 // (P * P)                            # camera: squared distance per step that moves the eye

FILES = [  # in assembly order; each is a group of codes
    ("clock.s", f"""{FPS} fps core. The engine runs time-based tasks (scheduler 0x020935A4) and gameplay
tasks have a 50000 us period (20 Hz). TKM: the clock (ticks, share of a tick per pass{", refresh register" if F == 4 else ""}). PA/PB/MAP:
50000 us tasks run every pass. RUNG: between ticks only actors, animation, collisions, camera and 3D
rendering run. EX, PERDT: exact shares."""),
    ("actors.s", """Actors: state machines, AI, controllers and timers at the original 20 Hz, movement every
pass (ACT, RG). CR keeps the input requests and the move direction between ticks. HIST, TMR, SPIN: things
the late update does once per step."""),
    ("physics.s", """Physics: displacement (IP), knockback (IK, KT) and the ground test (DY) by share. EV5, EV6, EVD: collisions
push every pass and tell the game once per tick."""),
    ("anim.s", """Animations: speed (AS) and cross-fade (AB) by share. FG: the logic sees the frames of the original."""),
    ("camera.s", """Cameras: follow (CAMW, CAMK, eye threshold), transitions (XT, XR), shake (SHK), step counter (STEPC)."""),
    ("screen.s", """Menus, HUD, loading: what is drawn moves between ticks. Menu camera (CAMP), fades (FADE), sprites (OBJ)."""),
]


def sites(c):
    """{file: [(address, patch)]}; c = label -> cave address."""
    return {
        "clock.s": [(0x02000C70, f"bl {c['TKM']}"), (0x020936F4, f"bl {c['PA']}"), (0x020937D4, f"bl {c['PB']}"),
                    (0x02093570, f"bl {c['RUNG']}")],
        "actors.s": [(0x020C1684, f"bl {c['ACT']}"), (0x020C184C, f"bl {c['ACT']}"),
                     (0x02014D76, f".thumb; blx {c['RG']}"),
                     (0x02032480, f".thumb; bx pc; nop; .arm; ldr pc, [pc, #-4]; .word {c['CR']}"),
                     (0x020351DC, f".thumb; blx {c['HIST']}"), (0x02032A8C, f".thumb; blx {c['TMR']}"),
                     (0x02040DB6, f".thumb; blx {c['SPIN']}"), (0x02044612, f".thumb; blx {c['SPIN']}")],
        "physics.s": [(0x0208181C, f"bl {c['EV5']}"), (0x02081878, f"bl {c['EV6']}"),
                      (0x02013D16, f".thumb; blx {c['EVD']}"), (0x02014296, f".thumb; blx {c['IP']}"),
                      (0x02013C94, f".thumb; blx {c['PU']}"),
                      (0x0201422E, f".thumb; blx {c['IK']}"), (0x020141BC, f".thumb; blx {c['KT']}"),
                      (0x020141C2, ".thumb; adds r6, r1, #0; str r6, [sp, #0x18]"),
                      (0x02014302, f".thumb; blx {c['DY']}")],
        "anim.s": [(0x02071520, f"bl {c['AS']}"), (0x02071544, f"bl {c['AS']}"), (0x02071630, f"bl {c['AB']}"),
                   (0x020150A8, f".thumb; ldr r2, [pc, #0]; bx r2; .word {c['FG']}")],
        "camera.s": [(0x0205286E, f".thumb; blx {c['CAMK']}"), (0x02052CCA, f".thumb; cmp r1, #{EYE}; ble . + 0x46"),
                     (0x020553DE, f".thumb; blx {c['XT']}"), (0x02055430, f".thumb; blx {c['XR']}"),
                     (0x02052B0C, f".thumb; blx {c['SHK']}"), (0x0205E4F8, f".thumb; blx {c['STEPC']}")],
        "screen.s": [(0x02101928, f".word {c['CAMP']}"), (0x02090C20, f"bl {c['OBJ']}")],
    }


GUARD = "5210FEA8 020CFDB0"                      # PXI callback 7 (SND_Init): set after the start-up code, for good
FIRST = 0x02000C70                               # the call to TKM: it prepares the data for the rest


def site(addr, text):
    """Assemble one patch; Thumb words at 4n+2 go out as two 16-bit codes."""
    lines = []
    for a, v in assemble(addr, text):
        if a % 4:
            lines += [f"1{a:07X} 0000{v & 0xFFFF:04X}", f"1{a + 2:07X} 0000{v >> 16:04X}"]
        else:
            lines.append(f"{a:08X} {v:08X}")
    return lines


def build():
    def read(name):  # without comments: the assembler step treats ";" as a new line
        return re.sub("@.*", "", open(os.path.join(ROOT, "games/fof/caves", name)).read())

    src = "".join(f".equ {k}, {v:#x}\n" for k, v in SYMBOLS.items()) + read("data.s")
    names = []
    for n, _ in FILES:  # a mark before each file, then the address of every label, to read them back
        text = read(n)
        labels = re.findall(r"^([A-Z][A-Z0-9]*):", text, re.M)
        src += f"\nMARK_{n[:-2]}:\n{text}\n    .align 2\n"
        names += [f"MARK_{n[:-2]}"] + labels
    names.append("CODEEND")
    src += "CODEEND:\n" + "".join(f"    .word {n}\n" for n in names)
    words = assemble(BASE, src)
    c = dict(zip(names, (v for _, v in words[-len(names):])))
    if c["CODEEND"] > DATA:
        raise SystemExit(f"caves end at 0x{c['CODEEND']:08X}, past the data block")
    marks = [c[f"MARK_{n[:-2]}"] for n, _ in FILES] + [c["CODEEND"]]
    where = sites({k: f"0x{v:08X}" for k, v in c.items()})
    txt = f"""# Action Replay codes for this game: "ADDRESS VALUE" in hex, one per line.
# Single source of truth: the XML is built from here with  tools/codes.py xml games/<game>
# Group with "## Title" and comment each code with its reason.
# Generated by games/fof/notes/build_codes.py {F} from games/fof/caves/*.s: edit those and rerun.
"""
    for (name, title), a, b in zip(FILES, marks, marks[1:]):
        code = [f"{k:08X} {v:08X}" for k, v in words if a <= k < b]
        rest = []
        for s in where[name]:
            (code if s[0] == FIRST else rest).extend(site(*s))
        # Every group carries its own conditions and one D2, which closes them all. Not game.json's "guard"
        # around "5... D0": a D0 inside a false condition turns the codes after it on (melonDS, real AR).
        codes = []
        for i in range(0, len(code), 30):  # 30 words and their conditions fill one delivered part
            codes += [GUARD] + code[i:i + 30] + ["D2000000 00000000"]
        for i in range(0, len(rest), 14):  # the calls to the caves, once the data is ready
            codes += [GUARD, f"5{READY:07X} 00000001"] + rest[i:i + 14] + ["D2000000 00000000"]
        txt += "\n" + "\n".join("## " + l for l in f"{title} (caves/{name})".split("\n")) + "\n" + "\n".join(codes) + "\n"
    return txt, c


if __name__ == "__main__":
    txt, labels = build()
    path = os.path.join(ROOT, "games", "fof" if F == 2 else "fof120", "codes.txt")
    if "--labels" in sys.argv:
        print("\n".join(f"{v:08X} {k}" for k, v in sorted(labels.items(), key=lambda x: x[1])))
    elif "--check" in sys.argv:
        same = os.path.exists(path) and open(path).read() == txt
        print("identical" if same else "DIFFERENT")
        sys.exit(not same)
    else:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(txt)
