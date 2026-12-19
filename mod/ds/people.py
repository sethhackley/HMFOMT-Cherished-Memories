"""Lumina, Romana and Sebastian (Seth's wish, 2026-12-18; Lumina is block 5, not 70, which is Kate: Seth, 2026-12-19): HMDS's villa family in the mansion (mansion.py).

Their art, their names and their lines are Harvest Moon DS's own: the sprites from chara/character.bin (chara.py), the
lines from their everyday talk in script/ScriptUS.bin (dstext.py). What they do is written here, in FoMT's engine (Seth's
rule: none of HMDS's code, none of its bugs):
- three more people, made as the puppy is (husband.c's puppy_make, places 94-96 the game leaves empty), each with a
  record of 24 bytes in IWRAM nothing else uses, FoMT's townsperson class, and days as FoMT's (standing at places by the clock)
- their pictures: 8 animations each (standing, walking; FoMT's facings) of one 32 x 32 part, from numbers no pack has, in
  front of hooks.s's anim_data_hook and frame_data_hook
- their names over what they say: Proc02D 43-45, past the game's 42 (0809FE3C)
- friendship and presents (Seth's wish, 2026-12-19), as FoMT's townspeople have them: their records are FoMT's own
  (friendship at +8, the day's talk and present at +9 and +10), which the game's record of 1-42 (080A06B0) now gives for
  places 94-96 too, so the scripts' Func07F, Proc080, Proc083, Proc087, Func088 work on them; kept in STORE from
  STORE_AT (the top bytes of the field's plots: basement.c clears them only below WIPE_END in this build), and each
  night FoMT's own night for a person (0809E3E8: +1 for a day talked to, sometimes -1 after days without) is theirs.
  What they think of a present is HMDS's (gifts.py), and so are their answers and how much each is worth (GIFTS)
- meeting them (Seth's wish, 2026-12-19): the first talk is their introduction (INTRO, new lines), as FoMT's townspeople
- their birthdays (Seth's wish, 2026-12-19) are HMDS's (birthdays()), which FoMT's birthday of a person (0809FE74, behind
  Func07E) now gives for them too: a present on the day gets HMDS's birthday answer and counts 5 times, as in both games
"""
import re, struct, subprocess
from . import chara, dstext, faces, gifts, mansion, nds, places, valley

# (name, place, HMDS block, HMDS script of their everyday talk)
PEOPLE = [("Lumina", 94, 5, 1226), ("Romana", 95, 3, 1239), ("Sebastian", 96, 4, 1242)]
assert [p[1] for p in PEOPLE] == list(range(PEOPLE[0][1], PEOPLE[0][1] + len(PEOPLE)))   # people.c: places DS_FIRST on
NAME = 43                                        # Proc02D: the game's names go to 42
ANIM = 2800                                      # past hooks.s's BED_ANIM (2700) and its 12
FRAME = 0xF100                                   # past hooks.s's 0xF000 and its 3
RECORDS = 0x03004800                             # 24 bytes each: IWRAM nothing else uses (HUSBAND_NOTES.md; special.py's are at 0x03004000)
BOX = (-16, -28)                                 # the 32 x 32 part's corner from the feet: every cell of the three fits
DS_FACING = [2, 0, 3, 1]                         # FoMT's facings (down, up, left, right) in HMDS's (up, right, down, left)
CLOCK = lambda h, m=0: (h - 6) * 60 + m          # FoMT's days count minutes from 6:00
DOWN, UP, LEFT, RIGHT = range(4)

# STORE (basement.c: the top bytes of the field's plots, which the game saves): "DSPL", then each one's friendship, +9,
# +10, then the day last seen to (2 bytes). The basement's first level clears STORE only below WIPE_END in this build.
STORE_AT = 713
WIPE_END = STORE_AT
STORE_END = STORE_AT + 4 + 3 * len(PEOPLE) + 2
assert STORE_END <= 1000                         # basement.c's MAGIC
BASEMENT = [f"-DWIPE_END={WIPE_END}"]
BIRTHDAYS = 0x0215A6D0                           # HMDS arm9: a person's birthday, season * 30 + day - 1, by 020A7834's number
HMDS_PERSON = {"Romana": 5, "Sebastian": 6, "Lumina": 7}         # HMDS's numbers for people (gifts.py's table's columns too)
BIRTHDAY_FUNC = 0x9FE74                          # FoMT's birthday of a person (Func07E: the date's byte 0x11 & 0x7F, season | day - 1 << 2), 1-42
BIRTHDAY_OLD = bytes.fromhex("f0b557464e464546")


