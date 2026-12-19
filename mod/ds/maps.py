"""Harvest Moon DS's maps (map/map.bin): a header of offsets, then LZ77 sections - tiles (three 32 KB blocks, 4bpp),
palettes, a tile map of three layers, attributes, and more."""
import struct
from . import nds
from .lz import lz10


def raw(k):
    b = nds.files()["map/map.bin"]
    n = struct.unpack_from("<I", b, 0)[0] // 4
    offs = [struct.unpack_from("<I", b, 4 * i)[0] for i in range(n)] + [len(b)]
    h = struct.unpack_from("<10I", b, offs[k])
    return b, offs, h


def count():
    b = nds.files()["map/map.bin"]; return struct.unpack_from("<I", b, 0)[0] // 4


def sections(k):
    b, offs, h = raw(k)
    get = lambda o: (lz10(b, o) or (None,))[0]
    return {"head": h, "tiles": get(h[1]), "pals": b[h[2]:h[3]], "map": get(h[3]), "attr": get(h[4]),
            "s4": b[h[5]:h[6]], "s6": b[h[8]:h[9]], "s7": b[h[9]:offs[k + 1]]}


def colour(v):
    return ((v & 31) * 255 // 31, (v >> 5 & 31) * 255 // 31, (v >> 10 & 31) * 255 // 31)


def size(s):
    """(width, height) in 8x8 tiles: three layers, each with its own 32 KB block of tiles; the attributes are 1 byte a tile"""
    n = len(s["attr"])
    for w in (64, 32, 128, 96, 48):
        if n % w == 0 and len(s["map"]) == 6 * n: return w, n // w
    return None


PALSET = 240                    # 15 palettes: two sets a season (2 * season: the map's top half, + 1: the bottom half?)


def render(k, season=0, layers=(0, 1, 2), half=None):
    """PIL image of map k, its layers drawn in the order given"""
    from PIL import Image
    s = sections(k); t, pal, m = s["tiles"], s["pals"], s["map"]
    P = [colour(struct.unpack_from("<H", pal, 2 * i)[0]) for i in range(len(pal) // 2)]
    W, H = size(s); img = Image.new("RGB", (W * 8, H * 8))
    px = img.load(); half = H // 2 if half is None else half
    for L in layers:
        base = 0x8000 * L
        for i in range(W * H):
            e = struct.unpack_from("<H", m, 2 * (L * W * H + i))[0]
            n, hf, vf, p = e & 1023, e >> 10 & 1, e >> 11 & 1, e >> 12
            d = t[base + 32 * n:base + 32 * n + 32]
            if len(d) < 32: continue
            ox, oy = (i % W) * 8, (i // W) * 8
            ps = 2 * season + (i // W >= half)
            for y in range(8):
                for x in range(8):
                    v = d[y * 4 + x // 2]; v = (v >> 4) if x & 1 else v & 15
                    if v: px[ox + (7 - x if hf else x), oy + (7 - y if vf else y)] = P[(ps * PALSET + p * 16 + v) % len(P)]
    return img
