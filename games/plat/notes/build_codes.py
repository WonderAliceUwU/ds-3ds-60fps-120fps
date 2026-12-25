"""Build Platinum's codes from the cave sources (caves/*.s) and the patch sites below.

    .venv/bin/python games/plat/notes/build_codes.py 2           # 60 fps -> games/plat/codes.txt
    .venv/bin/python games/plat/notes/build_codes.py 4           # 120 fps (WideMelon 120) -> games/plat120/codes.txt
    .venv/bin/python games/plat/notes/build_codes.py 2 --check   # compare with the file there, write nothing

F = game steps per original step (the original runs 30 a second). The caves get F and SH = log2(F) as
assembler symbols; no rate-dependent value is written by hand anywhere else.
"""
import difflib
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

CAVES = os.path.join(ROOT, "games", "plat", "caves")


def words(base, name, F, lo=0, hi=1 << 32, syms={}):
    """Assembled words of a cave file whose address is in [lo, hi)."""
    src = f".equ F, {F}\n.equ SH, {F.bit_length() - 1}\n"
    src += "".join(f".equ {k}, {v:#x}\n" for k, v in syms.items()) + open(os.path.join(CAVES, name)).read()
    return [(a, v) for a, v in assemble(base, src) if lo <= a < hi]


MENU, MENU_DATA, MENU_FAR, MENU_END = 0x023D9000, 0x023D0000, 0x023C0000, 0x023DED00   # C caves: code, variables (not written by the codes), limit
MENU_FILES = ("menu.c", "layers.c", "scene3d.c", "fieldscene.c")
LINK = """SECTIONS {
  . = %#x; .text : { *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); CODEEND = .; }
  . = %#x; .bss (NOLOAD) : { D = .; . += 0x200; *(.bss .bss.*) *(COMMON) . = ALIGN(4); BUFEND = .; }
  . = %#x; .far (NOLOAD) : { *(.far) FAREND = .; }
  .data : { *(.data .data.*) }
  /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) }
}""" % (MENU, MENU_DATA, MENU_FAR)


def menu():
    """The C caves of the menus: (words, addresses of their names). Needs clang and the GNU ARM binutils."""
    def run(*a):
        r = subprocess.run(a, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr)
        return r.stdout
    with tempfile.TemporaryDirectory() as t:
        objs = [f"{t}/hooks.o"]
        run("arm-none-eabi-as", "-mcpu=arm946e-s", os.path.join(CAVES, "menuhooks.s"), "-o", objs[0])
        for f in MENU_FILES:
            objs.append(f"{t}/{f}.o")
            run("clang", "--target=armv5te-none-eabi", "-mcpu=arm946e-s", "-O2", "-ffreestanding", "-fomit-frame-pointer", "-fno-builtin",
                "-fno-unroll-loops", "-fno-vectorize", "-fno-jump-tables", "-Wall", "-c", os.path.join(CAVES, f), "-o", objs[-1])
        open(f"{t}/ld", "w").write(LINK)
        run("arm-none-eabi-ld", "--no-warn-execstack", "-T", f"{t}/ld", "-o", f"{t}/a.elf", *objs)
        run("arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", f"{t}/a.elf", f"{t}/a.bin")
        names = {q[2]: int(q[0], 16) for q in (l.split() for l in run("arm-none-eabi-nm", f"{t}/a.elf").splitlines()) if len(q) == 3 and q[2][0] != "$"}
        b = open(f"{t}/a.bin", "rb").read()
    if names["CODEEND"] > MENU_END or names["BUFEND"] > MENU or names["FAREND"] > MENU_DATA:
        raise SystemExit(f"the menu caves do not fit: code to {names['CODEEND']:08X}, variables to {names['BUFEND']:08X}")
    return [(MENU + i, int.from_bytes(b[i:i + 4], "little")) for i in range(0, len(b), 4)], names


