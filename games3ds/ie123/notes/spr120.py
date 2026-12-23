"""Where every field character is really drawn, below a pixel (bench only): logs the matrix each billboard is submitted
with (IE1 0xBB7C58) on every VBlank, against the camera's target. swing: a sprite that moves and comes back in the next picture. The bench renders at x1, the Retroid at x4.5: a picture cannot show a shift that
these numbers do.

    IE_HZ120=1 IE_INTERP120=1 EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=2 spr120.py <state> <VBlanks> "<script>" [--game 2] [--all] [--where] [--from N]
        [--orig <hex site>:<hex word>,...]
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BUF, REC = 0x42F610, 20        # [0] = count, then (element | shadow, frame word, matrix words 3, 7, 11 = view position)
MAX = (0x42F9D0 - BUF - 8) // REC


def install(e, site):
    from hook import assemble, branch
    for k, v in assemble(0x235000, f"""
        push {{r1, r2, r3, ip}}
        ldr ip, =0x{BUF:X}
        ldr r1, [ip]
        cmp r1, #{MAX}
        bhs 9f
        ldr r2, [sp, #0x4C]             @ off screen to the side (|x| > 4): not logged
        lsl r2, r2, #1
        cmp r2, #0x84000000
        bhi 9f
        add r2, r1, #1
        str r2, [ip]
        mov r2, #{REC}
        mla ip, r1, r2, ip
        add ip, ip, #8
        orr r1, r4, r5
        str r1, [ip], #4
        ldr r1, [r4, #0x10]
        str r1, [ip], #4
        add r3, sp, #0x40
        {''.join(f'ldr r1, [r3, #{4 * i}]; str r1, [ip], #4;' for i in (3, 7, 11))}
    9:  pop {{r1, r2, r3, ip}}
        add r0, sp, #0xc
        bx lr
        .ltorg""").items():
        e.write(k, v, 4)
    e.write(BUF, 0, 4)
    e.write(site, branch(0xEB000000, site, 0x235000), 4)


def drain(e):
    n = min(e.read(BUF), MAX)
    b = e.read_bytes(BUF + 8, n * REC)
    e.write(BUF, 0, 4)
    return [struct.unpack_from("<II3f", b, i * REC) for i in range(n)]


SITE = {"1": 0xBB7CBC, "2": 0xB6AF74}
KP = 50.5                      # bottom-screen pixels per world unit at the field camera's distance


def main():
    a = sys.argv[1:]
    game = "2" if "--game" in a and a[a.index("--game") + 1] == "2" else "1"
    os.environ.setdefault("IE_SAVEDIR", "modtest/save" if game == "1" else "modtest/save_hz120")
    from even120 import G, words
    from hz120 import steps
    from ie import make_emu
    w, g = words(game), G[game]
    e = make_emu(a[0])
    for k, v in w.items():
        if e.host(k):
            e.write(k, v, 4)
    install(e, SITE[game])
    for x in a[a.index('--orig') + 1].split(',') if '--orig' in a else []:      # put these sites back: before/after
        x = x.split(':')
        e.write(int(x[0], 16), int(x[1], 16), 4)
    seq, ran, m = steps(a[2]), 0, int(os.environ.get("EMU3DS_VBLANK_MULT", "1"))
    frm = int(a[a.index("--from") + 1]) if "--from" in a else 20
    tr = {}
    for f in range(int(a[1])):
        keys, e.touch = seq[min(max(ran - (m > 1), 0), len(seq) - 1)]
        e.step(keys)
        ran += min(e.read(g["delta"]), 8)
        c = e.read(g["cam"])
        c += e.read(c + 0x5F0) * 0x130
        t = [e.read(c + 0x74 + 4 * i, "s32") / 4096 for i in range(3)]
        for x in drain(e):
            if f >= frm and abs(x[2] - t[0]) < 4 and abs(x[4] - t[2]) < 5:
                tr.setdefault(x[0], []).append((f, x[2] - t[0], x[3], x[4] - t[2]))
    bad = 0
    for el, x in sorted(tr.items()):
        p = np.array(x)
        if len(p) < 6:
            continue
        d = np.diff(p[:, 1:], axis=0) * KP
        back = [(d[i] * d[i + 1] < 0) & (np.minimum(abs(d[i]), abs(d[i + 1])) > 0.15) & (p[i + 2, 0] - p[i, 0] == 2)
                for i in range(len(d) - 1)]
        n = int(np.any(back, axis=1).sum()) if back else 0
        bad += n
        if n or "--all" in a:
            print(f"  {el:08x}{' shadow' if el & 1 else ''}: {len(p)} pictures, swings {n}, up to {np.abs(d).max():.2f} px, "
                  f"at {p[0, 1]:.1f},{p[0, 3]:.1f}" + (" pictures " + " ".join(str(int(p[i + 1, 0])) for i in range(len(back)) if np.any(back[i])) if '--where' in a else ""))
    print(f"{os.path.basename(a[0])} {a[2]}: {len(tr)} sprites near the player, {bad} swings")


if __name__ == "__main__":
    main()
