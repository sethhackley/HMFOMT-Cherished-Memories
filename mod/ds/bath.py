"""The hot spring where Flora and the farmer dug (Seth, 2026-12-30: "a hot spring should also be built in that spot a day after the
event that should function like the hotspring in mineral town"): from the day after her blue heart event (dig_events.py; people.c's
ds_bath_built) the grove east of the dig site has Gotz's bath house: Mineral Town's own, FoMT's pictures from its hill's map, the pool
where they dug. Two of the three trees there are gone for it. As there: the door is opened with nothing in hand, the farmer sits in the
pool till A is pressed, stamina and fatigue get better, an egg thrown in comes back boiled, and the two signs.
The grove has other maps then (a place of maps only, the last of the DS build's: asm/mine.c's mine_hub picks them), made of its own
(valley.py's) with FoMT's tiles and colours after them, whole: both fit."""
import struct
from . import mine, places, rocks, trail, valley

GROVE = 14                                       # valley.PIECES
X, Y = -41, -35                                  # from the hill's cells to the grove's
HOUSE = (104, 122, 50, 66)                       # the hill's cells: the hut, the pool, the fence and its shadow
OURS = (4, 5, 6)                                 # FoMT's palettes of it on the ground's layer (the rest is the hill's grass)
SIGN, SIGN_AT = (103, 64), (70, 31)              # the sign by the hut: ours before the fence (beside the hut is the way to its door)
EGG_SIGN = (118, 55)
WATER = (110, 56, 117, 61)                       # where a thrown thing falls into the pool (FoMT's list, 0810563C: kind 6)
DOOR = (105, 62)                                 # its 4 x 4 cells, open and shut (FoMT's stamps, 08103770, 08107094)
DOOR_SHUT, DOOR_OPEN, DOOR_OPEN_WINTER = 0x000, 0x378, 0x394
SPARKLE = (0x39, 2, 0x10_71A4)                   # the pool's tiles that move: the first, how many, FoMT's entry
FIRST = 0x180                                    # FoMT's tiles in the grove's maps: from here (the grove's own: some 290)
TREE = (65, 72, 16, 26)                          # the tree where the hut stands: its picture (all three are the same)
LEAVES = (65, 22, 7, 2)                          # its lowest leaves (x, y, w, h), under people but in the scene (dig_events.py)
SHADOWS = [(66, 72, 24, 27), (77, 83, 22, 25)]   # the two that go
EAST, NORTH_TREE = (11, -2), (6, -6)             # from it to the one where the pool ends, and to the one that stays behind
SOLIDS = [(65, 72, 22, 24), (67, 70, 24, 25), (76, 83, 20, 22), (78, 81, 22, 23), (79, 80, 23, 24)]
ROWS = {2: 12, 4: 13, 5: 14, 6: 15}              # FoMT's palettes in the grove's maps
FLAG = 14                                        # mine.py's FLAG +: set: the door open (1), shut (2), the tree over people (3), under (4)
UP, RIGHT, LEFT, DOWN = 1, 3, 2, 0


def location(): return rocks.location() + 1


px = lambda x, y: (x + 8 * X, y + 8 * Y)         # a point of the hill's


def night_of(pairs):
    """f(colour): its night colour as the place's go: each channel the best sum of the day's three (least squares over its colours).
    By the nearest colours alone (patches.night_of) the fence, a green the valley has not, was a bright blue"""
    ch = lambda c: [c >> 5 * n & 31 for n in range(3)]
    pairs = [(ch(d), ch(e)) for d, e in pairs if d]; fit = []
    for n in range(3):
        a = [[sum(d[i] * d[j] for d, _ in pairs) for j in range(3)] + [sum(d[i] * e[n] for d, e in pairs)] for i in range(3)]
        for i in range(3):                       # (Gauss-Jordan)
            p = max(range(i, 3), key=lambda r: abs(a[r][i])); a[i], a[p] = a[p], a[i]; a[i] = [v / a[i][i] for v in a[i]]
            for r in range(3):
                if r != i: a[r] = [v - a[r][i] * w for v, w in zip(a[r], a[i])]
        fit.append([r[3] for r in a])
    def night(c):
        out = [max(0, min(31, round(sum(k * v for k, v in zip(fit[n], ch(c)))))) for n in range(3)]
        return out[0] | out[1] << 5 | out[2] << 10
    return night


