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
  - Vesta's windmills turn: their 8 frames of 71 tiles follow the water's in map 8's animation section, a new frame
    every 6, as the DS game;
  - Vesta's six plots carry her crops, as the DS game stamps them (crop_stamps): a map for spring, summer and fall.
Walls are made fresh from the DS map's attribute bytes (0 walkable, 1 bank, 3 solid, 4 by the lamp posts, 0x10 the
map's ways out, 2 / 0x12 doors, 0x20 doorsteps, 0x40 / 0x43 the well, 0x61 / 0x71 the river), in FoMT's own codes.
The doors stay shut and the DS map's other ways out (the stairs north at the west end, north at the east end, south
by the bar) are closed until what is behind them is built.
"""
import struct
from . import maps, places, trail

H = 72                                            # both DS maps' height
ROAD, VESTA = (2, 81), (8, 87)                    # DS maps (spring to fall, winter): the main road; across the bridge
CROPS = (8,)                                      # the DS maps with Vesta's crops
PIECES = [(ROAD, 0, 64), (ROAD, 64, 106), (ROAD, 106, 136), (ROAD, 136, 192),  # each place: a DS map's columns,
          (VESTA, 0, 58), (VESTA, 58, 160)]                                       # west to east, side by side
ORDER = [3, 2, 1, 0, 4, 5]                        # the order they are made in (the east end of the road: 581, as before)
VALLEY = places.FIRST_PLACE + 1                   # 581, after the trail
LOCATION = {i: VALLEY + ORDER.index(i) for i in range(len(PIECES))}
ARRIVE = 2                                        # one arrives this many tiles in from a place's side
MIN_W = 30                                        # no place narrower than the screen (FoMT's own maps: 30 at least)
WATER = range(956, 960)                           # the DS maps' animated water tiles
WATER_DELAY = 16                                  # frames between water frames, as the DS game
WINDMILLS = range(629, 700)                       # Vesta's windmills' animated tiles (layers 1 and 2)
WINDMILL_DELAY = 6
# Vesta's crops (Seth's wish, 2026-12-18): the DS game stamps a crop all over her six plots, from the map file's last
# section (s7: a count, then for each stamp its offset, and at it width, height and that many tile words), stamp 0, 1
# or 2 for spring, summer and fall (a turnip, corn, a green pepper; three stamps, three growing seasons); none in
# winter. Each stamp is 2 x 3 tiles: its top row on layer 2, the rest on layer 1, a stamp every 2 columns and every
# 2 rows (each one's top over the last row of the one above), as the running DS game shows it
CROP_PLOTS = [(x, y, 22, 9) for y in (45, 57) for x in (24, 48, 72)] + [(40, 5, 12, 13)]   # DS map 8's plots: column,
# row, width, height: the six big ones, and the square by the greenhouses (Seth found it missing, 2026-12-18; the
# running DS game shows its crops, as far as the camera goes: the fence keeps one out)
CROP_CELLS = {(x, y) for px, py, pw, ph in CROP_PLOTS for x in range(px, px + pw) for y in range(py, py + ph)}
# the crops are solid while they grow (Seth: one walked through them, 2026-12-18); the plots are open in winter
SPRING, SUMMER, FALL, WINTER = range(4)                                  # FoMT's seasons


def crop_stamps(s):
    """the map file's crop stamps: for each, (width, height, tile words row by row)"""
    d = s["s7"]; n = struct.unpack_from("<H", d, 0)[0]; out = []
    for i in range(n):
        o = struct.unpack_from("<H", d, 2 + 2 * i)[0]; w, h = d[o], d[o + 1]
        out.append((w, h, list(struct.unpack_from(f"<{w * h}H", d, o + 2))))
    return out


