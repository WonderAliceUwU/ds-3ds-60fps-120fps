"""Field scroll per VBlank (camera follows the player), to judge 120 Hz smoothness without knowing positions.

    EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=<m> IE_SAVEDIR=modtest/save [IE_HZ120=1 IE_FINE120=1] \\
        .venv/bin/python games3ds/ie123/notes/scroll120.py <state> <frames> <KEY> [--force-words]
Holds KEY and prints the bottom screen's shift (pixels, phase correlation of consecutive images) per VBlank,
from VBlank 60 on (--from N): smooth 120 = about half the 60 Hz shift on every VBlank; 60 Hz steps = shift, 0, shift, 0.
--force-words writes patch60's words after load_state (a build other than the boot's mod); --ie2: the IE2 words
(ie2_match.bench_patches(), an IE2 state)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ie import make_emu  # noqa: E402


def bottom(emu):
    data, w, h, pitch = emu.fb
    a = np.frombuffer(data, np.uint8).reshape(h, pitch)[h // 2:, : w * 4].reshape(h // 2, w, 4)[:, 40:360, :3]
    return a.astype(np.float32).mean(axis=2)


def shift(a, b):
    f = np.fft.fft2(a) * np.conj(np.fft.fft2(b))
    r = np.fft.ifft2(f / (np.abs(f) + 1e-9)).real
    y, x = np.unravel_index(np.argmax(r), r.shape)
    h, w = r.shape
    return (x if x <= w // 2 else x - w), (y if y <= h // 2 else y - h)


FROM = int(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 60   # first VBlank measured


def main():
    st, n, key = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    words = {}
    if "--force-words" in sys.argv:
        if "--ie2" in sys.argv:
            import ie2_match
            words = ie2_match.bench_patches()
        else:
            import patch60 as P
            words = P.patches()
    emu = make_emu(st)
    # write before any step: blocks the JIT compiles do not see later writes (emu3ds docstring)
    miss = [a for a in words if not emu.host(a)]
    if miss:
        print("unmapped patch words:", len(miss), "e.g. %08X" % miss[0])
    for a, (_, v) in words.items():
        if emu.host(a):
            emu.write(a, v, 4)
    if words:
        emu.write(0x42F5A0, 0, 4)
    prev, out = None, []
    for f in range(n):
        emu.step(key)
        cur = bottom(emu)
        if prev is not None and f >= FROM:
            dx, dy = shift(prev, cur)
            out.append(dx if abs(dx) >= abs(dy) else dy)
        prev = cur
    print(" ".join(str(abs(x)) for x in out))
    nz = [abs(x) for x in out]
    print("VBlanks %d, total %d px, moving on %d, mean %.2f px/VBlank" % (len(nz), sum(nz), sum(1 for x in nz if x), sum(nz) / max(1, len(nz))))


if __name__ == "__main__":
    main()
