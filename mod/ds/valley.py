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
The doors stay shut. The rest of the valley outdoors joins on where HMDS's own ways out meet (EAST, NORTH, below).
"""
import functools, struct
from . import maps, nds, places, trail

ROAD, VESTA, MANSION = (2, 81), (8, 87), (0, 79)  # DS maps (spring to fall, winter): the main road; across the bridge;
                                                  # Lumina's mansion (Romana's house), up the stairs north of the road
CROPS = (8,)                                      # the DS maps with Vesta's crops
PIECES = [(ROAD, 0, 64), (ROAD, 64, 106), (ROAD, 106, 136), (ROAD, 136, 192),  # each place: a DS map's columns (and
          (VESTA, 0, 160), (VESTA, 0, 160),                                       # rows); the road and Vesta's west to
          (MANSION, 0, 64, 0, 20), (MANSION, 0, 64, 20, 78), (MANSION, 0, 64, 20, 78)]   # east, side by side; the
# mansion's grounds top to bottom (its colours need two places: the house and garden; the fountain's courtyard with the
# way down from the gate at row 44)
# The rest of the valley outdoors (Seth's wish, 2026-12-19; HMDS's festivals are mostly on the beach): HMDS's maps 3
# (south of the road: Galen and Nina's, Daryl's lab, Gustafa's yurt, the ranch), 4 (the beach, south of it), 6 (south of
# Vesta's: Carter's dig site), 7 (north of Vesta's: the waterfall, Carter's tent, the mine) and 9 (west of 7: the big tree,
# north of the road's east end). How they meet is HMDS's own: their ways out (attribute 0x10) on facing edges, the same
# width (the road's south ones 76-85 and 158-166 and map 3's north ones; Vesta's south ones and map 6's north ones; Vesta's
# north 95-110 and map 7's south 31-46; map 7's west rows 15-19 and map 9's east ones; the road's north 180-186 and map 9's
# south 20-26; map 3's south 120-139 and the beach's open top, 24-43). Not here: map 1 (HMDS's farm: hers is FoMT's) and 5
# (an island the boat goes to); their doors stay shut, as the road's. Pieces as the road's (15 palettes, 1023 tiles; map 6
# in two, no wider than FoMT's widest map, 176).
D3, BEACH, D6, D7, D9 = (3, 82), (4, 83), (6, 85), (7, 86), (9, 88)
PIECES += [(D3, 0, 70), (D3, 70, 116), (D3, 116, 192),                         # 9-11
           (BEACH, 0, 64),                                                       # 12
           (D6, 0, 96), (D6, 96, 192),                                           # 13-14
           (D7, 0, 96), (D7, 0, 96),                                             # 15-16
           (D9, 0, 96)]                                                          # 17
FIRST_BATCH = 9                                   # pieces made before the mansion's rooms (their numbers stay as they were)
MANSION_ROOMS = 6                                 # mansion.ROOMS: the pieces after them come after their numbers
# Joined (Seth, 2026-12-23: fewer loads, the camera scrolls on instead): Vesta's two halves, the mansion's courtyard and
# its way down, the waterfall and the mine, each now one place (their colours squeezed into 15 palettes as REDUCE's: the
# previews showed no change to be seen). The second of each keeps its number and its place (so every place after it keeps
# its number), the same as the first, which nothing goes to: JOINED, {that piece: the one it is part of}
JOINED = {5: 4, 8: 7, 16: 15}
EAST_END = 4                                      # Vesta's: the trail east of it
EAST = [(0, 1), (1, 2), (2, 3), (3, 4),           # (piece, the piece east of it): on the same DS rows
        (9, 10), (10, 11), (13, 14), (17, 15)]
NORTH = [(0, 7, 0), (7, 6, 0),                    # (piece, the piece north of it, north's DS column - south's): the road's
         (10, 1, 0), (11, 3, 0), (12, 11, 96),    # stairs and the mansion's way down meet in the same DS columns (23-40)
         (13, 4, 0), (14, 4, 0), (4, 15, -64), (3, 17, -160)]
ORDER = [3, 2, 1, 0, 4, 5, 8, 7, 6] + list(range(FIRST_BATCH, len(PIECES)))   # the order they are made in (the east end of
                                                                                # the road: 581, as before)
STEPS = {}                                        # {piece: {(DS x, y): step-on script body}}: more ways out, set
                                                  # by what comes after (mansion.py: the mansion's front door)
MIN_H = 20                                        # nor lower (FoMT's own maps: 20 at least)
VALLEY = places.FIRST_PLACE + 1                   # 581, after the trail
LOCATION = {i: VALLEY + ORDER.index(i) + (MANSION_ROOMS if i >= FIRST_BATCH else 0) for i in range(len(PIECES))}
ARRIVE = 2                                        # one arrives this many tiles in from a place's side
# maps whose colours do not fit FoMT's 15 palettes as they are: once 15 are full, a tile whose colours none holds takes the
# one nearest them, each colour it lacks as its nearest there (dropping a bit of every colour instead speckled the yurt's
# floor; making the closest colours one did not bring it down)
REDUCE = {38, 8, 87, 0, 79}                      # Gustafa's yurt: 18 palettes as it is; Vesta's and the mansion's (JOINED)


def flipped(t, f):
    """a 4bpp tile mirrored: 0x400 left to right, 0x800 top to bottom, 0xC00 both"""
    rows = [[t[4 * r + c // 2] >> 4 * (c & 1) & 15 for c in range(8)] for r in range(8)]
    if f & 0x400: rows = [r[::-1] for r in rows]
    if f & 0x800: rows = rows[::-1]
    return bytes(r[c] | r[c + 1] << 4 for r in rows for c in range(0, 8, 2))


def fewer_tiles(tiles, layers, keep, most):
    """tiles from keep on (the animations' before them stay) merged two by two, the pairs with the fewest pixels unlike
    first, till there are most; layers' words pointed at what is left"""
    v = [int.from_bytes(t, "little") for t in tiles]; low = int("1" * 64, 16)       # each pixel's lowest bit
    unlike = lambda x: bin((x | x >> 1 | x >> 2 | x >> 3) & low).count("1")
    pairs = sorted((unlike(v[i] ^ v[j]), i, j) for i in range(keep, len(v)) for j in range(i + 1, len(v)))
    into = {}
    for _, i, j in pairs:
        if len(tiles) - len(into) <= most: break
        if i in into or j in into: continue
        into[j] = i
    def root(i):
        while i in into: i = into[i]
        return i
    kept = [i for i in range(len(tiles)) if i not in into]; new = {i: n for n, i in enumerate(kept)}
    word = lambda w: w if w & 0x3FF == 0x3FF else new[root(w & 0x3FF)] | w & 0xFC00
    return [tiles[i] for i in kept], [[word(w) for w in l] for l in layers]


def fewest_palettes(pals, sets, most):
    """pals (each of 15 colours at most, every colour set of sets within one) brought down to most: again and again the
    two whose colours, made one palette, cost the least (each set's colours as their nearest in it: Seth saw a bed and
    a dresser in the yurt discoloured when the sets past 15 palettes each took the nearest whole palette); a palette of
    more than 15 colours keeps those most used, each one let go as its nearest kept"""
    def squeeze(cs):
        cs = set(cs); use = {c: sum(c in t for t in sets) for c in cs}
        while len(cs) > 15:                      # of the two closest, the one less used goes
            a, b = min(((a, b) for a in cs for b in cs if a < b), key=lambda p: colour_distance(*p))
            cs.discard(min((a, b), key=lambda c: (use[c], c)))
        return sorted(cs)
    def cost(q, c): return sum(min(colour_distance(x, y) for x in q) for y in c)
    groups = [[t for t in sets if t <= set(q)] for q in pals]       # each set in the first palette holding it
    seen = set()
    for g in groups: g[:] = [t for t in g if t not in seen]; seen |= set(g)
    groups = [g for g in groups if g]; pals = [squeeze(set().union(*g)) for g in groups]
    while len(pals) > most:
        best = None
        for i in range(len(pals)):
            for j in range(i + 1, len(pals)):
                q = squeeze(set(pals[i]) | set(pals[j])); e = sum(cost(q, c) for c in groups[i] + groups[j])
                if best is None or e < best[0]: best = e, i, j, q
        _, i, j, q = best; groups[i] += groups.pop(j); pals.pop(j); pals[i] = q
    return [list(q) for q in pals]


def colour_distance(a, b):
    """two (day, night) colours apart, by their RGB"""
    rgb = lambda c: (c & 31, c >> 5 & 31, c >> 10 & 31)
    return sum((p - q) ** 2 for x, y in zip(a, b) for p, q in zip(rgb(x), rgb(y)))
PACK_TRIES = 3000                                 # orders tried when a place's colours are hard to fit
MIN_W = 30                                        # no place narrower than the screen (FoMT's own maps: 30 at least)
WATER = range(956, 960)                           # the DS maps' animated water tiles
POND = range(952, 956)                            # the ponds' (maps 3 and 9: animations())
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
# The mansion's fountain spray (Seth: only the basin's water moved, 2026-12-18): the DS game swaps layer 2's tile
# words there, a 6 x 6 block at column 29, row 27, between four of the map file's stamps (s7: 8, 9, 6, 7, a new one
# every 8 frames; seen in the running game). FoMT's animations change tiles, not tile words, so here each of the
# block's cells gets a tile of its own and those tiles play the stamps' frames (cells that show the same words in every
# frame share one: the waterfall's)
# The waterfall (map 7; 2026-12-19, seen in the running game: a new frame every 4): layer 2's columns 3-20, rows 0-24,
# two 9-wide stamps side by side; each 4 rows are stamp 8 + f's first 3 (rows 1-3) under stamp f (row 0, and the 4th
# row of stamp 8 + f is stamp f's), f = 0-7
SPRAY = {k: ([(29, 27, (8, 9, 6, 7))], 4, 8) for k in (0, 79)}
SPRAY.update({k: ([(x, y, tuple(range(8, 16))) for x in (3, 12) for y in range(1, 21, 4)] +
                  [(x, y, tuple(range(8))) for x in (3, 12) for y in range(0, 25, 4)], 8, 4) for k in (7, 86)})


def height(k): return maps.size(maps.sections(k))[1]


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
    top = 0
    if season == FALL:                           # FoMT's eggplant (below): 4 rows, its foot where the stamp's is
        h, top, words = 4, -1, [n | EGGPLANT_P << 12 for n in EGGPLANT_TILES]
    out = {}
    for px, py, pw, ph in CROP_PLOTS:
        for y in range(py + top, py + top + ph - 2, 2):
            for x in range(px, px + pw - 1, 2):
                for r in range(h):
                    for c in range(w):
                        if words[r * w + c] and y + r >= py: out.setdefault((1, x + c, y + r), []).append(words[r * w + c])
    return {key: tuple(v) for key, v in out.items()}


SOLID, WATER_CODE = 1, 2
WALKABLE = (0, 4, 0x10, 0x20, 0x24, 0x08, 0x18)  # 0x08: the beach's sand (0x18: its way out north; 0x0B, its rocks' edge, solid)
RIVER = (0x61, 0x71, 0x63, 0x90, 0x91)           # 0x63: the sea; 0x90, 0x91: map 9's river (0x81 by it: a bank)


def to4(d):
    """an 8bpp tile of values 0-15 (64 bytes) as 4bpp (32)"""
    return bytes(d[i] | d[i + 1] << 4 for i in range(0, 64, 2))


def animations(s):
    """the DS map's animated tiles, as the DS game plays them (checked in the running game, 2026-12-18), each
    (layer kind: 0 layer 0, 1 layers 1 and 2; the DS tiles; frames: for each, the tiles' 4bpp pixels; delay);
    all from the map's animation section (s4):
      - the water: tiles 956-959, 8 frames of 4 (4bpp), a new frame every 16 (the mansion's fountain: 4 frames);
      - the windmills (Vesta's): layers 1 and 2's tiles 629-699, 8 frames of 71 (8bpp) after the water's, every 6;
      - the ponds (maps 3 and 9: the pond by the lab, the spring by the big tree; Seth, 2026-12-22: still): tiles 952-955,
        4 frames of 4 after the water's (their first the same as the water's), every 16 as the fountain's 4"""
    a, out = s["s4"], []
    nw = 8 if len(a) >= 1024 else len(a) // 128
    if nw:
        out.append((0, WATER, [[a[32 * (4 * f + i):32 * (4 * f + i + 1)] for i in range(4)] for f in range(nw)], WATER_DELAY))
    if len(a) == 1536:
        out.append((0, POND, [[a[1024 + 32 * (4 * f + i):1024 + 32 * (4 * f + i + 1)] for i in range(4)] for f in range(4)], WATER_DELAY))
    if len(a) >= 1024 + 8 * len(WINDMILLS) * 64:
        m = len(WINDMILLS); b = a[1024:]
        out.append((1, WINDMILLS, [[to4(b[64 * (m * f + i):64 * (m * f + i + 1)]) for i in range(m)] for f in range(8)], WINDMILL_DELAY))
    return out


@functools.lru_cache(None)
def animations_once(s4):
    """animations() of a map with this section, to look at only (tile_pixels asks for every tile: most of the build's time)"""
    return animations({"s4": s4})


def tile_pixels(s, L, n):
    """16 x 4 bits of DS tile n on layer L, unflipped, as GBA 4bpp (32 bytes); an animated tile: its first frame"""
    for kind, ts, frames, _ in animations_once(s["s4"]):
        if kind == int(L > 0) and n in ts: return frames[0][n - ts[0]]
    t = s["tiles"]
    if L == 0: return t[32 * n:32 * n + 32]
    return to4(t[0x8000 + 64 * n:0x8000 + 64 * n + 64])


# Vesta's eggplants (Seth saw them yellow at the Harvest Festival, 2026-12-21; then, purpled, still strange: "Why not use
# FoMT Grown Eggplant Sprites"): the map's fall stamp is an eggplant drawn in ground palette 13, whose colours are yellow
# (in every ground.bin set and in the map's own palettes: nothing in HMDS's files makes it purple). So in fall each stamp
# is FoMT's own ripe eggplant instead, as its farm draws it: two of the farm's fall crop table's entries (2x2 tiles each),
# 25 (its leaves and green top) over 26 (the fruit; Seth saw 26 alone as purple circles with no tops), from the farm's
# fall crop tiles (basement_art.crops), in the fall crop palette 14; 4 rows, its foot on the stamp's last row, its top
# over the fruit of the one above (as the DS stamps, and as FoMT's own field). They go into map 8's tiles at numbers it does not use, in a palette of
# their own, 14 (map 8's tiles use none of 8-15). By night their colours shift as HMDS's night palette shifts ground
# palette 13's (channel by channel, fitted on its 15 colours), halfway to that palette's night grey of the same brightness.
FOMT_FALL_CROPS, EGGPLANT_ENTRIES = 0x698B80, (25, 26)   # the farm's fall crop table (4 tile words an entry); its ripe eggplant
EGGPLANT_P, EGGPLANT_TILES = 14, tuple(range(1012, 1020))


@functools.lru_cache(maxsize=None)
def fomt_rom():
    import pathlib
    return (pathlib.Path(__file__).resolve().parent.parent.parent / "fomt/baserom.gba").read_bytes()


@functools.lru_cache(maxsize=None)
def fomt_eggplant():
    """(8 tiles as DS 8bpp, 2 a row, top left first; FoMT's 16 colours)"""
    import pathlib, sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    import basement_art
    rom = (pathlib.Path(__file__).resolve().parent.parent.parent / "fomt/baserom.gba").read_bytes()
    tiles, pals = basement_art.crops(rom, FALL)
    words = [w for e in EGGPLANT_ENTRIES for w in struct.unpack_from("<4H", rom, FOMT_FALL_CROPS + 8 * e)]
    assert len({w >> 12 for w in words}) == 1 and not any(w & 0xC00 for w in words), words
    out = []
    for w in words:
        d = tiles[32 * ((w & 0x3FF) - 0x2FE):][:32]
        out.append(bytes(v for b in d for v in (b & 15, b >> 4)))
    pal = list(struct.unpack_from("<16H", pals, 32 * ((words[0] >> 12) - 9)))
    return out, pal


def with_eggplants(s):
    """map 8's sections with FoMT's eggplant in its tiles"""
    t = bytearray(s["tiles"])
    for n, d in zip(EGGPLANT_TILES, fomt_eggplant()[0]):
        assert not any(t[0x8000 + 64 * n:0x8000 + 64 * n + 64]); t[0x8000 + 64 * n:0x8000 + 64 * n + 64] = d
    return {**s, "tiles": bytes(t)}


def eggplants(s, time):
    pal = fomt_eggplant()[1]
    if time == maps.DAY: return [0] + pal[1:]
    day, now = pal16(s, 1, 13, maps.DAY), pal16(s, 1, 13, time)
    out = [0]
    for c in pal[1:]:
        new, lum = 0, ((c & 31) * 3 + (c >> 5 & 31) * 6 + (c >> 10 & 31)) / 10
        grey = min(range(1, 16), key=lambda i: abs(((day[i] & 31) * 3 + (day[i] >> 5 & 31) * 6 + (day[i] >> 10 & 31)) / 10 - lum))
        for sh in (0, 5, 10):
            xs, ys = [d >> sh & 31 for d in day[1:]], [n >> sh & 31 for n in now[1:]]
            mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
            vx = sum((x - mx) ** 2 for x in xs)
            a = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / vx if vx else 1
            fit = max(0, min(31, my + a * ((c >> sh & 31) - mx)))
            new |= round((fit + (now[grey] >> sh & 31)) / 2) << sh
        out.append(new)
    return out


def pal16(s, kind, p, time):
    """the 16 colours (15-bit) of the DS palette (kind 0 normal: layer 0, 1 extended: layers 1, 2) number p"""
    if kind == 1 and p == EGGPLANT_P and s["k"] in CROPS: return eggplants(s, time)
    raw = s["pals"]
    if len(raw) == 4 * maps.PALSET:              # indoors: one set, whatever the time (checked on the mansion's hall)
        time = 0; indoors = True
    else: indoors = False
    base = 2 * time * maps.PALSET
    own = lambda: list(struct.unpack_from("<16H", raw, 2 * (base + maps.PALSET + (p - 1) * 16)))
    # the ground's palettes, but for an 8 of the map's own (the mansion's fountain: checked in the running game on
    # maps 0, 2 and 8, by day and at night)
    if kind == 1 and p in maps.GROUND and not indoors and not (p == maps.GROUND[0] and any(own())):
        return maps.ground_palettes()[len(maps.GROUND) * time + p - maps.GROUND[0]]
    i = base + (p - 2) * 16 if kind == 0 else base + maps.PALSET + (p - 1) * 16
    assert (2 <= p <= 16) if kind == 0 else (p >= 0), (kind, p)
    out = list(struct.unpack_from("<16H", raw, 2 * i))
    # the rock piles by the waterfall and the big tree (maps 7 and 9, layers 1-2 palette 15): the spring-to-fall map
    # leaves their palette empty (the game loads it at run time: ground.bin's, grey by day), the winter map has it
    # map 9's rock by the waterfall cave (Seth, 2026-12-22: black): neither 9 nor its winter map 88 has the palette, so
    # map 7's winter map's (the same rock: 9's tiles are 7's), in every season
    if kind == 1 and not any(out[1:]) and s["k"] in (7, 9, 88): return pal16(maps.sections(86), kind, p, time)
    return out


# The trees (2026-12-18): map/mapextra.bin's first block is 12 palettes, 6 colour sets by day then the same 6 by
# night; the running DS game puts a set in colours 1-7 of each palette that has set 4 (green leaves) in the map file:
# set 3, cherry blossom, in spring (checked on the mansion and the road, by day and at night); set 4 in summer (as
# the map file); set 5, red and yellow leaves, in fall (not seen in the running game: the season could not be
# changed there)
TREE_SETS = {0: 3, 1: 4, 2: 5}                    # FoMT season: colour set
GREEN = 4


def tree_sets():
    b = nds.files()["map/mapextra.bin"]; o = struct.unpack_from("<I", b, 0)[0]
    return [list(struct.unpack_from("<16H", b, o + 32 * i)) for i in range(12)]


def seasonal(day, night, season):
    """a palette's (day, night) colours in a season: tree leaves in the season's colours"""
    if season not in TREE_SETS: return day, night
    sets = tree_sets()
    if day[1:8] != sets[GREEN][1:8] or night[1:8] != sets[GREEN + 6][1:8]: return day, night
    v = TREE_SETS[season]
    return day[:1] + sets[v][1:8] + day[8:], night[:1] + sets[v + 6][1:8] + night[8:]


def has_trees(k):
    s = maps.sections(k); out = False
    for kind, ps in ((0, range(2, 16)), (1, range(16))):
        for p in ps:
            if seasonal(pal16(s, kind, p, maps.DAY), pal16(s, kind, p, maps.NIGHT), 0)[0] != pal16(s, kind, p, maps.DAY): out = True
    return out


def values(d): return {b >> sh & 15 for b in d for sh in (0, 4)} - {0}


def renumber(d, to):
    """tile d (4bpp) with its pixel values v as to[v] (0 stays 0)"""
    f = lambda v: to[v] if v else 0
    return bytes(f(b & 15) | f(b >> 4) << 4 for b in d)


# FoMT's upper layer is drawn over the player, and FoMT's player is taller than HMDS's: standing just south of something
# (a lamp's post, a flower box) her head reaches up into the last rows of its upper-layer tiles, which then cover it (Seth
# saw the lamps and flowers through her head, 2026-12-19). So an upper-layer tile her head can reach from the open ground
# just south of what it stands on is drawn under her (on layer 1, over what is there), the rest stays over her.
REACH = 3                                         # rows above her feet her head reaches (32 pixels tall)


# Trees (Seth saw her head go into the pines south of Vesta's, 2026-12-20): standing beside a trunk she is as near as its
# foot, but her head reaches into the foliage's last rows beside it, which covered it. So a tree's foliage in the REACH
# rows above its trunk's foot is drawn under her too; and so that from behind the tree she is not drawn over that, the
# open ground under those rows (tight behind the trunk) is closed: one walks behind a tree a little further back.
TREE_SPAN = 4                                     # columns either side of a trunk its crown reaches
TREE_TALL = 14                                    # rows above its foot a tree's crown reaches
# The beach's (maps 4 and 83) only "trees" are its two parasols: their canopies are overhead, so they stay over her
# wherever she is, and she walks under them (Seth saw her drawn over their lower halves, 2026-12-21)
OVERHEAD = (4, 83)


@functools.lru_cache(maxsize=None)
def trees(k):
    """(the upper-layer tiles to draw under the player, the cells closed, the tiles of trees' crowns) of DS map k (the
    walls: its spring-to-fall map's). A trunk: a solid run at most 2 wide under an upper-layer tile; its foot: the lowest
    row of the solid below it, as long as that is at most 3 wide (a trunk can lean: map 3's big trees; a fence is wider);
    or, for a trunk with no top of its own (against a hedge), a solid run at most 2 wide with open ground under it and an
    upper-layer tile over it, at most REACH rows up the solid.
    Its crown: the upper-layer tiles joined to its top, TREE_SPAN columns either side, TREE_TALL rows up. Where crowns
    overlap a tile is the crown of the tree in front (its foot further south: Seth saw her over the top of a tree whose
    crown was another's lower part, 2026-12-21); drawn under her are the crowns' tiles in the REACH rows above their own
    tree's foot."""
    s = maps.sections(k); W, H = maps.size(s)
    base = maps.sections(k - 79 if 79 <= k < 1000 else k)["attr"]
    up = lambda x, y: 0 <= x < W and 0 <= y < H and maps.entry(s, 2, x, y) & 1023
    solid = lambda x, y: not (0 <= x < W and 0 <= y < H) or base[y * W + x] not in WALKABLE
    def run(x, y):                               # the solid run through (x, y), at most 4 either side
        l, r = x, x
        while solid(l - 1, y) and x - l < 4: l -= 1
        while solid(r + 1, y) and r - x < 4: r += 1
        return l, r
    feet = {}                                    # foot: (the column of the trunk's top, the row over its top)
    for y in range(1, H):                        # down each trunk from its top (a trunk can lean: map 3's big trees)
        for x in range(W):
            if not (solid(x, y) and up(x, y - 1)) or solid(x, y - 1): continue
            l, r = run(x, y)
            if r - l >= 2: continue                                          # not a trunk's top
            f = y
            while f + 1 < H:
                below = [c for c in range(l - 1, r + 2) if solid(c, f + 1)]
                if not below: break
                nl, nr = run(below[0], f + 1)
                if nr - nl >= 3: break
                l, r, f = nl, nr, f + 1
            feet[x, f] = (x, y - 1)
    for f in range(H - 1):                       # and up from its foot (a trunk against a hedge has no top of its own)
        for x in range(W):
            l, r = run(x, f)
            if not solid(x, f) or r - l >= 2 or any(solid(c, f + 1) for c in range(l, r + 1)): continue
            top = next((y for y in range(f - 1, f - 1 - REACH, -1) if any(up(c, y) for c in range(l, r + 1))), None)
            if top is None or not all(solid(c, y) for c in range(l, r + 1) for y in range(top + 1, f)): continue
            if not any((c, f) in feet for c in range(l - 1, r + 2)): feet[x, f] = (x, top)
    owner = {}                                   # crown tile: the foot of the tree in front that has it
    for (_, f), (x, top) in sorted(feet.items()):
        crown, todo = set(), [(c, top) for c in range(x - 1, x + 2)]
        while todo:
            c = todo.pop(); cx, cy = c
            if c in crown or not up(cx, cy) or abs(cx - x) > TREE_SPAN or cy < f - TREE_TALL or cy >= f: continue
            crown.add(c); todo += [(cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)]
        for c in crown:
            if owner.get(c, -1) < f: owner[c] = f
    if k in OVERHEAD: return frozenset(), frozenset(), frozenset(owner)            # all over her, none closed
    lower = {(x, y) for (x, y), f in owner.items() if y >= f - REACH}
    closed = {c for c in lower if not solid(*c)}
    return frozenset(lower), frozenset(closed), frozenset(owner)


def lowered(k, x, y, crops=False):
    """whether DS map k's upper-layer tile at (x, y) goes under the player: a tree's crown as trees() says; else something
    solid starts within REACH rows below it, and the open ground just south of that is
    within REACH rows of it"""
    lower, _, crowns = trees(k)
    if (x, y) in crowns: return (x, y) in lower   # a tree's: as trees() says
    H = height(k); r = y + 1
    while r < H and r <= y + REACH and walkable(k, x, r, crops): r += 1
    if r > y + REACH or r >= H: return False                      # nothing solid under it near enough
    while r < H and not walkable(k, x, r, crops): r += 1
    return r < H and r - y <= REACH


def convert(k, x0, x1, season=None, y0=0, y1=None):
    """(tiles, day palettes, night palettes, three layers of GBA tile words, animations) of DS map k's columns
    x0..x1-1 (with Vesta's crops of a season, if given); animations: (first GBA tile, the frames' tiles one after the
    other, tiles a frame, delay), for places"""
    s = maps.sections(k); y1 = height(k) if y1 is None else y1
    if k in CROPS and season == FALL: s = with_eggplants(s)
    over = stamped(s, season) if k in CROPS else {}
    def raw(L, x, y):
        v = over.get((L, x, y))
        if v is None: return maps.entry(s, L, x, y)
        if len(v) == 1: return v[0]
        return v                                 # tiles one over the other: drawn as one (below)
    crops = bool(over)
    def plain(e): return isinstance(e, int) and e & 1023
    under = {}                                   # {(x, y): (layer 1's word or 0, layer 2's)}: upper tiles put under the player
    for y in range(y0, y1):
        for x in range(x0, x1):
            e1, e2 = raw(1, x, y), raw(2, x, y)
            if plain(e2) and (e1 == 0 or plain(e1) or not e1 & 1023) and isinstance(e1, int) and lowered(k, x, y, crops):
                under[x, y] = (e1 if e1 & 1023 else 0, e2)
    def entry(L, x, y):
        if (x, y) in under:
            e1, e2 = under[x, y]
            if L == 2: return 0
            if L == 1 and not e1: return e2      # nothing under it: the tile itself, a layer down
        return raw(L, x, y)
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
        if (kind, p) not in colours: colours[kind, p] = list(zip(*seasonal(pal16(s, kind, p, maps.DAY), pal16(s, kind, p, maps.NIGHT), season)))
        return colours[kind, p]
    anims = animations(s)
    spray = {}                                   # {(x, y): the cell's tile word in each frame}
    if k in SPRAY:
        placed, _, _ = SPRAY[k]; st = crop_stamps(s)
        for sx, sy, order in placed:             # later ones over earlier ones
            for r in range(st[order[0]][1]):
                for c in range(st[order[0]][0]):
                    spray[sx + c, sy + r] = [st[v][2][r * st[v][0] + c] for v in order]
        spray = {xy: tuple(f) for xy, f in spray.items() if any(f) and x0 <= xy[0] < x1 and y0 <= xy[1] < y1}
    def anim_of(L, n): return next((j for j, (kind, ts, _, _) in enumerate(anims) if kind == int(L > 0) and n in ts), None)
    under = {xy: v for xy, v in under.items() if xy not in spray and all(anim_of(1, w & 1023) is None for w in v if w)}
    merged = {xy: v for xy, v in under.items() if v[0]}                   # both: one tile, made in colours (below)
    # what is shown: each tile (layer kind, DS tile, DS palette) and the colours it uses; animated tiles: the DS
    # palettes each animation is shown in
    uses, anim_pals = {}, [set() for _ in anims]
    for L in range(3):
        for y in range(y0, y1):
            for x in range(x0, x1):
                if L == 2 and (x, y) in spray: continue
                e = entry(L, x, y); w = e[-1] if isinstance(e, tuple) else e; p = w >> 12
                if e == 0: continue                  # nothing (map 3's ground under its tower and tanks: what is over it hides it)
                n, d = pixels(L, e)
                if L and n == 0: continue
                j = anim_of(L, n) if isinstance(n, int) else None
                if j is not None: anim_pals[j].add(p); continue
                if values(d): uses[int(L > 0), n, p] = d
    def unflipped_(w):
        d = tile_pixels(s, 1, w & 1023); px = [[d[4 * r + c // 2] >> 4 * (c & 1) & 15 for c in range(8)] for r in range(8)]
        if w & 0x400: px = [row[::-1] for row in px]
        if w & 0x800: px = px[::-1]
        return [v for row in px for v in row]
    merged_px = {}                               # {(x, y): 64 colours (None: clear)}: layer 2's over layer 1's
    for xy, (w1, w2) in merged.items():
        a, b = unflipped_(w1), unflipped_(w2)
        merged_px[xy] = [colour(1, w2 >> 12)[q] if q else colour(1, w1 >> 12)[v] if v else None for v, q in zip(a, b)]
    need = {key: frozenset(colour(key[0], key[2])[v] for v in values(d)) for key, d in uses.items()}
    for xy, px in merged_px.items(): need["merged", xy] = frozenset(c for c in px if c is not None)
    anim_values = []
    for j, (kind, ts, frames, _) in enumerate(anims):
        used = set().union(*(values(d) for f in frames for d in f)); anim_values.append(used)
        if anim_pals[j]: need["anim", j] = frozenset(colour(kind, p)[v] for p in anim_pals[j] for v in used)
    def unflipped(w):                            # 4bpp pixels of a layer 1-2 tile word, its flips applied
        d = tile_pixels(s, 1, w & 1023); px = [[d[4 * r + c // 2] >> 4 * (c & 1) & 15 for c in range(8)] for r in range(8)]
        if w & 0x400: px = [row[::-1] for row in px]
        if w & 0x800: px = px[::-1]
        return bytes(px[r][c] | px[r][c + 1] << 4 for r in range(8) for c in range(0, 8, 2))
    if spray:
        need["spray"] = frozenset(colour(1, w >> 12)[v] for f in spray.values() for w in f if w & 1023
                                  for v in values(unflipped(w)))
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
    if len(pals) > 15:                           # dense: try other orders (seeded, so every build packs the same)
        import random
        rnd = random.Random(k * 1000 + x0 * 7 + y0); top = [c for c in sets if not any(c < d for d in sets)]
        for _ in range(PACK_TRIES):
            o = top[:]; rnd.shuffle(o); o.sort(key=lambda c: -len(c) // rnd.choice((1, 2, 3, 15)))
            p2 = pack(o, rnd.random() < 0.7)
            if len(p2) < len(pals): pals = p2
            if len(pals) <= 15: break
    from . import patches                        # the places with the valley's yellow patches keep 2 palettes for the debris
    debris = patches.reserves(k); most = patches.PAL0 - 1 if debris else 15
    if len(pals) > most and (k in REDUCE or debris): pals = fewest_palettes(pals, sets, most)
    assert len(pals) <= 15, (k, x0, len(pals))                                   # as FoMT's own maps 22, 25, 26, 34, 54
    def near(q, c): return min(range(len(q)), key=lambda i: colour_distance(q[i], c))
    def gpal(key):
        exact = next((i for i, q in enumerate(pals) if need[key] <= set(q)), None)
        if exact is not None: return exact + 1
        return min(range(len(pals)), key=lambda i: sum(colour_distance(pals[i][near(pals[i], c)], c) for c in need[key])) + 1
    class Pal(list):                             # .index(): the colour's place, or its nearest's (REDUCE)
        def index(self, c): return list.index(self, c) if c in self else near(self, c)
    pals = [Pal(q) for q in pals]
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
    cells = sorted(set(spray.values()))          # the frames' words of each tile (cells showing the same share it)
    if cells:
        g = gpal("spray"); first["spray"] = (len(tiles), g)
        def frame_tile(w):
            if not w & 1023: return bytes(32)
            d = unflipped(w); return renumber(d, {v: pals[g - 1].index(colour(1, w >> 12)[v]) + 1 for v in values(d)})
        data = b"".join(frame_tile(seq[f]) for f in range(SPRAY[k][1]) for seq in cells)
        out.append((len(tiles), data, len(cells), SPRAY[k][2])); tiles += [data[32 * i:32 * i + 32] for i in range(len(cells))]
    for L in range(3):
        kind = int(L > 0)
        for y in range(y0, y1):
            for x in range(x0, x1):
                if L == 2 and (x, y) in spray:
                    at, g = first["spray"]; layers[L].append(at + cells.index(spray[x, y]) | g << 12); continue
                if L == 1 and (x, y) in merged_px:
                    g = gpal(("merged", (x, y))); px = merged_px[x, y]
                    v = [0 if c is None else pals[g - 1].index(c) + 1 for c in px]
                    t = bytes(v[i] | v[i + 1] << 4 for i in range(0, 64, 2))
                    if t not in tile_at: tile_at[t] = len(tiles); tiles.append(t)
                    layers[L].append(tile_at[t] | g << 12); continue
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
                flip = 0
                if t not in tile_at and k in REDUCE:     # a flipped one already there: that one, flipped back (FoMT's bits 10, 11)
                    flip = next((f for f in (0x400, 0x800, 0xC00) if flipped(t, f) in tile_at), 0)
                    t = flipped(t, flip) if flip else t
                if t not in tile_at: tile_at[t] = len(tiles); tiles.append(t)
                layers[L].append(tile_at[t] | (e & 0xC00) ^ flip | gp << 12)
    room = patches.TILE0 if debris else 0x3FE     # tiles one may use
    if len(tiles) > room and (k in REDUCE or debris):    # too many: the most alike two plain tiles made one, till they fit
        tiles, layers = fewer_tiles(tiles, layers, len(out) and out[-1][0] + out[-1][2], room)
    assert len(tiles) <= room, len(tiles)
    day, night = [0] * 240, [0] * 240
    for g, q in enumerate(pals):
        for i, (dc, nc) in enumerate(q): day[16 * g + 1 + i], night[16 * g + 1 + i] = dc, nc
    if debris:                                   # the farm's debris: its tiles and its two palettes (by night as the place's)
        art, dpals = patches.debris_art(fomt_rom(), k in patches.WINTER)
        dark = patches.night_of([c for q in pals for c in q])
        tiles = tiles + [bytes(32)] * (patches.TILE0 - len(tiles)) + [art[32 * n:32 * n + 32] for n in range(patches.FOMT_TILES)]
        for j, q in enumerate(dpals):
            g = patches.PAL0 - 1 + j
            for c in range(1, 16): day[16 * g + c], night[16 * g + c] = q[c], dark(q[c])
    img = b"".join(tiles) + bytes(32 * (1024 - len(tiles)))                         # tile 0x3FF: empty
    return img, struct.pack("<240H", *day), struct.pack("<240H", *night), layers, out


def piece(i):
    """(DS maps, x0, x1, y0, y1) of piece i"""
    p = PIECES[i]; return p if len(p) == 5 else (*p, 0, height(p[0][0]))


def width(i): w = PIECES[i][2] - PIECES[i][1]; assert w >= MIN_W, (i, w); return w


def tall(i): _, _, _, y0, y1 = piece(i); assert y1 - y0 >= MIN_H, (i, y1 - y0); return y1 - y0


def walkable(k, x, y, crops=False):
    """crops: the crops are growing (spring to fall)"""
    if crops and k in CROPS and (x, y) in CROP_CELLS: return False
    if (x, y) in trees(k)[1]: return False        # tight behind a tree's trunk
    s = maps.sections(k); w = maps.size(s)[0]; return s["attr"][y * w + x] in WALKABLE


def crossing(i, j, crops=False):
    """{row: (row one arrives on in piece j, row one arrives on in piece i)}: the rows on which the way goes on
    from piece i's east side into piece j (east of it), both ways (the road's east end and Vesta's west end meet at the
    bridge). A row is a way across where both sides are open on it (the last ARRIVE + 2 columns: so the tile beside
    where one arrives is open too); one arrives on it if the row above is open too, else on the next row that is
    (FoMT's player reaches into the row above, and one put down against a wall is stuck there: Seth found it so
    on the hedge corner by the inn; between Vesta's plots he could not get across on the outer rows, and not on
    the 2-row paths above and below them: 2026-12-18; on such a path one arrives on the lower row)"""
    (k, _), _, x1, _, H = piece(i); (k2, _), x0, _, _, H2 = piece(j); assert H2 == H
    a, b = range(x1 - ARRIVE - 2, x1), range(x0, x0 + ARRIVE + 2)
    open_ = lambda k, xs, y: all(walkable(k, x, y, crops) for x in xs)
    safe = lambda k, xs, y: open_(k, xs, y) and open_(k, xs, y - 1)   # FoMT's player reaches up into the row above
    out = {}
    for y in range(2, H - 2):
        if not (open_(k, a, y) and open_(k2, b, y)): continue
        rb = next((z for z in (y, y - 1, y + 1) if 2 <= z < H - 2 and safe(k2, b, z)), None)
        ra = next((z for z in (y, y - 1, y + 1) if 2 <= z < H - 2 and safe(k, a, z)), None)
        if rb is not None and ra is not None: out[y] = (rb, ra)
    if (i, j) == (17, 15): out.update({y: out[16] for y in (17, 18, 19)})     # (the rock pile by the big tree keeps these rows shut: it can go, rocks.py)
    return out


def passage(south, north, dx=0, crops=False):
    """{column: (column one arrives on in the north piece, column one arrives on in the south one)}: the south piece's
    DS columns on which one goes from its top edge up into the north piece's bottom, both ways (as crossing, on its
    side); dx: the north piece's DS column for a south one's, less it (different DS maps)"""
    (k, _), sx0, sx1, sy0, _ = piece(south); (k2, _), nx0, nx1, _, ny1 = piece(north)
    a, b = range(sy0, sy0 + ARRIVE + 2), range(ny1 - ARRIVE - 2, ny1)
    open_ = lambda k, x, ys: all(walkable(k, x, y, crops) for y in ys)
    safe = lambda k, x, ys: open_(k, x, ys) and open_(k, x - 1, ys) and open_(k, x + 1, ys)
    out = {}
    for x in range(max(sx0, nx0 - dx) + 2, min(sx1, nx1 - dx) - 2):
        if not (open_(k, x, a) and open_(k2, x + dx, b)): continue
        cn = next((z for z in (x + dx, x + dx - 1, x + dx + 1) if safe(k2, z, b)), None)
        cs = next((z for z in (x, x - 1, x + 1) if safe(k, z, a)), None)
        if cn is not None and cs is not None: out[x] = (cn, cs)
    return out


def to_trail_rows():
    """the rows on which the road leaves Vesta's east side (the DS game's way out to Mineral Town)"""
    (k, _), _, x1, _, H = piece(EAST_END)
    return [y for y in range(2, H - 2) if all(walkable(k, x, z) for x in range(x1 - ARRIVE - 2, x1) for z in (y - 1, y, y + 1))]


ON_ROAD_EAST = (8 * (width(EAST_END) - 1 - ARRIVE), 8 * 13)   # where one arrives from the trail
trail.VALLEY_ENTRY = (LOCATION[EAST_END], *ON_ROAD_EAST)


def terrain(i, script, crops=False):
    """FoMT codes of piece i (crops: while the crops grow); script(kind, where): the step-on script of a way out
    ('west', 'east': on to the next place, arriving on that row; 'north', 'south': on that DS column; 'trail')"""
    (k, kw), x0, x1, y0, y1 = piece(i); s = maps.sections(k); w = maps.size(s)[0]; a = s["attr"]; out = []
    assert maps.sections(kw)["attr"] == a
    west, east, north, south = {}, {}, {}, {}    # {row or column on this piece's edge: (the piece one goes on to, where in it)}
    for p, q in EAST:
        if q == i: west.update({y: (p, ra) for y, (rb, ra) in crossing(p, i, crops).items()})
        if p == i: east.update({y: (q, rb) for y, (rb, ra) in crossing(i, q, crops).items()})
    if i == EAST_END: east = {y: None for y in to_trail_rows()}
    for p, q, dx in NORTH:
        if p == i: north.update({x: (q, cn) for x, (cn, cs) in passage(i, q, dx, crops).items()})
        if q == i: south.update({x + dx: (p, cs) for x, (cn, cs) in passage(p, i, dx, crops).items()})
    shore = press_shore(i, k, a, w, crops)
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = a[y * w + x]
            if x == x0 and y in west: out.append(script("west", west[y]) << 2); continue
            if x == x1 - 1 and y in east:
                out.append((script("trail", None) if east[y] is None else script("east", east[y])) << 2); continue
            if (x, y) in STEPS.get(i, {}): out.append(script("step", (x, y)) << 2); continue
            if y == y0 and x in north: out.append(script("north", north[x]) << 2); continue
            if y == y1 - 1 and x in south: out.append(script("south", south[x]) << 2); continue
            edge = x in (x0, x1 - 1) or y in (y0, y1 - 1)
            press = [name for (a, b, c, d), name in PRESS_WATER.get(i, []) if a <= x < b and c <= y < d]
            if v == 0x42 and i in ROCKS: out.append(script("rocks", None) << 17 | SOLID); continue        # rocks.py's piles
            if v in RIVER and press: out.append(script("water", press[0]) << 17 | WATER_CODE); continue
            if (x, y) in shore: out.append(script("water", shore[x, y]) << 17 | SOLID); continue
            out.append(WATER_CODE if v in RIVER else SOLID if not walkable(k, x, y, crops) or edge else 0)
    return out


ROCKS = (15, 17)                                 # the pieces with a pile of rocks (HMDS's cells 0x42) the Legendary Sword breaks: rocks.py


# water that runs a script when the farmer presses A at it or throws something in (as fishpond.py's): {piece: [((DS columns
# from, to, rows from, to), name)]}; the script's body is set by whoever named it (b.scripts[SCRIPTS[piece, "water", name]])
PRESS_WATER = {17: [((15, 34, 8, 21), "spring")]}    # the Harvest King's spring (king.py, people.py)


def press_shore(i, k, a, w, crops):
    """{cell: name}: the solid shore round pressable water (PRESS_WATER) that the farmer can face from open ground: its
    edge is drawn as water but solid, and facing it from where the ground meets it A found nothing (Seth, 2026-12-23: the
    feather at the spring's sides); within 2 cells of that water and of open ground"""
    out = {}
    for (x0, x1, y0, y1), name in PRESS_WATER.get(i, []):
        water = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if a[y * w + x] in RIVER}
        near = lambda c, cells: any((c[0] + dx, c[1] + dy) in cells for dx in range(-2, 3) for dy in range(-2, 3))
        ground = {(x, y) for y in range(y0 - 3, y1 + 3) for x in range(x0 - 3, x1 + 3) if walkable(k, x, y, crops)}
        for y in range(y0 - 2, y1 + 2):
            for x in range(x0 - 2, x1 + 2):
                if (x, y) not in water and not walkable(k, x, y, crops) and near((x, y), water) and near((x, y), ground):
                    out[x, y] = name
    return out


def body(i, kind, to):
    """the step-on script of piece i's way out: kind (terrain's), to: (the piece one goes on to, the row or column)"""
    if kind in ("water", "rocks"): return ""
    if kind == "step": return STEPS[i][to]
    if kind == "trail": return places.step(3, places.warp(trail.TRAIL, *trail.ON_TRAIL_WEST, 3))
    t, at = to
    if kind == "east":                          # on into the place east, ARRIVE tiles in
        return places.step(3, places.warp(LOCATION[t], 8 * ARRIVE, 8 * (at - piece(t)[3]), 3))
    if kind == "north":                         # up into the place north, ARRIVE tiles up from its bottom (at: column)
        return places.step(1, places.warp(LOCATION[t], 8 * (at - piece(t)[1]), 8 * (tall(t) - 1 - ARRIVE), 1))
    if kind == "south":                         # down into the place south, ARRIVE tiles down from its top
        return places.step(0, places.warp(LOCATION[t], 8 * (at - piece(t)[1]), 8 * ARRIVE, 0))
    return places.step(2, places.warp(LOCATION[t], 8 * (width(t) - 1 - ARRIVE), 8 * (at - piece(t)[3]), 2))


SCRIPTS = {}                                     # {(piece, kind, to): script number}: shared by both batches


def add_valley(rom, b):
    """b: places.Builder (after the trail's): the first pieces (their numbers as before)"""
    add_pieces(b, ORDER[:FIRST_BATCH])


def add_more(rom, b):
    """b: places.Builder (after the mansion's rooms): the rest of the valley"""
    add_pieces(b, ORDER[FIRST_BATCH:])


def add_pieces(b, order):
    def script(i, kind, to):
        if (i, kind, to) not in SCRIPTS: SCRIPTS[i, kind, to] = b.script(body(i, kind, to))
        return SCRIPTS[i, kind, to]
    for i in order:
        h = JOINED.get(i, i)                     # a JOINED piece: the place of the one it is part of, again (nothing goes to it)
        if h not in BUILT:
            seasons, x0, x1, y0, y1 = piece(h); tall(h)
            records, anims = [], []
            k, kw = seasons                      # with crops or trees: a map for each season (spring, summer, fall)
            for k, season in ([(k, SPRING), (k, SUMMER), (k, FALL)] if k in CROPS or has_trees(k) else [(k, None)]) + [(kw, None)]:
                img, day, night, layers, frames = convert(k, x0, x1, season, y0, y1)
                codes, index = trail.codes_of(terrain(h, lambda kind, y: script(h, kind, y), season in (SPRING, SUMMER, FALL)))
                anims.append(tuple(frames))
                at = [b.space.put(places.pack(d)) for d in (img, day, night)]
                records.append(places.record(b.space, *at, layers, codes, index, x1 - x0, y1 - y0, 0))
            BUILT[h] = records, anims
        records, anims = BUILT[h]
        assert b.place(records, 0, anims) == LOCATION[i]                            # music: as the trail's for now


BUILT = {}                                       # {piece: (its records, animations)}


def preview(path, winter=False, night=False, pieces=None):
    """the places side by side as FoMT will draw them (python3 -c 'from ds import valley; valley.preview(...)' from mod/)"""
    from PIL import Image
    from mapdata import draw
    pieces = range(len(PIECES)) if pieces is None else pieces
    shots = []
    for i in pieces:
        seasons, x0, x1, y0, y1 = piece(i)
        img, day, nightpal, layers, _ = convert(seasons[winter], x0, x1, None, y0, y1)
        shots.append(draw(img, nightpal if night else day, layers, width(i), y1 - y0))
    out = Image.new("RGB", (sum(s.width for s in shots), max(s.height for s in shots))); x = 0
    for s in shots: out.paste(s, (x, 0)); x += s.width
    out.save(path)
