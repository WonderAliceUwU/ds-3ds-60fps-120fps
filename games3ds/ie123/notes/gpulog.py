"""What the game sends to the GPU on every VBlank, draw by draw (bench): reads every command list it submits and keeps,
for each draw, the float uniforms (matrices), textures and vertex buffer. Works for what the software renderer cannot draw
(match players) and sees every later calculation, unlike a hook on the game's own code."""
import struct

import numpy as np

SITE, CAVE, BUF, MAX = 0x119750, 0x235000, 0x42F7C0, 60     # code.bin (both games): the submit call; free code; free bss


def f24(x):
    s, ex, m = x >> 23, (x >> 16) & 0x7F, x & 0xFFFF
    return 0.0 if not (ex or m) else (-1 if s else 1) * (1 + m / 65536) * 2.0 ** (ex - 63)


def install(e):
    """Note every command list the game sends (the GSP queue itself only keeps the last 15 commands of a pass)."""
    from hook import assemble, branch
    for k, v in assemble(CAVE, f"""
        push {{r2, r3, ip}}
        ldr ip, =0x{BUF:X}
        ldr r2, [ip]
        cmp r2, #{MAX}
        addlo r3, r2, #1
        strlo r3, [ip]
        addlo ip, ip, r2, lsl #3
        ldrlo r2, [r1, #4]
        ldrlo r3, [r1, #8]
        strlo r2, [ip, #8]
        strlo r3, [ip, #12]
        pop {{r2, r3, ip}}
        b 0x1AEBE8
        .ltorg""").items():
        e.write(k, v, 4)
    e.write(BUF, 0, 4)
    assert e.read(SITE) == branch(0xEB000000, SITE, 0x1AEBE8)
    e.write(SITE, branch(0xEB000000, SITE, CAVE), 4)


def lists(e):
    """Contents of the command lists sent since the last call, in order."""
    n = e.read(BUF)
    q = [(e.read(BUF + 8 + 8 * i), e.read(BUF + 12 + 8 * i)) for i in range(n)]
    e.write(BUF, 0, 4)
    return [e.read_bytes(a, k) for a, k in q if k < 0x100000 and e.host(a) and e.host(a + k - 1)]


def draws(data, st, mem=None):
    """Draws of one command list. st: GPU registers, kept between lists."""
    w = struct.unpack(f"<{len(data) // 4}I", data)
    r, u = st.setdefault("r", {}), st.setdefault("u", np.zeros((96, 4), np.float32))
    fifo, out, i = st.setdefault("fifo", []), [], 0
    while i + 1 < len(w):
        p0, h = w[i], w[i + 1]
        n = (h >> 20) & 0x7FF
        reg, seq = h & 0xFFFF, h >> 31
        i += 2
        for k, v in enumerate((p0,) + w[i:i + n]):
            a = reg + k * seq
            r[a] = v
            if a == 0x2C0:
                fifo.clear()
            elif 0x2C1 <= a <= 0x2C8:
                fifo.append(v)
                if len(fifo) == (4 if r.get(0x2C0, 0) >> 31 else 3):
                    ix = r[0x2C0] & 0xFF
                    if len(fifo) == 4:
                        x = struct.unpack("<4f", struct.pack("<4I", *fifo))
                    else:
                        q = (fifo[0] << 64) | (fifo[1] << 32) | fifo[2]
                        x = [f24((q >> s) & 0xFFFFFF) for s in (72, 48, 24, 0)]
                    if ix < 96:
                        u[ix] = x[::-1]
                    r[0x2C0] += 1
                    fifo.clear()
            elif a in (0x23C, 0x23D) and mem:                  # jump to another command buffer (this one ends here)
                return out + draws(mem(r.get(a - 2, 0) * 8, r.get(a - 4, 0) * 8), st, mem)
            elif a in (0x22E, 0x22F, 0x222) and v:
                out.append(dict(tex=r.get(0x85, 0) * 8, n=r.get(0x228, 0), base=r.get(0x200, 0) * 8, off=r.get(0x203, 0) & 0xFFFFFFF,
                                entry=r.get(0x2BA, 0) & 0xFFFF, first=r.get(0x22A, 0), idx=r.get(0x227, 0), fb=r.get(0x11D, 0) * 8, u=u.copy(),
                                vp=(f24(r.get(0x41, 0)&0xFFFFFF), f24(r.get(0x43, 0)&0xFFFFFF), r.get(0x68, 0)), blend=r.get(0x101, 0), depth=r.get(0x107, 0), fmt=(r.get(0x201, 0), r.get(0x202, 0), r.get(0x204, 0), r.get(0x205, 0)), kind=a))
        i += n + (n & 1)
    return out


class Log:
    def __init__(self, e):
        self.e, self.st = e, {}
        install(e)

    def step(self):
        """Draws sent since the last call (call it once per VBlank)."""
        def mem(a, n):                                          # physical address: FCRAM is mapped at 0x14000000
            v = a - 0x20000000 + 0x14000000
            return self.e.read_bytes(v, n) if a >= 0x20000000 and self.e.host(v) and self.e.host(v + n - 1) else b""
        return [d for b in lists(self.e) for d in draws(b, self.st, mem)]