def stamped(s, season):
    """{(layer, x, y): tile words, bottom one first} the DS game lays over map s in a season. The DS game puts a
    stamp's top row on its upper layer, over the row below of the stamp above; FoMT's upper layer is drawn over the
    player (Seth saw the leaves over the player's head, 2026-12-18), so here both go on layer 1, under the player,
    one over the other (the stamps share one palette: as the DS screen shows them)"""
    if season is None or season == WINTER: return {}
    w, h, words = crop_stamps(s)[season]; assert (w, h) == (2, 3) and len({v >> 12 for v in words}) == 1
    assert not any(v & 0xC00 for v in words)
    out = {}
    for px, py, pw, ph in CROP_PLOTS:
        for y in range(py, py + ph - 2, 2):
            for x in range(px, px + pw - 1, 2):
                for r in range(h):
                    for c in range(w): out.setdefault((1, x + c, y + r), []).append(words[r * w + c])
    return {key: tuple(v) for key, v in out.items()}


SOLID, WATER_CODE = 1, 2
WALKABLE = (0, 4, 0x10, 0x20, 0x24)
RIVER = (0x61, 0x71)


def to4(d):
    """an 8bpp tile of values 0-15 (64 bytes) as 4bpp (32)"""
    return bytes(d[i] | d[i + 1] << 4 for i in range(0, 64, 2))


def animations(s):
    """the DS map's animated tiles, as the DS game plays them (checked in the running game, 2026-12-18), each
    (layer kind: 0 layer 0, 1 layers 1 and 2; the DS tiles; frames: for each, the tiles' 4bpp pixels; delay);
    all from the map's animation section (s4):
      - the water: tiles 956-959, 8 frames of 4 (4bpp), a new frame every 16;
      - the windmills (Vesta's): layers 1 and 2's tiles 629-699, 8 frames of 71 (8bpp) after the water's, every 6"""
    a, out = s["s4"], []
    if len(a) >= 1024:
        out.append((0, WATER, [[a[32 * (4 * f + i):32 * (4 * f + i + 1)] for i in range(4)] for f in range(8)], WATER_DELAY))
    if len(a) >= 1024 + 8 * len(WINDMILLS) * 64:
        m = len(WINDMILLS); b = a[1024:]
        out.append((1, WINDMILLS, [[to4(b[64 * (m * f + i):64 * (m * f + i + 1)]) for i in range(m)] for f in range(8)], WINDMILL_DELAY))
    return out


def tile_pixels(s, L, n):
    """16 x 4 bits of DS tile n on layer L, unflipped, as GBA 4bpp (32 bytes); an animated tile: its first frame"""
    for kind, ts, frames, _ in animations(s):
        if kind == int(L > 0) and n in ts: return frames[0][n - ts[0]]
    t = s["tiles"]
    if L == 0: return t[32 * n:32 * n + 32]
    return to4(t[0x8000 + 64 * n:0x8000 + 64 * n + 64])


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


