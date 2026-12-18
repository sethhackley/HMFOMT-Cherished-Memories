"""The stone shed and the stone fence, made of the game's own pictures: the farm's woodbin and golden lumber, in
the greys of the field's stones (palette 10, the same in every season)."""
import struct
from mapdata import Map
from basement_art import Picture, crops, piece, split

PALETTE, SHIFT = 10, 20                            # the shed stands 20 tiles right of the woodbin
BIN_X, BIN_Y, BIN_W, BIN_H = 84, 4, 6, 11
FENCE = range(757, 761)                            # tiles of the fence, on the farm and in the basement
light = lambda c: (split(c)[0] * 3 + split(c)[1] * 6 + split(c)[2]) / 10
# Tiles of the farm's maps (spring to fall, winter) which neither the map, nor the buildings drawn over it, nor the game use
FREE = ([193, 194, 195, 199, 205, 206, 207, 216, 217, 224, 234, 235, 236, 245, 246, 247, 255, 260, 283, 539, 684, 698, 710, 716, 740, *range(749, 757), *range(761, 766)],
        [194, 195, 196, 206, 207, 208, 217, 218, 222, 232, 233, 234, 243, 244, 245, 253, 258, 280, 403, 404, 418, 676, 677, 678, 679, 708, 714, 715, 716, 717, 731, 747, *range(761, 766)])

def grey(p, low, high, top=7):
    """The picture in colours 1-7, its brightness from low to high spread over 1-top."""
    o = Picture(p.w, p.h)
    o.px = [[None if c is None else min(top, max(1, 1 + round((top - 1) * (light(c) - low) / (high - low)))) for c in r] for r in p.px]
    return o

def bits(p, tx, ty):
    """One tile of a picture of colour numbers."""
    px = [p.px[8 * ty + y][8 * tx + x] or 0 for y in range(8) for x in range(8)]
    return bytes(a | b << 4 for a, b in zip(px[::2], px[1::2]))

GOLDEN_LOG = range(0x32D, 0x331)                   # golden lumber as it stands on the field
GREY = {16: 1, 20: 2, 24: 3, 27: 4, 28: 5, 31: 6}  # its brightness, and the stones' greys: 1 darkest, 7 white
def stone(tiles, colours):
    """Golden lumber's tiles in grey. The item's palette and the field's both have the stones' greys at 1-7."""
    to = [0] + [GREY[min(GREY, key=lambda g: abs(g - light(c)))] for c in colours[1:]]
    return bytes(to[b & 15] | to[b >> 4] << 4 for b in tiles)

SNOWY_LOG = 0x6D6C78                               # golden lumber on the winter field, its four tiles in a row
UNDER_SNOW = {8: 1, 14: 1, 9: 1, 11: 1, 12: 2, 10: 3, 13: 4}    # its golds in grey; the snow (4-7, 15) stays
def snowy_fence(rom):
    to = [UNDER_SNOW.get(c, c) for c in range(16)]; d = rom[SNOWY_LOG:SNOWY_LOG + 128]
    out = bytes(to[b & 15] | to[b >> 4] << 4 for b in d)
    return [out[32 * k:32 * k + 32] for k in range(4)]

def fence(rom):
    """16x16, as four tiles"""
    sheet, colours = crops(rom, 0); at = 32 * (GOLDEN_LOG[0] - 0x2FE)
    out = stone(sheet[at:at + 128], struct.unpack_from("<16H", colours, 32 * (PALETTE - 9)))
    return [out[32 * k:32 * k + 32] for k in range(4)]

def shed(m, snow):
    body, roof = (piece(m, k, BIN_X, BIN_Y, BIN_W, BIN_H) for k in (1, 2))
    for y in range(24): body.px[y] = [None] * body.w       # the farm's fence behind the woodbin
    high = 31 if snow else 40                               # the season's light makes the palest greys yellow
    return grey(body, 5, high), grey(roof, 5, high)

def tiles(rom, m, n):
    """The shed's tiles put into the map's picture; -> picture, and for layers 1 and 2 {(x, y): entry}"""
    img, free, known, out = bytearray(m.img), list(FREE[n]), {}, []
    def flip(d, h, v):
        rows = [d[i:i + 4] for i in range(0, 32, 4)]
        if h: rows = [bytes((b >> 4 | b << 4) & 255 for b in r[::-1]) for r in rows]
        return b"".join(rows[::-1] if v else rows)
    for p in shed(m, n == 1):
        layer = {}
        for y in range(BIN_H):
            for x in range(BIN_W):
                d = bits(p, x, y)
                if not any(d): continue
                for k, f in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
                    if flip(d, *f) in known: e = known[flip(d, *f)] | k << 10; break
                else: e = known[d] = free.pop(0); img[32 * e:32 * e + 32] = d
                layer[x, y] = e | PALETTE << 12
        out.append(layer)
    for t, d in zip(FENCE, snowy_fence(rom) if n == 1 else fence(rom)): img[32 * t:32 * t + 32] = d
    return bytes(img), out, len(known)

def farm(rom, n, shed_script, sign_script):
    """The farm's map n (0, or 1 in winter) with the shed and its sign: picture, layers, collision numbers, their meanings."""
    m = Map(rom, n); img, (body, roof), used = tiles(rom, m, n); at = lambda x, y: y * m.w + x
    for y in range(8, 16):                                  # the ground: sand at the door, shadows
        for x in range(81, 91): m.layers[0][at(x + SHIFT, y)] = m.layers[0][at(x, y)]
    for y in range(12, 15):                         # the sign
        for x in (82, 83):
            if m.layers[1][at(x, y)] & 0x3FF != 0x3FF: m.layers[1][at(x + SHIFT, y)] = m.layers[1][at(x, y)]
    for k, part in ((1, body), (2, roof)):
        for (x, y), e in part.items(): m.layers[k][at(BIN_X + SHIFT + x, BIN_Y + y)] = e
    meaning, numbers = struct.unpack_from("<I", rom, 0x105EDC + 40 * n + 24)[0] - 0x08000000, struct.unpack_from("<I", rom, 0x105EDC + 40 * n + 28)[0] - 0x08000000
    t = bytearray(rom[numbers:numbers + m.w * m.h]); count = max(t) + 1
    codes = list(struct.unpack_from(f"<{count}I", rom, meaning)) + [shed_script << 17 | 1, sign_script << 17 | 1]; assert len(codes) < 256
    old = {codes.index(156 << 17 | 1): count, codes.index(160 << 17 | 1): count + 1}
    for y in range(7, 15):
        for x in range(82, 91):
            c = t[at(x, y)]; t[at(x + SHIFT, y)] = old.get(c, c)
    return img, m.layers, bytes(t), codes, used
