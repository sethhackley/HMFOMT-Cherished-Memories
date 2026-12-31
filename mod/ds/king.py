"""The Harvest King (Seth's wish, 2026-12-22): his pictures, his portrait and his scene at the spring by the big tree.

His sprite is Seth's own design (2026-12-22, his second; his exception to the rule of the games' own graphics), read
once from his picture, his colours kept: front, back and his left side are pixel grids in mod/data/harvest_king.txt
(18 x 32, 18 x 33, 17 x 32: about the Goddess's size). His frames go as the Goddess's: standing; walking
(stand, A, stand, B at 12: a forearm swung, from the side only the hem, the hem swayed, a pixel's bob); C (his mouth open, for talking) with standing
at 24; over the spring three raised frames (1, 2, 3, 2 at 12). The right is the left mirrored.
His portrait is made at build time from Seth's picture of him (ROOT / "Harvest King.png", never in the repository)."""
import os, pathlib, struct

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
SPRITE = ROOT / "mod" / "data" / "harvest_king.txt"
KING = [None,
        (242, 146, 96), (228, 102, 60), (200, 77, 50), (164, 65, 42),   # 1-4 hair: light, base, shade, outline
        (251, 214, 160), (232, 172, 121), (166, 112, 78),               # 5-7 skin: light, shade; the body's outline
        (248, 243, 231), (203, 220, 223), (147, 167, 174),              # 8-10 robe: white, shade, outline
        (205, 50, 54), (165, 44, 48),                                   # 11-12 sash: red, dark
        (194, 196, 200), (137, 144, 154),                               # 13-14 arm bands: light, dark
        (106, 49, 34)]                                                  # 15 eyes


# --- his three views, on canvases W x H, the lowest row (the shoes' outline) on BOTTOM
W, H = 24, 44
BOTTOM = 42
OUT = {1: 4, 2: 4, 3: 4, 5: 7, 6: 7, 8: 10, 9: 10, 13: 7, 14: 7}   # a fill's outline, as his own (his sash ends bare, as Seth drew it)
LEFT = {"front": 3, "back": 3, "side": 4}        # where each view starts on the canvas: his middle on column 11-12


def views():
    out, name = {}, None
    for line in SPRITE.read_text().splitlines():
        if line.startswith("#") or not line.strip(): continue
        if line.startswith("["): name = line.strip("[]"); out[name] = []; continue
        out[name].append([0 if ch == "." else int(ch, 16) for ch in line])
    return out


def canvas(view):
    g = views()[view]; c = [[0] * W for _ in range(H)]
    for j, r in enumerate(g):
        for i, v in enumerate(r): c[BOTTOM + 1 - len(g) + j][LEFT[view] + i] = v
    return c


def top(view): return BOTTOM + 1 - len(views()[view])     # his first row on the canvas


def outline(g):
    """an outline round any fill left bare (moving a part bares what was under it)"""
    src = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if src[y][x]: continue
            n = [src[y + b][x + a] for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)) if 0 <= x + a < W and 0 <= y + b < H]
            n = [v for v in n if v in OUT]
            if n: g[y][x] = OUT[n[0]]
    return g


# --- his frames. Rows are counted in each view's grid (as in harvest_king.txt), columns on the canvas.
def move(g, x0, x1, y0, y1, dx, dy):
    """move what is drawn in a box"""
    got = [(x, y, g[y][x]) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if g[y][x]]
    for x, y, v in got: g[y][x] = 0
    for x, y, v in got:
        if 0 <= x + dx < W and 0 <= y + dy < H: g[y + dy][x + dx] = v


def shift_rows(g, y0, dx):
    for y in range(y0, H):
        r = g[y]; g[y] = ([0] * dx + r[:W - dx]) if dx > 0 else (r[-dx:] + [0] * (-dx)) if dx < 0 else r


# each view's forearms (its columns, first and last row) swung as he walks, the row his hem sways from, his open mouth
ARMS = {"front": [((0, 3), (20, 25)), ((15, 17), (20, 25))],
        "back": [((0, 3), (20, 25)), ((15, 17), (20, 25))],
        "side": []}
HEM = {"front": 26, "back": 26, "side": 26}
MOUTH = {"front": [(9, 13)], "back": [], "side": [(1, 12)]}


def frame(view, pose):
    g = canvas(view); t = top(view)
    if pose in "AB":
        sway = 1 if pose == "A" else -1
        if view == "side":
            pass                                  # his arm is drawn over his robe: moved, it smears it; the hem sways
        else:
            (x0, x1), (y0, y1) = ARMS[view][0 if pose == "A" else 1]
            move(g, LEFT[view] + x0, LEFT[view] + x1, t + y0, t + y1, 0, -1)
        shift_rows(g, t + HEM[view], sway)
        g.insert(0, [0] * W); g.pop()
    if pose == "C":
        for x, y in MOUTH[view]: g[t + y][LEFT[view] + x] = 7
    return outline(g)


