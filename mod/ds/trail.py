"""The way to Forget-Me-Not Valley, step 1: both Huge Stones by the Kappa's lake are gone (west shore, and south by the path), and all five Large Stones on the hill,
so nobody needs a cursed, blessed or mythic hammer to reach the valley (Seth, 2026-12-18).

The mountain's stones and stumps are a list in the ROM (0x081043BC, 12 bytes each: type, location, x, y).
Entries 96-115 keep a hit count in the save. Entries 109 and 110 are the Huge Stones (type 20; Mother's Hill = 0;
264, 328 and 640, 664). Giving them a location no map has takes it out of the drawing, the walls and the hammer's reach, in old saves too.
"""
import struct

ROCKS = 0x1043BC
HUGE_STONES = {109: (264, 328), 110: (640, 664)}
# and all five Large Stones on the hill (type 19, a hammer of level 3: Seth, 2026-12-24, could not get by with iron tools):
# 98 in the strip along the west edge (only a tile's gap beside it), 97 by the way out to the trail, then (Seth's wish, the
# same day: one of them still stopped him) 96 on the hill's upper middle, 99 below, 100 by the path between the woods
LARGE_STONES = {96: (440, 176), 97: (64, 328), 98: (8, 488), 99: (376, 744), 100: (720, 440)}
NOWHERE = 0xFF


def remove_lake_stone(rom, place):
    for n, (x, y) in HUGE_STONES.items():
        at = ROCKS + 12 * n
        assert struct.unpack_from("<IIHH", rom, at) == (20, 0, x, y), n
        struct.pack_into("<I", rom, at + 4, NOWHERE)
    for n, (x, y) in LARGE_STONES.items():
        at = ROCKS + 12 * n
        assert struct.unpack_from("<IIHH", rom, at) == (19, 0, x, y), n
        struct.pack_into("<I", rom, at + 4, NOWHERE)


# --- the trail ---
import math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from . import places
from mapdata import Map

TRAIL = places.FIRST_PLACE                       # 580
HILL, HILL_WINTER = 14, 15                       # Mother's Hill's maps (location 0), the trail's source of tiles
W, H = 64, 40                                    # the trail, in 8x8 tiles
# The trail is Mother's Hill's own art, copied whole: its lower right corner (PIECE: the path's bend and the way out
# to the east), and above it the hill's diagonal stretch carried on to the west edge. That stretch repeats every two
# rows, shifted two tiles (rows 80 and 81), so it can be made as long as needed with no seam. Everything else is
# slope, from a patch of the hill's slope (FILL). Seams fall only between slope tiles.
PIECE = (93, 80, 57, 20)                         # source x, y, width, height: put at the trail's lower right
BAND = 10                                        # the repeated stretch: the path and its edges (row 80: x 93-102, row 81: 94-103)
FILL = (120, 78, 16, 10)                         # source x, y, width, height of plain slope


def source_of(x, y):
    """The place of Mother's Hill a tile of the trail comes from, and whether its trees' layers come too"""
    px, py, pw, ph = PIECE; ox, oy = W - pw, H - ph
    if x >= ox and y >= oy: return (x - ox + px, y - oy + py), True
    if y < oy:
        base = oy + (y - oy) % 2; sx = x - ox + px + (base - y)
        if px + base - oy <= sx < px + base - oy + BAND: return (sx, py + base - oy), False
    fx, fy, fw, fh = FILL
    return (fx + x % fw, fy + y % fh), False


def trail_maps(rom):
    """(spring-to-fall, winter): each (layers, terrain codes)"""
    hill, winter = Map(rom, HILL), Map(rom, HILL_WINTER)
    out = []
    for m in (hill, winter):
        layers = [[0x3FF] * (W * H) for _ in range(3)]; terrain = [0] * (W * H)
        for y in range(H):
            for x in range(W):
                (sx, sy), whole = source_of(x, y); s = sy * m.w + sx; i = y * W + x
                layers[0][i] = m.layers[0][s]
                if whole: layers[1][i], layers[2][i] = m.layers[1][s], m.layers[2][s]
                terrain[i] = hill.terrain[s] & 3
        out.append((layers, terrain))
    return hill, winter, out


