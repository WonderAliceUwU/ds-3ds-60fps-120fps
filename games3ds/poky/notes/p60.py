"""60 fps patch for Pokemon Y v1.0 (0004000000055E00): hooks and caves.

The engine has a native 60 Hz mode (menus use it); field and battle ask for 30 Hz. VBL (once per main loop)
turns every "30 please" into 60 while a module marked by this mod (MAGIC in its header) is loaded, and sets
BOOST. While BOOST is set every fixed per-update step below is halved, doubled or run on every other update.
Ideas and most hook sites come from Omega Ruby (games3ds/oras), found here by pattern.

HOOKS: name -> (module, address or CRO file offset, original word, how, cave source)
  how: "bl"/"b" replace the instruction; "word" = an import word (the thunk before it becomes `b cave`).
    layout() -> {module: {addr: word}}      apply(emu) writes it all into a bench emulator after load_state
"""
import functools, os, re, struct, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../..")
PRE = os.environ.get("ARM_NONE_EABI", "/opt/homebrew/bin/arm-none-eabi-")
VARS = 0x00660F00                     # page tail after code.bin's BSS (ends 0x660918)
CNT, WANT, BOOST = VARS, VARS + 4, VARS + 5
DSP, HALF = VARS + 6, VARS + 7
SYSP = VARS + 8                       # the frame system object, for the bench
CUTF, CUTLR, CUTN, CUTV = VARS + 0x10, VARS + 0x14, VARS + 0x18, VARS + 0x1C
MAGIC = 0x30365059                    # "YP60", at CRO+0x7C (end of the header hashes, which Azahar ignores)
CRS_PTR = 0x005D0E88                  # static pointer to the CRS: head of the loaded CRO list (+0x88 next, +0x84 name, +0x90 size)
# cave space: zero padding after each text segment; code.bin also has the padding after rodata
GAP = {"code": [(0x0053BEDC, 0x0053C000), (0x005A5A44, 0x005A6000)], "DllField": [(0xED0A4, 0xEE000)],
       "DllBattle": [(0xCD37C, 0xCE000)], "DllSequence": [(0x1144C, 0x12000)]}

GATE = f"""
    ldr   ip, ={BOOST:#x}
    ldrb  ip, [ip]
    cmp   ip, #1
"""                                   # eq = boosted
ODD = f"""
    bne   8f
    ldr   ip, ={CNT:#x}
    ldr   ip, [ip]
    tst   ip, #1
    b     9f
8:  cmp   ip, ip
9:
"""                                   # after GATE: eq = do the per-update work, ne = skip it (odd update)

def half(load, reg, tmp):             # `load` then reg * 0.5; tmp is saved
    return load + GATE + f"""
    bxne  lr
    vpush {{{tmp}}}
    vldr  {tmp}, half
    vmul.f32 {reg}, {reg}, {tmp}
    vpop  {{{tmp}}}
    bx    lr
"""
def every2(op):                       # a conditional-on-eq version of `op` runs on even updates only
    return GATE + ODD + f"""
    {op}
    bx    lr
"""
def dbl(op, reg, lim=None):           # reg doubled when boosted, stored by op through ip
    return GATE + f"""
    mov   ip, {reg}
    lsleq ip, ip, #1
""" + (f"    cmp   ip, #{lim}\n    movgt ip, #{lim}\n" if lim else "") + f"""
    {op}
    bx    lr
"""
def fconst(reg, a, b):
    return GATE + f"""
    vldrne {reg}, 1f
    vldreq {reg}, 2f
    bx    lr
1:  .float {a}
2:  .float {b}
"""
def cmp2(reg, n, n2=None):
    return GATE + f"""
    movne ip, #{n}
    moveq ip, #{2 * n if n2 is None else n2}
    cmp   {reg}, ip
    bx    lr
"""

