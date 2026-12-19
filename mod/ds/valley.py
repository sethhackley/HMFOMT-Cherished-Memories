"""Forget-Me-Not Valley's main road (Harvest Moon DS map 2, winter map 81), from the bridge at its east end, where
the road crosses the river and leaves the valley for the mountain trail (Seth chose the spot, 2026-12-18), west past
the houses, the well and the bar to the stairs at its west end.

The DS map is too big for one FoMT map (more than 1023 tiles and 15 palettes), so it is four places side by side
(PIECES), each a stretch of the DS map's columns; walking off one's side onto the road goes on in the next, on the
same row.

The art is Harvest Moon DS's own, copied whole: every 8x8 tile and palette as the DS game has them (both are 15-bit
colour, 16 colours a palette), read from Seth's HMDS ROM when the build runs. Nothing of the DS game is kept in the repo.
  - day colours: the map's day palettes; night: its night ones (FoMT does evening itself);
  - the colours are regrouped into FoMT's 15 palettes: each tile goes, as it is, into a palette that holds the
    colours it uses (its pixels renumbered to them), so the picture is the DS map's to the pixel;
  - layers 1 and 2's palettes 8-13 (the flower boxes, ...): the DS game's own, from ground.bin, as it loads them;
  - the trees: the map file's own tree palette, which is summer green (the DS game puts spring blossom and autumn
    leaves over it at run time; FoMT has one map for spring to fall), and snow in winter;
  - the river flows: the DS map's own water animation (8 frames of 4 tiles, in its animation section; the DS game
    shows tiles 956-959 as frame f's 4 tiles, a new frame every 16 frames), played by FoMT's own tile animation
    (places.s); the 4 tiles are the GBA map's tiles 0-3, and 4-7 for the second palette they are shown in (by the
    bridge).
Walls are made fresh from the DS map's attribute bytes (0 walkable, 1 bank, 3 solid, 4 by the lamp posts, 0x10 the
map's ways out, 2 / 0x12 doors, 0x20 doorsteps, 0x40 / 0x43 the well, 0x61 / 0x71 the river), in FoMT's own codes.
The doors stay shut and the DS map's other ways out (the stairs north at the west end, north at the east end, south
by the bar) are closed until what is behind them is built.
"""
import struct
from . import maps, places, trail

H = 72                                            # both DS maps' height
ROAD, VESTA = (2, 81), (8, 87)                    # DS maps (spring to fall, winter): the main road; across the bridge
PIECES = [(ROAD, 0, 64), (ROAD, 64, 106), (ROAD, 106, 136), (ROAD, 136, 192),  # each place: a DS map's columns,
          (VESTA, 0, 60), (VESTA, 60, 160)]                                       # west to east, side by side
ORDER = [3, 2, 1, 0, 4, 5]                        # the order they are made in (the east end of the road: 581, as before)
VALLEY = places.FIRST_PLACE + 1                   # 581, after the trail
LOCATION = {i: VALLEY + ORDER.index(i) for i in range(len(PIECES))}
ARRIVE = 2                                        # one arrives this many tiles in from a place's side
MIN_W = 30                                        # no place narrower than the screen (FoMT's own maps: 30 at least)
WATER = range(956, 960)                           # the DS maps' animated water tiles
WATER_DELAY = 16                                  # frames between water frames, as the DS game
SOLID, WATER_CODE = 1, 2
WALKABLE = (0, 4, 0x10, 0x20, 0x24)
RIVER = (0x61, 0x71)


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
    if kind == 1 and p in maps.GROUND: return maps.ground_palettes()[len(maps.GROUND) * time + p - maps.GROUND[0]]
    raw = s["pals"]; base = 2 * time * maps.PALSET
    i = base + (p - 2) * 16 if kind == 0 else base + maps.PALSET + (p - 1) * 16
    assert (2 <= p <= 16) if kind == 0 else (p >= 0), (kind, p)
    return list(struct.unpack_from("<16H", raw, 2 * i))


def values(d): return {b >> sh & 15 for b in d for sh in (0, 4)} - {0}


def renumber(d, to):
    """tile d (4bpp) with its pixel values v as to[v] (0 stays 0)"""
    f = lambda v: to[v] if v else 0
    return bytes(f(b & 15) | f(b >> 4) << 4 for b in d)


