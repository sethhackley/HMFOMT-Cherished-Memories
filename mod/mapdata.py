"""Maps of the game: unpacking its compressed data, packing ours, drawing a map to a picture."""
import struct

class Bits:
    def __init__(s, d, at): s.d, s.at, s.n, s.w = d, at, 0, 0
    def get(s, k):
        while s.n < k:
            s.w = s.w << 32 | struct.unpack_from("<I", s.d, s.at)[0]; s.at += 4; s.n += 32
        s.n -= k; v = s.w >> s.n; s.w &= (1 << s.n) - 1
        return v

def unpack(d, at):
    """The game's Unpack (0x080D102C)."""
    head = struct.unpack_from("<I", d, at)[0]; assert head & 0xFF == 0x70, hex(head)
    size = head >> 8; b = Bits(d, at + 4); kind = b.get(8); mode, huff, filt = kind & 7, kind >> 3 & 3, kind >> 5
    out = bytearray()
    if huff:
        n = 4 * huff; codes = {}; code = 0
        for length in range(1, 2 * n + 1):
            code <<= 1
            for _ in range(b.get(n)): codes[length, code] = b.get(n); code += 1
        def sym():
            c = l = 0
            while True:
                c = c << 1 | b.get(1); l += 1
                if (l, c) in codes: return codes[l, c]
        lit = sym if huff == 2 else lambda: sym() << 4 | sym()
    else: lit = lambda: b.get(8)
    def table(n):
        t, base = [], 1
        for _ in range(n): k = b.get(4) + 1; t.append((base, k)); base += 1 << k
        return t
    def copy(off, n):
        for _ in range(n): out.append(out[-off])
    def off(c): return t[c][0] + b.get(t[c][1])
    def varint(k):
        v = 0
        while True:
            v = v << k | b.get(k); more = v & 1; v >>= 1
            if not more: return v
    if mode == 4:
        while len(out) < size: out.append(lit())
    elif mode == 0:
        t = table(2)
        while len(out) < size:
            c = b.get(2)
            if c == 2:
                for _ in range(b.get(6) + 1): out.append(lit())
            elif c == 3: n = b.get(6) + 1; out.append(b.get(8)); copy(1, n)
            else: o = off(c); copy(o, b.get(6) + 3)
    elif mode == 1:
        t = table(4)
        while len(out) < size:
            if b.get(1): o = off(b.get(2)); copy(o, b.get(4) + 3)
            else: out.append(lit())
    elif mode == 2:
        t = table(7)
        while len(out) < size:
            if not b.get(1): out.append(lit()); continue
            c = b.get(3)
            if c < 7: o = off(c); copy(o, b.get(4) + 3); continue
            v = varint(4)
            if b.get(1): o = off(b.get(3)); copy(o, (v << 4 | b.get(4)) + 3)
            else:
                for _ in range(v + 1): out.append(lit())
    elif mode == 3:
        t = table(3)
        def two(): out.extend((lit(), lit()))
        while len(out) < size:
            if not b.get(1): two(); continue
            c = b.get(2)
            if c < 3: o = off(c); copy(2 * o, 2 * (b.get(3) + 2)); continue
            v = varint(3)
            if b.get(1): o = off(b.get(2)); copy(2 * o, 2 * ((v << 3 | b.get(3)) + 2))
            else:
                for _ in range(v + 1): two()
    else: raise ValueError(mode)
    del out[size:]
    if filt == 1:
        p = 0
        for i in range(0, size, 2):
            v = out[i] | out[i + 1] << 8
            a = (v >> 4) + p & 15; c = v + a & 15; e = (v >> 12) + c & 15; p = (v >> 8) + e & 15
            out[i] = a << 4 | c; out[i + 1] = e << 4 | p
    elif filt == 2:
        p = 0
        for i in range(size): p = out[i] = out[i] + p & 255
    elif filt == 3:
        p = 0
        for i in range(0, size, 2): p = p + (out[i] | out[i + 1] << 8) & 0xFFFF; out[i:i + 2] = struct.pack("<H", p)
    elif filt == 4:
        p = q = 0
        for i in range(0, size, 2): p = out[i] = out[i] + p & 255; q = out[i + 1] = out[i + 1] + q & 255
    return bytes(out)

def pack(data):
    """Stored without compression (kind 4)."""
    body = bytes([4]) + bytes(data); body += bytes(-len(body) % 4)
    return struct.pack("<I", 0x70 | len(data) << 8) + b"".join(body[i:i + 4][::-1] for i in range(0, len(body), 4))

TABLE = 0x105EDC

class Map:
    def __init__(s, rom, n):
        w = struct.unpack_from("<7I4xHHI", rom, TABLE + 40 * n); s.raw = w
        s.w, s.h = struct.unpack_from("<HH", rom, TABLE + 40 * n + 32)
        o = lambda p: p - 0x08000000
        s.img = unpack(rom, o(w[0])); s.pal = unpack(rom, o(w[1])); s.night = unpack(rom, o(w[2]))
        s.layers = [list(struct.unpack(f"<{s.w * s.h}H", unpack(rom, o(p))[:2 * s.w * s.h])) if p else [0x3FF] * (s.w * s.h) for p in w[3:6]]
        tm = struct.unpack_from("<I", rom, TABLE + 40 * n + 28)[0]
        if tm: s.terrain = [struct.unpack_from("<I", rom, o(w[6]) + 4 * rom[o(tm) + i])[0] for i in range(s.w * s.h)]

def colours(pal):
    return [tuple((c >> k & 31) * 255 // 31 for k in (0, 5, 10)) for c in struct.unpack(f"<{len(pal) // 2}H", pal)]

def draw(img, pal, layers, w, h, order=(0, 1, 2), base=16):
    """Layers of w*h tile entries to a picture. Layer 0 of a map is the ground."""
    from PIL import Image
    col = colours(pal); im = Image.new("RGB", (8 * w, 8 * h), (255, 0, 255)); px = im.load()
    for k in order:
        for i, e in enumerate(layers[k]):
            t = e & 0x3FF; p = e >> 12
            if t * 32 + 32 > len(img): continue
            for y in range(8):
                for x in range(8):
                    sx = 7 - x if e & 0x400 else x; sy = 7 - y if e & 0x800 else y
                    v = img[t * 32 + 4 * sy + sx // 2] >> 4 * (sx & 1) & 15
                    if v and 16 * p + v - base < len(col): px[i % w * 8 + x, i // w * 8 + y] = col[16 * p + v - base]
    return im