VBL = lambda: f"""
    ldr   ip, ={VARS:#x}
    ldr   r3, [ip]
    add   r3, r3, #1
    str   r3, [ip]
    str   r0, [ip, #8]
    ldrb  r1, [r0, #0xc]
    cmp   r1, #2
    addlo r1, r1, #1
    strblo r1, [ip, #4]
    ldrb  r1, [ip, #4]
    cmp   r1, #0
    ldrbeq r1, [r0, #0xd]
    addeq r1, r1, #1
    strbeq r1, [ip, #4]
    mov   r3, #0
    cmp   r1, #2
    bne   3f
    ldr   r2, ={CRS_PTR:#x}
    ldr   r2, [r2]
    ldr   r1, ={MAGIC:#x}
    cmp   r2, #0
    beq   2f
1:  ldr   r2, [r2, #0x88]
    cmp   r2, #0
    beq   2f
    ldr   r3, [r2, #0x7c]
    cmp   r3, r1
    bne   1b
    mov   r3, #0
    strb  r3, [r0, #0xc]
    mov   r3, #1
    b     3f
2:  mov   r3, #0
    ldrb  r1, [ip, #5]
    cmp   r1, #0
    movne r1, #1
    strbne r1, [r0, #0xc]
3:  strb  r3, [ip, #5]
    b     0x00108a88
"""
PSTEP = GATE + """
    bne   1f
    vldr  s3, half
    vmul.f32 s1, s1, s3
1:  vadd.f32 s2, s0, s1
    bx    lr
"""
INPUT = f"""
    ldrb  r1, [r8, r0]
""" + GATE + """
    moveq r1, #1
    bx    lr
"""
TVEC = f"""
    mov   r7, r3
    ldr   ip, ={DSP:#x}
    ldrb  ip, [ip]
    cmp   ip, #0
    bxne  lr
""" + GATE + """
    lsleq r7, r7, #1
    bx    lr
"""
SUBS = GATE + ODD + """
    movsne r0, r0
    bxne  lr
    subs  r0, r0, #1
    bx    lr
"""

TAP = f"""
    ldr   ip, ={VARS + 12:#x}
    mov   r1, #3
    strb  r1, [ip]
    mov   r1, #0x17
    bx    lr
"""

