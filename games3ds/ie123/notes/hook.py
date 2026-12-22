"""Bench hooks for IE 1-2-3: assemble ARM11 code and trace callers of a function.

    .venv/bin/python games3ds/ie123/notes/hook.py callers <state> <skip> <func> <frames> [reg]

`callers` puts a cave at the end of the text padding (0x258FB0..0x259000) that logs LR of every call
of <func> into a ring buffer in the unused tail of bss (BUF), then prints LR counts. The first
instruction of <func> is moved into the cave, so it must not be PC-relative.
"""
import os, subprocess, sys, tempfile
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BIN = "/opt/homebrew/bin/arm-none-eabi-"
PAD = 0x258FB0      # zero padding at the end of text, executable, up to 0x259000
BUF = 0x42F800      # ring buffer in the free tail of the last bss page (bss ends 0x42F59C): [0] = index, 64 LR words, 64 register words


def assemble(addr, src):
    src = src.replace(";", "\n")
    with tempfile.TemporaryDirectory() as d:
        s, o, elf, b = (os.path.join(d, n) for n in ("p.s", "p.o", "p.elf", "p.bin"))
        open(s, "w").write(".syntax unified\n.arm\n.global _start\n_start:\n" + src + "\n")
        for cmd in ([BIN + "as", "-mcpu=mpcore", "-mfpu=vfpv2", "-mfloat-abi=hard", "-o", o, s],
                    [BIN + "ld", "-Ttext=0x%08X" % addr, "-e", "_start", "-o", elf, o],
                    [BIN + "objcopy", "-O", "binary", "-j", ".text", elf, b]):
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(r.stderr.strip())
        data = open(b, "rb").read()
    return {addr + i: int.from_bytes(data[i:i + 4], "little") for i in range(0, len(data), 4)}


def split(src, blocks):
    """Place a cave too big for any single free block over several, joined with `b`. blocks: free (lo, hi), consumed
    largest first. -> ({addr: word}, start, [blocks used]) or None when they are not enough. Labels (numeric ones
    too) work across parts; no data words (`.word`, `.org`): each part has its own literal pool."""
    import re
    lines = [x.split("@")[0].strip() for x in src.replace(";", "\n").split("\n")]
    items, labels, seen = [], [], {}
    for x in lines:                              # items: [labels, instruction]
        while True:
            m = re.match(r"([A-Za-z_]\w*|\d+):\s*(.*)", x)
            if not m:
                break
            n = m.group(1)
            if n.isdigit():
                seen[n] = seen.get(n, 0) + 1
                n = f"N{n}_{seen[n]}"
            labels.append(n)
            x = m.group(2)
        if not x or x == ".ltorg":
            continue
        if x.startswith("."):
            raise SystemExit(f"split: data in a cave: {x}")
        refs = dict(seen)
        x = re.sub(r"\b(\d+)([bf])\b(?!\s*:)", lambda k: f"N{k[1]}_{refs.get(k[1], 0) + (k[2] == 'f')}", x) \
            if re.match(r"(b|bl)([a-z]{2})?\s+\d+[bf]$", x) else x
        items.append((labels, x))
        labels = []
    if labels:
        raise SystemExit("split: label at the end of a cave")
    parts, used, i = [], [], 0
    for lo, hi in sorted(blocks, key=lambda b: b[0] - b[1]):
        if i == len(items):
            break
        room, lits, j = (hi - lo) // 4 - 1, set(), i     # one word for the joining `b`
        while j < len(items):
            m = re.search(r"=(.+)$", items[j][1])
            new = lits | ({m.group(1).strip()} if m else set())
            if j - i + 1 + len(new) > room:
                break
            lits, j = new, j + 1
        if j - i < 3 and j < len(items):
            return None
        parts.append((lo, i, j))
        used.append((lo, hi))
        i = j
    if i < len(items):
        return None
    at = {n: lo + 4 * (k - a) for lo, a, b in parts for k in range(a, b) for n in items[k][0]}
    words = {}
    for p, (lo, a, b) in enumerate(parts):
        body = [re.sub(r"\b[A-Za-z_]\w*\b", lambda k: f"0x{at[k[0]]:X}" if k[0] in at else k[0], x) for _, x in items[a:b]]
        if p + 1 < len(parts):
            body.append(f"b 0x{parts[p + 1][0]:X}")
        w = assemble(lo, "\n".join(body) + "\n.ltorg\n")
        assert max(w) + 4 <= used[p][1], "split: part too long"
        words.update(w)
    return words, parts[0][0], used


def branch(op, src, dst):
    return op | (((dst - src - 8) >> 2) & 0xFFFFFF)


def word_at(addr):
    from cdis import word
    return word(addr)


def callers(emu, func, extra="", reg=None):
    """Install the LR logger on func; returns a function that drains the ring -> list of LRs."""
    orig = word_at(func)
    cave = assemble(PAD, f"""
        ldr ip, =0x{BUF:X}
        push {{r0, r1}}
        {(f"vmov r1, {reg}" if reg.startswith("s") else f"mov r1, {reg}") if reg else ""}
        ldr r0, [ip]
        add r0, r0, #1
        and r0, r0, #63
        str r0, [ip]
        add r0, ip, r0, lsl #2
        str lr, [r0, #4]
        str r1, [r0, #0x104]
        {extra}
        pop {{r0, r1}}
        .word 0x{orig:08X}
        ldr pc, =0x{func + 4:X}
        .ltorg""")
    assert PAD > 0x259000 or max(cave) < 0x259000, "cave too long"
    for a, w in cave.items():
        emu.write(a, w, 4)
    emu.write(func, branch(0xEA000000, func, PAD), 4)
    for i in range(65):
        emu.write(BUF + 4 * i, 0, 4)
    last = [0]

    def drain():
        idx = emu.read(BUF); out = []
        while last[0] != idx:
            last[0] = (last[0] + 1) & 63
            v = emu.read(BUF + 4 + 4 * last[0])
            out.append((v, emu.read(BUF + 0x104 + 4 * last[0])) if reg else v)
        return out
    return drain


if __name__ == "__main__":
    from ie import make_emu
    if sys.argv[1] == "callers":
        st, skip, func, n = sys.argv[2], int(sys.argv[3]), int(sys.argv[4], 0), int(sys.argv[5])
        reg = sys.argv[6] if len(sys.argv) > 6 else None
        emu = make_emu(st)
        drain = callers(emu, func, reg=reg)
        for f in range(skip):
            emu.touch = (50, 220) if f % 90 < 6 else None
            emu.step(None); drain()
        c = Counter()
        for f in range(n):
            emu.step(None); c.update(drain())
        for lr, k in c.most_common(25):
            print(f"lr {lr[0]:#x} {reg}={lr[1]:#x} x{k}" if reg else f"lr {lr:#x} x{k}")