# Between the hill and the trail: the hill's west edge behind where the stone stood, and the trail's east end.
# Facing: 0 down, 1 up, 2 left, 3 right.
HILL_EXIT = [(0, 43), (0, 44)]                   # tiles of the hill (solid there before)
TRAIL_EXIT = [(W - 1, y) for y in range(30, 38)]  # where the hill's own way out to the east was (its rows 90-97)
ON_TRAIL, ON_HILL = (8 * (W - 3), 8 * 34), (8 * 2 + 4, 8 * 43 + 8)
VALLEY_SIDE = 0                                  # the west edge: the way to the valley (rows VALLEY_ROWS), else closed
VALLEY_ROWS = (6, 13)                            # the path's rows at the west edge
ON_TRAIL_WEST = (8 * 3, 8 * 11)                  # where one arrives from the valley
VALLEY_ENTRY = None                              # (location, x, y) one arrives at from the trail: set by valley.py
# A signpost by the hill's way out: the hot spring's (2x2 in layer 1 at 103,64 on both hill maps), at SIGN_AT
SIGN_FROM, SIGN_AT = (103, 64), (3, 41)
SIGN_TEXT = r"Mountain Trail\r\nWest to\r\nForget-Me-Not Valley\x05"   # as the game writes its signs: a title, then a line


def add_trail(rom, b):
    """b: places.Builder. The trail's west edge is closed until a VALLEY_ENTRY is given (see valley.py)."""
    space = b.space
    to_trail, to_hill, sign = b.script(), b.script(), b.script()
    hill, winter, made = trail_maps(rom)
    trail = places.FIRST_PLACE + len(b.like); assert trail == TRAIL
    b.scripts[to_trail] = places.step(2, places.warp(TRAIL, *ON_TRAIL, 2))
    b.scripts[to_hill] = places.step(3, places.warp(0, *ON_HILL, 3))
    b.scripts[sign] = f'TalkOpen()\nProc024("{SIGN_TEXT}")\nTalkClose()\n'
    to_valley = b.script() if VALLEY_ENTRY else None
    if to_valley: b.scripts[to_valley] = places.step(2, places.warp(*VALLEY_ENTRY, 2))
    maps = []
    for (layers, terrain), m in zip(made, (hill, winter)):
        for x, y in TRAIL_EXIT: terrain[y * W + x] = to_hill << 2
        for y in range(H):
            i = y * W + VALLEY_SIDE
            if to_valley and VALLEY_ROWS[0] <= y <= VALLEY_ROWS[1] and not terrain[i] & 1: terrain[i] = to_valley << 2
            else: terrain[i] |= 1
        codes, index = codes_of(terrain)
        maps.append(places.record(space, *m.raw[:3], layers, codes, index, W, H, 0))
    for n in (HILL, HILL_WINTER):
        m = Map(rom, n); terrain = list(m.terrain); layers = [list(l) for l in m.layers]
        for x, y in HILL_EXIT:
            assert terrain[y * m.w + x] == 1; terrain[y * m.w + x] = to_trail << 2
        for dy in (0, 1):
            for dx in (0, 1):
                s, i = (SIGN_FROM[1] + dy) * m.w + SIGN_FROM[0] + dx, (SIGN_AT[1] + dy) * m.w + SIGN_AT[0] + dx
                assert layers[1][i] == layers[2][i] == 0x3FF
                layers[1][i] = m.layers[1][s]; terrain[i] = sign << 17 | 1
        codes, index = codes_of(terrain)
        b.change(n, places.record(space, *m.raw[:3], layers, codes, index, m.w, m.h, 0))
    b.place(maps, 0)                                                      # the trail's music: Mother's Hill's


def codes_of(terrain):
    """(codes, indexes) for a list of tile codes"""
    codes = sorted(set(terrain)); at = {c: i for i, c in enumerate(codes)}
    assert len(codes) < 256
    return codes, bytes(at[c] for c in terrain)


def preview(path):
    """Both seasons of the trail as one picture (python3 -c 'import ds.trail as t; t.preview(...)' from mod/)"""
    from PIL import Image
    from mapdata import draw
    rom = (pathlib.Path(__file__).resolve().parent.parent.parent / "fomt/baserom.gba").read_bytes()
    hill, winter, made = trail_maps(rom)
    im = Image.new("RGB", (W * 8, H * 16 + 8))
    for k, ((layers, _), m) in enumerate(zip(made, (hill, winter))):
        im.paste(draw(m.img, m.pal, layers, W, H).convert("RGB"), (0, k * (H * 8 + 8)))
    im.save(path)
