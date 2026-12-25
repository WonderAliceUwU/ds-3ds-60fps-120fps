"""Zone data of the ROM (a/0/1/2): python zones.py [zone]. Events: furniture 0x14, npc 0x30, warp 0x18, trigger 0x18.
zone(i) -> dict(raw parts, n=(furn, npc, warp, trig), warps=[(dest zone, dest warp, ...raw)])."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import romfs
_g = {}
def garc(name):
    if name in _g: return _g[name]
    with open(romfs.ROM, "rb") as f:
        o, s = next((o, s) for n, o, s in romfs.files(f) if n == name); f.seek(o); d = f.read(s)
    assert d[:4] == b"CRAG"; hs, = struct.unpack_from("<I", d, 4); data, = struct.unpack_from("<I", d, 0x10)
    n, = struct.unpack_from("<H", d, hs + 8); fatb = hs + struct.unpack_from("<I", d, hs + 4)[0]; r = []
    for i in range(n):
        e, = struct.unpack_from("<I", d, hs + 12 + 4 * i); v, a, b, l = struct.unpack_from("<IIII", d, fatb + 12 + e)
        r.append(d[data + a:data + a + l])
    _g[name] = r; return r
def lz11(d):
    if d[:1] != b"\x11": return d
    n = d[1] | d[2] << 8 | d[3] << 16; o = bytearray(); i = 4
    while len(o) < n:
        fl = d[i]; i += 1
        for b in range(7, -1, -1):
            if len(o) >= n: break
            if not fl >> b & 1: o.append(d[i]); i += 1; continue
            k = d[i] >> 4
            if k == 0: l = ((d[i] & 15) << 4 | d[i + 1] >> 4) + 0x11; ds = (d[i + 1] & 15) << 8 | d[i + 2]; i += 3
            elif k == 1: l = ((d[i] & 15) << 12 | d[i + 1] << 4 | d[i + 2] >> 4) + 0x111; ds = (d[i + 2] & 15) << 8 | d[i + 3]; i += 4
            else: l = k + 1; ds = (d[i] & 15) << 8 | d[i + 1]; i += 2
            for _ in range(l): o.append(o[-ds - 1])
    return bytes(o)
def parts(z):
    n, = struct.unpack_from("<H", z, 2); o = struct.unpack_from(f"<{n + 1}I", z, 4); return [z[o[i]:o[i + 1]] for i in range(n)]
def zone(i):
    p = parts(lz11(garc("/a/0/1/2")[i])); e = p[1]; n = tuple(e[4:8]); w = 12 + n[0] * 0x14 + n[1] * 0x30
    return dict(parts=p, n=n, warps=[(w + 0x18 * k, *struct.unpack_from("<HH", e, w + 0x18 * k), e[w + 0x18 * k + 4:w + 0x18 * k + 0x18].hex()) for k in range(n[2])])
if __name__ == "__main__":
    G = garc("/a/0/1/2"); print(len(G), "files", lz11(G[0])[:4], [len(x) for x in parts(lz11(G[0]))])
    for i in ([int(sys.argv[1])] if len(sys.argv) > 1 else range(len(G))):
        try: z = zone(i); print(i, "furn/npc/warp/trig", z["n"], "->", [(w[1], w[2]) for w in z["warps"]][:10], "enc", len(z["parts"][3]) if len(z["parts"]) > 3 else "")
        except Exception as x: print(i, G[i][:4], len(G[i]), x)
