"""Evenness of motion at 120 Hz: the same state and inputs for the same real time at a 60 Hz and a 120 Hz emulated
VBlank (azahar-rf core), with the current build's words forced; records what the renderer draws from on every VBlank
(field camera entry, every billboard/sprite node, match ball and camera) plus the bottom-screen image.

    IE_HZ120=1 IE_INTERP120=1 .venv/bin/python games3ds/ie123/notes/even120.py <state> <n60> "<script>" [--game 2]
        [--tag T] [--mults 1,2] [--from N] [--cpu PCT] [--moves]
--cpu: emulated CPU clock of the 120 run in %, to make passes miss VBlanks as on a loaded device. (n60 and script in 1/60 s units, as match120.py)

Both runs go in parallel; the data stays in out/ie123/hz120/even_<T>_<m>.npz for other looks (images: `img`).
Report, per object: a move is "even" when every 1/120 s step is half of the 1/60 s step around it. Counted per object
over the VBlanks where it moves: held (no move while the neighbours move), back (sign flips against both neighbours),
jump (step over 1.6x the mean of the neighbours). On-screen error = object minus camera target, same counts.
"""
import hashlib
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
DIR = os.path.join(ROOT, "out", "ie123", "hz120")
G = {"1": dict(cam=0x86098A0, nodes=0x86099E0, delta=0x8609B80, mgr=0x862210C, idx=0xC1C, ball=0xEF4, mcam=0x8609BA8),
     "2": dict(cam=0x8566168, nodes=0x85662A8, delta=0x8566468, mgr=0x857FAF8, idx=0xC70, ball=0xF48, mcam=0x85664BC),
     "3": dict(cam=0x87EB120, nodes=0x87EB260, delta=0x87EB378, mgr=0x87EB0FC, idx=0, ball=0, mcam=0x87EB3DC)}
MAXN = 128
VIEW = {"1": (0x8609980, 0x86099C0, 0x8609920, 0x1A0, 0x268), "2": (0x8566248, 0x8566288, 0x85661E8, 0x1A8, 0x274)}


def view(rd, game):
    """Matches: what the pitch view placed, as rows (label, x, y, z): the 22 shadows (sprite elements) and the ball and
    pitch models (labels 0x1000 + n, 0x2000 / 0x2001)."""
    v, el, mo, sh, pit = VIEW[game]
    v, el, mo = rd(v), rd(el), rd(mo)
    out = []
    t, i = (rd(el + (0x20 if game == "1" else 0x1C)), rd(v + sh)) if v and el else (0, 0)
    e = rd(t + 0x20 * (i - 1)) if t and 0 < i < 256 else 0
    for n in range(22 if e else 0):
        out.append([0x1000 + n, rd(e + 0xA8 * n + 0x1C, "s32"), rd(e + 0xA8 * n + 0x20, "s32"), 0])
    for k in range(2 if v and mo else 0):
        i = rd(v + pit - 4 + 4 * k)
        sz, at = (0x1C, 0x10) if game == "1" else (0x20, 0x14)
        q = rd(mo + 0x14)
        n = next((rd(q + sz * j + at) for j in range(rd(mo + 0xC)) if rd(q + sz * j + 8) & 1 and rd(q + sz * j) == i), 0)
        if n:
            out.append([0x2000 + k] + [rd(n + 0x54 + 4 * j, "s32") for j in range(3)])
    return out




CALC = {"1": (0xC18438, 0xEBF9C9A0), "2": (0xBF3628, 0xEBF7E95A)}     # states made with the build that skipped this call still do


def words(game):
    """Current build's words, cached by the sources' content and the IE_* environment."""
    if os.environ.get("IE_WORDS" + game):       # another build's words (a file of this cache), for before/after
        return {int(a): v for a, v in json.load(open(os.environ["IE_WORDS" + game])).items()}
    h = hashlib.md5(game.encode())
    for f in ("patch60.py", "ie2_match.py", "ie2_field.py", "compact.py", "hook.py") + (("ie3.py",) if game == "3" else ()):
        h.update(open(os.path.join(HERE, f), "rb").read())
    h.update(repr(sorted((k, v) for k, v in os.environ.items() if k.startswith("IE") and k != "IE_SAVEDIR")).encode())
    c = os.path.join(DIR, f"words_{h.hexdigest()}.json")
    if not os.path.exists(c):
        if game == "3":
            import ie3
            p = ie3.bench_patches()
        elif game == "2":
            import ie2_match
            p = ie2_match.bench_patches()
        else:
            import patch60
            p = patch60.patches()
        json.dump({str(a): v[1] for a, v in p.items()}, open(c + ".tmp", "w"))
        os.replace(c + ".tmp", c)
    return {**({CALC[game][0]: CALC[game][1]} if game in CALC else {}), **{int(a): v for a, v in json.load(open(c)).items()}}


