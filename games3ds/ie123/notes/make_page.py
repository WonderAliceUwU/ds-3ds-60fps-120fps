"""Make the public 120 fps and 16:9 package of Inazuma Eleven 1-2-3.

    .venv/bin/python games3ds/ie123/notes/make_page.py <folder with the three mods, as on the console: external/>

Writes release/patches120/<mod>/ (our code.ips and settings, and BPS diffs against the original CROs) and
release/inazuma-mod-maker.html: one page that a player opens in a browser, with their own game file, to get the mod as a zip.
Nothing of the game is written: a BPS says "copy from your own file" for code that only moved, and carries only the bytes that are new.
"""
import base64
import gzip
import json
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.join(os.path.dirname(HERE), "release")
sys.path[:0] = [HERE, REL]
import build_mod as B  # noqa: E402
import make_mod as M  # noqa: E402
from make_release import _num  # noqa: E402

NAMES = {"ie123-120fps": "120 fps", "ie123-120fps-16x9": "120 fps + world in 16:9",
         "ie123-120fps-16x9-partidos": "120 fps + world and matches in 16:9"}  # shown in the emulator
K = 12  # shortest piece worth copying from another place of the source


def bps_create(src, tgt):
    """BPS with SourceRead (same place), SourceCopy (code that moved) and TargetRead (new bytes)."""
    index = {}
    for i in range(0, len(src) - K + 1, 4):
        index.setdefault(src[i:i + K], i)
    p = bytearray(b"BPS1") + _num(len(src)) + _num(len(tgt)) + _num(0)
    n, i, rel, fresh, new = len(tgt), 0, 0, bytearray(), 0

    def flush():
        nonlocal new
        if fresh:
            p.extend(_num(((len(fresh) - 1) << 2) | 1) + fresh)
            new += len(fresh)
            fresh.clear()
    while i < n:
        j = i
        while j < n and src[j] == tgt[j]:
            j += 1
        if j - i >= 4 or j == n:
            flush()
            p += _num((j - i - 1) << 2)
            i = j
            continue
        at = index.get(tgt[i:i + K]) if i % 4 == 0 else None
        if at is not None:
            ln = K
            while i + ln < n and at + ln < len(src) and src[at + ln] == tgt[i + ln]:
                ln += 1
            ln &= ~3
            flush()
            d = at - rel
            p += _num(((ln - 1) << 2) | 2) + _num((abs(d) << 1) | (d < 0))
            rel = at + ln
            i += ln
            continue
        fresh.append(tgt[i])
        i += 1
    flush()
    p += struct.pack("<II", zlib.crc32(src) & 0xFFFFFFFF, zlib.crc32(tgt) & 0xFFFFFFFF)
    p += struct.pack("<I", zlib.crc32(bytes(p)) & 0xFFFFFFFF)
    return bytes(p), new


def main():
    ext = sys.argv[1]
    files, f = B.romfs_files(B.ROM)
    data = {}
    for mod in sorted(os.listdir(ext)):
        base = os.path.join(ext, mod)
        if not os.path.isdir(base):
            continue
        for folder, _, names in os.walk(base):
            for name in sorted(names):
                if name.startswith("."):
                    continue
                path = os.path.join(folder, name)
                rel = os.path.relpath(path, base)
                blob = open(path, "rb").read()
                if name.endswith(".cro"):
                    off, size = files["/cro/" + name]
                    f.seek(off)
                    src = f.read(size)
                    patch, new = bps_create(src, blob)
                    if M.bps_apply(src, patch) != blob:
                        raise SystemExit(f"{mod}/{name}: check failed")
                    print(f"{mod}/{name}: patch {len(patch)} bytes, {new} of them new")
                    rel, blob = rel + ".bps", patch
                elif rel not in ("exefs/code.ips", "refresh", "mod_name.txt", "widescreen.txt"):
                    raise SystemExit(f"unexpected file {mod}/{rel}: look at it before publishing")
                if rel == "mod_name.txt":
                    blob = NAMES[mod].encode()
                out = os.path.join(REL, "patches120", mod, rel)
                os.makedirs(os.path.dirname(out), exist_ok=True)
                open(out, "wb").write(blob)
                data[f"external/{mod}/{rel}"] = blob
    data["60/exefs/code.ips"] = open(os.path.join(REL, B.TID, "exefs", "code.ips"), "rb").read()
    for name in M.CROS:
        data[f"60/romfs/cro/{name}.bps"] = open(os.path.join(REL, "patches", "cro", name + ".bps"), "rb").read()
    packed = {k: base64.b64encode(gzip.compress(v, 9, mtime=0)).decode() for k, v in data.items()}
    page = open(os.path.join(HERE, "mod_maker_template.html"), encoding="utf-8").read()
    out = os.path.join(REL, "inazuma-mod-maker.html")
    open(out, "w", encoding="utf-8").write(page.replace("/*DATA*/{}", json.dumps(packed)))
    print("page", os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