ROWS = [3, 4, 5] + list(range(25, 85)) + [90, 91, 92]     # model x view, bones, view: 3x4 matrices, position in w


SIZES = [3, 4, 5, 25, 26, 27]                              # and the length of these rows: the size


def tracks(passes):
    """passes: [draws] per VBlank -> objects followed over time: (model, {VBlank: positions and sizes of its matrices}). Same model,
    nearest place (models drawn several times change order)."""
    live, done = {}, []
    for t, ds in enumerate(passes):
        new = {}
        for d in ds:
            new.setdefault((d["off"], d["n"]), []).append(np.concatenate([d["u"][ROWS, 3], np.sqrt((d["u"][SIZES, :3].astype(np.float64) ** 2).sum(1))]))
        for k, ps in new.items():
            old = [x for x in live.get(k, []) if t - 1 in x]
            pairs = sorted((float(np.abs(x[t - 1][:6] - p[:6]).max()), i, j) for i, x in enumerate(old) for j, p in enumerate(ps))
            ui, uj = set(), set()
            for _, i, j in pairs:
                if i not in ui and j not in uj:
                    ui.add(i), uj.add(j)
                    old[i][t] = ps[j]
            live[k] = old
            for j, p in enumerate(ps):
                if j not in uj:
                    x = {t: p}
                    live[k].append(x)
                    done.append((k, x))
    return done


def judge(x, frm):
    """x: {VBlank: positions} -> (steps of any matrix, uneven ones, regs concerned). Uneven: steps go long, short, long, short, off
    the mean by a quarter of it or more, four in a row."""
    ts = [t for t in sorted(x) if t >= frm]
    if len(ts) < 8:
        return 0, 0, []
    d = np.diff(np.stack([x[t] for t in ts]), axis=0)
    mean = (np.abs(d[:-2]) + 2 * np.abs(d[1:-1]) + np.abs(d[2:])) / 4
    z = d[1:-1] - (d[:-2] + d[2:]) / 2
    off = (np.abs(z) > np.maximum(0.25 * mean, 2e-4 + 2e-6 * np.abs(np.stack([x[t] for t in ts])[1:-2])))
    alt = (z[:-1] * z[1:] < 0) & off[:-1] & off[1:]
    un = alt[:-2] & alt[1:-1] & alt[2:]
    return int((mean > 2e-4).sum()), int(un.sum()), [int(r) for r in np.nonzero(un.any(0))[0]]


def main():
    """gpulog.py <state> <VBlanks> "<script>" [--game 2] [--save DIR] [--mult 2] [--from N] [--all] [--nopatch]
    [--cpu PCT] (IE_HZ120=1 IE_INTERP120=1; IE_WORDS1/IE_WORDS2 = words of another build): objects that come back or move unevenly"""
    import os
    import sys
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    game, m = opt("--game", "1"), opt("--mult", "2")
    os.environ.update(EMU3DS_CORE="rf", EMU3DS_VBLANK_MULT=m, BENCH_CPU=opt("--cpu", "100"),
                      IE_SAVEDIR=opt("--save", "modtest/save" if game == "1" else "modtest/save_hz120"))
    from even120 import G, words
    from hz120 import steps
    from ie import make_emu, nodraw
    e = make_emu(a[0])
    for k, v in ({} if "--nopatch" in a else words(game)).items():
        if e.host(k):
            e.write(k, v, 4)
    for x in filter(None, opt("--orig", "").split(",")):
        e.write(*(int(y, 16) for y in x.split(":")), 4)
    log, seq, ran, ps, ds = Log(e), steps(a[2]), 0, [], ""
    for f in range(int(a[1])):
        if f == 2 and "--draw" not in a:
            nodraw(e)
        keys, e.touch = seq[min(max(ran - (m != "1"), 0), len(seq) - 1)]
        e.step(keys)
        d = min(e.read(G[game]["delta"]), 8)
        ran += d
        ds += str(d)
        ps.append(log.step())
    frm = int(opt("--from", "12"))
    rows = [(k, x, judge(x, frm)) for k, x in tracks(ps)]
    mv = [r for r in rows if r[2][0]]
    bad = [r for r in mv if r[2][1]]
    print(f"{os.path.basename(a[0])} {a[2]}: {len(mv)} objects moving, {len(bad)} uneven; matrix steps {sum(r[2][0] for r in mv)}, "
          f"uneven {sum(r[2][1] for r in mv)}")
    if "--deltas" in a:
        print("  passes " + ds + " draws", [len(p) for p in ps][:16])
    for (o, n), x, j in sorted(bad, key=lambda r: -r[2][1])[:int(opt("--show", "8"))]:
        t = [t for t in sorted(x) if t >= frm]
        r, name = j[2][0], [f"c{q}" for q in ROWS] + [f"size{q}" for q in SIZES]
        print(f"  model {o:x}/{n}, pictures {t[0]}-{t[-1]}: uneven {j[1]}/{j[0]}, {','.join(name[q] for q in j[2][:6])}: {name[r]} steps "
              + " ".join(f"{v:.4f}" for v in np.diff([x[q][r] for q in t[:300]])[-10:]))
    if opt("--out"):
        import pickle
        pickle.dump([(k, x) for k, x, _ in rows], open(opt("--out"), "wb"))


if __name__ == "__main__":
    main()
