"""Every part of a chapter: from its state, asks the game to end each part (request 0x29, see saving.py) until the chapter changes.
python parts.py 1 2 ... 13 (0 = the first chapter, from street)    -> out/sm2120/st/cNNpM.mln, original game."""
from saving import *
if __name__ == "__main__":
    for c in map(int, sys.argv[1:]):
        m = M("sm2120", 1, 4, "street" if c == 0 else f"ch{c:02d}"); done = []; until(m, 14, "START*4 _*30 A*4 _*30")
        for _ in range(8):
            was = m.r(0x0215B3D4), m.r(0x0215B3D8)
            for _ in range(5):
                m.w(MODES + 0x30, 0); m.w(MODES + 0x2C, 0x29); go(m, "_*200"); until(m, 14, "START*4 _*30 A*4 _*30"); go(m, "_*60")
                if m.r(GM) != 14: until(m, 14, "START*4 _*50"); go(m, "_*20")
                now = m.r(0x0215B3D4), m.r(0x0215B3D8)
                if now != was: break
            if now[0] != c or now == was: break
            n = f"c{c:02d}p{now[1]}"; m.save(n); m.shot(f"{S}{n}.png"); done.append(n)
        print(c, done, "then", now, flush=True)
