"""Harvest Moon DS's maps (map/map.bin): a header (size, then offsets), then sections - tiles (LZ77), palettes,
a tile map of three layers (LZ77), attributes (LZ77, a byte a tile), and more."""
import functools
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


# Changes to HMDS's maps: {map: ([(layer, x, y, tile word)], [(x, y, cell code)])}
# Kate's room (20; Seth, 2026-12-21: the south part of its stair railing should be as in Wally and Hugh's room, 18):
# HMDS's map has the railing's corner post but not its front, and has one step off the stairs below where the front
# goes. Here the front as in 18 (18's tiles 0x7a-0x7d, 0x9a, 0x9b, 0xba, 0xbb are 20's 0x22e-0x231, 0x24e, 0x24f,
# 0x26e, 0x26f; 18's right end is behind its tall plant, so the left half's tiles repeated there, its top row too: 18's top-row ends, 0x230 and 0x231, left the balusters under them cut off: Seth, 2026-12-22), and one steps off on row 12 as in 18, rows 13 and 14 under the railing solid
EDITS = {20: ([(1, x, 13, 0x3000 | t) for x, t in zip(range(27, 31), (0x22E, 0x22F) * 2)]
              + [(1, x, y, 0x3000 | t) for y, ts in ((14, (0x24E, 0x24F)), (15, (0x26E, 0x26F))) for x, t in zip(range(27, 31), ts * 2)],
              [(x, 12, 0x10) for x in range(27, 31)] + [(x, y, 3) for y in (13, 14) for x in range(27, 31)])}


MADE = {}                                        # {number, from 1000: sections}: maps put together from HMDS's (mine.py)


@functools.lru_cache(maxsize=None)              # read-only: callers copy before changing (render)
def sections(k):
    if k in MADE: return MADE[k]
    b, offs, h = raw(k)
    get = lambda o: (lz10(b, o) or (None,))[0]
    s = {"head": h, "tiles": get(h[1]), "pals": b[h[2]:h[3]], "map": get(h[3]), "attr": get(h[4]),
         "s4": b[h[5]:h[6]], "s6": b[h[8]:h[9]], "s7": b[h[9]:offs[k + 1]], "k": k}
    if k in EDITS:
        W, H = size(s); m, a = bytearray(s["map"]), bytearray(s["attr"])
        for L, x, y, w in EDITS[k][0]: struct.pack_into("<H", m, 2 * (L * W * H + y * W + x), w)
        for x, y, c in EDITS[k][1]: a[y * W + x] = c
        s["map"], s["attr"] = bytes(m), bytes(a)
    return s


def size(s):
    """(width, height) in 8x8 tiles: the header's first word is width | height << 8"""
    return s["head"][0] & 255, s["head"][0] >> 8 & 255


# Worked out against the running game (melonDS save states, 2026-12-18):
#  - the tile map is three layers of width x height entries, one after the other (entry: tile 0-9, h flip 10,
#    v flip 11, palette 12-15); the game shows layer 0 on BG1, layers 1 and 2 on BG0 and BG2;
#  - layer 0 is 4bpp: its tiles are bytes 0-0x8000 of the tile data (32 bytes a tile);
#  - layers 1 and 2 are 8bpp backgrounds with extended palettes: their tiles start at 0x8000, 64 bytes a tile,
#    one pixel a byte, values 0-15;
#  - the palettes are 8 sets of 240 colours, two a time of day (DAWN, DAY, EVENING, NIGHT). The even set is loaded
#    at normal palette 2 (layer 0's palette p is the set's palette p - 2); the odd set at extended palette 1
#    (layers 1 and 2's palette p is its palette p - 1). The game fills the rest at run time from ground.bin,
#    mapextra.bin and others, and swaps some tiles (seasonal trees, the road), so for exact colours render from a
#    save state taken on the map: render(k, state=...).
#  Seasons are separate maps (79-88 are 0-9 in winter).
DAWN, DAY, EVENING, NIGHT = range(4)
PALSET = 240