def convert(k, x0, x1, season=None):
    """(tiles, day palettes, night palettes, three layers of GBA tile words, animations) of DS map k's columns
    x0..x1-1 (with Vesta's crops of a season, if given); animations: (first GBA tile, the frames' tiles one after the
    other, tiles a frame, delay), for places"""
    s = maps.sections(k); assert maps.size(s)[1] == H
    over = stamped(s, season) if k in CROPS else {}
    def entry(L, x, y):
        v = over.get((L, x, y))
        if v is None: return maps.entry(s, L, x, y)
        if len(v) == 1: return v[0]
        return v                                 # tiles one over the other: drawn as one (below)
    def pixels(L, e):                            # (tile key, 4bpp pixels) of a tile word, or of a stack of them
        if isinstance(e, tuple):
            d = bytearray(tile_pixels(s, L, e[0] & 1023))
            for w in e[1:]:
                for i, b in enumerate(tile_pixels(s, L, w & 1023)):
                    if b & 15: d[i] = d[i] & 0xF0 | b & 15
                    if b >> 4: d[i] = d[i] & 0x0F | b & 0xF0
            return tuple(w & 1023 for w in e), bytes(d)
        return e & 1023, tile_pixels(s, L, e & 1023)
    colours = {}
    def colour(kind, p):                         # (day, night) of each value of DS palette (kind, p)
        if (kind, p) not in colours: colours[kind, p] = list(zip(pal16(s, kind, p, maps.DAY), pal16(s, kind, p, maps.NIGHT)))
        return colours[kind, p]
    anims = animations(s)
    def anim_of(L, n): return next((j for j, (kind, ts, _, _) in enumerate(anims) if kind == int(L > 0) and n in ts), None)
    # what is shown: each tile (layer kind, DS tile, DS palette) and the colours it uses; animated tiles: the DS
    # palettes each animation is shown in
    uses, anim_pals = {}, [set() for _ in anims]
    for L in range(3):
        for y in range(H):
            for x in range(x0, x1):
                e = entry(L, x, y); w = e[-1] if isinstance(e, tuple) else e; p = w >> 12
                n, d = pixels(L, e)
                if L and n == 0: continue
                j = anim_of(L, n) if isinstance(n, int) else None
                if j is not None: anim_pals[j].add(p); continue
                if values(d): uses[int(L > 0), n, p] = d
    need = {key: frozenset(colour(key[0], key[2])[v] for v in values(d)) for key, d in uses.items()}
    anim_values = []
    for j, (kind, ts, frames, _) in enumerate(anims):
        used = set().union(*(values(d) for f in frames for d in f)); anim_values.append(used)
        if anim_pals[j]: need["anim", j] = frozenset(colour(kind, p)[v] for p in anim_pals[j] for v in used)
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
    gpal = lambda key: next(i for i, q in enumerate(pals) if need[key] <= set(q)) + 1
    def place(key, d, kind, p):                  # (GBA palette, renumbered tile)
        g = gpal(key); return g, renumber(d, {v: pals[g - 1].index(colour(kind, p)[v]) + 1 for v in values(d)})
    # the animations first: for each, its tiles once for each DS palette it is shown in, frame 0 in the image
    tiles, tile_at, layers, out, first = [], {}, [[], [], []], [], {}
    for j, (kind, ts, frames, delay) in enumerate(anims):
        ps = sorted(anim_pals[j])
        if not ps: continue
        g = gpal(("anim", j)); first[j] = (len(tiles), ps, g)
        data = b"".join(renumber(d, {v: pals[g - 1].index(colour(kind, p)[v]) + 1 for v in anim_values[j]})
                        for f in frames for p in ps for d in f)
        n = len(ts) * len(ps)
        out.append((len(tiles), data, n, delay)); tiles += [data[32 * i:32 * i + 32] for i in range(n)]
    for L in range(3):
        kind = int(L > 0)
        for y in range(H):
            for x in range(x0, x1):
                e = entry(L, x, y); w = e[-1] if isinstance(e, tuple) else e; p = w >> 12
                n = pixels(L, e)[0]; e = w & 0xFC00 if isinstance(e, tuple) else e
                if L and n == 0: layers[L].append(0x3FF); continue
                j = anim_of(L, n) if isinstance(n, int) else None
                if j is not None:
                    at, ps, g = first[j]; ts = anims[j][1]
                    layers[L].append(at + len(ts) * ps.index(p) + n - ts[0] | e & 0xC00 | g << 12); continue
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
    return img, struct.pack("<240H", *day), struct.pack("<240H", *night), layers, out


def width(i): w = PIECES[i][2] - PIECES[i][1]; assert w >= MIN_W, (i, w); return w


def walkable(k, x, y, crops=False):
    """crops: the crops are growing (spring to fall)"""
    if crops and k in CROPS and (x, y) in CROP_CELLS: return False
    s = maps.sections(k); w = maps.size(s)[0]; return s["attr"][y * w + x] in WALKABLE


