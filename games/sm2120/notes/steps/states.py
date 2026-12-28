"""Makes the states the other scripts use, with the original game, from power-on: python states.py     -> out/sm2120/st/, about 3 minutes.
The chapters come from chapters.py; a chapter that opens in a dialogue also gives chNNp, the same one in play."""
import subprocess
from lib import *
TIMED = {  # name: (from, seconds, "second:buttons:seconds")
    "title": (None, 21, []),
    "intro": ("title", 54, [f"{t}:A:0.2" for t in range(1, 41, 4)]),
    "street": ("intro", 30, "3:A:.2 6:A:.2 9:A:.2 12:A:.2 15:A:.2 20:RIGHT:3 25:B:.5".split()),
    "thugs": ("street", 11.4, "0.3:RIGHT:4.2 4.5:A:.15 5:A:.15 5.5:A:.15 6:RIGHT:2 6.5:B:.4 8:RIGHT:3 8.5:B:.1".split()),
    "menu": ("title", 4, []),
    "select": ("title", 16, ["1:A:.2", "5:A:.2"]),          # the list of chapters
}
GM, TICK = 0x0215B438, 0x021581B0


def have(n): return os.path.exists(f"{ROOT}/out/sm2120/st/{n}.mln")


def done(m, n):
    m.save(n); m.shot(f"{ROOT}/out/sm2120/{n}.png"); print(n, "game mode", m.r(GM), flush=True)


if __name__ == "__main__":
    for n, (src, secs, ks) in TIMED.items():
        if have(n): continue
        m = M("sm2120", 1, 2, src); t0 = m.t; ks = [(float(a), wm.keys(b), float(c)) for a, b, c in (k.split(":") for k in ks)]
        while m.t - t0 < secs:
            t = m.t - t0; m.f(sum({b for a, b, c in ks if a <= t < a + c}))
        done(m, n)
    todo = [c for c in range(1, 14) if not have(f"ch{c:02d}")]
    for k in range(0, len(todo), 4):
        for p in [subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "chapters.py"), str(c)]) for c in todo[k:k + 4]]: p.wait()
    for c in (5, 7, 10, 12):
        n = f"ch{c:02d}p"
        if have(n): continue
        m = M("sm2120", 1, 2, n[:4]); i = 0; k = 0
        while k < 90 and i < 6000:
            t = m.r(TICK); m.f(wm.KEY["A"] if i % 40 < 6 and k < 20 else 0); i += 1
            k = k + 1 if m.r(GM) == 14 and m.r(TICK) != t else 0
        done(m, n)
    todo = [str(i) for i in range(1, 29) if not have(f"mg{i:02d}")]
    for p in [subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "minigames.py"), "ch08", *todo[j::4]]) for j in range(4) if todo[j::4]]: p.wait()
