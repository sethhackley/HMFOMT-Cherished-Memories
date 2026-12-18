"""The opening flashback for a girl: the farmer as a little girl, and a boy who plays with her.

The flashback is 10 sepia pictures. Each has a scenery layer and a layer of people, 32x20 maps over one shared set of
tiles. This repaints the people, so the scenery is shared. Pixels are hex palette numbers: 1 dark .. f white."""
import pathlib, struct, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "fomt/tools/scripts"))
from decompress import unpack

TILES, MAPS, FREE, BLANK = 0x743058, 0xFB1E4, 880, 1023
MAP_SIZE = 32 * 20 * 2

# Heads, from the top of the hair. "." leaves the picture as it is.
FRONT = """
....666666....
..669bccb966..
.69bceeeecb96.
.6bceccccecb6.
69bccccccccb96
6bccb8cc8bccb6
6bca86cb68acb6
6bb85a86a58bb6
6ba5cccccc5ab6
6ab5f6ee6f5ba6
6ab5d4dd4d5ba6
6ab86effe68ba6
6ab956cc659ba6
69a68444486a96
.6a6......6a6.
..6........6..
"""
BACK = """
....666666....
..669bccb966..
.69bceeeecb96.
.6bceccccecb6.
69bccccccccb96
6bccccccccccb6
6bccbccccbccb6
6bcbccbccbccb6
6bcbcbccbcbcb6
6acbcbccbcbca6
6acb8cbbc8bca6
6abb8cb8cb8ba6
69ab8bb8ba8a96
698a68a86a8896
.686867868686.
...6..66..6...
"""
# looking right
SIDE = """
....666666...
..669bccb96..
.69bceeeccb6.
.6bceccccecb6
69bcccccccbb6
6bccccccb8cb6
6bccbcccb86c6
6bcbccbcb865a
6bcbccbc855cc
6bcbccba5ccec
6bccb68e9ef8c
6bcca5ceceed8
6bbca56c9bc8.
6abca6.......
69aba6.......
.69a96.......
..666........
"""
MIRRORED = "\n".join(r[::-1] for r in SIDE.split())
# chin on her hands, so the fringe is lower and the head shorter
SAD = "\n".join(FRONT.split()[k] for k in (0, 1, 2, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15))

# The boy: the game's village boy, standing, with lighter hair. Animation and where his top left corner goes.
BOY_FRONT, BOY_LEFT = 2232, 2234

# picture -> (x, y, width, height to wipe) and (x, y, art) to paint. "people" is the layer in front
def rows(x, y, art):
    return [(x + i, y + j, int(c, 16)) for j, r in enumerate(art.split()) for i, c in enumerate(r) if c != "."]

def side_wipe(x, y, mirror=False):  # the cap, its brim and its strap, around a SIDE head at x, y
    out = ([(x + i, y + j) for j in range(-2, 6) for i in range(-5, 17)] + [(x + i, y + j) for j in range(6, 10) for i in range(-5, 12)]
           + [(x + i, y + j) for j in range(10, 13) for i in range(-5, 5)])
    return [(2 * x + 11 - i, j) for i, j in out] if mirror else out

def box(x, y, w, h):
    return [(x + i, y + j) for j in range(h) for i in range(w)]

ARM = [(125, 69, 7), (126, 69, 9), (124, 70, 9), (125, 70, 15), (126, 70, 13), (127, 70, 9), (125, 71, 13), (126, 71, 12), (127, 71, 5)]
EDITS = {
    0: (box(121, 50, 14, 13), rows(121, 50, FRONT)),
    1: (box(113, 58, 14, 13), rows(113, 58, FRONT) + ARM),
    2: (side_wipe(126, 62, True), rows(126, 62, MIRRORED)),
    3: (box(113, 74, 14, 14), rows(113, 76, BACK)),
    4: (side_wipe(96, 56), rows(95, 56, SIDE)),
    5: (side_wipe(104, 65), rows(103, 65, SIDE)),
    6: (box(112, 66, 16, 11), rows(113, 67, SAD)),
    7: (side_wipe(112, 66) + box(134, 64, 22, 26), rows(111, 66, SIDE)),
    8: (box(121, 50, 14, 13), rows(121, 50, FRONT)),
    9: (box(121, 65, 14, 16) + box(114, 24, 24, 26), rows(121, 67, BACK)),
}