def colour(v):
    return ((v & 31) * 255 // 31, (v >> 5 & 31) * 255 // 31, (v >> 10 & 31) * 255 // 31)


def file_palettes(s, time=DAY):
    """(normal, extended): 16 palettes of 16 colours each, as the file gives them (None where the game fills it in)"""
    pal = s["pals"]; c = lambda i: colour(struct.unpack_from("<H", pal, 2 * i)[0])
    even, odd = 2 * time * PALSET, (2 * time + 1) * PALSET
    normal = [[c(even + (p - 2) * 16 + v) for v in range(16)] if 2 <= p < 17 else None for p in range(16)]
    ext = [[c(odd + (p - 1) * 16 + v) for v in range(16)] if 1 <= p < 16 else None for p in range(16)]
    return normal, ext


GROUND = range(8, 14)                       # layers 1 and 2's palettes 8-13: the game's, from ground.bin


def ground_palettes():
    """map/ground.bin's palettes: after its two LZ77 blocks, 6 a time of day (DAWN to NIGHT), each 16 colours (15-bit);
    the game loads time t's six at layers 1 and 2's palettes 8-13 (whatever the season; checked against the running game)"""
    b = nds.files()["map/ground.bin"]; o = 0
    for _ in range(2): o = (o + lz10(b, o)[1] + 3) & ~3
    return [list(struct.unpack_from("<16H", b, o + 32 * i)) for i in range(4 * len(GROUND))]


GPU, BANK_G = 0x1068FBC, 0x95020          # melonDS save state: the GPU section, and bank G (BG extended palettes)


def state_palettes_and_tiles(path):
    """(normal, extended, tiles) the game had loaded in a melonDS DS save state"""
    st = open(path, "rb").read(); g = GPU; vram = g + 0x1020
    assert st[g:g + 4] == b"GPUG", "not a melonDS state with the GPU where expected"
    pal = lambda o: [colour(v) for v in struct.unpack_from("<16H", st, o)]
    normal = [pal(g + 0x20 + 32 * p) for p in range(16)]
    ext = [pal(g + BANK_G + 512 * p) for p in range(16)]
    return normal, ext, st[vram + 0x8000:vram + 0x10000] + st[vram + 0x10000:vram + 0x1C000]


def pixels(s, L, e):
    """the 8x8 colour indexes (0 = clear) of map entry e on layer L, flips applied"""
    t = s["tiles"]; n, hf, vf = e & 1023, e >> 10 & 1, e >> 11 & 1
    if L == 0:
        d = t[32 * n:32 * n + 32]; rows = [[(d[y * 4 + x // 2] >> 4 * (x & 1)) & 15 for x in range(8)] for y in range(8)]
    else:
        d = t[0x8000 + 64 * n:0x8000 + 64 * n + 64]
        if len(d) < 64: return [[0] * 8 for _ in range(8)]
        rows = [list(d[8 * y:8 * y + 8]) for y in range(8)]
    if hf: rows = [r[::-1] for r in rows]
    if vf: rows = rows[::-1]
    return rows


def entry(s, L, x, y):
    W, H = size(s); return struct.unpack_from("<H", s["map"], 2 * (L * W * H + y * W + x))[0]


def render(k, time=DAY, layers=(0, 1, 2), state=None, box=None):
    """PIL image of map k (or the tiles box (x0, y0, x1, y1) of it), its layers drawn in the order given; with a
    save state taken on the map, its tiles and palettes are the game's own (exact), else the file's (some black)"""
    from PIL import Image
    s = dict(sections(k)); W, H = size(s)
    if state: normal, ext, s["tiles"] = state_palettes_and_tiles(state)
    else: normal, ext = file_palettes(s, time)
    x0, y0, x1, y1 = box or (0, 0, W, H)
    img = Image.new("RGB", ((x1 - x0) * 8, (y1 - y0) * 8)); px = img.load()
    for L in layers:
        pals = normal if L == 0 else ext
        for y in range(y0, y1):
            for x in range(x0, x1):
                e = entry(s, L, x, y); p = pals[e >> 12]
                if p is None: continue
                for j, row in enumerate(pixels(s, L, e)):
                    for i, v in enumerate(row):
                        if v: px[(x - x0) * 8 + i, (y - y0) * 8 + j] = p[v]
    return img
