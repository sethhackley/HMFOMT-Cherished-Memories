"""The basement's four rooms: tiles, colours and maps, made from pieces of the game's own maps and a little new art.

Crops are drawn by the farm's code with the farm's tiles 0x2FE-0x3FF and palettes 9-15, so those stay where they are;
tiles 1-0x2FD and palettes 1-8 are ours. The beds lie where the farm's field begins (tile 34,22), so that the farm's
own code finds them."""
import struct
from mapdata import Map, colours, draw, pack

W, H = 62, 46                       # a room, in tiles; only LEFT-RIGHT, TOP-BOTTOM is seen
LEFT, RIGHT, TOP, WALL, FLOOR, BOTTOM = 31, 58, 11, 12, 18, 38      # wall columns, rows: ledge, face, first of the floor, ledge
BED_X, BED_Y, BED_W, BED_H = 34, 22, 11, 7                          # in tiles; in plots (2x2 tiles)
UP, DOWN = 34, 52                   # first column of the stairs, 4 wide
BASIN = (41, 16, 8, 3)
STANDS = [(36, 23), (48, 23), (36, 31), (48, 31)]; STAND_W, STAND_H = 6, 4
BLANK = 0x3FF
WALL_P, FLOOR_P, STAIR_P, WATER_P, WOOD_P, STAND_P = 1, 2, 3, 4, 5, 6

rgb = lambda r, g, b: r | g << 5 | b << 10
split = lambda c: (c & 31, c >> 5 & 31, c >> 10 & 31)
def tint(pal, to, dark=(0, 0, 0)):
    """Colours by brightness, from dark to the given light colour."""
    out = []
    for c in pal:
        v = (split(c)[0] * 3 + split(c)[1] * 6 + split(c)[2]) / 310
        out.append(rgb(*(min(31, round(d + (t - d) * v)) for t, d in zip(to, dark))))
    return out

class Sheet:
    def __init__(s, farm):
        s.tiles = [bytes(32)] * 0x2FE
        s.known, s.next = {}, 1
    def tile(s, data):
        data = bytes(data)
        if data not in s.known:
            assert s.next < 0x2FE, "out of tiles"
            s.known[data] = s.next; s.tiles[s.next] = data; s.next += 1
        return s.known[data]
    def take(s, m, layer, x, y, pal):
        """A tile of another map, as an entry for ours."""
        e = m.layers[layer][y * m.w + x]; t = e & 0x3FF
        data = m.img[32 * t:32 * t + 32]
        return BLANK if t == 0x3FF or not any(data) else s.tile(data) | e & 0xC00 | pal << 12
    def picture(s, p, index, pal):
        """Rows of entries; every colour of the picture has its index."""
        out = []
        for ty in range(0, p.h, 8):
            line = []
            for tx in range(0, p.w, 8):
                px = [index.get(p.px[ty + y][tx + x], 0) for y in range(8) for x in range(8)]
                line.append(s.tile(a | b << 4 for a, b in zip(px[::2], px[1::2])) | pal << 12 if any(px) else BLANK)
            out.append(line)
        return out
    def art(s, rows, key, pal):
        """Hand-drawn: lines of text, one letter a pixel; gives rows of entries."""
        assert len(rows) % 8 == 0 and len({len(r) for r in rows}) == 1 and len(rows[0]) % 8 == 0, [len(r) for r in rows]
        out = []
        for ty in range(0, len(rows), 8):
            line = []
            for tx in range(0, len(rows[0]), 8):
                px = [key[rows[ty + y][tx + x]] for y in range(8) for x in range(8)]
                line.append(s.tile(a | b << 4 for a, b in zip(px[::2], px[1::2])) | pal << 12 if any(px) else BLANK)
            out.append(line)
        return out

class Picture:
    """A picture of colours (None: nothing), put together from pieces of the game's own art."""
    def __init__(s, w, h): s.w, s.h, s.px = w, h, [[None] * w for _ in range(h)]
    def put(s, other, x, y):
        for j in range(other.h):
            for i in range(other.w):
                if other.px[j][i] is not None and 0 <= x + i < s.w and 0 <= y + j < s.h: s.px[y + j][x + i] = other.px[j][i]
        return s
    def cut(s, x, y, w, h):
        o = Picture(w, h); o.px = [[s.px[y + j][x + i] if 0 <= y + j < s.h and 0 <= x + i < s.w else None for i in range(w)] for j in range(h)]; return o
    def right(s):
        """A quarter turn: what was on top is on the right."""
        o = Picture(s.h, s.w); o.px = [[s.px[s.h - 1 - i][j] for i in range(s.h)] for j in range(s.w)]; return o