def fmt(ws, notes={}):
    return [f"{a:08X} {v:08X}" + (f"   # {notes[a]}" if a in notes else "") for a, v in ws]


def blx(site, target, what, second=None):
    """A Thumb `blx target` at site: one word, or two halves when the site is not word aligned."""
    w = assemble(site, f".thumb\nblx 0x{target:X}")[0][1]
    note = f"   # Thumb blx 0x{target:08X} ({what})"
    if site % 4 == 0:
        return [f"{site:08X} {w:08X}{note}"]
    return [f"1{site:07X} 0000{w & 0xFFFF:04X}{note}, first half",
            f"1{site + 2:07X} 0000{w >> 16:04X}" + (f"   # {second}" if second else "")]


def blx_words(site, target, before, after, notes):
    """The same at an unaligned site as two whole words, around the untouched halves before / after."""
    w = assemble(site, f".thumb\nblx 0x{target:X}")[0][1]
    return [f"{site - 2:08X} {(w & 0xFFFF) << 16 | before:08X}   # {notes}",
            f"{site + 2:08X} {after << 16 | w >> 16:08X}"]


def entry(site, target, reg, what):
    """Entry hook of a Thumb function that saves no lr: ldr reg,[pc,#0] + bx reg + literal."""
    w = assemble(site, f".thumb\nldr r{reg},[pc,#0]\nbx r{reg}")[0][1]
    return [f"{site:08X} {w:08X}   # Thumb ldr r{reg},[pc,#0] + bx r{reg} -> 0x{target:08X} ({what})",
            f"{site + 4:08X} {target:08X}"]


HEAD = """# Action Replay codes for this game: "ADDRESS VALUE" in hex, one per line.
# Single source of truth: the XML is built from here with  tools/codes.py xml games/<game>
# Group with "## Title" and comment each code with its reason.
"""

FASTBARS = ("""## Optional: Fast HP and EXP bars. In battle the HP and EXP gauges move twice as fast (cave source:
## caves/fastbars.s). Battle overlay 16 call sites patched only while their original words are there.""",
            lambda F: fmt(words(0x023DF300, "fastbars.s", F)) + [
                "522629A8 F0041C20   # if HP site (ov16 0x022629AA, bl Healthbox_DrawHPBar) is original",
                "522629AC 2100FDA5"]
            + blx_words(0x022629AA, 0x023DF300, 0x1C20, 0x2100,
                        "Thumb blx 0x023DF300 (two words around the unaligned site)")
            + ["D2000000 00000000",
               "52262A24 1C207001   # if EXP site (ov16 0x02262A28, bl Healthbox_DrawExpBar) is original",
               "52262A28 FD9AF004"]
            + [blx(0x02262A28, 0x023DF308, "")[0].replace(" ()", "")] + ["D2000000 00000000"])


def battle_cave(F):
    """caves/battle.s without its variables (0x023DF400-0x023DF41F: the cheat engine would reset them every
    frame) and with one zero of the tail of the WHITE list (its terminator)."""
    c = words(0x023DF400, "battle.s", F, 0x023DF420)
    while c[-1][1] == 0 and c[-2][1] == 0:
        c.pop()
    return fmt(c)