def grey(c):  # brightness of a GBA colour
    return .3 * (c & 31) + .59 * (c >> 5 & 31) + .11 * (c >> 10 & 31)

def boy(rom, pack, pal, anim, x, y):
    """One standing village boy as sepia pixels, with the top of his hair at y."""
    anims, frames, oam, tiles, pals, _, steps = pack
    first = struct.unpack("<HH", anims[anim])[1]
    n, o, _, t, _, p, _, _ = struct.unpack("<8H", frames[struct.unpack("<HH", steps[first])[0]])
    px = {}
    for a0, a1, a2, _ in reversed([struct.unpack("<4H", oam[o + i]) for i in range(n)]):
        w, h = {0: ((8, 8), (16, 16), (32, 32)), 1: ((16, 8), (32, 8), (32, 16)), 2: ((8, 16), (8, 32), (16, 32))}[a0 >> 14][a1 >> 14]
        oy, ox = (a0 & 255) - (a0 & 128) * 2, (a1 & 511) - (a1 & 256) * 2
        colors = struct.unpack("<16H", pals[p + (a2 >> 12)])
        for j in range(h):
            for i in range(w):
                fx, fy = (w - 1 - i if a1 & 0x1000 else i), (h - 1 - j if a1 & 0x2000 else j)
                b = tiles[t + (a2 & 1023) + fy // 8 * (w // 8) + fx // 8][fy % 8 * 4 + fx % 8 // 2]
                c = b >> 4 * (fx % 2) & 15
                if c: px[ox + i, oy + j] = min(range(1, 16), key=lambda k: abs(grey(pal[k]) - grey(colors[c])))
    left, top = min(i for i, _ in px), min(j for _, j in px)
    out = []
    for (i, j), c in px.items():
        i, j = i - left, j - top
        face = j >= 8 and (3 <= i <= 10 if anim == BOY_FRONT else i <= 4)
        if j <= 11 and not face: c = {1: 2, 3: 4, 6: 5, 9: 7}.get(c, c)
        out.append((x + i, y + j, c))
    return out

def build(rom, pack):
    """Returns (tiles, maps of the 10 people layers) for the girl's flashback."""
    tiles = [bytes(t) for t in (lambda b: [b[i:i + 32] for i in range(0, len(b), 32)])(bytes(unpack(rom, TILES)[0]))]
    pal = struct.unpack_from("<16H", rom, 0x747A14)
    assert len(tiles) == FREE
    index, maps = {t: i for i, t in reversed(list(enumerate(tiles)))}, []
    index[bytes(32)] = BLANK
    for pic in range(10):
        m = list(struct.unpack("<640H", bytes(unpack(rom, struct.unpack_from("<I", rom, MAPS + 8 * pic + 4)[0] - 0x08000000)[0])))
        wipe, paint = EDITS[pic]
        paint = list(paint)
        if pic == 7: paint += boy(rom, pack, pal, BOY_LEFT, 138, 67)
        if pic == 9: paint += boy(rom, pack, pal, BOY_FRONT, 119, 27)
        cells = {}
        for x, y, c in [(x, y, 0) for x, y in wipe] + paint:
            k = y // 8 * 32 + x // 8
            if k not in cells:
                e = m[k]; assert e >> 12 == 0, (pic, x, y)
                t = tiles[e & 1023] if e & 1023 != BLANK else bytes(32)
                cells[k] = [t[(7 - j if e & 0x800 else j) * 4 + (7 - i if e & 0x400 else i) // 2] >> 4 * ((7 - i if e & 0x400 else i) & 1) & 15
                            for j in range(8) for i in range(8)]
            cells[k][y % 8 * 8 + x % 8] = c
        for k, px in cells.items():
            t = bytes(px[i] | px[i + 1] << 4 for i in range(0, 64, 2))
            if t not in index:
                index[t] = len(tiles); tiles.append(t)
            m[k] = index[t]
        maps.append(struct.pack("<640H", *m))
    assert len(tiles) <= BLANK, len(tiles)
    return b"".join(tiles), maps
