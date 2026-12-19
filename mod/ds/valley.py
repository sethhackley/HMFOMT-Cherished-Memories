"""Forget-Me-Not Valley, step 1: the east end of the valley's main road (Harvest Moon DS map 2, winter map 81), where
the road crosses the river on a wooden bridge and leaves the valley. The bridge leads onto the mountain trail
(Seth chose the spot, 2026-12-18).

The art is Harvest Moon DS's own, copied whole: every 8x8 tile and palette as the DS game has them (both are 15-bit
colour, 16 colours a palette), read from Seth's HMDS ROM when the build runs. Nothing of the DS game is kept in the repo.
  - day colours: the map's day palettes; night: its night ones (FoMT does evening itself);
  - the trees: the map file's own tree palette, which is summer green (the DS game puts spring blossom and autumn
    leaves over it at run time; FoMT has one map for spring to fall), and snow in winter;
  - the river flows: the DS map's own water animation (8 frames of 4 tiles, in its animation section; the DS game
    shows tiles 956-959 as frame f's 4 tiles, a new frame every 16 frames), played by FoMT's own tile animation
    (places.s); the 4 tiles are the GBA map's tiles 0-3.
Walls are made fresh from the DS map's attribute bytes (0 walkable, 1 bank, 3 solid, 4 by the lamp posts, 0x10 the
map's ways out, 0x61 / 0x71 the river), in FoMT's own codes. The other ways out of this end (the road on west,
north and south) are closed until more of the valley is built.
"""
import struct
from . import maps, places, trail

SOURCE, SOURCE_WINTER = 2, 81
X0 = 136                                          # the DS map's columns X0.. (east of the big house's fence)
W, H = 192 - X0, 72
VALLEY = places.FIRST_PLACE + 1                   # 581, after the trail
BRIDGE_EXIT = [(W - 1, y) for y in range(33, 39)]  # the bridge's east end (the DS map's way out, 0x10)
ON_BRIDGE = (8 * (W - 3), 8 * 36)                  # where one arrives from the trail
WATER = range(956, 960)                           # the DS map's animated water tiles
WATER_DELAY = 16                                  # frames between water frames, as the DS game
trail.VALLEY_ENTRY = (VALLEY, *ON_BRIDGE)

SOLID, WATER_CODE = 1, 2


def tile_pixels(s, L, n):
    """16 x 4 bits of DS tile n on layer L, unflipped, as GBA 4bpp (32 bytes)"""
    t = s["tiles"]
    if L == 0:
        if n in WATER:
            k = n - WATER[0]; return s["s4"][32 * k:32 * k + 32]                  # frame 0
        return t[32 * n:32 * n + 32]
    d = t[0x8000 + 64 * n:0x8000 + 64 * n + 64]
    return bytes(d[i] | d[i + 1] << 4 for i in range(0, 64, 2))


def pal16(s, kind, p, time):
    """the 16 colours (15-bit) of the DS palette (kind 0 normal: layer 0, 1 extended: layers 1, 2) number p"""
    raw = s["pals"]; base = 2 * time * maps.PALSET
    i = base + (p - 2) * 16 if kind == 0 else base + maps.PALSET + (p - 1) * 16
    assert (2 <= p <= 16) if kind == 0 else (p >= 0), (kind, p)
    return list(struct.unpack_from("<16H", raw, 2 * i))


def convert(k):
    """(tiles, day palettes, night palettes, three layers of GBA tile words) of DS map k's east end"""
    s = maps.sections(k); assert maps.size(s) == (192, 72)
    tiles, tile_at, pal_at, layers = [tile_pixels(s, 0, n) for n in WATER], {}, {}, [[], [], []]
    for L in range(3):
        kind = 0 if L == 0 else 1
        for y in range(H):
            for x in range(X0, X0 + W):
                e = maps.entry(s, L, x, y); n, p = e & 1023, e >> 12
                if L and n == 0: layers[L].append(0x3FF); continue
                if L == 0 and n in WATER: g = n - WATER[0]                                 # GBA tiles 0-3
                else:
                    d = tile_pixels(s, L, n)
                    if d not in tile_at: tile_at[d] = len(tiles); tiles.append(d)
                    g = tile_at[d]
                if (kind, p) not in pal_at: pal_at[kind, p] = len(pal_at) + 1          # GBA palettes from 1
                layers[L].append(g | e & 0xC00 | pal_at[kind, p] << 12)
    assert len(tiles) < 0x3FF and len(pal_at) <= 14, (len(tiles), len(pal_at))
    day, night = [0] * 240, [0] * 240
    for (kind, p), g in pal_at.items():
        day[16 * (g - 1):16 * g] = pal16(s, kind, p, maps.DAY); night[16 * (g - 1):16 * g] = pal16(s, kind, p, maps.NIGHT)
    img = b"".join(tiles) + bytes(32 * (1024 - len(tiles)))                         # tile 0x3FF: empty
    return img, struct.pack("<240H", *day), struct.pack("<240H", *night), layers


def terrain(to_trail):
    a = maps.sections(SOURCE)["attr"]; out = []
    for y in range(H):
        for x in range(X0, X0 + W):
            v = a[y * 192 + x]
            if (x - X0, y) in BRIDGE_EXIT: out.append(to_trail << 2); continue
            edge = x == X0 or y in (0, H - 1) or x == X0 + W - 1
            out.append(WATER_CODE if v in (0x61, 0x71) else SOLID if v in (1, 3) or edge else 0)
    assert maps.sections(SOURCE_WINTER)["attr"] == a
    return out


def add_valley(rom, b):
    """b: places.Builder (after the trail's)"""
    to_trail = b.script(places.step(3, places.warp(trail.TRAIL, *trail.ON_TRAIL_WEST, 3)))
    codes, index = trail.codes_of(terrain(to_trail))
    records, anims = [], []
    for k in (SOURCE, SOURCE_WINTER):
        s4 = maps.sections(k)["s4"]; assert len(s4) == 8 * 4 * 32
        anims.append((0, s4, 4, WATER_DELAY))
        img, day, night, layers = convert(k)
        at = [b.space.put(places.pack(d)) for d in (img, day, night)]
        records.append(places.record(b.space, *at, layers, codes, index, W, H, 0))
    assert b.place(*records, 0, anims) == VALLEY                                 # music: as the trail's for now


def preview(path, k=SOURCE, night=False):
    """the place as FoMT will draw it (python3 -c 'from ds import valley; valley.preview(...)' from mod/)"""
    from mapdata import draw
    img, day, nightpal, layers = convert(k)
    draw(img, nightpal if night else day, layers, W, H).save(path)
