"""Saved states of any level, by its numbers as the game counts them (0.0.0 is 1-1, area 1; the stage is that of its file):

    python games/nsmb120/notes/wide_places.py 0.0.0 0.1.1 ...     # writes out/nsmb120/st/<world.stage.area>.mln

From out/nsmb120/st/map.mln, a state with the file to choose, in a menu: the loader of levels is told to load another one, with the original
game. The state is some seconds into the level."""
import os
import sys

sys.path.insert(0, os.path.abspath(__file__ + "/../../../../tools"))
import wm  # noqa: E402

LOADER = 0x0200696C


def branch(at, to):
    return 0xEA000000 | (to - at - 8) >> 2 & 0xFFFFFF


def place(g, name, more=0):
    """more: seconds to wait after the level begins."""
    if os.path.exists(g.state(name)) and not more:
        return g.state(name)
    w, s, a = map(int, name.split("."))
    m = wm.M(g, 1, 4, state="map")
    code = [0xE3A02000 | w, 0xE3A03000 | s, 0xE3A0C000 | a, 0xE5CDC000, 0xE92D43F0]
    for i, x in enumerate(code + [branch(0x02002F14, LOADER + 4)]):
        m.w(0x02002F00 + 4 * i, x)
    m.w(LOADER, branch(LOADER, 0x02002F00))
    m.f("A", n=9)                 # the file, on the map 250 steps later; then to the next point, a level
    m.f(0, n=400)
    m.f("RIGHT", n=12)
    m.f(0, n=108)
    m.f("A", n=9)
    t = 0
    for i in range(1500):
        m.f(0)
        if m.rh(0x0203BD34) == 3:
            m.w(LOADER, 0xE92D43F0)
            t += 1
            if t > 300 + 60 * more:
                break
    else:
        return None
    m.save(name)
    return g.state(name)


if __name__ == "__main__":
    for q in sys.argv[1:]:
        print(q, "ok" if place(wm.Game("nsmb120"), q) else "did not open", flush=True)
