"""IE1 interpolated 120 (IE_HZ120=1 IE_INTERP120=1) in a match or any other scene: the same state and the same inputs
for the same real time at a 60 Hz and a 120 Hz emulated VBlank (azahar-rf core), with patch60's words forced.

    IE_HZ120=1 IE_INTERP120=1 .venv/bin/python games3ds/ie123/notes/match120.py <state> <n60> "<script>"
        [--mults 1,2] [--save out.st] [--ram START:LEN] [--from N] [--shots DIR] [--words-off]

n60 and the script are in 1/60 s units: at mult m every step is held for m VBlanks and m*n60 VBlanks run, so both
runs cover the same real time. Per run: new images per screen per 1/60 s (2/2 = a new image every VBlank at 120),
the engine delta and FLAG patterns, and per VBlank from --from on the newest replay-ring ball x/y (what the match
renderer draws) and the match camera, as moves per VBlank (smooth 120 = about half the 60 Hz move on every VBlank).
--ram dumps guest memory at the end of each run and compares the runs word by word (logic after the same real time).
--save writes the end state of the first run (e.g. a live-play state from match_rf.st). --shots DIR saves the
bottom screen of every VBlank from --from on (PNG, run m -> DIR/m_<vblank>.png).
"""
import json
import os
import subprocess
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
from hz120 import steps  # noqa: E402

MGR = 0x0862210C
CAM = 0x08609BA8
DELTA = 0x08609B80
FLAG = 0x42F5A0
RAMDIR = os.path.join(ROOT, "out", "ie123", "hz120")


