"""Spider-Man: Shattered Dimensions 120 against the original, one logic step at a time, in WideMelon 120's core on a computer.

    HOSTLIB=<libhost> STATES=<folder> python games/ssd120/notes/compare.py STATE "KEYS" SECONDS [NAME]
    HOSTLIB=<libhost> STATES=<folder> python games/ssd120/notes/compare.py --boot "KEYS" SECONDS OUT_STATE

STATE  savestate made by this library with the codes off
KEYS   "0.1:R:1.8 2:R+B:.4 3:128/176:.2" = second:keys (or stylus x/y):how long. A B X Y L SEL ST LT RT and R L U D
       (pad: L and R are left and right, LT and RT the shoulder buttons)
--boot starts the original from cold, presses KEYS and saves OUT_STATE

Both get the same keys at the same step. It prints steps and different pictures a second, how many whole pictures (the last
of each step) are the same as the original's, the words of RAM that differ, and the in-between pictures that look like
neither neighbour ("strange": a flash) or that repeat the one before.
WARM (default 0.5) is how long the patched game runs before the comparison: if all the steps differ by a few pixels it
started one step off, use 0.53.

The library: apply host_lib.diff to a COPY of widemelon-120 (never to the checkout) and link melonDS-android-lib as
tools/core, then build tools/hostlib with CMake (its CMakeLists.txt says how).
"""
import ctypes as C
import json
import multiprocessing as mp
import os
import sys
import zlib

import numpy as np

G = os.path.abspath(__file__ + "/../..")
ROM = os.path.join(G, "../..", json.load(open(f"{G}/game.json"))["rom"])
STEP = 0x02008EC0  # one step of the main loop
HZ = 59.8260982880808
KEY = dict(A=1, B=2, SEL=4, ST=8, R=16, L=32, U=64, D=128, RT=256, LT=512, X=0x400, Y=0x800)
U = C.c_uint32


def library():
    lib = C.CDLL(os.environ["HOSTLIB"])
    for n, r, a in [("h_new", None, [C.c_char_p]), ("h_load", C.c_int, [C.c_char_p]), ("h_save", None, [C.c_char_p]),
                    ("h_codes", None, [C.POINTER(U), C.c_int]), ("h_frame", C.c_int, [U, C.c_int, C.c_int]),
                    ("h_pic", None, [C.c_void_p]), ("h_ram", C.c_void_p, []), ("h_hook", None, [U, C.c_int])]:
        f = getattr(lib, n)
        f.restype, f.argtypes = r, a
    return lib


def parse(txt):
    out = []
    for k in txt.split():
        t, m, *d = k.split(":")
        out.append((float(t), m, float(d[0]) if d else .1))
    return out


def held(keys, now):
    m, x, y = 0, -1, -1
    for t, k, d in keys:
        if t <= now < t + d:
            if "/" in k:
                x, y = map(int, k.split("/"))
            else:
                for q in k.split("+"):
                    m |= KEY[q]
    return m, x, y


def codes():
    w = [l.split("#")[0].split() for l in open(f"{G}/codes.txt")]
    return [int(v, 16) for q in w if len(q) == 2 for v in q]


def path(state):
    return os.path.join(os.environ.get("STATES", "."), state).encode()


def record(a):
    state, keys, sec, patch = a
    lib = library()
    lib.h_opt(0 if patch else 1, 4)  # refresh: 0 what the game asks for, 1 always 60 Hz; ARM9 clock x4
    lib.h_new(ROM.encode())
    assert lib.h_load(path(state)), state
    ram = np.ctypeslib.as_array((C.c_uint8 * 0x400000).from_address(lib.h_ram()))
    if patch:
        w = codes()
        lib.h_codes((U * len(w))(*w), len(w))
    pics, bottom, marks, rams, on, t = [], [], [], {}, [0], 0.
    keys = parse(keys)

    def step(pc):
        if not on[0]:
            on[0] = 1
            return
        marks.append(len(pics))
        if len(marks) % 10 == 0:
            rams[len(marks)] = ram[0x4000:].copy().view(np.uint32)
    cb = C.CFUNCTYPE(None, U)(step)
    warm = float(os.environ.get("WARM", .5)) if patch else .5
    while t < warm - 1e-6:
        t += 1 / HZ / lib.h_frame(0, -1, -1)
    lib.h_cb(cb, None)
    lib.h_hook(STEP, 2)
    while not on[0]:
        lib.h_frame(0, -1, -1)
    t = 0.
    b = np.zeros((384, 256), np.uint32)
    while t < sec:
        t += 1 / HZ / lib.h_frame(*held(keys, len(marks) / 30))
        lib.h_pic(b.ctypes.data)
        pics.append(b[:192].copy())
        bottom.append(zlib.crc32(b[192:].tobytes()))
    return np.array(pics), marks, rams, bottom, t


def rgb(p):
    return ((p[..., None] >> np.array([16, 8, 0])) & 255).astype(int)


def main():
    if sys.argv[1] == "--boot":
        lib = library()
        lib.h_opt(1, 1)
        lib.h_new(ROM.encode())
        t, keys = 0., parse(sys.argv[2])
        while t < float(sys.argv[3]):
            t += 1 / HZ / lib.h_frame(*held(keys, t))
        lib.h_save(path(sys.argv[4]))
        return
    state, keys, sec = sys.argv[1], sys.argv[2], float(sys.argv[3])
    with mp.get_context("spawn").Pool(2) as pool:
        (a, ma, ra, ba, ta), (b, mb, rb, bb, tb) = pool.map(record, [(state, keys, sec, 0), (state, keys, sec, 1)])
    new = lambda p, t: sum((x != y).any() if hasattr(x, "any") else x != y for x, y in zip(p, p[1:])) / t
    print("steps/s %.1f -> %.1f | different pictures/s: top %.1f -> %.1f, bottom %.1f -> %.1f" % (
        len(ma) / ta, len(mb) / tb, new(a, ta), new(b, tb), new(ba, ta), new(bb, tb)))
    n = min(len(ma), len(mb)) - 3
    bad = [i for i in range(n) if (a[ma[i] + 1] != b[mb[i] + 1]).any()]
    print("whole pictures the same:", n - len(bad), "of", n, "| different at", bad[:12])
    print("steps that did not take 1/30 s: original", [i for i in range(n) if ma[i + 1] - ma[i] != 2][:12],
          "patch", [i for i in range(n) if mb[i + 1] - mb[i] != 4][:12])
    words = set()
    for k in ra:
        if k in rb:
            words |= {int(q) * 4 + 0x02004000 for q in np.flatnonzero(ra[k] != rb[k])}
    pages = {}
    for w in words:
        pages[w >> 12 << 12] = pages.get(w >> 12 << 12, 0) + 1
    print("RAM words that differ:", len(words), {hex(k): v for k, v in sorted(pages.items())})
    diff = lambda p, q: float(np.abs(rgb(p) - rgb(q)).mean())
    total = same = 0
    strange = []
    for i in range(1, n):
        w0, w1 = mb[i - 1] + 1, mb[i] + 1
        d = diff(b[w0], b[w1])
        for j in range(w0 + 1, w1):
            total += 1
            same += bool(d) and not (b[j] != b[j - 1]).any()
            if min(diff(b[j], b[w0]), diff(b[j], b[w1])) > d + .15:
                strange.append((i, j - w0))
    print("in-between pictures", total, "| repeated while something moves", same, "| strange (step, picture)", strange[:12])
    if len(sys.argv) > 4:
        np.save(sys.argv[4], b)


if __name__ == "__main__":
    main()