DIRS = {"down": ("front", False), "up": ("back", False), "left": ("side", False), "right": ("side", True)}


def flip(g): return [r[::-1] for r in g]


def frames(direction):
    view, mirror = DIRS[direction]
    return {p: (flip if mirror else lambda g: g)(frame(view, p)) for p in "SABC"}


# --- over the spring, as the Goddess's 1915-1926 (played 1, 2, 3, 2 at 12): raised 9, 8, 7 pixels, below his hands a
# wisp of robe, longer as he sinks. On a canvas RISE rows taller, the standing frames' feet at the same place.
RISE = 9
CUT = {"front": 26, "back": 26, "side": 26}     # in the view's grid: the first row below his hands


def hover(view, k):
    """k 0-2: raised RISE - k pixels, the tail 4 + k rows below his hands (40 rows in all at most)"""
    g = canvas(view); cut = top(view) + CUT[view]
    for y in range(cut, H): g[y] = [0] * W
    edge = [x for x in range(W) if g[cut - 1][x] in (8, 9, 10)]
    if view == "side": edge = [x for x in edge if x < LEFT[view] + 13]
    x0, x1 = min(edge), max(edge); L = min(4 + k, 39 - CUT[view]); mid = (x0 + x1) / 2
    for i in range(L + 1):
        y = cut + i; half = (x1 - x0 + 2) / 2 * (1 - i / (L + 1))
        a, b = round(mid - half), round(mid + half)
        for x in range(a, b + 1): g[y][x] = 10 if x in (a, b) or i == L else 9 if x >= b - 2 else 8
    g = outline(g)
    tall = [[0] * W for _ in range(RISE)] + g
    raised = RISE - k
    return tall[raised:] + [[0] * W for _ in range(raised)]


def hovers(direction):
    view, mirror = DIRS[direction]
    return [flip(hover(view, k)) if mirror else hover(view, k) for k in range(3)]


# --- in the game: frames as people.py's (objects, tiles, the palette), his portrait
ANCHOR = (12, BOTTOM - 3)                        # his feet on the standing canvas: the robe's hem 2 rows below, as hers
ORDER = ("down", "up", "left", "right")          # FoMT's facings
POSES = ("S", "A", "B", "C", "H0", "H1", "H2")  # each facing's frames, in this order


def palette():
    return struct.pack("<16H", 0, *((r >> 3) | (g >> 3) << 5 | (b >> 3) << 10 for r, g, b in KING[1:]))