def convert(k, x0, x1):
    """(tiles, day palettes, night palettes, three layers of GBA tile words, water frames or None) of DS map k's
    columns x0..x1-1"""
    s = maps.sections(k); assert maps.size(s)[1] == H
    colours = {}
    def colour(kind, p):                         # (day, night) of each value of DS palette (kind, p)
        if (kind, p) not in colours: colours[kind, p] = list(zip(pal16(s, kind, p, maps.DAY), pal16(s, kind, p, maps.NIGHT)))
        return colours[kind, p]
    # what is shown: each tile (layer kind, DS tile, DS palette) and the colours it uses
    uses, water_pal = {}, set()
    for L in range(3):
        for y in range(H):
            for x in range(x0, x1):
                e = maps.entry(s, L, x, y); n, p = e & 1023, e >> 12
                if L == 0 and n in WATER: water_pal.add(p); continue
                d = tile_pixels(s, L, n)
                if values(d): uses[int(L > 0), n, p] = d
    frames = None
    need = {key: frozenset(colour(key[0], key[2])[v] for v in values(d)) for key, d in uses.items()}
    wps = sorted(water_pal)                      # the DS palettes the water is shown in
    if wps:
        raw = s["s4"][:8 * 4 * 32]                # the water's frames come first (map 8: the windmills' after them)
        used = set().union(*(values(raw[i:i + 32]) for i in range(0, len(raw), 32)))
        need["water"] = frozenset(colour(0, wp)[v] for wp in wps for v in used)
    # FoMT's palettes: each tile's colours in one of them, as few as can be (biggest first, where it adds fewest)
    def pack(order, best_fit):
        pals = []
        for c in order:
            if any(c <= set(q) for q in pals): continue
            fit = [q for q in pals if len(set(q) | c) <= 15]
            if not fit: pals.append(sorted(c)); continue
            q = min(fit, key=lambda q: len(c - set(q))) if best_fit else fit[0]; q += sorted(c - set(q))
        return pals
    sets = sorted(set(need.values()), key=lambda c: (-len(c), sorted(c)))
    orders = [sets, sorted(sets, key=lambda c: (-len(c), sorted(c, reverse=True))), sorted(sets, key=lambda c: -len(c) // 3)]
    pals = min((pack(o, f) for o in orders for f in (True, False)), key=len)
    assert len(pals) <= 15, (k, x0, len(pals))                                   # as FoMT's own maps 22, 25, 26, 34, 54
    def place(key, d, kind, p):                  # (GBA palette, renumbered tile)
        g = next(i for i, q in enumerate(pals) if need[key] <= set(q))
        to = {v: pals[g].index(colour(kind, p)[v]) + 1 for v in values(d)}
        return g + 1, renumber(d, to)
    tiles, tile_at, layers = [], {}, [[], [], []]
    if wps:                                      # 4 tiles a DS palette, each frame
        g = next(i for i, q in enumerate(pals) if need["water"] <= set(q)) + 1
        frames = b""
        for f in range(8):
            for wp in wps:
                to = {v: pals[g - 1].index(colour(0, wp)[v]) + 1 for v in used}
                frames += b"".join(renumber(raw[32 * (4 * f + i):32 * (4 * f + i + 1)], to) for i in range(4))
        tiles = [frames[32 * i:32 * i + 32] for i in range(4 * len(wps))]            # GBA tiles 0-7: frame 0
    for L in range(3):
        kind = int(L > 0)
        for y in range(H):
            for x in range(x0, x1):
                e = maps.entry(s, L, x, y); n, p = e & 1023, e >> 12
                if L == 0 and n in WATER: layers[L].append(4 * wps.index(p) + n - WATER[0] | e & 0xC00 | g << 12); continue
                if (kind, n, p) not in uses:                                         # nothing to see
                    if L: layers[L].append(0x3FF); continue
                    t, gp = bytes(32), 1
                else: gp, t = place((kind, n, p), uses[kind, n, p], kind, p)
                if t not in tile_at: tile_at[t] = len(tiles); tiles.append(t)
                layers[L].append(tile_at[t] | e & 0xC00 | gp << 12)
    assert len(tiles) < 0x3FF, len(tiles)
    day, night = [0] * 240, [0] * 240
    for g, q in enumerate(pals):
        for i, (dc, nc) in enumerate(q): day[16 * g + 1 + i], night[16 * g + 1 + i] = dc, nc
    img = b"".join(tiles) + bytes(32 * (1024 - len(tiles)))                         # tile 0x3FF: empty
    return img, struct.pack("<240H", *day), struct.pack("<240H", *night), layers, frames and (frames, 4 * len(wps))


def width(i): w = PIECES[i][2] - PIECES[i][1]; assert w >= MIN_W, (i, w); return w


def walkable(k, x, y):
    s = maps.sections(k); w = maps.size(s)[0]; return s["attr"][y * w + x] in WALKABLE


def crossing(i):
    """the rows on which the road goes on from piece i's east side into piece i + 1 (both places' sides and where one
    arrives walkable, and a tile round them: the player is bigger than a tile, and one put down against a wall is
    stuck there; Seth found it so on the hedge corner by the inn, 2026-12-18); the road's east end and Vesta's west
    end meet at the bridge"""
    (k, _), _, x1 = PIECES[i]; (k2, _), x0, _ = PIECES[i + 1]
    return [y for y in range(2, H - 2) if all(walkable(k, x, z) for x in range(x1 - ARRIVE - 2, x1) for z in (y - 1, y, y + 1))
            and all(walkable(k2, x, z) for x in range(x0, x0 + ARRIVE + 2) for z in (y - 1, y, y + 1))]


def to_trail_rows():
    """the rows on which the road leaves Vesta's east side (the DS game's way out to Mineral Town)"""
    (k, _), _, x1 = PIECES[-1]
    return [y for y in range(2, H - 2) if all(walkable(k, x, z) for x in range(x1 - ARRIVE - 2, x1) for z in (y - 1, y, y + 1))]


ON_ROAD_EAST = (8 * (width(len(PIECES) - 1) - 1 - ARRIVE), 8 * 13)   # where one arrives from the trail
trail.VALLEY_ENTRY = (LOCATION[len(PIECES) - 1], *ON_ROAD_EAST)


def terrain(i, script):
    """FoMT codes of piece i; script(kind, y): the step-on script of a way out ('west', 'east', 'trail')"""
    (k, kw), x0, x1 = PIECES[i]; s = maps.sections(k); w = maps.size(s)[0]; a = s["attr"]; out = []
    assert maps.sections(kw)["attr"] == a
    west = crossing(i - 1) if i > 0 else []
    east = crossing(i) if i < len(PIECES) - 1 else to_trail_rows()
    for y in range(H):
        for x in range(x0, x1):
            v = a[y * w + x]
            if x == x0 and y in west: out.append(script("west", y) << 2); continue
            if x == x1 - 1 and y in east: out.append(script("east" if i < len(PIECES) - 1 else "trail", y) << 2); continue
            edge = x in (x0, x1 - 1) or y in (0, H - 1)
            out.append(WATER_CODE if v in RIVER else SOLID if v not in WALKABLE or edge else 0)
    return out


def add_valley(rom, b):
    """b: places.Builder (after the trail's)"""
    scripts = {}
    def script(i, kind, y):
        if (i, kind, y) not in scripts:
            if kind == "trail": body = places.step(3, places.warp(trail.TRAIL, *trail.ON_TRAIL_WEST, 3))
            elif kind == "east":                    # on into the next place east, ARRIVE tiles in
                body = places.step(3, places.warp(LOCATION[i + 1], 8 * ARRIVE, 8 * y, 3))
            else:
                body = places.step(2, places.warp(LOCATION[i - 1], 8 * (width(i - 1) - 1 - ARRIVE), 8 * y, 2))
            scripts[i, kind, y] = b.script(body)
        return scripts[i, kind, y]
    for i in ORDER:
        seasons, x0, x1 = PIECES[i]
        codes, index = trail.codes_of(terrain(i, lambda kind, y: script(i, kind, y)))
        records, anims = [], []
        for k in seasons:
            img, day, night, layers, frames = convert(k, x0, x1)
            anims.append((0, *frames, WATER_DELAY) if frames else None)
            at = [b.space.put(places.pack(d)) for d in (img, day, night)]
            records.append(places.record(b.space, *at, layers, codes, index, x1 - x0, H, 0))
        assert b.place(*records, 0, anims) == LOCATION[i]                           # music: as the trail's for now


def preview(path, winter=False, night=False, pieces=None):
    """the places side by side as FoMT will draw them (python3 -c 'from ds import valley; valley.preview(...)' from mod/)"""
    from PIL import Image
    from mapdata import draw
    pieces = range(len(PIECES)) if pieces is None else pieces
    shots = []
    for i in pieces:
        img, day, nightpal, layers, _ = convert(PIECES[i][0][winter], *PIECES[i][1:])
        shots.append(draw(img, nightpal if night else day, layers, width(i), H))
    out = Image.new("RGB", (sum(s.width for s in shots), 8 * H)); x = 0
    for s in shots: out.paste(s, (x, 0)); x += s.width
    out.save(path)