def grove(rom, seasons_map, season, script):
    """the grove's map with it: (img, day, night, layers, frames, codes)"""
    from mapdata import Map
    pair, x0, x1, y0, y1 = valley.piece(GROVE); w, h = x1 - x0, y1 - y0; winter = seasons_map == pair[1]
    img, day, night, layers, frames = valley.convert(seasons_map, x0, x1, season, y0, y1); assert not frames
    m = Map(rom, trail.HILL_WINTER if winter else trail.HILL)
    used = {e & 0x3FF for l in layers for e in l} - {0x3FF}; assert max(used) < FIRST and max(e >> 12 for l in layers for e in l if e & 0x3FF != 0x3FF) < min(ROWS.values())
    codes = valley.terrain(GROVE, script, season in (valley.SPRING, valley.SUMMER, valley.FALL))
    # the two trees: gone, their shadows grass; the one behind drawn whole (the one in front of it covered it)
    a, b, c, d = TREE
    tree = {(L, x, y): layers[L][y * w + x] for L in (1, 2) for y in range(c, d) for x in range(a, b if y >= c + 4 else b - 1)}      # (its top: the next one's foliage beside it)
    for y in range(c, c + 3):                    # (the same picture, where nothing is in front)
        for x in range(a, a + 5): assert layers[1][(y + NORTH_TREE[1]) * w + x + NORTH_TREE[0]] == tree[1, x, y], (x, y)
    for (L, x, y), e in tree.items():
        for dx, dy in ((0, 0), EAST): layers[L][(y + dy) * w + x + dx] = 0x3FF
    for (L, x, y), e in tree.items(): layers[L][(y + NORTH_TREE[1]) * w + x + NORTH_TREE[0]] = e
    for a, b, c, d in SHADOWS:
        for y in range(c, d):
            for x in range(a, b): layers[0][y * w + x] = layers[0][(18 + y % 2 - (1 if a > 70 else 0)) * w + (62 + x % 2 if a > 70 else x)]
    for a, b, c, d in SOLIDS:
        for y in range(c, d):
            for x in range(a, b): assert codes[y * w + x] == valley.SOLID, (x, y); codes[y * w + x] = 0
    # FoMT's
    tiles = {}; at = lambda n: tiles.setdefault(n, FIRST + len(tiles))
    for base in (DOOR_SHUT, DOOR_OPEN_WINTER if winter else DOOR_OPEN):    # the same numbers in every season (asm/mine.c)
        for n in range(16): at(base + n)
    for n in range(SPARKLE[1]): at(SPARKLE[0] + n)
    word = lambda e: 0x3FF if e & 0x3FF == 0x3FF else at(e & 0x3FF) | e & 0xC00 | ROWS[e >> 12] << 12
    def put(x, y, X_, Y_, ground=True):
        i, j = y * m.w + x, Y_ * w + X_
        if ground and m.layers[0][i] >> 12 in OURS: layers[0][j] = word(m.layers[0][i])
        for L in (1, 2): layers[L][j] = word(m.layers[L][i]) if m.layers[L][i] >> 12 in ROWS and m.layers[L][i] & 0x3FF != 0x3FF else layers[L][j] if y < 54 else 0x3FF
        c = m.terrain[i]
        if c: codes[j] = c
    for y in range(HOUSE[2], HOUSE[3]):
        for x in range(HOUSE[0], HOUSE[1]):
            if (x - SIGN[0], y - SIGN[1]) not in ((1, 0), (1, 1)): put(x, y, x + X, y + Y, ground=y >= 53)
    for y in (0, 1):
        for x in (0, 1): put(SIGN[0] + x, SIGN[1] + y, SIGN_AT[0] + x, SIGN_AT[1] + y, ground=False)
    enter = script("bath", None)
    for j, c in enumerate(codes):
        if c >> 17 == 85: codes[j] = enter << 17 | c & 0x1FFFF
        elif c >> 2 & 0x7FFF == 85: codes[j] = enter << 2 | c & 3
    pic = bytearray(img)
    for n, k in tiles.items(): pic[32 * k:32 * k + 32] = m.img[32 * n:32 * n + 32]
    assert FIRST + len(tiles) < 0x3FF
    day, night = bytearray(day), bytearray(night)
    dark = night_of([(struct.unpack_from("<H", day, 2 * i)[0], struct.unpack_from("<H", night, 2 * i)[0]) for i in range(16 * (min(ROWS.values()) - 1)) if i % 16])
    for p, q in ROWS.items():                    # (by night as the valley's: FoMT's own night is less blue)
        row = struct.unpack_from("<16H", m.pal, 32 * (p - 1)); struct.pack_into("<16H", day, 32 * (q - 1), *row); struct.pack_into("<16H", night, 32 * (q - 1), *(dark(c & 0x7FFF) for c in row))
    first, data, delay = struct.unpack_from("<III", rom, SPARKLE[2]); n, count = struct.unpack_from("<HH", rom, data - 0x08000000); assert (first, n) == SPARKLE[:2]
    o = data - 0x08000000 + 4
    return bytes(pic), bytes(day), bytes(night), layers, [(at(first), bytes(rom[o:o + 32 * n * count]), n, delay)], codes


