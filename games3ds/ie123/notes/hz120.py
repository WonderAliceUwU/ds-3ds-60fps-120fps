"""Same state, same inputs, on the azahar-rf core with a 60 Hz and a 120 Hz emulated VBlank (docs/3DS.md,
"120 Hz bench"), with or without the 60 fps patch: what changes per VBlank.

    .venv/bin/python games3ds/ie123/notes/hz120.py <state> <frames> "<KEYS*n,mash:K:n,touch:X:Y*n,...>"
        [--game 1|2] [--orig] [--mults 1,2] [--every N] [--ram START:LEN] [EXTRA=addr[:type],...]

One frame = one emulated VBlank in both runs (1/60 s at mult 1, 1/120 s at mult 2), so a system that steps
per VBlank shows the same values at the same frame in both, and one that follows emulated real time (audio,
system tick) moves half as far per frame at mult 2. Per run it prints: new images on each screen per 60
frames, the engine delta histogram ([0x08609B80] IE1, [0x08566468] IE2) (VBlanks between game updates: 1 = an update every VBlank;
a 2 where mult 1 had 1 means the update no longer fits in 1/120 s), and the gate FLAG. EXTRA columns are
compared frame by frame (first frames that differ, then a row every N frames). --ram compares guest memory
at the last frame, word by word (e.g. 0x08000000:0x800000 = the heap): what differs follows real time.
The bench boots with the built mod (IE_SAVEDIR defaults to modtest/save): the azahar-rf core puts the code of
its own boot back after a state load (Loader::BootCode), so a state saved with the mod needs a modded boot.
--words also writes the patch words as abshot.py does (IE2: ie2_match.bench_patches(); IE1: patch60.patches())
after load_state, where they are still original (for a boot without the mod). Each run is its own process (the core is a singleton).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DELTA = {"1": 0x08609B80, "2": 0x08566468}   # engine delta of ina_main1 / ina_main2
FLAG = 0x42F5A0                              # patch60.FLAG (not imported: see child())
FINE = 0x42FF90                              # patch60.FINE (IE_HZ120=1 builds): env HZ120_FINE=1 holds it on
FORCE_FINE = os.environ.get("HZ120_FINE") == "1"
FORCE_WORDS = "--force-words" in sys.argv     # write every patch word (a build with other hooks than the boot's mod)
RAMDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "out", "ie123", "hz120")
T = {"i32": "s32", "s32": "s32", "u32": "u32", "f32": "f32", "u16": "u16", "s16": "s16", "u8": "u8"}


def steps(script):
    """drive.py-style script -> list of (keys, touch) per frame."""
    out = []
    for part in filter(None, script.split(",")):
        if part.startswith("mash:"):
            _, k, n = part.split(":")
            out += [(k if i % 8 < 2 else None, None) for i in range(int(n))]
            continue
        what, n = (part.split("*") + ["1"])[:2]
        n = int(n)
        if what.startswith("touch:"):
            _, x, y = what.split(":")
            out += [(None, (int(x), int(y)))] * n
        else:
            out += [(None if what in ("-", "") else what, None)] * n
    return out


def words(game, orig):
    if orig or not ("--words" in sys.argv or "--force-words" in sys.argv):   # the bench boot has the built mod
        return {}
    import patch60 as P
    if game == "2":
        import ie2_match
        return dict(ie2_match.bench_patches())
    return dict(P.patches())


def mapped(emu, a):
    """emu.host(a), rescanning the page table once per run if a is unmapped (the rf core can move its page
    table around a state load, and emu3ds caches the first one it finds). Known gap: on the IE2 state the
    delta/FLAG reads at mult 2 still came back unmapped (images were fine): the scan may pick a stale table."""
    if not emu.host(a) and not getattr(emu, "_rescanned", False):
        emu._pt, emu._rescanned = None, True
    return emu.host(a)


def child(st, n, script, game, orig, extra, ram=None):
    from ie import make_emu
    w = words(game, orig)                    # (imports patch60 only with --words)                    # computed before the core starts
    emu = make_emu(st)
    for a, (o, v) in w.items():
        if emu.host(a) and (emu.read(a) == o or FORCE_WORDS):   # a modded boot has them already
            emu.write(a, v, 4)
    if w:
        emu.write(FLAG, 0, 4)
    seq = steps(script)
    seq += [(None, None)] * max(0, n - len(seq))
    rows = []
    prev = None
    for f in range(n):
        keys, touch = seq[f]
        emu.touch = touch
        if FORCE_FINE:                       # bench: every scene counts as converted (divider shows every VBlank)
            for a in (FINE, FINE + 8):
                if mapped(emu, a):
                    emu.write(a, 4, 4)
        emu.step(keys)
        data, wd, h, pitch = emu.fb
        cur = (hash(data[:pitch * (h // 2)]), hash(data[pitch * (h // 2):]))
        new = (1, 1) if prev is None else (int(cur[0] != prev[0]), int(cur[1] != prev[1]))
        prev = cur
        # (the rf core can leave the page table empty for the first VBlank after a state load)
        rd = lambda a: emu.read(a) if mapped(emu, a) else -1  # noqa: E731
        row = [new[0], new[1], rd(DELTA[game]), rd(FLAG)]
        for a, t in extra:
            try:
                row.append(emu.read(a, T[t]))
            except Exception:
                row.append(None)
        rows.append(row)
    if ram:
        import base64, zlib
        start, ln = ram
        buf = bytearray()
        for p in range(start, start + ln, 0x1000):
            buf += emu.read_bytes(p, 0x1000) if mapped(emu, p) else b"\0" * 0x1000
        open(os.environ["HZ120_RAM"], "wb").write(zlib.compress(bytes(buf)))
    print("JSON" + json.dumps(rows))


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in
                                                                       ("--game", "--mults", "--every", "--ram"))]
    st, n, script = pos[0], int(pos[1]), (pos[2] if len(pos) > 2 else "")
    game, every = opt("--game", "1"), int(opt("--every", "30"))
    orig = "--orig" in a
    mults = [int(m) for m in opt("--mults", "1,2").split(",")]
    ram = tuple(int(x, 0) for x in opt("--ram").split(":")) if opt("--ram") else None
    os.environ.setdefault("IE_SAVEDIR", "modtest/save")
    extra = []
    for e in filter(None, os.environ.get("EXTRA", "").split(",")):
        addr, t = (e.split(":") + ["i32"])[:2]
        extra.append((int(addr, 0), t))
    if "--child" in a:
        return child(st, n, script, game, orig, extra, ram)
    res = {}
    for m in mults:
        env = dict(os.environ, EMU3DS_CORE="rf", EMU3DS_VBLANK_MULT=str(m), HZ120_RAM=os.path.join(RAMDIR, f"ram_{m}.z"))
        r = subprocess.run([sys.executable, __file__, "--child", st, str(n), script, "--game", game]
                           + (["--orig"] if orig else []) + (["--words"] if "--words" in a else []) + (["--force-words"] if "--force-words" in a else []) + (["--ram", opt("--ram")] if ram else []),
                           capture_output=True, text=True, env=env)
        line = [x for x in r.stdout.splitlines() if x.startswith("JSON")]
        if not line:
            print(f"mult {m}: child failed\n{r.stderr[-2000:]}")
            return
        res[m] = json.loads(line[0][4:])
    print(f"{os.path.basename(st)} {n} VBlanks, {'original' if orig else 'patched'} (game {game})")
    for m, rows in res.items():
        hist = {}
        for r in rows:
            hist[r[2]] = hist.get(r[2], 0) + 1
        print(f"mult {m}: delta {dict(sorted(hist.items()))}  flag>0 {sum(r[3] > 0 for r in rows)}")
        for i in range(0, n, 60):
            seg = rows[i:i + 60]
            print(f"  {i:5d} top {sum(r[0] for r in seg):2d}/{len(seg)}  bot {sum(r[1] for r in seg):2d}/{len(seg)}"
                  f"  delta {''.join(str(min(r[2], 9)) for r in seg)}")
    if len(res) == 2 and ram:
        import zlib
        m1, m2 = sorted(res)
        a1, a2 = (zlib.decompress(open(os.path.join(RAMDIR, f"ram_{m}.z"), "rb").read()) for m in (m1, m2))
        words = [i for i in range(0, len(a1), 4) if a1[i:i + 4] != a2[i:i + 4]]
        pages = sorted({(ram[0] + i) & ~0xFFF for i in words})
        print(f"RAM {ram[0]:08X}+{ram[1]:X}: {len(words)} words differ in {len(pages)} pages: "
              + " ".join(f"{p:08X}" for p in pages[:24]))
    if len(res) == 2 and extra:
        m1, m2 = sorted(res)
        r1, r2 = res[m1], res[m2]
        diff = [f for f in range(n) if r1[f][4:] != r2[f][4:]]
        print(f"EXTRA columns differ at {len(diff)} of {n} frames; first: {diff[:10]}")
        for f in list(range(0, n, every)) + [n - 1]:
            print(f"  {f + 1:5d}  " + "  ".join(f"{x}|{y}" for x, y in zip(r1[f][4:], r2[f][4:])))


if __name__ == "__main__":
    main()
