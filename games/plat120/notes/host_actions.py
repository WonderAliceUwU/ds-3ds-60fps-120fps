"""Every movement action of the game forced on the player (0 to 0x9B), original against 120: when its last movement
happens, where it ends, how high it goes. This is how the special moves of late places were checked without being there.

    HOST=... ROM=... SAVES=... .venv/bin/python games/plat120/notes/host_actions.py [action in hex ...]   (as host_scenes.py)

The action is written in the map object (action +0xA4, step +0xA8, flags +0: 0x10 set, 0x20 clear) for one step, with
the codes on and at 30, so each action begins at 30 and goes on at 120. About a minute and a half for all of them.
"""
import concurrent.futures
import os
import sys

import host_scenes as h

O = h.PLAYER
VECTORS = [f"{O + x:08X}" for x in range(0x70, 0xA0, 4)]  # position, then the sprite's offsets


def host_words(out):
    w = {}
    for line in out.splitlines():
        p = line.split()
        if p[:1] == ["W"]:
            w.setdefault(p[2], []).append((float(p[1]), int(p[3])))
    return w


def force(action, flags, start, codes):
    results, base = [], os.path.join(h.OUT, f"action{action:02X}")
    for refresh, arm9x, cheats in (("1", "1", None), ("0", "4", codes)):
        with open(base + ".poke", "w") as f:
            f.write(f"{O + 0xA4:08X} {action:08X}\n{O + 0xA8:08X} 00000000\n{O:08X} {(flags | 0x10) & ~0x20:08X}\n")
            if cheats:
                f.write(open(cheats).read())
        h.host(0.02, "9:1:1", "--state-in", start, "--codes", base + ".poke", "--state-out", base + ".mln")
        w = host_words(h.host(1.4, "9:1:1", "--state-in", base + ".mln", "--watch", ",".join(VECTORS),
                              *(["--codes", cheats] if cheats else []), refresh=refresh, arm9x=arm9x))
        moved = [t for k in VECTORS for (t, x), (_, y) in zip(w[k][1:], w[k]) if x != y]
        results.append((max(moved or [0]), [round(w[k][-1][1] / 65536, 2) for k in VECTORS[:3]],
                        round(max(abs(x) for k in VECTORS[3:] for _, x in w[k]) / 65536, 2)))
    for ext in (".poke", ".mln"):
        os.remove(base + ext)
    return action, results


def main():
    os.makedirs(h.OUT, exist_ok=True)
    start, codes = h.state("twinleaf"), h.codes("plat120")
    flags = host_words(h.host(0.1, "9:1:1", "--state-in", start, "--watch", f"{O:08X}"))[f"{O:08X}"][-1][1] & 0xFFFFFFFF
    actions = [int(a, 16) for a in sys.argv[1:]] or range(0x9C)
    bad = 0
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        for action, (a, b) in pool.map(lambda i: force(i, flags, start, codes), actions):
            wrong = abs(a[0] - b[0]) > 0.045 or a[1] != b[1] or abs(a[2] - b[2]) > 0.13
            bad += wrong
            if wrong or len(actions) < 20:
                print(f"{action:02X} original {a}, 120 {b}{'  <- different' if wrong else ''}")
    print(f"{len(actions)} actions, {bad} different")


if __name__ == "__main__":
    main()