def ways(b):
    """the scripts of going in (85, at the hill) and of coming out (86, which the engine runs when A is pressed in the pool), there"""
    door = lambda n: f"Proc03F({mine.FLAG + FLAG}, {n})\n"
    (x, step), (pool, y), (_, out) = px(856, 536), px(912, 472), px(856, 536)
    wait = "Proc00C(0)\n"
    text = "Enter the Hot Spring\\r\\nfrom here. However, you\\r\\ncan't get in while\\x05\\r\\nholding something.\\x05"
    into = b.script(f"""    const HANDS = "{text}"
    if GetEntityFacing(0) == {UP}
    {{
        if Func040() == 1
        {{
            SetEntityAnim(0, 454)
            Proc008(0, {x}, 1)
            {wait}            Proc017({pool}, {y}, 1)
            PlaySong(0, 156)
            {door(1)}            Proc00A(0, {y}, 1)
            {wait}            PlaySong(0, 205)
            {door(2)}            Proc037(30)
            PlaySong(0, 105)
            SetEntityFacing(0, {RIGHT})
            SetEntityAnim(0, 298)
            Proc008(0, {pool}, 2)
            {wait}            SetEntityAnim(0, 242)
            PlaySong(0, 109)
            Proc018()
            Proc065()
        }}
        else
        {{
            TalkOpen()
            TalkMessage(HANDS)
            TalkClose()
        }}
    }}
""")
    import romance
    b.wrap(86, romance.TRUE, b.script(f"""    if GetEntityLocation(0) == {valley.LOCATION[GROVE]}
    {{
        Proc066()
        Proc017({x}, {out}, 2)
        SetEntityFacing(0, {LEFT})
        PlaySong(0, 109)
        SetEntityAnim(0, 298)
        Proc008(0, {x}, 2)
        {wait}        Proc037(30)
        PlaySong(0, 156)
        {door(1)}        SetEntityFacing(0, {DOWN})
        SetEntityAnim(0, 454)
        Proc00A(0, {out}, 1)
        {wait}        Proc018()
        PlaySong(0, 205)
        {door(2)}    }}
    else
    {{
        Proc038(MOVED(86))
    }}
"""))
    return into


def add(rom, b):
    """b: places.Builder, after rocks.py's cave: a place of maps only (nobody goes there: the grove's when it is built)"""
    into = ways(b); pair = valley.piece(GROVE)[0]; k, kw = pair
    script = lambda kind, y: into if kind == "bath" else valley.SCRIPTS[GROVE, kind, y]
    records, anims = [], []
    for s, season in [(k, valley.SPRING), (k, valley.SUMMER), (k, valley.FALL), (kw, None)] if valley.has_trees(k) else [(k, None), (kw, None)]:
        img, day, night, layers, frames, codes = grove(rom, s, season, script); words, index = trail.codes_of(codes)
        at = [b.space.put(places.pack(d)) for d in (img, day, night)]; w = valley.width(GROVE)
        records.append(places.record(b.space, *at, layers, words, index, w, len(codes) // w, 0)); anims.append(tuple(frames))
    at = b.place(records, 0, anims); assert at == location(), at


def install(rom, space):
    """the pool in FoMT's list of waters (080A45A8 goes through 8: 9 now); returns asm/mine.c's defines"""
    from . import people
    at = places.u32(rom, 0xA4634); assert at == 0x0810563C and rom[0xA463E:0xA4640] == b"\x07\x2c"
    x, y = X, Y; a, b, c, d = WATER; old = rom[at - 0x08000000:][:24 * 8]; assert struct.pack("<6I", 0, a, b, c, d, 6) in old
    struct.pack_into("<I", rom, 0xA4634, space.put(old + struct.pack("<6I", valley.LOCATION[GROVE], a + x, b + y, c + x, d + y, 6), 4)); rom[0xA463E] = 8
    first = places.FIRST_MAP + 4 * (location() - places.FIRST_PLACE)
    return [f"-DGROVE={valley.LOCATION[GROVE]}", f"-DBATH_MAPS={first}", f"-DBATH_BUILT={people.SYMBOLS['ds_bath_built'] | 1:#x}", f"-DBATH_TILES={FIRST | ROWS[4] << 12:#x}",
            f"-DBATH_DOOR={(DOOR[1] + Y) * valley.width(GROVE) + DOOR[0] + X}", f"-DGROVE_W={valley.width(GROVE)}",
            f"-DTREE_AT={LEAVES[1] * valley.width(GROVE) + LEAVES[0]}", f"-DTREE_W={LEAVES[2]}", f"-DTREE_H={LEAVES[3]}"]


def preview(path, winter=False, night=False):
    from mapdata import draw
    rom = (places.ROOT / "fomt/baserom.gba").read_bytes(); pair = valley.piece(GROVE)[0]
    img, day, dark, layers, _, codes = grove(rom, pair[winter], None if winter else valley.SUMMER if valley.has_trees(pair[0]) else None, lambda kind, y: 1)
    draw(img, dark if night else day, layers, valley.width(GROVE), len(codes) // valley.width(GROVE)).save(path); return codes