def child(st, n60, script, m, game, tag):
    from hz120 import steps
    from ie import make_emu
    w, g = words(game), G[game]
    e = make_emu(st)
    for a, v in w.items():
        if e.host(a):
            e.write(a, v, 4)
    e.write(0x42F5A0, 0, 4)
    seq = steps(script)
    seq += [(None, None)] * max(0, n60 - len(seq))
    rd = lambda a, t="u32": e.read(a, t) if e.host(a) else 0  # noqa: E731
    img, top, meta, cam, nodes = [], [], [], [], []
    ran = 0                                     # updates run so far: the script follows them, not the VBlanks, so both
    for f in range(n60 * m):                    # runs give each update the same input
        keys, touch = seq[min(max(ran - (m > 1), 0), len(seq) - 1)]   # (at 60 the next pass still reads the old keys)
        e.touch = touch
        e.step(keys)
        data, wd, h, pitch = e.fb
        a = np.frombuffer(data, np.uint8).reshape(h, pitch)[:, :wd * 4].reshape(h, wd, 4)
        ran += min(rd(g["delta"]), 8)
        img.append(a[h // 2:, 40:360, 2::-1].copy())
        top.append(a[:h // 2, :, 2::-1].copy())
        idx = rd(g["mgr"] + g["idx"])
        b = g["mgr"] + g["ball"] + idx * 0x2C if idx < 90 else 0
        meta.append([rd(g["delta"]), rd(0x42F5A0), rd(0x42FFAC), idx] + [rd(b + 4 * i, "s32") if b else 0 for i in range(3)]
                    + [rd(g["mcam"], "s32"), rd(g["mcam"] + 4, "s32")])
        c = rd(g["cam"])
        c = c + rd(c + 0x5F0) * 0x130 + 0x68 if c and rd(c + 0x5F0) < 8 else 0
        cam.append([rd(c + 4 * i, "s32") if c else 0 for i in range(6)])
        row, nd = [], rd(g["nodes"])
        nd = rd(nd + 0x28) if nd else 0
        while nd and len(row) < MAXN:
            row.append([nd] + [rd(nd + 0xC + 4 * i, "s32") for i in range(3)])
            nd = rd(nd + 0x20)
        if b:
            row = (row + view(rd, game))[:MAXN]
        nodes.append(row + [[0] * 4] * (MAXN - len(row)))
    np.savez(os.path.join(DIR, f"even_{tag}_{m}.npz"), img=np.stack(img), top=np.stack(top), meta=np.array(meta, np.int64),
             cam=np.array(cam, np.int64), nodes=np.array(nodes, np.int64))


def judge(x, thr=1):
    """x: positions per VBlank -> (moving, held, back, jump) counts."""
    d = np.diff(x)
    mv = held = back = jump = 0
    for i in range(1, len(d) - 1):
        a, b, c = d[i - 1], d[i], d[i + 1]
        if max(abs(a), abs(b), abs(c)) <= thr:
            continue
        mv += 1
        n = (a + c) / 2
        if a * c > 0 and abs(n) > thr:
            held += abs(b) < 0.25 * abs(n)
            back += b * n < 0 and abs(b) > thr
            jump += abs(b) > 1.6 * abs(n) + thr
    return mv, held, back, jump


def ideal(tag, frm=0, show=12):
    """The 120 run against the 60 run: S pictures must be the 60 Hz update k, L pictures the midpoint of k-1 and k.
    Prints, per object, the worst distance from that ideal in 1/60 s steps of the camera/object, and where."""
    a, b = (np.load(os.path.join(DIR, f"even_{tag}_{m}.npz")) for m in (1, 2))
    na, nb, ca, cb, db = a["nodes"], b["nodes"], a["cam"], b["cam"], b["meta"][:, 0]
    da = a["meta"][:, 0]
    ta, tb = np.cumsum(da), np.cumsum(db)               # updates run so far: the same number = the same moment
    at = {int(t): i for i, t in reversed(list(enumerate(ta)))}
    lag = [f - 2 * at[int(t)] for f, t in enumerate(tb) if db[f] and int(t) in at]
    print(f"-- against 60 Hz: passes with delta 0/1/2+: {(db == 0).sum()}/{(db == 1).sum()}/{(db > 1).sum()}; "
          f"an update is shown {min(lag)}..{max(lag)} VBlanks after the 60 Hz run's")
    bad = {}
    for f in range(2 * frm + 4, len(db)):
        k = at.get(int(tb[f]), 0)
        if not 1 <= k < len(ca):
            continue
        s = db[f] == 0
        objs = [("camera", ca[k - 1, 3:], ca[k, 3:], cb[f, 3:])]
        ma = a["meta"]
        if ma[k, 3] < 90 and ma[k, 4:7].any():      # a match: no field camera
            objs = []
        pa, pp = ({r[0]: r[1:] for r in na[j] if r[0]} for j in (k, k - 1))
        for r in nb[f]:
            if r[0] in pa and r[0] in pp:
                objs.append((f"{r[0]:08X}", pp[r[0]], pa[r[0]], r[1:]))
        for n, p, c, v in objs:
            want = c if s else c - (c - p) // 2
            e = int(np.abs(v - want).max())
            step = int(np.abs(c - p).max())
            if step or e:
                t = bad.setdefault(n, [0, 0, []])
                t[0] += 1
                if e > max(16, step // 8):
                    t[1] += 1
                    t[2].append((f, "S" if s else "L", e, step))
    for n, (tot, k, w) in bad.items():
        print(f"  {n}: {tot} moving pictures, {k} off" + ("" if not k else ": " + " ".join(f"{f}{t}:{e}/{st}" for f, t, e, st in w[:show])))


def quarters(tag, show=10):
    """Matches with the original's logic (M30: an update of delta 2 every 4 pictures): the pictures between two states
    must be 1/4, 2/4 and 3/4 of the way. Prints, per object, the updates it moved in and the pictures off that line."""
    b = np.load(os.path.join(DIR, f"even_{tag}_2.npz"))
    nb, db = b["nodes"], b["meta"][:, 0]
    up = [f for f in range(1, len(db)) if db[f]]
    print("-- pictures per update: " + " ".join(f"{k}:{(np.diff(up) == k).sum()}" for k in sorted(set(np.diff(up)))))
    tot = {}
    for f, g in zip(up, up[1:]):
        if g - f != 4:
            continue
        rows = [{r[0]: r[1:] for r in nb[j] if r[0]} for j in range(f - 1, g)]
        for n in rows[0]:
            if not all(n in r for r in rows):
                continue
            p, c = rows[0][n], rows[4][n]
            step = int(np.abs(c - p).max())
            e = [int(np.abs(rows[i][n] - (p + (c - p) * i // 4)).max()) for i in (1, 2, 3)]
            if step or max(e):
                t = tot.setdefault(n, [0, []])
                t[0] += 1
                t[1] += [(f + i - 1, x, step) for i, x in zip((1, 2, 3), e) if x > max(16, step // 16)]
    for n, (k, w) in tot.items():
        print(f"  {n:08X}: {k} updates moving, {len(w)} pictures off " + " ".join(f"{f}:{x}/{s}" for f, x, s in w[:show]))


def scroll(img):
    """Background shift (dx, dy) of each picture against the one before, by phase correlation without the middle."""
    g = img.astype(np.float32).mean(3)
    g = np.concatenate([g[:, 130:, :110], g[:, 130:, 210:]], 2)
    g -= g.mean((1, 2), keepdims=True)
    g *= np.hanning(g.shape[1])[None, :, None] * np.tile(np.hanning(110), 2)[None, None]
    F = np.fft.rfft2(g)
    out = []
    for a, b in zip(F, F[1:]):
        c = b * np.conj(a)
        p = np.fft.irfft2(c / (np.abs(c) + 1e-3), g.shape[1:])
        y, x = np.unravel_index(np.argmax(p), p.shape)
        out.append((x - g.shape[2] if x > g.shape[2] // 2 else x, y - g.shape[1] if y > g.shape[1] // 2 else y))
    return np.array(out)


def pace(tag, frm=5):
    """Straight walk, from the pictures: how far the background is, on every 1/120 s, from an even scroll at the 60 Hz
    run's speed, in pixels; and the pixels moved per picture."""
    a, b = (scroll(np.load(os.path.join(DIR, f"even_{tag}_{m}.npz"))["img"][frm * m:]) for m in (1, 2))
    ax = int(np.argmax(np.abs(a.sum(0))))
    mv = np.nonzero(a[:, ax])[0]
    n = mv[-1] - 1                                  # walked until here at 60 Hz
    d = b[2:2 * n, ax]
    v = float(np.sign(d.sum()) * abs(a[1:n, ax].mean())) / 2
    e = np.cumsum(d) - v * np.arange(1, len(d) + 1)
    e -= np.median(e)
    print(f"  {tag}: {abs(v):.2f} px per 1/120 s; off even motion: mean {np.abs(e).mean():.2f}, worst {np.abs(e).max():.1f} px;"
          f" px per picture {' '.join(str(int(x)) for x in d[:70] * int(np.sign(v)))}")


def changed(x, y):
    """A new picture. One pixel in the corner changes on every buffer swap, also when nothing moves: not counted."""
    return int((x != y).any(-1).sum()) > 4


def news(tag):
    b = np.load(os.path.join(DIR, f"even_{tag}_2.npz"))
    im, d = b["img"], b["meta"][:, 0]
    s = "".join("#" if changed(x, y) else "." for x, y in zip(im, im[1:]))
    print(f"  {tag}: new pictures {s.count('#')}/{len(s)} {s}\n    delta " + "".join(str(min(int(v), 9)) for v in d))


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    vals = {"--game", "--tag", "--mults", "--from", "--m", "--cpu"}
    pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in vals)]
    st, n60, script, game, tag = pos[0], int(pos[1]), pos[2], opt("--game", "1"), opt("--tag", "t")
    os.environ.setdefault("IE_SAVEDIR", "modtest/save" if game == "1" else "modtest/save_hz120")
    if "--child" in a:
        return child(st, n60, script, int(opt("--m")), game, tag)
    ms = [int(x) for x in opt("--mults", "1,2").split(",")]
    words(game)
    ps = [subprocess.Popen([sys.executable, __file__] + a + ["--child", "--m", str(m)],
                           env=dict(os.environ, EMU3DS_CORE="rf", EMU3DS_VBLANK_MULT=str(m),
                                    BENCH_CPU=opt("--cpu", "") if m > 1 else ""),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for m in ms]
    for m, p in zip(ms, ps):
        out = p.communicate()[0]
        if p.returncode:
            print(f"mult {m} failed\n{out[-2000:]}")
            return
    if "--moves" in a:
        for m in ms:
            report(tag, m, int(opt("--from", "0")))
    if ms == [1, 2]:
        for m in ms:
            im = np.load(os.path.join(DIR, f"even_{tag}_{m}.npz"))["img"]
            print(f"mult {m}: new pictures {sum(bool((x != y).any()) for x, y in zip(im, im[1:]))}/{len(im) - 1}")
        ideal(tag, int(opt("--from", "0")))


def report(tag, m, frm=0):
    z = np.load(os.path.join(DIR, f"even_{tag}_{m}.npz"))
    s = slice(frm * m, None)
    img, meta, cam, nodes = z["img"][s], z["meta"][s], z["cam"][s], z["nodes"][s]
    new = [int((img[i] != img[i - 1]).any()) for i in range(1, len(img))]
    print(f"-- mult {m}: {len(img)} VBlanks, new images {sum(new)}/{len(new)}, delta "
          + "".join(str(min(int(v), 9)) for v in meta[:60, 0]))
    print("  camera target x,y,z (moving, held, back, jump):", *[judge(cam[:, 3 + i]) for i in range(3)])
    ids = [i for i in dict.fromkeys(nodes[:, :, 0].ravel()) if i]
    for n in ids:
        at = [np.argmax(nodes[f, :, 0] == n) if (nodes[f, :, 0] == n).any() else -1 for f in range(len(nodes))]
        ok = [f for f in range(len(nodes)) if at[f] >= 0]
        p = np.array([nodes[f, at[f], 1:] for f in ok])
        j = [judge(p[:, i]) for i in range(3)]
        r = [judge(p[:, i] - cam[ok, 3 + i], 24) for i in range(3)]
        if any(v[0] for v in j):
            print(f"  node {n:08X} slot {at[ok[0]]:2d} in {len(ok)} VBlanks: world {j[0]} {j[1]} {j[2]}  minus camera {r[0]} {r[1]} {r[2]}")


if __name__ == "__main__":
    main()