def sections_60(F):
    """[(text, code lines)] of the 60 fps codes."""
    return [
        ("""## 60 fps in the overworld only (cave source: caves/gate.s). The main loop waits a 2nd VBlank per step
## unless the step overran (gSystem.frameCounter). The cave also skips it while the field map runs
## (FieldSystem.runningFieldMap) and no field task runs, so battles, menus, other apps and overworld
## events (scripts, dialogue, cutscenes, warps, battle transition) stay at 30 (battles: see the optional
## extra "Battles at 60"). Flag 0x023DF0F0 = 1 at 60.""",
         fmt(words(0x023DF000, "gate.s", F)) + blx(0x02000DC4, 0x023DF000, "was ldr r0,[r4,#0x30] + cmp r0,#0")),
        ("""# Battle part of the gate (cave source: caves/battlegate.s): inert unless the optional extra
# "Battles at 60" writes its enable byte 0x023DF0F1 every frame. Then the battle (BATTLE_STATE_MAIN,
# battle_anim overlay loaded) runs at 60 too. Counts steps at 0x023DF0F3 for the battle caves.""",
         fmt(words(0x023DF260, "battlegate.s", F))),
        ("""## Walking at the original speed. MovementAction_InitWalk 0x02065980 (all map objects: player, NPCs,
## scripted moves) takes distance (fx32) and duration (steps) as immediates from 28 callers: at 60 the
## distance per step is halved and the duration doubled (as the cybervisi0n PC port does).""",
         fmt(assemble(0x02065988, f".thumb\nasrs r6,r2,#{F.bit_length() - 1}\nlsls r7,r3,#{F.bit_length() - 1}"),
             {0x02065988: "Thumb asrs r6,r2,#1 + lsls r7,r3,#1 (was adds r6,r2,#0 + adds r7,r3,#0)"})),
        ("""## Animations at the original speed in the overworld (cave source: caves/anim.s). Sprite_UpdateAnim 0x02021E2C
## (2D cell anims), billboard GetAndAdvanceAnim 0x02021804 (overworld characters) and Easy3DAnim_UpdateLooped
## 0x020171CC advance by a frame delta per step: halved while the gate flag is set (as the PC port does).""",
         fmt(words(0x023DF060, "anim.s", F))
         + blx(0x02021E2E, 0x023DF060, "Sprite_UpdateAnim", "second half (unaligned site: two 16-bit writes)")
         + blx(0x02021806, 0x023DF078, "billboard anim") + blx(0x020171CE, 0x023DF094, "Easy3DAnim_UpdateLooped")),
        ("""## Overworld overlay patches (cave source: caves/overlay.s). Overlay 5 shares its addresses with other
## overlays, so the gate patches it itself every step while the original/patched words are there:
## animated map textures (water, flowers: frame duration x2 at 60) and two scale-pulse effects
## (ov5_021F17B8 per-step rate 0x40 -> 0x20 at 60, as the PC port does).""",
         fmt(words(0x023DF100, "overlay.s", F), {
             0x023DF1F0: "link: map prop table (caves/mapprop.s), which links on to 0x023DFC00"}) + [""]),
        ("""## Map prop animations at the original speed (cave source: caves/mapprop.s): the field map advances them
## a whole frame per step (Lake Verity water, doors). While the gate flag is set the update runs every other
## step. Site ov5 0x021D1382, patched by overlay.s through the linked table at 0x023DF380.""",
         fmt(words(0x023DF340, "mapprop.s", F, 0, 0x023DF374) + words(0x023DF340, "mapprop.s", F, 0x023DF380, 0x023DF3B0))),
        ("""## Walk on spot at the original speed (cave source: caves/mapprop.s, spot): MovementAction_InitWalkOnSpot
## 0x02065C64 stores duration+1 steps (wall bump, turning in place); at 60 it stores twice that.""",
         fmt(words(0x023DF340, "mapprop.s", F, 0x023DF3B0))
         + [l.replace(" (was adds r1,r6,#1), first half", ", first half (was adds r1,r6,#1)")
            for l in blx(0x02065C76, 0x023DF3B0, "was adds r1,r6,#1", "second half (was strh r1,[r0,#2])")]
         + [None]),
        ("""## 3D animations at the original speed in the overworld (cave source: caves/anim3d.s): Easy3DAnim_Update
## 0x02017204 and Simple3D_UpdateAnim 0x02073AC0 halve their frame delta while the gate flag is set.""",
         fmt(words(0x023DF200, "anim3d.s", F)) + entry(0x02017204, 0x023DF200, 2, "Easy3DAnim_Update")
         + entry(0x02073AC0, 0x023DF228, 3, "Simple3D_UpdateAnim")),
        (FASTBARS[0], FASTBARS[1](F)),
        ("""## Optional: Battles at 60. Battles run at 60 fps at the original speed (cave source: caves/battle.s).
## Needs the "60 FPS" codes. Per-step battle logic, tasks, particles, Pokemon sprite anims, fades and
## sound ticks run only on even steps (original timing); drawing runs every step.""",
         battle_cave(F)
         + [blx(0x0201CDFC, 0x023DF420, "SysTaskManager_ExecuteTasks callback call")[0]]
         + blx(0x0203D1BE, 0x023DF424, "ApplicationMain_Battle: bl Battle_Main")
         + blx(0x02000DFE, 0x023DF428, "main loop: bl ExecScreenFade")
         + blx(0x02000E0C, 0x023DF42C, "main loop: bl SoundSystem_Tick")
         + blx(0x020146CE, 0x023DF430, "ParticleSystem_UpdateAll: bl ParticleSystem_Update")
         + blx(0x020077FC, 0x023DF434, "PokemonSpriteManager_DrawSprites: bl sprite anim tick")
         + blx(0x02000D8C, 0x023DF438, "main loop: bl ReadKeypadAndTouchpad")
         + blx(0x0201465C, 0x023DF43C, "ParticleSystem_Draw: blx SPLManager_Draw")
         + entry(0x02007768, 0x023DF440, 3, "PokemonSpriteManager_DrawSprites entry")
         + entry(0x0200C7EC, 0x023DF444, 3, "SpriteSystem_DrawSprites entry")
         + entry(0x0200C8A0, 0x023DF448, 3, "SpriteSystem_FreeSpriteManager entry")
         + ['223DF0F1 00000008   # enable "Battles at 60" (the gate counts it down per step): last, after the caves']),
    ]