def child(st, n60, script, m, opt):
    words = {}
    if "--words-off" not in sys.argv:
        import patch60 as P
        words = P.patches()                      # computed before the core starts
    from ie import make_emu
    emu = make_emu(st)
    for a, (_, v) in words.items():             # before any step: the JIT does not see later writes
        if emu.host(a):
            emu.write(a, v, 4)
    if words:
        emu.write(FLAG, 0, 4)
    seq = steps(script)
    seq += [(None, None)] * max(0, n60 - len(seq))
    rows, prev = [], None
    frm = int(opt("--from", "0"))
    shots = opt("--shots")
    for f in range(n60 * m):
        keys, touch = seq[f // m]
        emu.touch = touch
        emu.step(keys)
        data, wd, h, pitch = emu.fb
        cur = (hash(data[:pitch * (h // 2)]), hash(data[pitch * (h // 2):]))
        new = (1, 1) if prev is None else (int(cur[0] != prev[0]), int(cur[1] != prev[1]))
        prev = cur
        rd = lambda a, t="u32": emu.read(a, t) if emu.host(a) else -1  # noqa: E731
        idx = rd(MGR + 0xC1C)
        ball = MGR + 0xEF4 + idx * 0x2C if 0 <= idx < 90 else 0
        nodes, nd = [], rd(0x086099E0)
        nd = rd(nd + 0x28) if nd > 0 else 0
        while nd > 0 and len(nodes) < 40:           # billboard/sprite nodes: x, y of each
            nodes += [rd(nd + 0xC, "s32"), rd(nd + 0x10, "s32"), rd(nd + 0x14, "s32")]
            nd = rd(nd + 0x20)
        rows.append([new[0], new[1], rd(DELTA), rd(FLAG), rd(ball, "s32") if ball else 0,
                     rd(ball + 4, "s32") if ball else 0, rd(CAM, "s32"), rd(CAM + 4, "s32"), nodes])
        if shots and f >= frm * m:
            from PIL import Image
            import numpy as np
            a = np.frombuffer(data, np.uint8).reshape(h, pitch)[h // 2:, : wd * 4].reshape(h // 2, wd, 4)
            Image.fromarray(a[:, :, 2::-1].copy()).save(os.path.join(shots, f"{m}_{f:05d}.png"))
    if opt("--save") and m == int(opt("--mults", "1,2").split(",")[0]):
        emu.save_state(opt("--save"))
    if opt("--ram"):
        start, ln = (int(x, 0) for x in opt("--ram").split(":"))
        buf = bytearray()
        for p in range(start, start + ln, 0x1000):
            buf += emu.read_bytes(p, 0x1000) if emu.host(p) else b"\0" * 0x1000
        open(os.path.join(RAMDIR, f"ram_{m}.z"), "wb").write(zlib.compress(bytes(buf)))
    print("JSON" + json.dumps(rows))


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    vals = {"--show", "--mults", "--save", "--ram", "--from", "--shots", "--m"}
    pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in vals)]
    st, n60, script = pos[0], int(pos[1]), (pos[2] if len(pos) > 2 else "")
    os.environ.setdefault("IE_SAVEDIR", "modtest/save")
    if "--child" in a:
        return child(st, n60, script, int(opt("--m")), opt)
    mults = [int(x) for x in opt("--mults", "1,2").split(",")]
    res = {}
    for m in mults:
        env = dict(os.environ, EMU3DS_CORE="rf", EMU3DS_VBLANK_MULT=str(m))
        args = [x for x in a if x != "--child"]
        r = subprocess.run([sys.executable, __file__] + args + ["--child", "--m", str(m)],
                           capture_output=True, text=True, env=env)
        line = [x for x in r.stdout.splitlines() if x.startswith("JSON")]
        if not line:
            print(f"mult {m}: child failed\n{r.stderr[-3000:]}")
            return
        res[m] = json.loads(line[0][4:])
    frm = int(opt("--from", "0"))
    for m, rows in res.items():
        print(f"mult {m}:")
        for i in range(0, len(rows), 60 * m):
            seg = rows[i:i + 60 * m]
            print(f"  {i // m:5d} top {sum(r[0] for r in seg):3d}/{len(seg)} bot {sum(r[1] for r in seg):3d}/{len(seg)}"
                  f"  delta {''.join(str(min(max(r[2], 0), 9)) for r in seg[:60])}"
                  f"  flag {''.join(str(min(max(r[3], 0), 9)) for r in seg[:60])}")
        mv = rows[frm * m:frm * m + 40 * m]
        d = [((r[4] - p[4]) >> 12, (r[5] - p[5]) >> 12, r[6] - p[6], r[7] - p[7]) for p, r in zip(mv, mv[1:])]
        nm = [[(x - y) for x, y in zip(r[8], p[8])] for p, r in zip(mv, mv[1:]) if len(r[8]) == len(p[8])]
        moving = [i for i in range(len(nm[0]) if nm else 0) if any(v[i] for v in nm)]
        print(f"  nodes {len(mv[0][8]) // 3}, moving coords {len(moving)}; per VBlank (first 3):",
              " ".join("/".join(str(v[i]) for i in moving[:3]) for v in nm))
        print("  ball dx,dy px / cam dx,dy per VBlank from", frm, ":", " ".join(f"{x},{y}/{c},{e}" for x, y, c, e in d))
    if len(res) == 2 and opt("--ram"):
        start = int(opt("--ram").split(":")[0], 0)
        m1, m2 = mults
        a1, a2 = (zlib.decompress(open(os.path.join(RAMDIR, f"ram_{m}.z"), "rb").read()) for m in (m1, m2))
        w = [i for i in range(0, len(a1), 4) if a1[i:i + 4] != a2[i:i + 4]]
        pages = {}
        for i in w:
            pages[(start + i) & ~0xFFF] = pages.get((start + i) & ~0xFFF, 0) + 1
        for i in w[:int(opt("--show", "0"))]:
            print(f"  {start + i:08X} {int.from_bytes(a1[i:i + 4], 'little'):08X} {int.from_bytes(a2[i:i + 4], 'little'):08X}")
        print(f"RAM {len(w)} words differ in {len(pages)} pages: "
              + " ".join(f"{p:08X}:{c}" for p, c in sorted(pages.items())[:40]))


if __name__ == "__main__":
    main()