F, B, S = "DllField", "DllBattle", "DllSequence"
HOOKS = {
    # --- engine (code.bin) ---
    "VBL": ("code", 0x0010682C, 0xEB000895, "bl", VBL),
    "LYT": ("code", 0x0014DF34, 0xED978A07, "bl", half("vldr s16, [r7, #0x1c]", "s16", "s17")),
    "SKY": ("code", 0x0045B77C, 0xED968A08, "bl", half("vldr s16, [r6, #0x20]", "s16", "s17")),
    "H3D": ("code", 0x00369F3C, 0xEDD01A0C, "bl", half("vldr s3, [r0, #0x30]", "s3", "s4")),
    "FADE": ("code", 0x0011C660, 0xE580300C, "b", """
    push  {ip}
""" + GATE + """
    pop   {ip}
    lsleq r3, r3, #1
    str   r3, [r0, #0xc]
    strb  ip, [r0, #0x45]
    strb  r4, [r0]
    pop   {r4, r5}
    bx    lr
"""),
    "PSTEP": ("code", 0x002ECD58, 0xEE301A20, "bl", PSTEP),
    "PSTEP2": ("code", 0x002ECDA4, 0xEE301A20, "bl", PSTEP),
    "INPUT1": ("code", 0x00357BCC, 0xE7D81000, "bl", INPUT),
    "INPUT2": ("code", 0x00357DDC, 0xE7D81000, "bl", INPUT),
    "TEXT1": ("code", 0x0038E674, 0xE2800001, "bl", every2("addeq r0, r0, #1")),
    "TEXT2": ("code", 0x0038E6EC, 0xE2800001, "bl", every2("addeq r0, r0, #1")),
    # MotionUpdate: frame += step. Field models (vtable xx31C in the page-aligned DllField) with < 64 curves
    # are props with a key on every frame: full step on even updates only (ORAS "STEP").
    "STEP": ("code", 0x00396670, 0xED901A09, "bl", """
    vldr  s2, [r0, #0x24]
""" + GATE + """
    bxne  lr
    ldrh  ip, [r0, #0x28]
    cmp   ip, #0x40
    bhs   2f
    ldr   ip, [r0]
    mov   ip, ip, lsl #20
    cmp   ip, #0x31c00000
    bne   2f
    ldr   ip, =0x660f00
    ldr   ip, [ip]
    tst   ip, #1
    bxeq  lr
    vsub.f32 s2, s2, s2
    bx    lr
2:  vldr  s3, half
    vmul.f32 s2, s2, s3
    bx    lr
"""),
    # --- field ---
    "DUR": (F, 0x79C58, 0xE1C421B0, "bl", dbl("strh ip, [r4, #0x10]", "r2")),
    "FTIME": (F, 0x73A10, 0xEDD50A1C, "bl", half("vldr s1, [r5, #0x70]", "s1", "s0")),
    "BLINK1": (F, 0x48214, 0xE2422001, "bl", every2("subeq r2, r2, #1")),
    "BLINK2": (F, 0x4826C, 0xE2422001, "bl", every2("subeq r2, r2, #1")),
    "WAIT1": (F, 0xDB1AC, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "WAIT2": (F, 0xDE91C, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "WAIT3": (F, 0xDEB18, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "WAIT4": (F, 0xDF6DC, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "TURN": (F, 0x79078, 0xE5C4601D, "bl", dbl("strb ip, [r4, #0x1d]", "r6", 255)),
    # Turning on the spot: the action chain takes 3 updates before the walk can start (tap = turn only). When
    # boosted the player's control (0xAF018, called at 0x20070) sleeps 3 more updates after a turn action (0x17).
    "TAP1": (F, 0x70970, 0xE3A01017, "bl", TAP),
    "TAPW": (F, 0x20070, 0xEB023BE8, "bl", GATE + f"""
    bne   1f
    ldr   ip, ={VARS + 12:#x}
    push  {{r0}}
    ldrb  r0, [ip]
    subs  r0, r0, #1
    strbpl r0, [ip]
    pop   {{r0}}
    bxpl  lr
1:  b     0xaf018
"""),
    "JUMP": (F, 0x79ABC, 0xE5C59003, "bl", dbl("strb ip, [r5, #3]", "r9", 127)),
}
SHARE = {"PSTEP2": "PSTEP", "INPUT2": "INPUT1", "TEXT2": "TEXT1", "BLINK2": "BLINK1", "WAIT2": "WAIT1", "WAIT3": "WAIT1", "WAIT4": "WAIT1"}
OFF = set(x for x in os.environ.get("OFF", "").split(",") if x)       # bench: leave these hooks out

@functools.lru_cache(None)
def assemble(addr, src):
    with tempfile.TemporaryDirectory() as d:
        s, o, e, b = (os.path.join(d, n) for n in ("p.s", "p.o", "p.elf", "p.bin"))
        tail = "\n    .balign 4\nhalf: .float 0.5\n" if re.search(r"\bhalf\b", src) else ""
        open(s, "w").write(".syntax unified\n.arm\n.global _start\n_start:\n" + src + tail + "\n    .pool\n")
        for c in ([PRE + "as", "-mcpu=mpcore", "-mfpu=vfpv2", "-mfloat-abi=hard", "-o", o, s],
                  [PRE + "ld", "-Ttext=0x%08X" % addr, "-e", "_start", "-o", e, o],
                  [PRE + "objcopy", "-O", "binary", "-j", ".text", e, b]):
            r = subprocess.run(c, capture_output=True, text=True)
            if r.returncode: raise SystemExit(src + r.stderr)
        data = open(b, "rb").read()
    return struct.unpack(f"<{len(data) // 4}I", data)

def br(op, a, t): return op | ((t - a - 8) >> 2) & 0xFFFFFF

def layout(info=None):
    out, at, placed = {}, {m: [list(g) for g in GAP[m]] for m in GAP}, {}
    for n, (m, a, orig, how, src) in HOOKS.items():
        if n in OFF: continue
        if SHARE.get(n) in placed: cave = placed[SHARE[n]]
        else:
            src = src() if callable(src) else src
            for g in at[m]:
                w = assemble(g[0], src)
                if g[0] + 4 * len(w) <= g[1]: break
            else: raise SystemExit(f"no cave space in {m} for {n}")
            cave = g[0]; g[0] += 4 * len(w)
            out.setdefault(m, {}).update({cave + 4 * i: x for i, x in enumerate(w)})
        placed[n] = cave
        if how == "word": a -= 4; orig = 0xE51FF004
        cond = orig & 0xF0000000 if how == "bl" and (orig >> 28) != 14 and n in COND else 0xE0000000
        out.setdefault(m, {})[a] = br((0x0B000000 if how == "bl" else 0x0A000000) | cond, a, cave)
    for m in out:
        if m != "code": out[m][0x7C] = MAGIC
    if info is not None: info.update({m: [hex(g[1] - g[0]) for g in v] for m, v in at.items()})
    return out
COND = set()

def check():
    """Every hook site still holds its original word in the player's files."""
    sys.path.insert(0, HERE)
    from armdis import load
    for n, (m, a, orig, how, src) in HOOKS.items():
        w, b = load(m); x = int(w[((a - 4 if how == "word" else a) - b) // 4])
        assert x == (0xE51FF004 if how == "word" else orig), (n, hex(x))

def cros(emu):
    """{name: base} of the loaded CROs."""
    r, p = {}, emu.read(CRS_PTR)
    while p:
        p = emu.read(p + 0x88)
        if p:
            q = emu.read(p + 0x84); r[emu.read_bytes(q, 40).split(b"\0")[0].decode("latin1")] = p
    return r

def apply(emu, mods=None):
    """Write the patch right after load_state (before the JIT compiles the hooked code)."""
    L = layout(); base = cros(emu); done = []
    for m, ws in L.items():
        if m == "code": b = 0
        elif m in base: b = base[m]
        else: continue
        for a, w in ws.items(): emu.write(a + b, w, 4)
        done.append(m)
    return done

if __name__ == "__main__":
    i = {}; check(); L = layout(i); print({m: len(v) for m, v in L.items()}, "free:", i)
