"""others.py: the rest of the final list. Power-on, codes turned on in mid-play, 60 Hz, pause opened and closed fast, saving, one long run (others.py long)."""
import tempfile
from lib import *
MODE, GM = 0x023E4004, 0x0215B438
pic = lambda m: np.concatenate([np.asarray(x).reshape(192, -1) for x in m.screens()]).copy()
def modes(new, seq, st=None, sav=""):
    m = M("sm2120", 0 if new else 1, 4 if new else 2, st, codes=new, sav=sav); out = []      # 0: 120 Hz only when the game asks, as in the app (videos)
    for i, q in enumerate(seq):
        m.f(*q, n=m.now); g = m.r(GM)
        if not out or out[-1][1] != g: out.append((round(m.t, 1), g))
    return m, out
def main():
    q = script("_*300 " + "A*6 _*54 " * 60)
    for new in (False, True):
        sav = os.path.join(tempfile.gettempdir(), f"sm2_{int(new)}.sav")
        if os.path.exists(sav): os.remove(sav)
        open(sav, "wb").write(b"\xff" * 8192)
        m, o = modes(new, q, sav=sav); print("power-on", "codes" if new else "original", o, "| save file used:", sum(b != 255 for b in open(sav, "rb").read()), "bytes", flush=True)
    m = M("sm2120", 2, 4, "thugs", codes=False); m.f(wm.keys("RIGHT"), n=60); m.codes(m.g.codes); n = 0; last = pic(m)
    for i in range(240):
        m.f(wm.keys("RIGHT") if i % 60 < 40 else wm.keys("A")); p = pic(m); n += i >= 120 and (p != last).any(); last = p
    print("codes on in mid-play: mode", m.r(MODE), "new pictures in the second second:", int(n), "of 120", flush=True)
    for st in ("street", "ch07p", "title"):
        a, b = M("sm2120", 1, 2, st, codes=False), M("sm2120", 1, 2, st, codes=True); d = []
        for k in script("RIGHT*40 B*10 _*20 A*8 _*42"): a.f(*k); b.f(*k); d.append(int((pic(a) != pic(b)).sum()))
        print("60 Hz", st, "pictures equal", sum(x == 0 for x in d), "of", len(d), "worst", max(d), flush=True)
    for st in ("street", "ch11"):
        r = []
        for new in (False, True):
            m, o = modes(new, script("RIGHT*10 START*3 _*5 " * 24 + "_*60 RIGHT*60"), st); r.append((o[-1][1], len(o), m.r(0x0215B440)))
        print("pause opened and closed fast", st, "(mode at the end, changes, clock)", *r, flush=True)
def long():
    m = M("sm2120", 2, 4, "ch01", codes=True); q = chance(11, 600 * 60); last = None; still = worst = 0; c = {}; new = 0
    for i, k in enumerate(q):
        for _ in range(2):
            m.f(*k); p = m.screens()[0].tobytes() + m.screens()[1].tobytes(); still = still + 1 if p == last else 0; new += p != last; last = p; worst = max(worst, still)
        g = m.r(GM); c[g] = c.get(g, 0) + 1
        if i % 3600 == 3599: print("minute", (i + 1) // 3600, "longest still", round(worst / 120, 1), "s, new pictures/s", new // 60, "seconds in each game mode", {a: b // 60 for a, b in c.items()}, "mode", m.r(MODE), flush=True); new = 0
if __name__ == "__main__": long() if sys.argv[1:] == ["long"] else main()
