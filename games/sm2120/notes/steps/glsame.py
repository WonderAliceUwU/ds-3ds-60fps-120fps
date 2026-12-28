"""OpenGL against the software renderer in the very same run, picture by picture: the same moment, so half a step of movement cannot enter.

    GLHOST=<glhost with SOFT> python glsame.py state...      SCRIPT="RIGHT*60 ..." for other buttons, KEEP=1 keeps the worst pictures

GLHOST: a copy of tools/wm120/gl with glhost_soft.diff applied to its host.cpp, built as build.sh --gl does (default out/glsoft/b/glhost).
The diff: SOFT=1 leaves the software renderer in and takes its picture, and
--clipout writes steps*4 + phase of this game (0215D6F4, 023E4078) as its second number.
For the original at 60 Hz and the codes at 120 Hz: share of the pixels, and of squares of 8 x 8, further than 12 of 255 from the
software renderer's: median, 95 %, worst. A layer or a model missing, doubled, late or out of order in the codes' pictures only would show as a
worst or a median well over the original's. 'late' = the same with the software picture before or after: must be larger."""
import subprocess, tempfile
from lib import *
P0 = "RIGHT*60 RIGHT+B*20 RIGHT*40 A*8 _*12 A*8 _*12 X*8 _*20 Y*20 LEFT*60 _*20 UP*40 _*60 B*20 _*60 L*40 _*60"
PIC = np.dtype([("t", "<f8"), ("s", "<f8"), ("p", "<u4", (384, 256))])


def run(st, codes, soft, seq, arm9=None):
    g = wm.Game("sm2120"); items = []; i = 0
    while i < len(seq):
        j = i
        while j < len(seq) and seq[j] == seq[i]: j += 1
        k, t = seq[i]; k = 0x80000000 | t[0] << 8 | t[1] if t else k
        if k: items.append(f"{.3 + i / 60:.4f}:{k:x}:{(j - i) / 60:.4f}")
        i = j
    end = .3 + len(seq) / 60; f = tempfile.mktemp(".raw", dir=g.out)
    r = subprocess.run([os.environ.get("GLHOST", f"{ROOT}/out/glsoft/b/glhost"), g.rom, "--secs", str(end + .1), "--state-in", g.state(st), "--keys", ",".join(items), "--clip", f"0:{end}", "--clipout", f]
                       + (["--codes", os.environ.get("CODES", g.codes)] if codes else []), capture_output=True, text=True,
                       env=dict(os.environ, REFRESH="0" if codes else "1", ARM9X=arm9 or ("0" if codes else "4"), SOFT=str(int(soft))))
    q = np.fromfile(f, PIC); os.remove(f)
    return q, sum("GL error" in x for x in r.stderr.splitlines())


def small(a): return wm.rgb(a).reshape(24, 8, 32, 8, 3).mean((1, 3))


def block(a, b):
    """The same in squares of 8 x 8 averaged: fine texture, that each renderer samples at its own point, goes; a thing out of place stays."""
    return float((np.abs(small(a) - small(b)).max(-1) > 12).mean() * 100)


def far(a, b): return float((np.abs(wm.rgb(a).astype("i2") - wm.rgb(b).astype("i2")).max(-1) > 12).mean() * 100)


if __name__ == "__main__":
    seq = script(os.environ.get("SCRIPT", P0))
    for st in sys.argv[1:]:
        line = st; O = None
        for codes in (False, True):
            (a, e), (b, _) = run(st, codes, False, seq), run(st, codes, True, seq)
            n = min(len(a), len(b)); eq = float((a["s"][:n] == b["s"][:n]).mean() * 100); s = 20 if codes else 10
            for half, nm in ((slice(0, 192), "upper"), (slice(192, 384), "lower")):
                px = np.median([far(a["p"][i, half], b["p"][i, half]) for i in range(s, n - 1, 5)])
                d = np.array([block(a["p"][i, half], b["p"][i, half]) for i in range(s, n - 1)])
                late = np.median([min(block(a["p"][i, half], b["p"][i + k, half]) for k in (-1, 1)) for i in range(s, n - 1, 5)])
                line += f" | {'codes' if codes else 'original'} {nm} pixels {px:.1f} squares {np.median(d):.2f} {np.percentile(d, 95):.2f} {d.max():.2f} at {s + int(d.argmax())}, late {late:.2f}"
                if codes and nm == "upper" and os.environ.get("KEEP"):
                    i = s + int(d.argmax()); sheet([q["p"][k].reshape(2, 192, 256) for q in (a, b) for k in (i - 1, i, i + 1)], f"{ROOT}/out/sm2120/glsame_{st}.png", 6)
            line += f" | same step {eq:.0f} %, GL errors {e}"
        print(line, flush=True)