def objects(grid, anchor):
    """(objects: (attr0, attr1, first tile), tiles) of a frame: a 16 x 32 and an 8 x 32 part from the top of what is drawn,
    a 32 x 8 below them if it is taller: 16 tiles, all a person has (more and the talk's letters are drawn over them)"""
    rows = [y for y, r in enumerate(grid) if any(r)]; cols = [x for x in range(W) if any(r[x] for r in grid)]
    y0, x0 = rows[0], cols[0]
    assert rows[-1] - y0 < 40 and cols[-1] - x0 < 24, (rows, cols)
    get = lambda x, y: grid[y][x] if 0 <= y < len(grid) and 0 <= x < W else 0
    out, tiles = [], []
    parts = [(0, 0, 16, 32, 2, 2), (16, 0, 8, 32, 2, 1)] + ([(0, 32, 32, 8, 1, 1)] if rows[-1] - y0 >= 32 else [])
    for dx, dy, pw, ph, shape, size in parts:
        ax, ay = x0 + dx, y0 + dy
        out.append((((ay - anchor[1]) & 255) | shape << 14, ((ax - anchor[0]) & 511) | size << 14, len(tiles)))
        for ty in range(ph // 8):
            for tx in range(pw // 8):
                t = bytearray(32)
                for y in range(8):
                    for x in range(8): t[4 * y + x // 2] |= get(ax + 8 * tx + x, ay + 8 * ty + y) << 4 * (x & 1)
                tiles.append(bytes(t))
    return out, tiles


def pictures():
    """[(objects, tiles)] of his frames: POSES for each of ORDER"""
    out = []
    for dn in ORDER:
        f, h = frames(dn), hovers(dn)
        for p in "SABC": out.append(objects(f[p], ANCHOR))
        for g in h: out.append(objects(g, (ANCHOR[0], RISE + ANCHOR[1])))
    return out


def animations(first):
    """his animations' steps (frame number, frames shown) by facing: standing, walking, talking (as her 1649), over the
    spring (as her 1653); first: the number of his first frame"""
    f = lambda dn, p: first + len(POSES) * ORDER.index(dn) + POSES.index(p)
    return {"stand": [[(f(d, "S"), 0)] for d in ORDER],
            "walk": [[(f(d, "S"), 12), (f(d, "A"), 12), (f(d, "S"), 12), (f(d, "B"), 12)] for d in ORDER],
            "talk": [[(f(d, "S"), 24), (f(d, "C"), 24)] for d in ORDER],
            "hover": [[(f(d, "H0"), 12), (f(d, "H1"), 12), (f(d, "H2"), 12), (f(d, "H1"), 12)] for d in ORDER],
            # over the spring facing one way whichever way the game turns him (it turns one who moves the way he goes):
            # for each of ORDER, that way's hover in all 4 facings
            "facing": [[(f(d, p), 12) for p in ("H0", "H1", "H2", "H1")] for d in ORDER for _ in ORDER],
            "bed": [[(first + len(ORDER) * len(POSES), 0)] for d in ORDER]}      # bed_frame(), after pictures()


# --- asleep in bed at the farm (married to the girl, Seth 2026-12-22): the Kappa's bed (special.py's picture, 1-8 its
# colours) with his head from Seth's front view on the pillow, eyes shut; 32 x 32, one part as hooks.s's BED_PARTS
BED_HEAD = 14                                    # rows of his front view: his hair and face
HEAD_COLOURS = {1: 9, 2: 10, 3: 11, 4: 12, 5: 13, 6: 14, 7: 15, 8: 13, 13: 10, 14: 11, 15: 15}   # his eyes shut: a line
def bed_rows():
    import special
    rows = [[0 if c == "." else int(c, 16) for c in r] for r in (ROOT / "mod/data/kappa_bed.txt").read_text().split()]
    pillow = ["7" * 24] + ["787888888888888888888757"] * 4 + ["777555555666666677777767", "766777777888888877777777"]
    out = [[0] * 32 for _ in range(8)] + [[0] * 4 + [int(c, 16) for c in l] + [0] * 4 for l in pillow] + rows[15:]
    assert len(out) == 32 and all(v <= 8 for r in out for v in r)
    head = views()["front"][:BED_HEAD]; x0 = (32 - len(head[0])) // 2
    for y, r in enumerate(head):
        for x, v in enumerate(r):
            if v: out[y][x0 + x] = HEAD_COLOURS[v]
    return out
def head():
    """his head on the status screen's family page (husband.c's HEADS: 4 tiles of 16 x 16, then 16 colours): the top of
    his front view, his own colours"""
    g = views()["front"][:16]; x0 = (len(g[0]) - 16) // 2
    v = [[r[x0 + x] for x in range(16)] for r in g]
    tiles = b"".join(bytes(v[ty * 8 + y][tx * 8 + x] | v[ty * 8 + y][tx * 8 + x + 1] << 4 for x in range(0, 8, 2))
                     for ty in range(2) for tx in range(2) for y in range(8))
    return tiles + palette()


def bed_palette():
    import special
    return struct.pack("<16H", 0, *((r >> 3) | (g >> 3) << 5 | (b >> 3) << 10 for r, g, b in special.KAPPA_PALETTE[1:9] + [KING[k] for k in (1, 2, 3, 4, 5, 6, 7)]))
def bed_frame():
    v = bed_rows(); tiles = []
    for ty in range(4):
        for tx in range(4):
            tiles.append(b"".join(bytes(v[ty * 8 + y][tx * 8 + x] | v[ty * 8 + y][tx * 8 + x + 1] << 4 for x in range(0, 8, 2)) for y in range(8)))
    return [(96, 0x8000 | 0x1FC, 0)], tiles


PICTURE = pathlib.Path(os.environ.get("HARVEST_KING_PNG", ROOT / "Harvest King.png"))   # Seth's: official art, so read at build
                                                 # time and never committed (HARVEST_KING_PNG: from elsewhere)
FIGURE = (470, 40, 840, 688)                     # the King in it, the tops of his hair included
ROCK = (0, 150, 30, 340)                         # in FIGURE: the rock behind him on the left, grey, touching his hair
PORTRAIT = (5, 0, 345, 300)                      # in FIGURE: his head with all his hair and his shoulders, on nothing, as
                                                 # FoMT's portraits are (Seth, 2026-12-22: not a square, not cut off);
                                                 # made smaller to 80 x 71, at most faces.TILES tiles
SPECK = 60                                       # loose bits of the background smaller than this (pixels) are dropped


def figure():
    """FIGURE as RGBA: the background (bluish, or pale and grey) taken away from the edges in, and bluish pixels it encloses"""
    from PIL import Image
    from collections import deque
    im = Image.open(PICTURE).convert("RGB").crop(FIGURE); w, h = im.size; px = im.load()
    def bgish(c):
        r, g, b = c
        return b > r + 6 or ((r * 3 + g * 6 + b) / 10 > 200 and max(c) - min(c) < 60)
    seen = {(x, y) for x in range(w) for y in (0, h - 1)} | {(x, y) for y in range(h) for x in (0, w - 1)}
    q = deque(seen)
    while q:
        x, y = q.popleft()
        for a in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= a[0] < w and 0 <= a[1] < h and a not in seen and bgish(px[a]): seen.add(a); q.append(a)
    alpha = Image.new("L", (w, h), 255); k = alpha.load()
    x0, y0, x1, y1 = ROCK
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            rock = x0 <= x < x1 and y0 <= y < y1 and max(r, g, b) - min(r, g, b) < 40
            if (x, y) in seen or b > r + 6 or rock: k[x, y] = 0
    drop_specks(alpha)
    out = im.convert("RGBA"); out.putalpha(alpha); return out


def drop_specks(alpha, least=SPECK):
    """clears the opaque islands (alpha 128 on) of fewer than least pixels"""
    w, h = alpha.size; px = alpha.load(); seen = set()
    for y in range(h):
        for x in range(w):
            if px[x, y] < 128 or (x, y) in seen: continue
            part = [(x, y)]; seen.add((x, y)); i = 0
            while i < len(part):
                cx, cy = part[i]; i += 1
                for n in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= n[0] < w and 0 <= n[1] < h and n not in seen and px[n] >= 128: seen.add(n); part.append(n)
            if len(part) < least:
                for q in part: px[q] = 0


def portrait():
    """(objects, tiles, palette) as faces.pack: PORTRAIT made as large as fits faces.WIDTH x HEIGHT in faces.TILES tiles,
    a little sharper and more colourful, what is left of the background's specks taken out"""
    from PIL import Image, ImageFilter, ImageEnhance
    from . import faces
    c = figure().crop(PORTRAIT); s = min(faces.WIDTH / c.width, faces.HEIGHT / c.height)
    while True:
        cc = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
        rgb = ImageEnhance.Color(cc.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1, percent=80, threshold=2))).enhance(1.15)
        alpha = cc.getchannel("A").point(lambda v: 255 if v >= 128 else 0); drop_specks(alpha, 4)
        rgb.putalpha(alpha); rgb = rgb.crop((alpha.getbbox()[0], 0, alpha.getbbox()[2], rgb.height))
        out = faces.pack(rgb)
        if len(out[1]) <= faces.TILES: return out
        s -= 0.005


# --- his lines (Seth's choice, 2026-12-22: new, proud and gruff); 28 characters a line (the farmer's name as 12), 3 a page
BIRTHDAY = (3, 25)                               # (season from 0, day): Winter 25 (Seth, 2026-12-22)
INTRO = (r"Who dares disturb my\r\nspring?!\x05\x0CHmph. An offering, is it?\r\nAt least you know your\r\nmanners.\x05\x0C"
         r"I am the Harvest King,\r\nlord of this valley's\r\nharvests!\x05\x0CRemember my name,\r\n\xFF!.\x05\x0C"
         r"Bring me offerings, and I\r\nmay look kindly on your\r\nfields.\x05")
GREETINGS = [
    r"Hmph. You again,\r\n\xFF!?\x05\x0CVery well. Your offering\r\nis accepted.\x05",
    r"Back again, are you?\x05\x0CGood. A farmer should know\r\nwho rules the harvest.\x05",
    r"The Harvest Goddess has\r\nher spring, and I have mine.\x05\x0CMine is better. Don't tell\r\nher I said that.\x05",
    r"Work your fields well. I am\r\nwatching, \xFF!.\x05\x0CAlways watching.\x05",
    r"Hm? The soil here grows\r\nricher with every harvest.\x05\x0CThat's my doing, of course.\r\nYou're welcome.\x05",
]
KEPT = (37, 38, 39, 40, 59, 60, 61, 62, 63, 89, 94)   # not thrown into water (fishpond.KEPT: the game's own refusals), but
                                                         # Golden Lumber (90): his favourite (Seth, 2026-12-22)

# --- what he thinks of an offering (Seth, 2026-12-22: as the Harvest Goddess, but he loves Golden Lumber): her tables in
# vanilla script 571 (by the held item's number, foods and articles; what is in none is nothing to her: no word, no
# friendship), her answers' kinds and what each is worth to her friendship, the day's first offering and later ones
# (her love points left for marrying him). On his birthday 5 times, wrapped a quarter more, as hers.
GOLDEN = 12                                      # his own kind: Golden Lumber
SAID = {"food": {1: (3, 9),
                 2: (0, 1, 2, 4, 5, 6, 7, 8, *range(10, 21), *range(28, 34), 70),
                 3: (*range(21, 28), *range(34, 45), *range(46, 56), 71, 72, 73, 160, 161, 162),
                 4: (45, *range(57, 70), *range(74, 160), *range(163, 171))},
        "article": {2: range(0, 5), 3: (*range(5, 17), 40, 41, 42, 43), 4: (*range(17, 37), *range(48, 54), 89, 91, 92),
                    5: (54, 55, 56, 57, 58), 6: (37, 38, 39, *range(59, 79), 80, 82, 84, 93),
                    9: (44, 45, 46, 47), 10: (85, 86, 87, 88), 11: (81,), GOLDEN: (90,)}}
WORTH = {1: (9, 3), 2: (3, 1), 3: (1, 0), 4: (-3, -3), 5: (-9, -9), 6: (0, 0), 9: (-3, -3), 10: (-3, -3), 11: (-3, -3),
         GOLDEN: (9, 3)}                         # (the day's first, a later one): hers, Golden Lumber as what she loves
LOVE = {1: 500, 2: 300, 3: 100, 4: -500, 5: -800, 6: 0, 9: -500, 10: -500, 11: -500, GOLDEN: 500}   # her love points, the day's
                                                 # first only; his for the girl (Seth, 2026-12-22: she may marry him)
THINKS = {1: r"Hmph. That offering...\r\nI liked it. Very much.\x05\x0CDon't let it go to your\r\nhead, mortal!\x05",
          2: r"That offering was not bad.\r\nNot bad at all. Hmph.\x05",
          3: r"That offering? It was\r\nneither here nor there.\x05",
          4: r"That offering? I didn't\r\ncare for it one bit.\x05",
          5: r"You call THAT an offering?!\r\nI hated it!\x05\x0CNever throw such a thing\r\ninto my spring again!\x05",
          6: r"That offering left me cold.\r\nWhat use is it to a king?\x05",
          GOLDEN: r"Golden Lumber?! Ha ha ha!\r\nNow THAT is an offering!\x05\x0CThe townsfolk grumble at\r\nit, but what do they know?\x05\x0C"
                  r"It shines like the harvest\r\nsun! You have fine taste,\r\n\xFF!.\x05"}
# --- the Blue Feather (Seth, 2026-12-22: the girl may marry him; she holds it at his spring once his heart is red). As the
# bachelors' proposals: her love 60000 or more (his heart red), the Large Bed in the house (flag 25: the big house's), and
# no one else she is engaged or married to. Used on his spring as the Goddess's feather on hers (a tool,
# used with B as the tools are, as on the Goddess's spring: people.c's ds_feather_hook starts spring(feather=True)); yes: she has chosen him
# (people.CHOSEN_FLAG), engaged by the Kappa's flag (romance's 378: people.c gives her scripts his own copy of the Kappa's
# flags once she has chosen him), the feather his (Proc052, as the bachelors' 33 take theirs); otherwise she keeps it
FEATHER = 75                                     # the Blue Feather (vanilla 993: Func04F() == 75)
PROPOSAL = {
    "YES": r"A Blue Feather...?\x05\x0CYou would give your heart\r\nto the King of the Harvest?\x05\x0C......\r\nVery well. I accept it.\x05\x0C"
           r"Prepare yourself,\r\n\xFF!. A king's\r\nwedding is no small thing!\x05",
    "NO": r"A Blue Feather? Hmph.\x05\x0CYou are not ready to stand\r\nbeside a king. Not yet.\x05",
    "TAKEN": r"You already wear another's\r\npromise, \xFF!.\x05\x0CGo to him. A king does\r\nnot share.\x05",
    "KEPT": r"You have my word already.\r\nKeep your feather.\x05",
    "BOY": r"A Blue Feather? Ha!\x05\x0CGive it to some lucky\r\ngirl, farmer. Not to me!\x05",
    "HOME": r"The spring is still.\x05\x0CThe Harvest King must be\r\nat home.\x05",
}
def free():
    """she is engaged or married to no one (romance's numbers of More Friends' flags: the bachelors', Won's, the Gourmet's,
    the Kappa's; the King's are the Kappa's once she has chosen him)"""
    import romance
    return " && ".join(f"Func03E({romance.FLAG.get(m, m)}) == 0" for m in (79, 80, 89, 90, 99, 100, 108, 109, 118, 119, 378, 379, 389, 390, 400, 401))
def proposal(face, indent):
    import romance
    from . import bar_married, dig_married, people, rock
    k, married = romance.FLAG[378], romance.FLAG[379]
    i = indent
    return f"""{i}if Func03E(568) != 1
{i}{{
{i}    TalkMessage(P_BOY)
{i}}}
{i}else if Func03E({people.CHOSEN_FLAG}) == 1 && (Func03E({rock.CHOSEN_FLAG}) == 1 || Func03E({bar_married.CHOSEN_FLAG}) == 1 || Func03E({dig_married.CHOSEN_FLAG}) == 1)
{i}{{
{i}    TalkMessage(P_TAKEN)
{i}}}
{i}else if Func03E({people.CHOSEN_FLAG}) == 1
{i}{{
{i}    TalkMessage(P_KEPT)
{i}}}
{i}else if !({free()})
{i}{{
{i}    TalkMessage(P_TAKEN)
{i}}}
{i}else if Func089({face}) >= 60000 && Func03E(25) == 1
{i}{{
{i}    TalkMessage(P_YES)
{i}    Proc08A({face}, 3000)
{i}    var_5 = 2
{i}    Proc052()
{i}    Proc03F({people.CHOSEN_FLAG}, 1)
{i}    Proc03F({k}, 2)
{i}}}
{i}else
{i}{{
{i}    TalkMessage(P_NO)
{i}}}
"""
ANSWER = {**{c: c for c in THINKS}, 9: 4, 10: 4, 11: 4}   # her 9-11 (jewellery, ...) get her "didn't like" answer


def check(text):
    for page in text.split(r"\x05\x0C"):
        lines = page.replace(r"\x05", "").split(r"\r\n")
        assert len(lines) <= 3, page
        for l in lines: assert len(l.replace(r"\xFF!", "N" * 12)) <= 28, l


def consts():
    for t in [INTRO] + GREETINGS + list(THINKS.values()) + list(PROPOSAL.values()): check(t)
    return f'    const INTRO = "{INTRO}"\n' + "".join(f'    const HELLO_{i} = "{t}"\n' for i, t in enumerate(GREETINGS)) + \
        "".join(f'    const THINKS_{c} = "{t}"\n' for c, t in THINKS.items()) + "".join(f'    const P_{k} = "{t}"\n' for k, t in PROPOSAL.items())


def cases(table, indent, body):
    """a switch's cases: body(key) for each key of table, its numbers"""
    return "".join(f"{indent}case {', '.join(map(str, table[k] if isinstance(table, dict) else k))}\n{indent}{{\n{body(k)}{indent}}}\n"
                   for k in table)


def judged(indent):
    """var_1: what he thinks of the held item (SAID's kinds, 0 nothing), var_3: wrapped; before it is thrown"""
    i2 = indent + "        "
    kind = lambda k: cases(SAID[k], i2, lambda c: f"{i2}    var_1 = {c}\n")
    return (f"{indent}var_1 = 0\n{indent}var_3 = Func042()\n"
            f"{indent}if Func041() == 0\n{indent}{{\n{indent}    switch Func043()\n{indent}    {{\n{kind('food')}{indent}    }}\n{indent}}}\n"
            f"{indent}else\n{indent}{{\n{indent}    switch Func044()\n{indent}    {{\n{kind('article')}{indent}    }}\n{indent}}}\n")


def answer(indent):
    """what he says of it"""
    by = {}
    for c, a in ANSWER.items(): by.setdefault(a, []).append(c)
    table = {a: cs for a, cs in by.items()}
    return f"{indent}switch var_1\n{indent}{{\n" + cases(table, indent, lambda a: f"{indent}    TalkMessage(THINKS_{a})\n") + f"{indent}}}\n"


def worth(rec, face, indent):
    """the friendship it is worth to him, as the Goddess's (people.py's record calls: Func088 a present today, Proc087), and
    for the girl the love (his love record is found by his portrait's number, face: people.c's ds_love_hook)"""
    pick = lambda k: f"{indent}    switch var_1\n{indent}    {{\n" + "".join(
        f"{indent}    case {c}\n{indent}    {{\n{indent}        var_2 = {w[k]}\n{indent}    }}\n" for c, w in WORTH.items()) + f"{indent}    }}\n"
    i2 = indent + "        "
    love = f"{i2}switch var_1\n{i2}{{\n" + "".join(f"{i2}case {c}\n{i2}{{\n{i2}    var_4 = {v}\n{i2}}}\n" for c, v in LOVE.items()) + f"{i2}}}"
    return f"""{indent}if var_1 != 0
{indent}{{
{indent}    var_2 = 0
{indent}    var_4 = 0
{indent}    if Func088({rec}) == 0
{indent}    {{
{love}
{pick(0).replace(chr(10) + indent, chr(10) + indent + "    ")[:-1].replace(indent + "    switch", indent + "        switch", 1)}
{indent}    }}
{indent}    else
{indent}    {{
{pick(1).replace(chr(10) + indent, chr(10) + indent + "    ")[:-1].replace(indent + "    switch", indent + "        switch", 1)}
{indent}    }}
{indent}    if Func07E({rec})
{indent}    {{
{indent}        var_2 *= 5
{indent}        var_4 *= 5
{indent}    }}
{indent}    if var_3
{indent}    {{
{indent}        var_2 = var_2 + var_2 / 4
{indent}        var_4 = var_4 + var_4 / 4
{indent}    }}
{indent}    Proc080({rec}, var_2)
{indent}    if Func03E(568) == 1
{indent}    {{
{indent}        Proc08A({face}, var_4)
{indent}    }}
{indent}    Proc087({rec})
{indent}}}
{indent}var_2 = Func07F({rec})
"""


def hello(indent):
    """one of GREETINGS, at random"""
    n = len(GREETINGS)
    cases = "".join(f"{indent}case {i}\n{indent}{{\n{indent}    TalkMessage(HELLO_{i})\n{indent}}}\n" for i in range(n - 1))
    cases += f"{indent}default\n{indent}{{\n{indent}    TalkMessage(HELLO_{n - 1})\n{indent}}}\n"
    return f"{indent}switch Func03D(0, {n - 1})\n{indent}{{\n{cases}{indent}}}\n"


# --- at home, married to her (Seth, 2026-12-22): a line a day, and what she gives him (his tastes, worth friendship and love)
HOME = [r"Welcome home, \xFF).\x05\x0CYour King has kept the\r\nhouse in order. Hmph.\x05",
        r"The fields look fine today.\x05\x0COf course they do. I'm\r\nhere.\x05",
        r"Don't work yourself too\r\nhard. A king's wife must\r\nrest too.\x05",
        r"I visited my spring this\r\nmorning. The Goddess says\r\nhello.\x05\x0C...She also says I'm\r\nspoiled. Hmph.\x05",
        r"Ha! This little house\r\nfeels like a palace with\r\nyou in it.\x05"]
ANIMAL = r"A fine creature. Raise it\r\nwell, \xFF).\x05"


def married():
    import romance
    from . import people
    return f"Func03E({people.CHOSEN_FLAG}) == 1 && Func03E({romance.FLAG[379]}) == 2"


def unwed():
    """she is married to no one (the heart by his name is shown only then, as the game's bachelorettes')"""
    import romance
    return " && ".join(f"Func03E({romance.FLAG.get(m, m)}) == 0" for m in (80, 90, 100, 109, 119, 379, 390, 401))


def talk(place, rec, title, face):
    """people.py's talk script for him: married to her, at home; else he is in his spring all day (only for a scene that
    leaves him out)"""
    for t in HOME + [ANIMAL]: check(t)
    home = "".join(f"                case {i}\n                {{\n                    TalkMessage(HOME_{i})\n                }}\n" for i in range(len(HOME) - 1)) + \
        f"                default\n                {{\n                    TalkMessage(HOME_{len(HOME) - 1})\n                }}\n"
    lines = "".join(f'    const HOME_{i} = "{t}"\n' for i, t in enumerate(HOME)) + f'    const ANIMAL = "{ANIMAL}"\n'
    from . import nickname
    return consts() + lines + nickname.consts("King", "ASK") + f"""    var var_0, var_1, var_2, var_3, var_4
    var_0 = GetEntityFacing({place})
    SetEntityFacing({place}, GetOppositeFacing(GetEntityFacing(0)))
{nickname.at_talk("King", married(), place, title, (face, face))}    if {married()}
    {{
        var_1 = 0
        if Func041() == 2 || Func041() == 3
        {{
            var_1 = 100
        }}
        else if Func041() == 0 || Func041() == 1
        {{
{judged("            ")}        }}
        TalkOpen()
        Proc02D({title})
        Proc030({face})
        Proc032({face})
        if var_1 == 100
        {{
            TalkMessage(ANIMAL)
        }}
        else if var_1 == 0
        {{
            switch Func03D(0, {len(HOME) - 1})
            {{
{home}            }}
        }}
        else
        {{
{answer("            ")}        }}
        TalkClose()
        Proc083({rec})
        if var_1 != 0 && var_1 != 100
        {{
{worth(rec, face, "            ")}            Proc046()
        }}
    }}
    else
    {{
        TalkOpen()
        Proc02D({title})
        Proc030({face})
        if {unwed()}
        {{
            Proc032({face})
        }}
{hello("        ")}        TalkClose()
        Proc083({rec})
    }}
    SetEntityFacing({place}, var_0)
"""


GLIDE = (16, 32, 132)                            # pixels from the farmer: where he comes up, stops, and goes (as hers)


def spring(place, rec, title, face, facing, feather=False):
    """The spring's water (valley.PRESS_WATER): something thrown in (what the game lets one throw into water, as
    fishpond.py's), then he rises as the Goddess does from hers (vanilla script 571: two flashes, a fade to white with her
    chime, there 16 pixels in front of the farmer, gliding 16 more), says who he is the first time (FoMT's met mark,
    Func086 / Proc083, on his record), after that one of his greetings, and goes back as she does (away 100, a fade to
    white, gone). Facing the farmer all the while, as she does (Seth, 2026-12-22): the game turns one who moves the way
    he goes, so his animation then is one that shows him facing her whichever way he is turned (animations()'s "facing"). place: his place (the scripts' entity), facing: his first "facing" animation (people.king_anim);
    feather: the Blue Feather used on his spring (a tool, used with B, as on the Goddess's: people.c's ds_feather_hook starts
    this one), his answer to it (proposal) instead of an offering (Seth, 2026-12-23)"""
    X, Y = "GetEntityX(0)", "GetEntityY(0)"
    away = {0: (0, 1), 1: (0, -1), 2: (-1, 0), 3: (1, 0)}       # by the farmer's facing (down, up, left, right)
    toward = {0: 1, 1: 0, 2: 3, 3: 2}                           # the way he faces: back at her
    def at(f, d):
        dx, dy = away[f]
        return f"{X} + {dx * d}" if dx else X, f"{Y} + {dy * d}" if dy else Y
    move = lambda f, d: f"Proc00A({place}, {at(f, d)[1]}, 1)" if away[f][1] else f"Proc008({place}, {at(f, d)[0]}, 1)"
    look = lambda f: f"SetEntityAnim({place}, {facing + 4 * toward[f]})"
    branch = lambda body: "".join(f"    {'if' if i == 0 else 'else if' if i < 3 else 'else'}{f' GetEntityFacing(0) == {f}' if i < 3 else ''}\n    {{\n{body(f)}    }}\n"
                                  for i, f in enumerate((1, 0, 2, 3)))
    appear = branch(lambda f: f"        SetEntityPosition({place}, {at(f, GLIDE[0])[0]}, {at(f, GLIDE[0])[1]}, {toward[f]})\n        {look(f)}\n")
    glide_in = branch(lambda f: f"        {move(f, GLIDE[1])}\n        {look(f)}\n")
    leave = branch(lambda f: f"        {move(f, GLIDE[2])}\n        {look(f)}\n")
    import romance
    from . import people, lumina                 # SCENE_FLAG 2: the spring's place his for the scene (Lumina's while she stands there)
    start = """    var_5 = 1
""" if feather else """    if Func064() == 1
    {
        exit
    }
    var_5 = 0
    if Func040() == 1 || Func041() > 1
    {
        exit
    }
"""
    return f"""{consts()}    var var_1, var_2, var_3, var_4, var_5
{start}    if Func03E({people.CHOSEN_FLAG}) == 1 && Func03E({romance.FLAG[379]}) == 2 && Func03E(2008) == 0 && Func03E(2013) == 0 && Func03E(2021) == 0
    {{
        TalkOpen()
        TalkMessage(P_HOME)
        TalkClose()
        exit
    }}
    if var_5 == 0 && Func041() == 1 && ({" || ".join(f"Func044() == {a}" for a in KEPT)})
    {{
        exit
    }}
    var_1 = 0
    if var_5 == 0
    {{
{judged("        ")}    }}
    if var_5 == 0
    {{
        PlaySong(0, 108)
        Proc04E()
        PlaySong(0, 109)
        SetEntityAnim(0, 402)
    }}
    Proc03F({lumina.SCENE_FLAG}, 2)
    Proc037(4)
    Proc036(1, 0)
    Proc036(1, 0)
    Proc034(1, 1)
    PlaySong(0, 190)
{appear}    Proc035(1, 1)
{glide_in}    Proc00C({place})
    TalkOpen()
    Proc02D({title})
    Proc030({face})
    if {unwed()}
    {{
        Proc032({face})
    }}
    if var_5 == 1
    {{
{proposal(face, "        ")}    }}
    else if Func086({rec}) == 0
    {{
        TalkMessage(INTRO)
    }}
    else
    {{
{hello("        ")}    }}
{answer("    ")}    TalkClose()
    Proc083({rec})
{worth(rec, face, "    ")}{leave}    Proc034(1, 1)
    PlaySong(0, 190)
    Proc037(30)
    Proc00F({place})
    Proc03F({lumina.SCENE_FLAG}, 0)
    Proc035(1, 1)
"""