def crossing(i, crops=False):
    """{row: (row one arrives on in piece i + 1, row one arrives on in piece i)}: the rows on which the road goes on
    from piece i's east side into piece i + 1, both ways (the road's east end and Vesta's west end meet at the
    bridge). A row is a way across where both sides are open on it; one arrives on it if there is open ground a
    tile round, else on the next row that has (the player is bigger than a tile, and one put down against a wall is
    stuck there: Seth found it so on the hedge corner by the inn; and between Vesta's plots, 3 rows wide, he could
    not get across on the outer two: 2026-12-18)"""
    (k, _), _, x1 = PIECES[i]; (k2, _), x0, _ = PIECES[i + 1]
    a, b = range(x1 - ARRIVE - 2, x1), range(x0, x0 + ARRIVE + 2)
    open_ = lambda k, xs, y: all(walkable(k, x, y, crops) for x in xs)
    safe = lambda k, xs, y: all(open_(k, xs, z) for z in (y - 1, y, y + 1))
    out = {}
    for y in range(2, H - 2):
        if not (open_(k, a, y) and open_(k2, b, y)): continue
        rb = next((z for z in (y, y - 1, y + 1) if 2 <= z < H - 2 and safe(k2, b, z)), None)
        ra = next((z for z in (y, y - 1, y + 1) if 2 <= z < H - 2 and safe(k, a, z)), None)
        if rb is not None and ra is not None: out[y] = (rb, ra)
    return out


def to_trail_rows():
    """the rows on which the road leaves Vesta's east side (the DS game's way out to Mineral Town)"""
    (k, _), _, x1 = PIECES[-1]
    return [y for y in range(2, H - 2) if all(walkable(k, x, z) for x in range(x1 - ARRIVE - 2, x1) for z in (y - 1, y, y + 1))]


ON_ROAD_EAST = (8 * (width(len(PIECES) - 1) - 1 - ARRIVE), 8 * 13)   # where one arrives from the trail
trail.VALLEY_ENTRY = (LOCATION[len(PIECES) - 1], *ON_ROAD_EAST)


def terrain(i, script, crops=False):
    """FoMT codes of piece i (crops: while the crops grow); script(kind, row): the step-on script of a way out ('west',
    'east': on to the next place, arriving on that row; 'trail')"""
    (k, kw), x0, x1 = PIECES[i]; s = maps.sections(k); w = maps.size(s)[0]; a = s["attr"]; out = []
    assert maps.sections(kw)["attr"] == a
    west = crossing(i - 1, crops) if i > 0 else {}
    east = crossing(i, crops) if i < len(PIECES) - 1 else {y: None for y in to_trail_rows()}
    for y in range(H):
        for x in range(x0, x1):
            v = a[y * w + x]
            if x == x0 and y in west: out.append(script("west", west[y][1]) << 2); continue
            if x == x1 - 1 and y in east:
                out.append((script("trail", None) if east[y] is None else script("east", east[y][0])) << 2); continue
            edge = x in (x0, x1 - 1) or y in (0, H - 1)
            out.append(WATER_CODE if v in RIVER else SOLID if not walkable(k, x, y, crops) or edge else 0)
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
        records, anims = [], []
        k, kw = seasons                          # with crops: a map for each season (spring, summer, fall), else one
        for k, season in ([(k, SPRING), (k, SUMMER), (k, FALL)] if k in CROPS else [(k, None)]) + [(kw, None)]:
            img, day, night, layers, frames = convert(k, x0, x1, season)
            codes, index = trail.codes_of(terrain(i, lambda kind, y: script(i, kind, y), season in (SPRING, SUMMER, FALL)))
            anims.append(tuple(frames))
            at = [b.space.put(places.pack(d)) for d in (img, day, night)]
            records.append(places.record(b.space, *at, layers, codes, index, x1 - x0, H, 0))
        assert b.place(records, 0, anims) == LOCATION[i]                            # music: as the trail's for now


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