def halves(site, target, what):
    """A Thumb blx as two 16-bit writes whatever the alignment (the word around it is not ours)."""
    w = assemble(site, f".thumb\nblx 0x{target:X}")[0][1]
    return [f"1{site:07X} 0000{w & 0xFFFF:04X}   # Thumb blx 0x{target:08X} ({what})", f"1{site + 2:07X} 0000{w >> 16:04X}"]


def sections_120(F):
    """[(text, code lines)] of the 120 fps codes: only the free overworld is faster."""
    def thumb(site, target):
        return assemble(site, f".thumb\nblx 0x{target:X}")[0][1]
    fx, mat = thumb(0x021F51F0, 0x023DF824), thumb(0x021F634A, 0x023DF828)
    pk = thumb(0x02255636, 0x023DF418)
    table = {"BLX_PKTICK_LO": (pk & 0xFFFF) << 16 | 0x2102, "BLX_PKTICK_HI": 0xF653 << 16 | pk >> 16,
             "BLX_FXWAIT": fx, "BLX_MATAW_LO": (mat & 0xFFFF) << 16 | 0x69E8, "BLX_MATAW_HI": 0x280F << 16 | mat >> 16}
    code, name = menu()
    table["BLX_FIELD"], table["FIELD_WAS"] = thumb(0x021D13AC, name["field_draw"]), assemble(0x021D13AC, ".thumb\nbl 0x21D15F4")[0][1]
    f = 0x023DF800  # caves/field120.s
    t = 0x023DF400  # caves/throttle120.s
    return [
        ("""## Menus, dialogue, title, battles: three pictures in between each two steps (cave sources: caves/menu.c, layers.c,
## scene3d.c, fieldscene.c, menuhooks.s). The code, then the calls to it.""",
         fmt(code)
         + blx(0x02017730, name["VBL"], "VBlank interrupt")
         + halves(0x0209179E, name["SUMMARY"], "a Pokemon's summary: the swap")
         + halves(0x02000DCE, name["wait1"], "main loop: OS_WaitIrq, first") + halves(0x02000DEE, name["wait2"], "main loop: OS_WaitIrq, second")
         + halves(0x0201919E, name["SETOFFSET"], "Bg_SetOffset: write the register")
         + entry(0x0201C2B8, name["RUNSCROLL"], 3, "Bg_RunScheduledUpdates")
         + entry(0x0201469C, name["scene_particles"], 3, "ParticleSystem_DrawAll") + entry(0x02007768, name["scene_sprites"], 3, "PokemonSpriteManager_DrawSprites")
         + entry(0x020241BC, name["SWAPREQ"], 3, "ask for the swap of the 3D side") + ["0201CA74 46C04778   # Thumb bx pc + nop, ARM ldr pc,[pc,#-4] (Easy3D: draw a model)", "0201CA78 E51FF004", f"0201CA7C {name['MODEL3D']:08X}"] + blx(0x02000DE0, name["scene_late_swap"], "main loop: the swap asked for")),
        ("""## 120 fps in the free overworld (cave sources: caves/gate120.s, load120.s): one step per VBlank at 120 Hz while the field
## map runs and no script, dialogue, warp or menu does. Asks WideMelon 120 for 120 Hz there and 60 Hz elsewhere,
## where the game keeps its own 30. Without that emulator's register nothing changes.""",
         fmt(words(0x023DF260, "gate120.s", F)) + fmt(words(0x023DED00, "load120.s", F, syms={"GATE": name["gate"]})) + blx(0x02000DC4, 0x023DF260, "was ldr r0,[r4,#0x30] + cmp r0,#0")),
        ("""## Motion and waits of characters, jumps, uneven walks, camera height (cave source: caves/field120.s).""",
         fmt(words(f, "field120.s", F))
         + halves(0x020659D2, f, "walk: one step") + blx(0x020662D2, f + 4, "movement action Delay")
         + blx(0x02064704, f + 8, "wandering NPC's wait") + blx(0x020645F2, f + 8, "looking around NPC's wait")
         + blx(0x02064A42, f + 0xC, "turning NPC's wait") + blx(0x02065E1C, f + 0x10, "InitJump: distance, steps")
         + blx(0x02065E30, f + 0x14, "InitJump: height clock") + blx(0x02065F18, f + 0x18, "jump: height")
         + blx(0x02066534, f + 0x1C, "uneven walk: steps") + blx(0x02066574, f + 0x20, "uneven walk: distance")
         + entry(0x02020250, f + 0x2C, 3, "camera follow")),
        ("""## Walk on spot (wall bump, turning in place): F times as many steps, and jumps, uneven walks and walks on spot
## that cross a change of rate (cave source: caves/cross120.s).""",
         fmt(words(0x023DF6A0, "cross120.s", F)) + blx(0x02065C76, 0x023DF6AC, "InitWalkOnSpot")
         + entry(0x02065EA0, 0x023DF6A0, 3, "jump: one step") + entry(0x02065C98, 0x023DF6A4, 3, "walk on spot: one step")
         + entry(0x02066560, 0x023DF6A8, 3, "uneven walk: one step")),
        ("""## Item data kept in RAM: the game reads two items from the card at the end of every tile (cave source:
## caves/itemcache120.s).""",
         fmt(words(0x023DFEA0, "itemcache120.s", F))
         + ["020069A8 46C04778   # Thumb bx pc + nop, ARM ldr pc,[pc,#-4] -> 0x023DFEA0 (read one member of an archive)",
            "020069AC E51FF004", "020069B0 023DFEA0"]),
        ("""## Special walks and jumps along any axis, used in late places, a small hop, going up and down (cave source: caves/wall120.s).""",
         fmt(words(0x023DFD60, "wall120.s", F))
         + entry(0x020668EC, 0x023DFD60, 3, "special walk: one step") + entry(0x02067068, 0x023DFD64, 3, "special jump: one step")
         + entry(0x02066764, 0x023DFD68, 3, "small hop: one step")
         + blx(0x02066368, 0x023DFD6C, "going up: one step") + blx(0x020663DC, 0x023DFD6C, "going down: one step")),
        ("""## Animation clocks / F (cave sources: caves/anim.s, caves/anim3d.s).""",
         fmt(words(0x023DF060, "anim.s", F)) + blx(0x02021E2E, 0x023DF060, "Sprite_UpdateAnim")
         + blx(0x02021806, 0x023DF078, "billboard anim") + blx(0x020171CE, 0x023DF094, "Easy3DAnim_UpdateLooped")
         + fmt(words(0x023DF200, "anim3d.s", F)) + entry(0x02017204, 0x023DF200, 2, "Easy3DAnim_Update")
         + entry(0x02073AC0, 0x023DF228, 3, "Simple3D_UpdateAnim")),
        ("""## Overlay 5 patches, applied by the gate (cave sources: caves/overlay.s, mapprop.s, table120.s): map textures and
## props, scale-pulse effects, two waits.""",
         fmt(words(0x023DF100, "overlay.s", F))
         + fmt(words(0x023DF340, "mapprop.s", F, 0, 0x023DF374) + words(0x023DF340, "mapprop.s", F, 0x023DF380, 0x023DF3B0))
         + fmt(words(0x023DFC00, "table120.s", F, syms=table))),
        ("""## Everything else in the free overworld at the original rate, once every F steps (cave source:
## caves/throttle120.s): other tasks, fades, sound fades, effects that only count.""",
         fmt(words(t, "throttle120.s", F, syms={"BEGIN": name["begin"], "EFFECTRUN": name["EFFECTRUN"]})) + blx(0x0201CDFC, t, "SysTaskManager_ExecuteTasks callback call")
         + halves(0x0207154A, t + 4, "field effect update") + blx(0x02000D8C, t + 8, "main loop: bl ReadKeypadAndTouchpad")
         + halves(0x02000DFA, t + 0x14, "main loop: bl BrightnessController_Update")
         + halves(0x02000DFE, t + 0xC, "main loop: bl ExecScreenFade") + blx(0x02000E0C, t + 0x10, "main loop: bl SoundSystem_Tick")),
        (FASTBARS[0], FASTBARS[1](F)),
    ]


