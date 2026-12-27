"""Make out/pl/base.st: a new game right at the first event, from which every place is opened. (boot to the title first: out/pl/title.st)"""
import sys

sys.path.insert(0, "games3ds/plvpw/notes")
from pl import PL, Bench


if __name__ == "__main__":
    g = PL("base")
    g.draw(False)
    g.go(1600)
    g.save_state("out/pl/title.st")
    g.load("out/pl/title.st")
    b = Bench(g)
    g.write(b.STOP, 0xFFFFFFFF)

    def script(s):
        l = b.log()[1]
        if not l or l[-1][1] == 2010:
            return ("START+A" if s % 40 < 4 else None,)
        t = s - l[-1][0]
        if l[-1][1] == 2100:
            return ("A" if t < 150 and s % 40 < 4 else None, None, (160, 223) if 200 <= t < 212 else (97, 143) if 290 <= t < 302 else None)
        return ()
    for i in range(12000):
        b.fill(script, 1 << 30)
        g.step()
        if b.log()[1] and b.log()[1][-1][1] == 1200:
            break
    g.go(60)
    print(i, b.log(), g.save_state("out/pl/base.st"))
    b.goto(1200, 20010)  # out of the movie: a quiet place with nothing decoding
    for i in range(700):
        b.fill(lambda s: (), 1 << 30)
        g.step()
    print(b.log()[1][-1], g.save_state("out/pl/base.st"))