def birthdays():
    """[(season from 0, day from 1)] for PEOPLE, from HMDS's own table (Romana Spring 2, Sebastian Fall 23, Lumina Spring 29)"""
    a = nds.arm9(); index = {5: 3, 6: 4, 7: 5}   # 020A7834: person -> row, worked out from its code (HMDS person - 2 for these)
    out = []
    for name, *_ in PEOPLE:
        b = a[BIRTHDAYS - 0x02000000 + index[HMDS_PERSON[name]]]; out.append((b // 30, b % 30 + 1))
    return out


FRIEND_FUNC = 0xA06B0                            # the record of 1-42 (husband.py puts special.c's hook there): ours in front
MAP_FRAME = 0xE8328                              # the maps' frame in their vtable (basement.py's frame_hook): ours in front

HALL, ROMANA_ROOM, SEBASTIAN_ROOM, KITCHEN, LUMINA_ROOM = (mansion.LOCATION[k] for k in (10, 11, 12, 13, 15))


AWAY = (564, 0, 0, UP)                           # FoMT's "elsewhere" (the game's own days use it so)


def spot(location, x, y, facing):
    """standing at cell (x, y) of a place (8 pixels a cell), facing"""
    return (location, 8 * x, 8 * y, facing)


# --- walking (Seth's wish, 2026-12-19): out of the front door to the garden and back, as FoMT's people walk: a path's
# points say by which minute (from the entry's start) one has come to which x (axis 0) or y (axis 1); a walk off one
# place's edge goes on in the next entry, from the next place's edge (FoMT's own days, e.g. 080F1A80). Indoors the
# clock stands still (mansion.py's INDOORS), so their rooms are left as they were: one comes out of the door and goes in.
SPEED = 24                                       # pixels a minute, as FoMT's townspeople (24-26)
GROUNDS_SPLIT = 20                               # DS map 0: rows 0-19 the garden (valley piece 6), 20 on the courtyard (7)
FRONT_DOOR = (32, 24)                            # mansion.FRONT_MAT's right half
# the way between the door and the garden, clear of what stands in the courtyard (the right lamp's post: column 39, rows
# 24-30; the fountain: columns 28-35, from row 28; the flower beds: columns 45-46, from row 28; the roof's east edge
# reaches into column 43, and a person is wider than a tile (Seth saw Lumina walk through the house's side on 43,
# 2026-12-19)): along row 25 to column 37, down it to row 31, along to column 44, up to row 26, along to column 46,
# and up it into the garden
WAY = [(32, 25), (37, 25), (37, 31), (44, 31), (44, 26), (46, 26)]
GARDEN_COLUMN = 46


def walk(t, cells, facing):
    """entries [(time, (location, x, y, facing, points))] for a walk from t along DS map 0's cells (each step straight
    along a row or column), then standing at the last cell facing; and the minute it ends"""
    garden, courtyard = valley.LOCATION[6], valley.LOCATION[7]
    edge = 8 * GROUNDS_SPLIT
    px = [(8 * x, 8 * y) for x, y in cells]
    moves = []                                   # (x, y) to go to, split where one crosses from one place to the other
    for (x0, y0), (x1, y1) in zip(px, px[1:]):
        assert x0 == x1 or y0 == y1, (x0, y0, x1, y1)
        if x0 == x1 and (y0 < edge) != (y1 < edge) and y0 != edge and y1 != edge: moves.append((x0, edge))
        moves.append((x1, y1))
    where = lambda y, up: garden if y < edge or (y == edge and up) else courtyard
    local = lambda loc, y: y if loc == garden else y - edge
    out, now, (x, y) = [], t, px[0]
    loc = where(y, moves[0][1] < y)
    began, start, points = now, (loc, x, local(loc, y)), []
    for nx, ny in moves:
        up = ny < y
        minutes = max(1, -(-(abs(nx - x) + abs(ny - y)) // SPEED))
        if nx == x and where(y, up) != loc:       # over the edge: the walk goes on in the other place
            out.append((began, start, points))
            loc = where(y, up); began, start, points = now, (loc, x, local(loc, y)), []
        points.append((now + minutes - began, nx if nx != x else local(loc, ny), 0 if nx != x else 1))
        now += minutes; x, y = nx, ny
    out.append((began, start, points))
    entries = []
    for t0, (l, sx, sy), pts in out:
        first = pts[0]; f = (RIGHT if first[1] > sx else LEFT) if first[2] == 0 else (DOWN if first[1] > sy else UP)
        entries.append((t0, (l, sx, sy, f, pts)))
    entries.append((now, (loc, x, local(loc, y), facing, [])))
    return entries, now


def outside(t, cell, facing):
    """from the front door to a cell of the garden: entries, and the minute one is there"""
    x, y = cell
    cells = [FRONT_DOOR, *WAY, (GARDEN_COLUMN, y), (x, y)]
    return walk(t, [c for i, c in enumerate(cells) if i == 0 or c != cells[i - 1]], facing)


def inside(t, cell):
    """from a cell of the garden back in at the front door (after it, where one is indoors): entries, the minute"""
    x, y = cell
    cells = [(x, y), (GARDEN_COLUMN, y), *WAY[::-1], FRONT_DOOR]
    entries, end = walk(t, [c for i, c in enumerate(cells) if i == 0 or c != cells[i - 1]], UP)
    return entries[:-1], end                     # in at the door: what comes after says where


# their days: (from, where); FoMT's routine 1 on dry days, 2 when it rains or snows (no walks in the garden)
def days():
    piano, desk = spot(LUMINA_ROOM, 19, 16, LEFT), spot(ROMANA_ROOM, 10, 14, DOWN)
    kitchen, hall, bed = spot(KITCHEN, 10, 13, UP), spot(HALL, 30, 28, DOWN), spot(SEBASTIAN_ROOM, 20, 14, DOWN)
    night = (CLOCK(22), AWAY)                                      # in bed, as FoMT's people are: not to be seen
    def visit(t_out, cell, facing, t_in, before, after):
        """indoors (before), out to the garden at t_out, back in at t_in (then after)"""
        out, _ = outside(t_out, cell, facing); back, end = inside(t_in, cell)
        return out + back + [(end, after)]
    lumina = visit(CLOCK(13), (45, 17), DOWN, CLOCK(15), piano, piano)        # in front of the house: further right,
    romana = visit(CLOCK(10), (47, 13), DOWN, CLOCK(12), desk, desk)          # the cherry trees hide one
    sebastian = visit(CLOCK(8), (47, 17), RIGHT, CLOCK(11), kitchen, hall)    # his flowers
    return {
        "Lumina": ([(0, piano)] + lumina + [night], [(0, piano), night]),
        "Romana": ([(0, desk)] + romana + [night], [(0, desk), night]),
        "Sebastian": ([(0, kitchen)] + sebastian + [(CLOCK(17), kitchen), (CLOCK(21), bed), night],
                      [(0, kitchen), (CLOCK(11), hall), (CLOCK(17), kitchen), (CLOCK(21), bed), night]),
    }


# --- what they say: HMDS's lines (their everyday talk at the villa), by the line's number in their script; a list is said
# in turn. None that call the farmer a young man (she may be the girl), none of HMDS's married or event talk.
LINES = {                                        # each: (HMDS's line numbers, the portrait's HMDS expression)
    "Lumina": {
        "home": [([115], 0), ([116], 0), ([119, 120], 2), ([123, 124], 4), ([125, 126], 5)],
        "room": [([129, 130], 5)],
        "garden": [([131], 0), ([132, 133], 1)],
    },
    "Romana": {
        "home": [([13, 14], 0), ([17, 18], 2), ([23, 24], 1)],
        "room": [([19, 20], 2)],
        "garden": [([25, 26], 1), ([23, 24], 0)],
    },
    "Sebastian": {
        "home": [([12, 13], 0), ([18, 19], 0), ([20, 21], 1), ([24, 25], 3)],
        "room": [([22, 23], 0)],
        "garden": [([16, 17], 3)],
    },
}
# HMDS's expressions (console/face.bin): Lumina 0 as ever, 1 laughing, 2 sulking, 4 glad, 5 shy; Romana 0, 1 laughing,
# 2 cross; Sebastian 0, 1 laughing, 3 worried (the others are a stand-in bear's)
FACE_SECTION = {"Lumina": 6, "Romana": 4, "Sebastian": 5}   # face.bin's sections: character.bin's blocks + 1
FACES_PACK = 0x0852D984                          # FoMT's portraits: a pack, Proc030's number its animation
FACES_REFS = (0xADC7C, 0xADD00, 0xADD3C)         # the code's three words that point at it


def faces_used():
    """[(name, HMDS expression)] in the order they are added to FoMT's portraits"""
    out = []
    for name in LINES:
        for e in [e for sets in LINES[name].values() for _, e in sets] + [g[1] for g in GIFTS[name].values()] + [BIRTHDAY_LINE[name][1], INTRO[name][1]]:
            if (name, e) not in out: out.append((name, e))
    return out


# their answers to a present (HMDS's scripts 1226, 1239, 1242, the unmarried branch): by HMDS's category (gifts.py),
# (line, the portrait's HMDS expression, friendship for the day's first present, for another the same day)
GIFTS = {
    "Lumina": {0: (10, 1, 9, 3), 1: (12, 1, 9, 3), 2: (14, 1, 3, 1), 3: (15, 0, 1, 0), 4: (17, 5, -3, -3), 5: (19, 2, -9, -9),
               6: (20, 2, -20, -20), 8: (22, 0, 1, 1), 10: (25, 1, 3, 1), 11: (28, 1, 3, 1), 12: (31, 0, 9, 3)},
    "Romana": {1: (3, 1, 9, 3), 2: (4, 1, 3, 1), 3: (5, 0, 1, 0), 4: (6, 2, -3, -3), 5: (7, 2, -9, -9), 8: (8, 1, 1, 1),
               9: (9, 2, -3, -3), 10: (10, 1, 3, 1), 11: (11, 1, 3, 1), 12: (12, 1, 9, 3)},
    "Sebastian": {1: (3, 1, 9, 3), 2: (4, 1, 3, 1), 3: (5, 0, 1, 0), 4: (6, 3, -3, -3), 5: (7, 3, -9, -9), 8: (8, 0, 1, 1),
                  10: (9, 1, 3, 1), 11: (10, 1, 3, 1), 12: (11, 1, 3, 1)},
}
# on their birthday, for a present they like or think fine (HMDS's categories 0-3, as FoMT's 1-3): then worth 5 times (both
# games). HMDS's own lines, but Sebastian's (his line 2: "For me? Are you sure? Thank you very much.") never says it is his
# birthday, so his is new (Seth's wish, 2026-12-19), in HMDS's way of writing (\x81c its "...")
BIRTHDAY_LINE = {"Lumina": (5, 1), "Romana": (2, 1),
                 "Sebastian": (b"A birthday present?\nFor me?\nOh my\x81c\x05At my age, I seldom get one.\nThank you very much, truly.\x05", 1)}
# the first time she talks to them, as FoMT's townspeople (Func086, then Proc083 marks them met; a present waits for the next
# talk): neither game has these (FoMT has no villa; HMDS's three never introduce themselves), so they are new (Seth's wish,
# 2026-12-19), in HMDS's way of writing and from what HMDS tells of them. Nothing in them says whether she is a girl or a boy.
INTRO = {
    "Lumina": (b"Oh! Um\x81c hello.\nYou must be the farmer\nfrom Mineral Town.\x05\x0cI'm Lumina. I live here\nwith my grandma, Romana.\x05\x0c"
               b"I play the piano most days.\nPlease come and listen\nsometime.\x05", 1),
    "Romana": (b"My, a visitor.\nYou must be the farmer\nfrom Mineral Town.\x05\x0cI am Romana.\nThis villa is my home.\x05\x0c"
               b"Mind your manners here.\nSebastian will see to\nanything you need.\x05", 0),
    "Sebastian": (b"Welcome to the villa.\nI am Sebastian, butler to\nMs. Romana and Miss Lumina.\x05\x0c"
                  b"If there is anything you\nneed, please do not\nhesitate to ask.\x05", 1),
}
NEUTRAL, ANIMAL = 3, 8                           # an item HMDS has not (Honey, Miso Soup...): as one it thinks nothing of;
                                                 # an animal in the farmer's arms (Func041 2, 3): HMDS's for animals
NOT_TAKEN = gifts.NONE                           # HMDS has the item but no answer for it (Butter, Book...): not a present
FOMT_KEPT = [37, 38, 39, *range(59, 79), 80, 82, 84, 93, 94]   # articles FoMT's townspeople never take (vanilla script 1025's
                                                 # var_0 = 6: the jewels, the girls' things, albums, Photo, Invitation...)

ROOM = {"Lumina": LUMINA_ROOM, "Romana": ROMANA_ROOM, "Sebastian": KITCHEN}
WIDTH, NAME_WIDTH, PAGE = 28, 12, 3              # goddess.check's: 28 characters a line (the farmer's name as 12), 3 lines a page


def words(s):
    """HMDS's line as plain words: its full-width spaces and line breaks become spaces; its pages are kept"""
    s = s.replace(b"\x81@", b" ").replace(b"\x81\x99", b"!").replace(b"\x81\xcd", b"!").replace(b"\x81\xf4", b"!")
    pages, out = [p for p in re.split(rb"\x05\x0c|\x05", s) if p.strip()], []
    for p in pages:
        p = re.sub(rb"\s+", b" ", p.replace(b"\n", b" ")).strip()
        if out and not re.search(rb"([.!?]|\x81c)[\"']?$", out[-1]): out[-1] += b" " + p   # HMDS's page ended mid-sentence
        else: out.append(p)
    return out


def lines_of(text):
    """text's words in lines of WIDTH, the farmer's name counted as NAME_WIDTH"""
    lines, line = [], []
    width = lambda ws: sum(NAME_WIDTH if w == b"\xff$" else len(w) for w in ws) + len(ws) - 1
    for w in text.replace(b"\xff$", b" \xff$ ").split():
        if line and width(line + [w]) > WIDTH: lines.append(line); line = []
        line.append(w)
    lines.append(line)
    return [b" ".join(l).replace(b" \xff$ ", b" \xff$").replace(b"\xff$ ", b"\xff$") for l in lines]


def wrap(page):
    """a page's text in pages of PAGE lines, a sentence not split between two pages unless it is longer than one"""
    sentences = re.split(rb"(?:(?<=[.!?])|(?<=\x81c)) (?=\S)", page)
    sentences = [x for x in sentences if x]
    pages, now = [], b""
    for x in sentences:
        both = now + b" " + x if now else x
        if len(lines_of(both)) <= PAGE: now = both; continue
        if now: pages.append(lines_of(now))
        now = x
        while len(lines_of(now)) > PAGE:                  # one sentence longer than a page
            ls = lines_of(now); pages.append(ls[:PAGE]); now = b" ".join(ls[PAGE:])
    if now: pages.append(lines_of(now))
    return pages


def fomt_text(strings, numbers):
    """the lines (their numbers in HMDS's script, or text of our own written as HMDS's), as one mary string: pages of at most 3 lines"""
    pages = [p for n in numbers for page in words(strings[n] if isinstance(n, int) else n) for p in wrap(page)]
    out = r"\x05\x0C".join(r"\r\n".join(escape(l) for l in p) for p in pages) + r"\x05"
    return out


def escape(b):
    out = ""
    i = 0
    while i < len(b):
        c = b[i]
        if b[i:i + 2] == b"\xff$": out += r"\xFF!"; i += 2; continue      # the farmer's name: HMDS's code, FoMT's
        if c >= 0x80: out += f"\\x{c:02X}"; i += 1; continue
        out += '\\"' if c == 34 else chr(c); i += 1
    return out


def talk(name, place, title, first_face):
    """first_face: the number FoMT's portraits give the first of faces_used(). Holding something they take: their answer
    to it, then the friendship it is worth (FoMT's: a wrapped one a quarter more) and it is theirs (not an animal);
    else what they say that day, which counts as talked to (FoMT's Proc083). The last look at the record (Func07F) puts what
    changed into STORE at once (people.c's ds_sync, before each look)."""
    s = dstext.strings(dict((p[0], p[3]) for p in PEOPLE)[name]); kinds = LINES[name]; used = faces_used()
    face = lambda e: first_face + used.index((name, e))
    consts, cases = "", {}
    def const(c, numbers):
        nonlocal consts
        text = fomt_text(s, numbers); assert len(text) < 2000
        for line in re.split(r"\\x05\\x0C|\\r\\n|\\x05", text):
            assert len(line.replace(r"\xFF!", "N" * NAME_WIDTH).replace(r"\x81", "")) <= WIDTH + 1, (name, line)
        consts += f'    const {c} = "{text}"\n'
    for kind, sets in kinds.items():
        cases[kind] = []
        for i, (numbers, e) in enumerate(sets):
            const(f"{kind.upper()}_{i}", numbers); cases[kind].append((f"{kind.upper()}_{i}", face(e)))
    for c, (line, e, _, _) in GIFTS[name].items(): const(f"GIFT_{c}", [line])
    def choose(kind):
        names = cases[kind]
        say = lambda n, indent: f"{indent}Proc030({n[1]})\n{indent}TalkMessage({n[0]})\n"
        if len(names) == 1: return say(names[0], "            ")
        body = "".join(f"                case {i}\n                {{\n{say(n, '                    ')}                }}\n" for i, n in enumerate(names[:-1]))
        body += f"                default\n                {{\n{say(names[-1], '                    ')}                }}\n"
        return f"            switch Func03D(0, {len(names) - 1})\n            {{\n{body}            }}\n"
    # what each held item is to them
    known = gifts.categories(name)
    def items(kind, func, count):
        by = {}
        for n in range(count):
            c = NOT_TAKEN if kind == 1 and n in FOMT_KEPT else known.get((kind, n), NEUTRAL)
            if c not in GIFTS[name] and c != NOT_TAKEN: c = NEUTRAL
            by.setdefault(c, []).append(n)
        body = "".join(f"                    case {', '.join(map(str, ns))}\n                    {{\n                        var_1 = {c}\n                    }}\n"
                       for c, ns in sorted(by.items()))
        return f"                switch {func}()\n                {{\n{body}                }}\n"
    food, article = len(gifts.fomt_items("food")), len(gifts.fomt_items("article"))
    answers = "".join(f"                case {c}\n            {{\n                Proc030({face(e)})\n                TalkMessage(GIFT_{c})\n            }}\n"
                      for c, (line, e, _, _) in GIFTS[name].items())
    line, e = BIRTHDAY_LINE[name]; const("BIRTHDAY", [line])
    const("INTRO", [INTRO[name][0]])
    liked = " || ".join(f"var_1 == {c}" for c in (0, 1, 2, 3) if c in GIFTS[name])
    worth = lambda k: "".join(f"                case {c}\n                {{\n                    var_2 = {g[k]}\n                }}\n" for c, g in GIFTS[name].items())
    return f"""{consts}    var var_0, var_1, var_2
    var_0 = GetEntityFacing({place})
    SetEntityFacing({place}, GetOppositeFacing(GetEntityFacing(0)))
    TalkOpen()
    Proc02D({title})
    var_1 = {NOT_TAKEN}
    if Func086({place}) == 0
    {{
        Proc030({face(INTRO[name][1])})
        TalkMessage(INTRO)
        TalkClose()
        Proc083({place})
        var_1 = -1
    }}
    else if Func040() == 0
    {{
        switch Func041()
        {{
            case 0
            {{
{items(0, "Func043", food)}            }}
            case 1
            {{
{items(1, "Func044", article)}            }}
            case 2, 3
            {{
                var_1 = {ANIMAL}
            }}
        }}
    }}
    if var_1 != {NOT_TAKEN} && var_1 != -1
    {{
        if ({liked}) && Func07E({place})
        {{
            Proc030({face(e)})
            TalkMessage(BIRTHDAY)
        }}
        else
        {{
            switch var_1
            {{
{answers}            }}
        }}
        var_2 = 0
        if Func088({place}) == 0
        {{
            switch var_1
            {{
{worth(2)}            }}
        }}
        else
        {{
            switch var_1
            {{
{worth(3)}            }}
        }}
        if Func07E({place})
        {{
            var_2 *= 5
        }}
        if Func042()
        {{
            var_2 = var_2 + var_2 / 4
        }}
        Proc080({place}, var_2)
        TalkClose()
        if var_1 != {ANIMAL}
        {{
            Proc046()
        }}
        Proc087({place})
    }}
    else if var_1 == {NOT_TAKEN}
    {{
        if GetEntityLocation({place}) == {valley.LOCATION[6]}
        {{
{choose("garden")}        }}
        else if GetEntityLocation({place}) == {ROOM[name]}
        {{
{choose("room")}        }}
        else
        {{
{choose("home")}        }}
        TalkClose()
        Proc083({place})
    }}
    var_2 = Func07F({place})
    SetEntityFacing({place}, var_0)
"""


# --- their pictures
def palette_row(b, ext, row):
    """a row of HMDS's OBJ extended palette ext, as the running game builds it in VRAM (checked for 3 by its colours on
    screen; 2 by its first rows, the same way): rows 0-13 run on from the file's row FIRST[ext], row 14 is the file's
    ext + 9, row 15 its ext + 2"""
    FIRST = {2: 18, 3: 28}
    file_row = FIRST[ext] + row if row < 14 else ext + (9 if row == 14 else 2)
    o = len(b) - 32 * chara.PALETTES + 32 * file_row
    return bytes(b[o:o + 32])


def frames_of(b, block):
    """(tiles of each of the 12 cells: 4bpp, 1D, 16 tiles of 32 bytes, the palette)"""
    x0, y0 = BOX; tiles, rows = [], set()
    ext, = {a2 >> 12 for c in range(12) for _, _, a2 in block[1][c]}
    for c in range(12):
        px = chara.cell_pixels(b, block, c); pic = bytearray(512)
        for (x, y), v in px.items():
            x, y = x - 32 - x0, y - 56 - y0; assert 0 <= x < 32 and 0 <= y < 32, (x, y)
            rows.add(v >> 4); t = (y // 8) * 4 + x // 8; o = 32 * t + (y % 8) * 4 + (x % 8) // 2
            pic[o] |= (v & 15) << (4 * (x & 1))
        tiles.append(bytes(pic))
    assert len(rows) == 1, rows
    return tiles, palette_row(b, ext, rows.pop())


def pictures():
    """steps of each animation (frame number, frames shown), the frames' tiles, which person's palette each frame takes"""
    b, blocks = chara.blocks(); anims, tiles, pals, owner = [], [], [], []
    for who, (_, _, k, _) in enumerate(PEOPLE):
        block = blocks[k]; cells, ds_anims = block[1], block[2]
        assert len(cells) >= 12 and len(ds_anims) >= 8
        t, p = frames_of(b, block); first = len(tiles); tiles += t; pals.append(p); owner += [who] * len(t)
        for base in (0, 4):                                                  # standing, walking
            for f in range(4):
                anims.append([(FRAME + first + cell, shown) for cell, shown in ds_anims[base + DS_FACING[f]]])
    return anims, tiles, pals, owner


# --- the code
def data_header(anims, tiles, pals, owner, names):
    out = [f"#define DS_ANIMS {len(anims)}\n#define DS_FRAMES {len(tiles)}\n#define DS_PEOPLE {len(PEOPLE)}\n"]
    out.append("static const u16 ds_steps[] = {" + ", ".join(f"{f}, {n}" for a in anims for f, n in a) + "};\n")
    starts, k = [], 0
    for a in anims: starts.append(k); k += len(a)
    out.append("static const u8 ds_step_at[] = {" + ", ".join(map(str, starts)) + "};\n")
    out.append("static const u8 ds_step_count[] = {" + ", ".join(str(len(a)) for a in anims) + "};\n")
    out.append("static const u8 ds_owner[] = {" + ", ".join(map(str, owner)) + "};\n")
    out.append("static const u32 ds_tiles[][128] __attribute__((aligned(4))) = {\n" + ",\n".join(
        "{" + ", ".join(f"{w:#x}" for w in struct.unpack("<128I", t)) + "}" for t in tiles) + "};\n")
    out.append("static const u16 ds_pals[][16] __attribute__((aligned(4))) = {\n" + ",\n".join(
        "{" + ", ".join(f"{w:#x}" for w in struct.unpack("<16H", p)) + "}" for p in pals) + "};\n")
    out.append("__attribute__((used)) const char *const ds_names[] = {" + ", ".join(f'"{n}"' for n in names) + "};\n")
    return "".join(out)


def routines_header(talks):
    out, all_days = [], days()
    for who, (name, place, _, _) in enumerate(PEOPLE):
        for r, day in enumerate(all_days[name], 1):
            paths = []
            for i, (t, (loc, x, y, facing, *walking)) in enumerate(day):
                pts = walking[0] if walking else []
                if pts:
                    out.append(f"static const short points_{who}_{r}_{i}[] = {{ " + ", ".join(f"{m}, {c}, {a}, 0" for m, c, a in pts) + " };\n")
                out.append(f"static const Path path_{who}_{r}_{i} = {{ {f'points_{who}_{r}_{i}' if pts else 0}, {len(pts)}, {x}, {y}, {loc | facing << 10} }};\n")
                paths.append(f"{{ {t}, &path_{who}_{r}_{i} }}")
            out.append(f"static const Entry entries_{who}_{r}[] = {{ {', '.join(paths)} }};\n")
            out.append(f"static const Day day_{who}_{r} = {{ {len(day)}, entries_{who}_{r} }};\n")
        out.append(f"static const Day *const days_{who}[3] = {{ 0, &day_{who}_1, &day_{who}_2 }};\n")
    out.append("static const Routines ds_routines[DS_PEOPLE] = {" + ", ".join(f"{{ ds_select, 3, days_{w} }}" for w in range(len(PEOPLE))) + "};\n")
    out.append("static const u16 ds_talk[DS_PEOPLE] = {" + ", ".join(map(str, talks)) + "};\n")
    out.append("static const u8 ds_place[DS_PEOPLE] = {" + ", ".join(str(p[1]) for p in PEOPLE) + "};\n")
    out.append("const u8 ds_birthday[DS_PEOPLE] = {" + ", ".join(str(s | (d - 1) << 2) for s, d in birthdays()) + "};\n")
    return "".join(out)


PUPPY_JUMP = 0x37BB8                             # husband.py's: puppy_hook behind ldr r3, [pc] / bx r3
ANIM_JUMP, FRAME_JUMP = 0x5E760, 0x5E790         # build.py's: anim_data_hook, frame_data_hook, the same way
NAME_FUNC = 0x9FE3C                              # 0809FE3C: a name by number, 0-42
NAME_OLD = bytes.fromhex("00b500222a2900d8")


def add_people(rom, b):
    """b: places.Builder (after the mansion's). Their talk scripts now, the code when the places are put in."""
    first_face = struct.unpack_from("<H", rom, FACES_PACK - 0x08000000)[0]      # after FoMT's portraits
    talks = [b.script(talk(name, place, NAME + i, first_face)) for i, (name, place, _, _) in enumerate(PEOPLE)]
    b.extra.append(lambda rom, space: install(rom, space, talks))


def read_pack(rom, at):
    """build.py's: animations, frames, objects, tiles, palettes, affine, steps"""
    out = []
    for size in (4, 16, 8, 32, 32, 8, 4):
        n = struct.unpack_from("<H", rom, at)[0]
        out.append([bytes(rom[at + 4 + i * size:at + 4 + (i + 1) * size]) for i in range(n)]); at += 4 + n * size
    return out


def add_faces(rom, space):
    """FoMT's portraits with theirs after them (faces.fomt_face: HMDS's, scaled down), put in anew; the code pointed at it"""
    o = FACES_PACK - 0x08000000; pack = read_pack(rom, o)
    for name, e in faces_used():
        objects, tiles, palette = faces.fomt_face(FACE_SECTION[name], e)
        pack[0].append(struct.pack("<HH", 1, len(pack[6]))); pack[6].append(struct.pack("<HH", len(pack[1]), 0))
        pack[1].append(struct.pack("<8H", len(objects), len(pack[2]), len(tiles), len(pack[3]), 1, len(pack[4]), 0, 0))
        pack[2] += [struct.pack("<4H", a0, a1, t, 0) for a0, a1, t in objects]; pack[3] += tiles; pack[4].append(palette)
    blob = b"".join(struct.pack("<HH", len(part), 0) + b"".join(part) for part in pack)
    at = space.put(blob)
    for ref in FACES_REFS:
        assert places.u32(rom, ref) == FACES_PACK, hex(ref); struct.pack_into("<I", rom, ref, at)
    return len(faces_used())


def install(rom, space, talks):
    d = places.ROOT / "build/obj"
    n_faces = add_faces(rom, space)
    anims, tiles, pals, owner = pictures()
    (d / "people_data.h").write_text(data_header(anims, tiles, pals, owner, [p[0] for p in PEOPLE]))
    (d / "people_routines.h").write_text(routines_header(talks))
    old = {}
    for name, at in (("OLD_PUPPY", PUPPY_JUMP), ("OLD_ANIM", ANIM_JUMP), ("OLD_FRAME", FRAME_JUMP), ("OLD_FRIEND", FRIEND_FUNC)):
        assert struct.unpack_from("<HH", rom, at) == (0x4B00, 0x4718), hex(at); old[name] = places.u32(rom, at + 4)
    assert rom[NAME_FUNC:NAME_FUNC + 8] == NAME_OLD
    assert rom[BIRTHDAY_FUNC:BIRTHDAY_FUNC + 8] == BIRTHDAY_OLD
    old["OLD_MAP_FRAME"] = places.u32(rom, MAP_FRAME); assert old["OLD_MAP_FRAME"] & 1 and old["OLD_MAP_FRAME"] != 0x080A64B9
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    code_at = places.BASE + ((len(space.data) + 15) & ~15)
    defs = [f"-D{k}={v:#x}" for k, v in old.items()] + [f"-DDS_ANIM={ANIM}", f"-DDS_FRAME={FRAME:#x}", f"-DDS_NAME={NAME}",
            f"-DDS_RECORDS={RECORDS:#x}", f"-DDS_STORE={STORE_AT}", f"-DDS_FIRST={PEOPLE[0][1]}", f"-DDS_BOX_Y={BOX[1] & 255:#x}", f"-DDS_BOX_X={BOX[0] & 511:#x}"]
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-nostdlib", f"-I{d}", *defs,
        f"-Wl,-Ttext={code_at:#x},-e,0,--build-id=none", places.ROOT / "mod/ds/asm/people.c", "-lgcc", "-o", d / "people.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "people.elf", d / "people.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "people.elf").splitlines() if len(l.split()) == 3}
    assert space.put((d / "people.bin").read_bytes(), 16) == code_at
    for at, name in ((PUPPY_JUMP, "ds_people_hook"), (ANIM_JUMP, "ds_anim_hook"), (FRAME_JUMP, "ds_frame_hook"), (FRIEND_FUNC, "ds_friend_hook")):
        struct.pack_into("<I", rom, at + 4, sym[name] | 1)
    struct.pack_into("<HHI", rom, NAME_FUNC, 0x4B00, 0x4718, sym["ds_name_hook"] | 1)
    struct.pack_into("<I", rom, MAP_FRAME, sym["ds_map_frame"] | 1)
    struct.pack_into("<HHI", rom, BIRTHDAY_FUNC, 0x4B00, 0x4718, sym["ds_birthday_hook"] | 1)
    print(f"people: {', '.join(p[0] for p in PEOPLE)}; {len(anims)} animations, {len(tiles)} frames, {n_faces} portraits, {len((d / 'people.bin').read_bytes())} bytes")