def render(F):
    out = HEAD if F == 2 else HEAD + "# Generated by games/plat/notes/build_codes.py 4: edit the caves in games/plat/caves, not this file.\n"
    for title, lines in {2: sections_60, 4: sections_120}[F](F):
        glued = lines[-1] is None       # no blank line after this section
        out += "\n" * (not out.endswith("\n\n")) + title + "\n" + "\n".join(l for l in lines if l is not None) + "\n"
        out += "" if glued else "\n"
        if glued:
            out += "\0"
    return out.replace("\0\n", "").replace("\0", "").rstrip("\n") + "\n"


def main():
    F = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    if F not in (2, 4):
        raise SystemExit("factor must be 2 or 4")
    path = os.path.join(ROOT, "games", {2: "plat", 4: "plat120"}[F], "codes.txt")
    text = render(F)
    if "--check" in sys.argv:
        old = open(path, encoding="utf-8").read()
        print(f"factor {F}: {'IDENTICAL to' if old == text else 'DIFFERENT from'} {os.path.relpath(path, ROOT)} "
              f"({len(text)} bytes)")
        if old != text:
            print("\n".join(difflib.unified_diff(old.splitlines(), text.splitlines(), "current", "built", lineterm="", n=0)))
            raise SystemExit(1)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)
    print(f"factor {F}: {sum(1 for l in text.splitlines() if l and l[0] in '0123456789ABCDEF')} codes -> {os.path.relpath(path, ROOT)}")


if __name__ == "__main__":
    main()