def piece(m, k, x, y, w, h):
    """Part of one layer of a map, in tiles."""
    o = Picture(8 * w, 8 * h)
    for j in range(8 * h):
        for i in range(8 * w):
            e = m.layers[k][(y + j // 8) * m.w + x + i // 8]; t = e & 0x3FF
            if t == 0x3FF: continue
            sx, sy = (7 - i % 8 if e & 0x400 else i % 8), (7 - j % 8 if e & 0x800 else j % 8)
            v = m.img[32 * t + 4 * sy + sx // 2] >> 4 * (sx & 1) & 15
            if v: o.px[j][i] = struct.unpack_from("<H", m.pal, 32 * ((e >> 12) - 1) + 2 * v)[0]
    return o

def item(rom, tiles, pal):
    """The picture of an item in someone's hands, 16x16. pal: where its colours 1-15 are."""
    o = Picture(16, 16)
    for j in range(16):
        for i in range(16):
            v = rom[tiles + 32 * (j // 8 * 2 + i // 8) + 4 * (j % 8) + i % 8 // 2] >> 4 * (i & 1) & 15
            if v: o.px[j][i] = struct.unpack_from("<H", rom, pal + 2 * (v - 1))[0]
    return o

def reduce(pictures, n=15):
    """At most n colours for all of the pictures: the closest ones become one. -> {colour: index from 1}, colours"""
    count = {}
    for p in pictures:
        for r in p.px:
            for c in r:
                if c is not None: count[c] = count.get(c, 0) + 1
    groups = [[c] for c in count]
    main = lambda g: max(g, key=count.get)
    def far(a, b):
        (r, g, b_), (r2, g2, b2) = split(main(a)), split(main(b))
        return (3 * (r - r2) ** 2 + 6 * (g - g2) ** 2 + (b_ - b2) ** 2) * min(sum(map(count.get, a)), sum(map(count.get, b))) ** .5
    while len(groups) > n:
        a, b = min(((a, b) for i, a in enumerate(groups) for b in groups[:i]), key=lambda q: far(*q))
        groups.remove(a); groups.remove(b); groups.append(a + b)
    return {c: i + 1 for i, g in enumerate(groups) for c in g}, [0] + [main(g) for g in groups] + [0] * (n - len(groups))

LUMBER, LUMBER_PAL, MUSHROOM, MUSHROOM_PAL = 0x67056C, 0x5298D6, 0x670F6C, 0x6784F2
def stand_pictures(rom, fence):
    """48x32 each: a rack made of the farm's fence; the game's piece of lumber lying on it; with small and with ripe mushrooms."""
    post = piece(fence, 1, 73, 12, 8, 5)
    posts = post.cut(POST_X, POST_Y, POST_W, POST_H); rail = post.cut(POST_X + POST_W, RAIL_Y, 4, RAIL_H)
    rack = Picture(48, 32)
    for x in range(4, 44, 4): rack.put(rail, x, 21)
    for x in (4, 21, 38): rack.put(posts, x, 16)
    wood = item(rom, LUMBER, LUMBER_PAL).right()                        # its sawn top is on the right now
    log = Picture(38, 16); bark = wood.cut(1, 0, 8, 16)
    for n in range(5):
        log.put(bark.cut(1, 0, 6, 16), 1 + 6 * n, 0)
    log.put(bark.cut(0, 0, 2, 16), 0, 0); log.put(wood.cut(7, 0, 9, 16), 29, 0)
    loaded = Picture(48, 32).put(rack, 0, 0).put(log, 5, 8)
    cap = item(rom, MUSHROOM, MUSHROOM_PAL)
    m = [None] + list(struct.unpack_from("<12H", rom, MUSHROOM_PAL))
    young = Picture(8, 7); young.px = [[m[int(c, 16)] for c in r] for r in ("00255200", "02799720", "157aa751", "14677641", "01144110", "008cc800", "00088000")]
    small, ripe = (Picture(48, 32).put(loaded, 0, 0) for _ in range(2))
    for x, y in ((8, 8), (18, 6), (27, 9)): small.put(young, x, y)
    for x, y in ((12, -1), (3, 3), (21, 3)): ripe.put(cap, x, y)
    index, colours = {}, [0]                                            # each its share of the 15 colours
    for p, n in ((cap, 7), (wood, 5), (rack, 3)):
        i, c = reduce([p], n); index.update({k: v + len(colours) - 1 for k, v in i.items() if k not in index}); colours += c[1:n + 1]
    return [rack, loaded, small, ripe], index, colours
POST_X, POST_Y, POST_W, POST_H, RAIL_Y, RAIL_H = 18, 15, 6, 14, 20, 4

WOOD_COLOURS = [0, 0, 0, rgb(24, 17, 9), rgb(18, 11, 5)] + [0] * 11         # the boards around the beds, and black

LOOK = [  # floor tint light, dark; wall tint light, dark
    ((24, 30, 19), (6, 9, 5), (27, 29, 23), (5, 7, 4)),       # spring
    ((31, 28, 19), (11, 8, 4), (31, 29, 22), (9, 6, 3)),      # summer
    ((31, 23, 15), (10, 5, 3), (31, 25, 18), (9, 5, 3)),      # fall
    ((20, 19, 21), (5, 4, 6), (23, 22, 25), (5, 4, 7)),       # mushrooms
]

# The farm's crops: where its loading code keeps the addresses of 115 tiles and three palettes for all seasons, and of
# 143 tiles and four palettes for spring, summer and fall
CROPS, SEASONS, CROP_COLOURS, SEASON_COLOURS = 0xA80D4, (0xA81FC, 0xA82E8, 0xA83F0), 0xA97F0, (0xA9834, 0xA984C, 0xA98CC)
def crops(rom, season):
    """-> tiles 0x2FE-0x3FF, palettes 9-15"""
    part = lambda a, n: (lambda p: rom[p:p + n])(struct.unpack_from("<I", rom, a)[0] - 0x08000000)
    return part(CROPS, 115 * 32) + part(SEASONS[season], 143 * 32), part(CROP_COLOURS, 96) + part(SEASON_COLOURS[season], 128)

def build(rom):
    """-> [(image, palette, layers, solid)] for the four rooms, {state: stand entries}, tiles used, the wall without the stairs down"""
    farm, mine, upstairs, church, barn, fence = (Map(rom, n) for n in (0, 59, 22, 31, 40, 6))
    s = Sheet(farm); rooms = []
    pictures, index, stand_colours = stand_pictures(rom, fence)
    stands = [s.picture(p, index, STAND_P) for p in pictures]
    black = s.tile(b"\xff" * 32) | WOOD_P << 12                             # the last of the wood's colours
    water = piece(barn, 1, 17, 18, 8, 3)                                    # the horse barn's trough
    for r in water.px: r[:3] = [None] * 3                                   # bits of its hay
    index, water_colours = reduce([water]); trough = s.picture(water, index, WATER_P)
    edge = lambda n: s.art(["".join("bBbbBbbb"[(x + y) % 8] if n == "t" and y in (6, 7) or n == "b" and y in (0, 1) or n == "l" and x in (6, 7) or n == "r" and x in (0, 1) else "." for x in range(8)) for y in range(8)], {".": 0, "b": 3, "B": 4}, WOOD_P)[0][0]
    for level in range(4):
        ground, mid, front = ([BLANK] * (W * H) for _ in range(3)); solid = [1] * (W * H)
        def put(layer, x, y, e): layer[y * W + x] = e
        for y in range(TOP, H):                                             # walls: the mine's, its pattern repeats every 8
            for x in range(LEFT, RIGHT + 1):
                sx = 0 if x == LEFT else 29 if x == RIGHT else 1 + (x - LEFT - 1) % 24
                if y < FLOOR: sy = y - TOP
                elif y < BOTTOM: sy = 7 + (y - FLOOR) % 12
                else: sy = 19 + y - BOTTOM
                if sy > 25: continue
                if FLOOR <= y < BOTTOM and LEFT < x < RIGHT:
                    put(ground, x, y, s.take(church, 0, 6 + (x - LEFT) % 4, 14 + (y - FLOOR) % 4, FLOOR_P)); solid[y * W + x] = 0
                    continue
                for k, layer in enumerate((ground, mid, front)):
                    e = s.take(mine, k, sx, sy, WALL_P)
                    if e != BLANK: put(layer if y < BOTTOM else front, x, y, e)
        wall = [[layer[(FLOOR - 5 + y) * W + DOWN + x] for y in range(5) for x in range(4)] for layer in (ground, mid, front)]
        for n, x0 in enumerate((UP, DOWN) if level < 3 else (UP,)):           # stairs in the wall
            for y in range(5):
                for x in range(4):
                    e = s.take(upstairs, 1, 3 + x, 5 + (y if n == 0 else y), STAIR_P)
                    if e == BLANK: e = s.take(upstairs, 0, 3 + x, 5 + y, STAIR_P)
                    if n: e = (e & 0xFFF) | 7 << 12                          # going down: the dark colours
                    put(ground, x0 + x, FLOOR - 5 + y, e); put(mid, x0 + x, FLOOR - 5 + y, BLANK); put(front, x0 + x, FLOOR - 5 + y, BLANK)
                    if 1 <= x <= 2 and y >= 3: solid[(FLOOR - 5 + y) * W + x0 + x] = 0
        if level < 3:
            bx, by, bw, bh = BASIN
            for y in range(bh):
                for x in range(bw): put(mid, bx + x, by + y, trough[y][x]); solid[(by + y) * W + bx + x] = 1
            for x in range(2 * BED_W):                                       # a board around the beds
                put(mid, BED_X + x, BED_Y - 1, edge("t")); put(mid, BED_X + x, BED_Y + 2 * BED_H, edge("b"))
            for y in range(2 * BED_H):
                put(mid, BED_X - 1, BED_Y + y, edge("l")); put(mid, BED_X + 2 * BED_W, BED_Y + y, edge("r"))
        else:
            for x0, y0 in STANDS:
                for y in range(1, STAND_H):
                    for x in range(STAND_W): solid[(y0 + y) * W + x0 + x] = 1
        ground = [black if e == BLANK else e for e in ground]                # the colour behind the map turns green when someone talks
        pal = [list(struct.unpack_from("<16H", farm.pal, 32 * k)) for k in range(15)]       # rows 1-15
        row = lambda m, n: list(struct.unpack_from("<16H", m.pal, 32 * (n - 1)))
        fl, fd, wl, wd = LOOK[level]
        pal[WALL_P - 1] = tint(row(mine, 5), wl, wd)
        fp = {e >> 12 for y in range(14, 18) for e in church.layers[0][y * church.w + 6:y * church.w + 10]}; assert len(fp) == 1, fp
        pal[FLOOR_P - 1] = tint(row(church, fp.pop()), fl, fd)
        sp = {e >> 12 for y in range(5, 10) for k in (0, 1) for e in upstairs.layers[k][y * upstairs.w + 3:y * upstairs.w + 7] if e & 0x3FF != 0x3FF}
        steps = row(upstairs, 12)
        pal[STAIR_P - 1] = tint(steps, (31, 26, 17), (7, 4, 2)); pal[7 - 1] = tint(steps, (17, 12, 8), (1, 1, 1))
        pal[WATER_P - 1] = water_colours; pal[STAND_P - 1] = stand_colours; pal[WOOD_P - 1] = WOOD_COLOURS
        tiles, colour = crops(rom, min(level, 2)); pal[8:] = [list(struct.unpack_from("<16H", colour, 32 * k)) for k in range(7)]
        rooms.append((tiles, struct.pack("<240H", *(c for r in pal for c in r)), (ground, mid, front), solid))
    return [(b"".join(s.tiles) + r[0], *r[1:]) for r in rooms], stands, s.next, [[black if e == BLANK and not k else e for e in l] for k, l in enumerate(wall)]

if __name__ == "__main__":
    import pathlib
    from PIL import Image
    root = pathlib.Path(__file__).resolve().parent.parent
    rooms, stands, used, _ = build((root / "fomt/baserom.gba").read_bytes()); print("tiles", used)
    out = Image.new("RGB", (2 * 8 * 30, 2 * 8 * 36))
    for n, (img, pal, layers, solid) in enumerate(rooms):
        layers = [list(l) for l in layers]
        if n == 3:
            for k, (x0, y0) in enumerate(STANDS):
                for y in range(STAND_H):
                    for x in range(STAND_W): layers[1][(y0 + y) * W + x0 + x] = stands[k][y][x]
        im = draw(img, pal, layers, W, H).crop((8 * 30, 8 * 10, 8 * 60, 8 * 46)); out.paste(im, (n % 2 * 240, n // 2 * 288))
    out.resize((out.width * 2, out.height * 2), 0).save(root / "analysis/shots/m.png")
