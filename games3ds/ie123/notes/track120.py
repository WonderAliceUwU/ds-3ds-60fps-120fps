"""Where each object really is in the drawn pictures of an even120.py run (out/ie123/hz120/even_<tag>_<m>.npz):
the drawn position of a character (a crop around it matched against the next picture) against the background's scroll.

    track120.py <tag> <m> <x0,y0,x1,y1> [--from F] [--n N]     crop on the bottom screen in picture F

Prints, per picture: background shift (phase of the whole screen by block matching on its corners) and the object's
shift, in pixels. For a follow camera a walking player should be 0 on every picture and the background even."""
import os
import sys

import numpy as np

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "out", "ie123", "hz120")


def shift(a, b, box, r=5):
    """Shift (dx, dy) of box's content from picture a to picture b, and its match error."""
    x0, y0, x1, y1 = box
    t = a[y0:y1, x0:x1].astype(np.int16)
    best = None
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if not (0 <= x0 + dx and x1 + dx <= b.shape[1] and 0 <= y0 + dy and y1 + dy <= b.shape[0]):
                continue
            e = np.abs(b[y0 + dy:y1 + dy, x0 + dx:x1 + dx].astype(np.int16) - t).mean()
            k = (e, abs(dx) + abs(dy), dx, dy)
            best = k if best is None or k < best else best
    return best[2], best[3], round(float(best[0]), 1)


def main():
    a = sys.argv[1:]
    opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d  # noqa: E731
    img = np.load(os.path.join(DIR, f"even_{a[0]}_{a[1]}.npz"))["img"]
    box = [int(v) for v in a[2].split(",")]
    f, n = opt("--from", 0), opt("--n", 30)
    bg = [(20, 150, 90, 220), (230, 150, 300, 220)]
    for i in range(f, min(f + n, len(img) - 1)):
        o = shift(img[i], img[i + 1], box)
        print(i, "bg", *[shift(img[i], img[i + 1], b) for b in bg], "obj", o)
        if o[2] < 25:
            box = [box[0] + o[0], box[1] + o[1], box[2] + o[0], box[3] + o[1]]


if __name__ == "__main__":
    main()
