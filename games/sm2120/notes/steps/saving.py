"""Saving and loading with the codes on: python saving.py      The save is 512 bytes, read from the emulator's state; no file of the player's is touched.

From power-on with an empty save, original and codes: a new game in slot 1, chapter 1 opened, played for some seconds, and ended by asking
the game for what it does itself when a chapter is completed (five times, request 0x29 at 021F1EDC + 0x2C, seen by 02013F24 -> 02013648: grade, time,
save). Then the bytes are compared, each save is started from power-on in the other one, the list of chapters is compared, chapter 2
opened, and the slot erased."""
from lib import *
MODES, GM, TICK = 0x021F1EDC, 0x0215B438, 0x021581B0
S = f"{ROOT}/out/sm2120/"
AT = 16945070           # of the save in a state, found with a save of random bytes (find_at)


def find_at():
    pat = bytes(np.random.default_rng(5).integers(0, 256, 512, "u1")); f = S + "pat.sav"; open(f, "wb").write(pat)
    m = M("sm2120", 1, 2, None, sav=f); m.save("tmp"); d = open(m.g.state("tmp"), "rb").read(); os.remove(m.g.state("tmp")); return d.find(pat)


def sram(m, at):
    n = f"tmp{os.getpid()}"; m.save(n); d = open(m.g.state(n), "rb").read(); os.remove(m.g.state(n)); return d[at:at + 512]


def go(m, s):
    """Buttons by time, so 60 and 120 Hz get the same."""
    end = m.t
    for k, t in script(s):
        end += 1 / 60
        while m.t < end - 1e-6: m.f(k, t)


def until(m, mode, keys="_*4", secs=60):
    t = m.t; seq = script(keys); i = 0; end = m.t
    while m.r(GM) != mode and m.t - t < secs:
        end += 1 / 60; q = seq[i % len(seq)]; i += 1
        while m.t < end - 1e-6: m.f(*q)
    return m.r(GM) == mode


def title(m):
    """Past the logos and the video, untouched."""
    go(m, "_*1500"); return m.r(GM) in (1, 17)


def start(new, sav):
    return M("sm2120", 0 if new else 1, 4 if new else 2, None, codes=new, sav=sav)


if __name__ == "__main__":
    at = find_at(); print("save at", at); empty = S + "empty.sav"; open(empty, "wb").write(b"\xff" * 512); out = {}; pics = []
    for new in (False, True):
        m = start(new, empty); first = sram(m, at); ok = title(m); go(m, "A*6 _*170 A*6 _*170"); boot = sram(m, at)
        pics.append(m.screens()); ok2 = until(m, 14, "START*4 _*30 A*4 _*30"); go(m, "_*300"); mode = m.r(GM)
        for part in range(5):                                # a chapter has several parts: each one saves
            was = m.r(0x0215B3D4), m.r(0x0215B3D8)
            for _ in range(6):                               # a START too many leaves the pause open, and it takes the request
                m.w(MODES + 0x30, 0); m.w(MODES + 0x2C, 0x29); go(m, "_*200"); end = sram(m, at)
                until(m, 14, "START*4 _*30 A*4 _*30"); go(m, "_*120"); where = m.r(0x0215B3D4), m.r(0x0215B3D8); out[new] = sram(m, at)
                if where != was: break
            print("   part", part, "saved", sum(a != b for a, b in zip(boot, end)), "chapter and part now", where, "mode", m.r(GM), flush=True)
        pics.append(m.screens())
        print("codes" if new else "original", "title", ok, "in play", ok2, "mode", mode, "->", m.r(GM), "| bytes changed at the start", sum(a != b for a, b in zip(first, boot)),
              "after the chapter", sum(a != b for a, b in zip(boot, end)), "later", sum(a != b for a, b in zip(end, out[new])), flush=True)
    d = [(i, out[False][i], out[True][i]) for i in range(512) if out[False][i] != out[True][i]]; print("bytes that differ", len(d), d[:12])
    for by in (False, True):
        f = S + f"by{int(by)}.sav"; open(f, "wb").write(out[by])
        for new in (False, True):
            m = start(new, f); title(m); go(m, "A*6 _*170"); pics.append(m.screens()); go(m, "A*6 _*200"); pics.append(m.screens()); a = m.r(GM)
            go(m, "DOWN*6 _*60 A*6 _*200"); ok = until(m, 14, "START*4 _*30 A*4 _*30"); go(m, "_*60"); pics.append(m.screens())
            print("saved by", "codes" if by else "original", "| opened by", "codes" if new else "original", "| list, mode", a, "| chapter opened", m.r(0x0215B3D4), "in play", ok, flush=True)
    for new in (False, True):
        m = start(new, S + "by1.sav"); title(m); go(m, "A*6 _*170 " + "DOWN*6 _*50 " * 3 + "A*6 _*170"); pics.append(m.screens()); go(m, "UP*6 _*50 " * 3 + "A*6 _*170 DOWN*6 _*50 A*6 _*170"); pics.append(m.screens()); out[new] = sram(m, at)
        print("erase", "codes" if new else "original", "bytes changed", sum(a != b for a, b in zip(out[new], open(S + "by1.sav", "rb").read())))
    print("after erasing, the same bytes:", out[False] == out[True]); sheet(pics, S + "saving.png", 6)
