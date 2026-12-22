"""Where a pass's emulated time goes (bench only): replaces `bl` sites by a probe that stamps the system tick, and
prints the mean time of each site after the pass's VBlank, for S (draw only) and L (update) passes, in % of 1/120 s.

    IE_HZ120=1 IE_INTERP120=1 EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=2 prof120.py <state> <VBlanks> "<script>" [--game 2]
        [--sites a,b,...]      (probes live in the dead code.bin POOL, stamps in the spare bss 0x42F608-0x42F800)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
STAMP = 0x42F610
VB = 2240568.0          # ticks in 1/120 s
CODE = [0x14FF34, 0x14FF38, 0x14FF3C, 0x14FF40, 0x14FF64, 0x14FF6C, 0x14FF7C, 0x14FF9C, 0x14FFA8, 0x14FFB4]
SITES = {"1": [0xC17DDC, 0xC18090, 0xC1825C, 0xC182B4, 0xC182FC, 0xC18320, 0xC1832C, 0xC18390, 0xC183C4] + CODE + [0xC18B80],
         "2": CODE}


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    game = opt("--game", "1")
    os.environ.setdefault("IE_SAVEDIR", "modtest/save" if game == "1" else "modtest/save_hz120")
    from even120 import G, words
    from hook import assemble, branch
    from hz120 import steps
    from ie import make_emu
    sites = [int(x, 16) for x in opt("--sites").split(",")] if opt("--sites") else SITES[game]
    w = words(game)
    e = make_emu(a[0])
    for k, v in w.items():
        if e.host(k):
            e.write(k, v, 4)
    base, probes = 0x235000, {}
    for i, s in enumerate(sites):
        op = e.read(s)
        assert op >> 24 == 0xEB, f"{s:X}: not a bl ({op:08X})"
        dst = s + 8 + 4 * ((op & 0xFFFFFF) - ((op & 0x800000) << 1))
        for k, v in assemble(base, f"""
            push {{r0, r1, r2, r3, ip, lr}}
            svc #0x28
            ldr r2, =0x{STAMP:X}
            str r0, [r2, #{4 * i}]
            pop {{r0, r1, r2, r3, ip, lr}}
            ldr pc, =0x{dst:X}
            .ltorg""").items():
            probes[k] = v
        probes[s] = branch(0xEB000000, s, base)
        base += 0x40
    for k, v in probes.items():
        e.write(k, v, 4)
    seq = steps(a[2])
    acc = {}
    prev = None
    for f in range(int(a[1])):
        keys, e.touch = seq[min(f // 2, len(seq) - 1)]
        t0 = e.read(0x42FF80) if e.host(0x42FF80) else 0
        d = e.read(G[game]["delta"])
        e.step(keys)
        t = struct.unpack(f"<{len(sites)}I", e.read_bytes(STAMP, 4 * len(sites)))
        if f > 20:
            # stamps made during this VBlank period, relative to the VBlank that began it (t0 = its tick)
            kind = "S" if e.read(G[game]["delta"]) == 0 else "L"
            for i, x in enumerate(t):
                dt = (x - t0) & 0xFFFFFFFF
                if dt < 2 * VB:
                    acc.setdefault((kind, i), []).append(dt / VB * 100)
        prev = d
    for k in "SL":
        print(k, " ".join(f"{sites[i]:X}:{sum(v) / len(v):.0f}(max {max(v):.0f})" for (q, i), v in sorted(acc.items(), key=lambda z: sum(z[1]) / len(z[1])) if q == k))


if __name__ == "__main__":
    main()
