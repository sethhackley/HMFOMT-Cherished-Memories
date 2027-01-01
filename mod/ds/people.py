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
- Daryl and Leia (Seth's wish, 2026-12-21): the same, in Daryl's lab and Leia's bath under it (interiors.py), as guests of
  Sebastian's and Romana's places (GUESTS), with records 100 and 101 (RECORD); the lab's hatch is hatch()
"""
import functools, re, struct, subprocess
from . import bar, bar_married, bride, chara, cute, dark, dig_events, dig_married, dstext, duck_festival, ducks, faces, festivals, gifts, groom, interiors, keira, keira_married, king, king_scenes, leia, leia_married, lumina, lumina_wife, mansion, mine, nds, places, rock, savetail, sword, sword_swing, town_husband, valley, wedding_guests
from . import lumina as lumina_mod

# (name, place, HMDS block, HMDS script of their everyday talk). Daryl and Leia (Seth's wish, 2026-12-21) are the
# guests of a place: the game has 100 places (0-99, all taken now; the scene keeps them at fixed slots, with its own
# fields right after), so a guest shares one with a host who never goes where the guest is: when the farmer is in one of
# GUESTS' locations, the place holds the guest's own person (pictures, talk, day, record), elsewhere the host's (people.c)
PEOPLE = [("Lumina", 94, 5, 1226), ("Romana", 95, 3, 1239), ("Sebastian", 96, 4, 1242),
          ("Daryl", 96, 18, 1121), ("Leia", 95, 45, 1225), ("Muffy", 17, 1, 1232), ("Griffin", 18, 21, 1216),
          ("Kai", 26, 36, None), ("Vesta", 24, 11, None), ("Hardy", 20, 15, None), (keira.NAME, keira.PLACE, keira.BLOCK, keira.TALK), ("Carter", 10, 9, 1116), ("Flora", 11, 10, 1124), ("Nami", 14, 2, None), ("Ruby", 15, 13, None), ("Rock", 13, 14, 1330),
          ("Harvest King", 94, None, None)]
# Rock (Seth, 2026-12-23) and the two his inn scene needs (Nami, Ruby: HMDS's sprites, Cute's portraits) have places of the
# game's whose people never come to the valley (Thomas, Harris, Ellen): theirs anywhere in the valley (people.c's borrow)
BORROWED = {"Rock": 13, "Nami": 14, "Ruby": 15, "Muffy": 17, "Griffin": 18, "Kai": 26, "Vesta": 24, "Hardy": 20, "Carter": 10, "Flora": 11, keira.NAME: keira.PLACE}
# Kai, Vesta and Dr. Hardy (Seth, 2026-12-25: in Muffy's and Griffin's heart events, bar.py) in the places of FoMT's Kai,
# Doug and the Doctor: Kai's own and the Doctor's for theirs, HMDS's sprites (character.bin 36, 11, 15: HMDS's person - 4, as Ruby's and Rock's)
# Carter the archaeologist and Flora (Seth, 2026-12-28; the mine: mine.py) in Basil's and Anna's, never in the valley
# Muffy and Griffin (Seth, 2026-12-24) in Jeff's and Sasha's: the Blue Bar's people, never in the valley themselves
EXTRAS = ("Kai", "Vesta", "Hardy", "Nami", "Ruby")   # only in a scene (Rock's; Muffy's and Griffin's): away all day, one line if talked to after it
KING = "Harvest King"                             # not HMDS's: his pictures, portrait and lines are king.py's
LAB, LEIAS = interiors.LOCATION[interiors.LAB], interiors.LOCATION[interiors.BASEMENT]       # (BASEMENT: basement.c's flags)
SPRING = valley.LOCATION[17]                     # the big tree's place, his spring in it (king.py)
LEIA_TUB = (188, 72)                            # where HMDS's scenes have her: leaning on her bath's edge (leia_tub)
GUESTS = {"Daryl": ("Sebastian", (LAB, LEIAS)), "Leia": ("Romana", (LEIAS,)), KING: ("Lumina", (SPRING,))}    # whose place, where
HOSTS = [p for p in PEOPLE if p[0] not in GUESTS and p[0] not in BORROWED]
assert PEOPLE[:len(HOSTS)] == HOSTS and [p[1] for p in HOSTS] == list(range(HOSTS[0][1], HOSTS[0][1] + len(HOSTS)))
EXTRA = 100                                      # the guests' records (Func07F...), past the places: people.c's ds_friend_hook
RECORD = {p[0]: p[1] if p in HOSTS else EXTRA + i - len(HOSTS) for i, p in enumerate(PEOPLE)}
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
# the first two guests' after the last day (people.c's DS_STORE2), then a mark ("K") and the later guests' (DS_STORE3)
STORE_END = STORE_AT + 4 + 3 * len(HOSTS) + 2 + 2 + 3 * len(GUESTS) + 1
# the Harvest King's as the girl's to marry (Seth, 2026-12-22): STORE 983-999 (before basement.c's mark at 1000), "KM" then
# his love (2 bytes: his record's +20, as the engine's love records), the rest kept for his proposal, wedding and family
KING_STORE, KING_STORE_END = 983, 1000
# the valley's residents added after Rock (Muffy and Griffin, Seth 2026-12-24) in the save's tail (savetail.py: STORE
# numbers from savetail.STORE_AT are its bytes; till the tail, STORE 937-982, the last 15 things put down's): "VR", then
# each one's friendship, +9, +10 (people.c's at_), then the love of the one of them a save may court (Muffy the boy's,
# Griffin the girl's: 2 bytes), then their scenes seen (events in bits 0-2, the rival scenes in bits 3-5); the rest is
# free for more
RESIDENTS_STORE, RESIDENTS_END = savetail.STORE_AT, savetail.STORE_AT + savetail.OLD_RESIDENTS[1] - savetail.OLD_RESIDENTS[0]
RESIDENTS = ("Muffy", "Griffin")
DIGGERS = ("Carter", "Flora")
assert RESIDENTS_END - savetail.STORE_AT <= savetail.EXTRA
assert STORE_END <= 740                          # patches.py's STORE_AT
BASEMENT = [f"-DWIPE_END={WIPE_END}"]
BIRTHDAYS = 0x0215A6D0                           # HMDS arm9: a person's birthday, season * 30 + day - 1, by 020A7834's number
HMDS_PERSON = {"Romana": 5, "Sebastian": 6, "Lumina": 7, "Daryl": 22, "Leia": 49, "Rock": 18, "Nami": 4, "Ruby": 17, "Muffy": 3, "Griffin": 4, "Kai": 40, "Vesta": 15, "Hardy": 19, "Carter": 13, "Flora": 14, keira.NAME: keira.PERSON}   # HMDS's numbers for people (their scripts' own: call 0x6a)
BIRTHDAY_FUNC = 0x9FE74                          # FoMT's birthday of a person (Func07E: the date's byte 0x11 & 0x7F, season | day - 1 << 2), 1-42
BIRTHDAY_OLD = bytes.fromhex("f0b557464e464546")


def birthdays():
    """[(season from 0, day from 1)] for PEOPLE, from HMDS's own table (Romana Spring 2, Sebastian Fall 23, Lumina Spring 29,
    Daryl Summer 29, Leia Summer 30)"""
    a = nds.arm9(); index = {5: 3, 6: 4, 7: 5, 22: 20, 49: 47, 18: 16, 4: 2, 17: 15, 3: 1, 40: 38, 15: 13, 19: 17, 13: 11, 14: 12, keira.PERSON: 48}   # 020A7834: person -> row, from its code (HMDS person - 2 for these)
    out = []
    for name, *_ in PEOPLE:
        if name == KING: out.append(king.BIRTHDAY); continue
        b = a[BIRTHDAYS - 0x02000000 + index[HMDS_PERSON[name]]]; out.append((b // 30, b % 30 + 1))
    return out


FRIEND_FUNC = 0xA06B0                            # the record of 1-42 (husband.py puts special.c's hook there): ours in front
GET_FLAG, SET_FLAG = 0x4590C, 0x48FFC              # script flags (build.py's romance.s hooks, special.c's in front): ours in front
PAGE_JUMP = 0x61644                              # the status screen's spouse page (husband.c's page_hook): ours in front
SPOUSE_FUNC, ENGAGED_FUNC = 0xA0490, 0xA041C      # whom she is married or engaged to (the same)
CHOSEN_FLAG = 2000                               # people.c: she has said yes to the Harvest King (no table: people.c answers it)
def king_defines():
    """people.c's numbers for the King as her husband"""
    import romance
    kappa = romance.FLAG[378]; assert [romance.FLAG[m] for m in range(378, 389)] == list(range(kappa, kappa + 11))
    place = [p[1] for p in PEOPLE if p[0] == KING][0]
    return [f"-DDS_KAPPA_FLAG={kappa}", f"-DDS_CHOSEN_FLAG={CHOSEN_FLAG}", f"-DDS_KING_PLACE={place}", f"-DDS_FIRST_PLACE={places.FIRST_PLACE}",
            f"-DDS_KING_BED={king_anim('bed')}", f"-DDS_LUMINA_BED={LUMINA_BED}",
            f"-DDS_ROCK_BED={ROCK_BED}", f"-DDS_MUFFY_BED={MUFFY_ASLEEP}", f"-DDS_GRIFFIN_BED={GRIFFIN_ASLEEP}", f"-DDS_KEIRA_BED={KEIRA_ANIM}", f"-DDS_LEIA_TUB={LEIA_TUB_ANIM}", f"-DDS_LEIA_SWIM={LEIA_SWIM_ANIM}", f"-DDS_LEIA_SURF={leia.SURF}", f"-DDS_LEIA_SPOT={leia.SEA_AT[1]}", f"-DDS_LEIA_ASLEEP={LEIA_ASLEEP}", f"-DDS_LEIA_CHOSEN_FLAG={leia_married.CHOSEN_FLAG}", f"-DDS_FARM={FARM}", f"-DDS_POND_X={leia_married.POND[0]}", f"-DDS_POND_Y={leia_married.POND[1]}", f"-DDS_LEIA_ROOM={LEIAS}", f"-DDS_LAB={LAB}", f"-DDS_LEIA_X={LEIA_TUB[0]}", f"-DDS_KEIRA_EVENTS_FLAG={keira.EVENTS_FLAG}", f"-DDS_KEIRA_GEM_FLAG={keira.GEM_FLAG}",
            f"-DDS_DIG_EVENTS_FLAG={dig_events.EVENTS_FLAG}", f"-DDS_DIG_RIVAL_FLAG={dig_events.RIVAL_FLAG}", f"-DDS_BED_FLAG={dig_events.BED_FLAG}",
            f"-DDS_WIFE_FLAG={bar_married.WIFE_FLAG}", f"-DDS_RES_CHOSEN_FLAG={bar_married.CHOSEN_FLAG}", f"-DDS_RES_WEDDING_FLAG={bar_married.WEDDING_FLAG}",
            f"-DDS_CARTER_BED={CARTER_ASLEEP}", f"-DDS_FLORA_BED={FLORA_ASLEEP}", f"-DDS_KEIRA_ASLEEP={KEIRA_ASLEEP}", f"-DDS_KEIRA_CHOSEN_FLAG={keira_married.CHOSEN_FLAG}", f"-DDS_KEIRA_ROOM={mine.KEIRA_ROOM}", f"-DDS_KEIRA_BED_X={mine.BED_CELLS[0][0]}", f"-DDS_KEIRA_BED_Y={mine.BED_CELLS[0][1]}", f"-DDS_DIG_CHOSEN_FLAG={dig_married.CHOSEN_FLAG}", f"-DDS_DIG_VISIT_FLAG={dig_married.VISIT_FLAG}", f"-DDS_DIG_WEDDING_FLAG={dig_married.WEDDING_FLAG}",
            f"-DDS_FALL_FLAG={romance.FLAG[town_husband.FALL_SEEN]}"]


FEATHER_JUMP = 0x2FBE0
PERSON_JUMP = 0x2FAF0                            # the feather shown to someone (special.c's hook there): people.c's ds_person_hook in front
LUMINA_FEATHER = None                            # a tool used on water: the Goddess's spring, the Kappa's lake (special.c), ours
ROCK_FEATHER = None
BAR_FEATHERS = None                              # Muffy's, Griffin's, and over the counter (bar.py)
DIG_FEATHERS = None                              # Carter's, Flora's
KEIRA_FEATHER = None
LEIA_FEATHER = None
FEATHER_SCRIPT = None


def spring_header():
    """people.c's ds_feather_spring: the cells (8 pixels each) of his spring's water and its solid shore that she can face
    (valley.PRESS_WATER, valley.press_shore), a row of bits each from DS_SPRING_X, and the script the feather starts"""
    from . import maps
    (k, _), x0, _, y0, _ = valley.piece(17)
    sec = maps.sections(k); w = maps.size(sec)[0]; a = sec["attr"]
    (cx0, cx1, cy0, cy1), _ = valley.PRESS_WATER[17][0]
    cells = {(x, y) for y in range(cy0, cy1) for x in range(cx0, cx1) if a[y * w + x] in valley.RIVER}
    cells |= set(valley.press_shore(17, k, a, w, False))
    xs = [c[0] for c in cells]; ys = [c[1] for c in cells]; bx, by = min(xs), min(ys)
    assert max(xs) - bx < 32
    rows = [sum(1 << (x - bx) for x in range(bx, max(xs) + 1) if (x, y) in cells) for y in range(by, max(ys) + 1)]
    return (f"#define DS_SPRING_LOC {SPRING}\n#define DS_SPRING_X {bx - x0}\n#define DS_SPRING_Y {by - y0}\n#define DS_SPRING_ROWS {len(rows)}\n"
            f"#define DS_SPRING_SCRIPT {FEATHER_SCRIPT}\nstatic const u32 ds_spring_cells[] = {{ {', '.join(f'{r:#x}' for r in rows)} }};\n")

LOVE_FUNC = 0xA0878                              # the love record (husband.py puts special.c's hook there): ours in front
SCENE_END = 0xE5ECC                              # the end of the map's scene, in its vtable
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
    room, desk = spot(LUMINA_ROOM, 19, 16, LEFT), spot(ROMANA_ROOM, 10, 14, DOWN)
    piano = (HALL, 324, 232, DOWN)               # in front of the grand piano's stool (the hall's bottom right), facing the keys (Seth, 2026-12-23)
    kitchen, hall, bed = spot(KITCHEN, 10, 13, UP), spot(HALL, 30, 28, DOWN), spot(SEBASTIAN_ROOM, 20, 14, DOWN)
    night = (CLOCK(22), AWAY)                                      # in bed, as FoMT's people are: not to be seen
    def visit(t_out, cell, facing, t_in, before, after):
        """indoors (before), out to the garden at t_out, back in at t_in (then after)"""
        out, _ = outside(t_out, cell, facing); back, end = inside(t_in, cell)
        return out + back + [(end, after)]
    romana = visit(CLOCK(10), (47, 13), DOWN, CLOCK(12), desk, desk)          # in front of the house: the cherry trees hide one
    sebastian = visit(CLOCK(8), (47, 17), RIGHT, CLOCK(11), kitchen, hall)    # his flowers
    lab, bath = spot(LAB, 25, 10, UP), (LEIAS, *LEIA_TUB, DOWN)            # at his desk; in her bath (36's 25, 10; 37's tank)
    # after her yellow (leia.py): by the water at night, till SEA_TILL; else in the sea
    # (out of the sea and back into it, to be seen: Seth, 2026-12-31: "leia sea has her teleport or pop in to her spot at 8pm")
    (x, y), far = leia.SEA_AT, leia.SEA_FAR; swim = -(-(far - y) // SPEED); come, go = CLOCK(leia.SEA_FROM), CLOCK(24 + leia.SEA_TILL)
    sea = [(0, AWAY), (come, (leia.BEACH, x, far, UP, [(swim, y, 1)])), (come + swim, (leia.BEACH, x, y, DOWN)),
           (go, (leia.BEACH, x, y, DOWN, [(swim, far, 1)])), (go + swim, AWAY)]
    return {
        "Daryl": ([(0, lab), night], [(0, lab), night]),
        "Leia": ([(0, bath)], [(0, bath)], sea),
        KING: ([(0, AWAY)], [(0, AWAY)]),                                     # in his spring: out of it only in his scene                                   # a mermaid in a bath: there day and night
        "Lumina": lumina_days(room, piano, night),
        "Rock": rock_days(),
        **bar_days(),
        **dig_days(),
        keira.NAME: ([(0, (mine.KEIRA_ROOM, *keira.AT, DOWN))],) * 2,          # asleep, day and night
        "Nami": ([(0, AWAY)], [(0, AWAY)]), "Ruby": ([(0, AWAY)], [(0, AWAY)], [(0, RUBY_INN)]),   # only in scenes; the inn's counter for the rest of the day of one there (people.c's ds_ruby_inn)
        **{n: ([(0, AWAY)], [(0, AWAY)]) for n in ("Kai", "Vesta", "Hardy")},     # only in Muffy's and Griffin's (bar.py)
        "Romana": ([(0, desk)] + romana + [night], [(0, desk), night]),
        "Sebastian": ([(0, kitchen)] + sebastian + [(CLOCK(17), kitchen), (CLOCK(21), bed), night],
                      [(0, kitchen), (CLOCK(11), hall), (CLOCK(17), kitchen), (CLOCK(21), bed), night]),
    }


# Lumina's days: HMDS's (Seth found them, 2026-12-23): out of the front door at 8:00 to the King's spring (Sunday to Friday),
# the beach (Saturday) or the inn (when it rains), there till 13:00 (the beach till 13:20), then home. HMDS's walks take
# her to the spring by 10:30 and the beach by 10:00; FoMT's pace (SPEED) by 10:32 and 9:50. Indoors before and after
# (HMDS: "inside mansion"): her room, and back home the piano till 18:00 (Seth's), then her room, away at 22:00 as FoMT's.
LUMINA_SPRING = (17, 24, 22)                     # below the water (the big tree's map 9: its rows 8-20), facing it
LUMINA_BEACH = (12, 28, 30)                      # where she watches the Duck Festival
INN_MAT = (125, 59)                              # the inn's door mat on the road (interiors.outside: its door (2, 124, 57))
LUMINA_INN = (interiors.LOCATION[25], 8 * 18, 8 * 18, UP)   # in its hall, at the counter's left half, facing it
SATURDAY = 6                                     # FoMT's weekdays from Sunday (husband.c)


def lumina_days(room, piano, night):
    """her days: [Sunday to Friday, rain, Saturday] (people.c picks the third: routines_header)"""
    def day(goal, facing, back_at, inside=None):
        there = route(DOOR_CELL, goal)
        go, _ = walk_route(CLOCK(8), there, facing)
        if inside: go[-1] = (go[-1][0], inside)            # in at the door
        back, home = walk_route(back_at, there[::-1], UP)
        assert home < CLOCK(18), home
        return [(0, room)] + go + back[:-1] + [(home, piano), (CLOCK(18), room), night]
    i, _, _ = interiors.piece_of(2, *INN_MAT)
    return (day(LUMINA_SPRING, UP, CLOCK(13)), day((i, *INN_MAT), UP, CLOCK(13), LUMINA_INN),
            day(LUMINA_BEACH, DOWN, CLOCK(13, 20)))


# Rock's days (Seth, 2026-12-23: HMDS's): in his room at the Inner Inn (room 31, upstairs: HMDS Cute's) till he sets out; on
# Tuesdays at 10:00 to the Goddess Pond (below the big tree's pond, beside Lumina's place there), at 17:00 to the Blue Bar
# till 22:00, then back to the inn; other days to the beach (there by 10:00) till 17:00, then the inn's hall (behind its
# counter: "helping around the house") till 22:00; away from then, as FoMT's people, whatever the weather (Seth's: "all
# weather"). (Seth's list left his days but Tuesday unmarried blank: these are his married days' places, from the inn.)
TUESDAY = 2
BAR_MAT = (82, 55)                               # the Blue Bar's door mat on the road (its door (2, 81, 53))
ROCK_ROOM = (interiors.LOCATION[31], 8 * 19, 8 * 14, DOWN)   # his room (HMDS Cute's map 31: where 216 has him)
ROCK_INN = (interiors.LOCATION[25], 8 * 24, 8 * 11, DOWN)
ROCK_BAR = (interiors.LOCATION[22], 8 * 12, 8 * 16, UP)
ROCK_SPRING = (17, 27, 22)                       # facing up, to the pond
ROCK_BEACH = (12, 30, 56)                        # facing down, to the sea
ROCK_MANSION = spot(HALL, 20, 26, DOWN)          # married to Lumina: the mansion's hall in the morning (Seth's "inside mansion")


def way(a, b):
    """route(a, b), or route(b, a) walked back: route() cannot cross a join westward (a person stands on a place's first
    column only coming over it from the west), and Lumina's walks home are her walks out reversed for the same reason"""
    try: return route(a, b)
    except ValueError: return route(b, a)[::-1]


def rock_days():
    """[other days, the same when it rains, Tuesdays] (people.c picks the third: routines_header)"""
    for loc, x, y, _ in (ROCK_ROOM, ROCK_INN, ROCK_BAR):
        k = [k for k, l in interiors.LOCATION.items() if l == loc][0]
        assert all(interiors.at(k, c, y // 8) in valley.WALKABLE for c in (x // 8 - 1, x // 8)), (k, x, y)
    inn = (interiors.piece_of(2, *INN_MAT)[0], *INN_MAT); bar = (interiors.piece_of(2, *BAR_MAT)[0], *BAR_MAT)
    go, _ = walk_route(CLOCK(10), way(inn, ROCK_SPRING), UP)
    to_bar, _ = walk_route(CLOCK(17), way(ROCK_SPRING, bar), UP); to_bar[-1] = (to_bar[-1][0], ROCK_BAR)
    home, end = walk_route(CLOCK(22), way(bar, inn), UP); home[-1] = (end, AWAY)
    tuesday = [(0, ROCK_ROOM)] + go + to_bar + home
    there = way(inn, ROCK_BEACH); trip = walk_route(0, there, DOWN)[1]
    go, _ = walk_route(CLOCK(10) - trip, there, DOWN)
    back, _ = walk_route(CLOCK(17), there[::-1], UP); back[-1] = (back[-1][0], ROCK_INN)
    other = [(0, ROCK_ROOM)] + go + back + [(CLOCK(22), AWAY)]
    # married to Lumina (Seth's, 2026-12-24: HMDS's), living at the mansion: out of its front door at 8:00 (with her, on the
    # days she goes to the spring), the beach by 10:00 and the inn 18:20-22:00 (Tuesdays the spring and the Blue Bar as
    # before), home to the mansion from 22:00 (in by 23:20), then away as the others there
    def home(t, start):
        cells = way(start, DOOR_CELL); entries, end = walk_route(t, cells, UP)
        return entries[:-1] + [(end, AWAY)]
    go, _ = walk_route(CLOCK(8), way(DOOR_CELL, ROCK_BEACH), DOWN)
    wed_other = [(0, ROCK_MANSION)] + go + back + home(CLOCK(22), inn)
    go, _ = walk_route(CLOCK(8), way(DOOR_CELL, ROCK_SPRING), UP)
    wed_tuesday = [(0, ROCK_MANSION)] + go + to_bar + home(CLOCK(22), bar)
    return other, other, tuesday, wed_other, wed_tuesday


# Muffy's and Griffin's days (Seth, 2026-12-24: HMDS's). The Blue Bar (interiors 22), Griffin's room behind it (23), Muffy's
# up the ladder (24). They set out at HMDS's times; FoMT's pace (SPEED) brings them where they go when it does. On
# Wednesdays both go to Mineral Town: out of the valley by the road east of Vesta's (to the trail), away till they come
# back that way. Nights at the bar: HMDS's (Muffy's "17-6 inside the Blue Bar"), so no "away" at 22:00 as FoMT's people.
WEDNESDAY = 3
BAR, GRIFFIN_ROOM, MUFFY_ROOM = (interiors.LOCATION[k] for k in (22, 23, 24))
MUFFY_BED = (MUFFY_ROOM, 8 * 8, 8 * 10, DOWN)    # her room
MUFFY_BAR = (BAR, 8 * 14, 8 * 11, DOWN)          # behind the counter (its rows 12-14), facing the customers
GRIFFIN_BAR = (BAR, 8 * 8, 8 * 11, DOWN)
GRIFFIN_DAY = (GRIFFIN_ROOM, 8 * 12, 8 * 15, DOWN)
MUFFY_INN = (interiors.LOCATION[25], 8 * 9, 8 * 16, DOWN)   # the inn's hall, left of the counter (Lumina's, Rock's elsewhere)
RUBY_INN = (interiors.LOCATION[25], 8 * 23, 8 * 11, DOWN)   # behind its counter, as Cute 305 has her
MUFFY_BRIDGE = (3, 188, 35)                      # the bridge at the road's east end, over the river
MUFFY_SPRING = (17, 21, 22)                      # the Goddess Pond, left of Lumina's place there, facing it


def trail_cell():
    """the road's end east of Vesta's, where one goes on to the mountain trail (and Mineral Town)"""
    rows = valley.to_trail_rows(); y = rows[len(rows) // 2]
    return (valley.EAST_END, valley.width(valley.EAST_END) - valley.ARRIVE - 3, y)


def bar_days():
    """{name: days}: Muffy's [sunny, rain, Wednesday sunny, Wednesday rain, her black event's], Griffin's [other days, the same in rain, Wednesday, his black, blue or yellow event's]"""
    for loc, x, y, _ in (MUFFY_BED, MUFFY_BAR, GRIFFIN_BAR, GRIFFIN_DAY, MUFFY_INN, RUBY_INN):
        k = [k for k, l in interiors.LOCATION.items() if l == loc][0]
        assert all(interiors.at(k, c, y // 8) in valley.WALKABLE for c in (x // 8 - 1, x // 8)), (k, x, y)
    inn = (interiors.piece_of(2, *INN_MAT)[0], *INN_MAT); bar = (interiors.piece_of(2, *BAR_MAT)[0], *BAR_MAT)
    trail = trail_cell()
    def go(t, a, b, facing, inside=None, away=False):
        """a walk from cell a at t to cell b: in at a door (inside), or out of the valley (away)"""
        entries, end = walk_route(t, way(a, b), facing)
        if inside: entries[-1] = (entries[-1][0], inside)
        if away: entries[-1] = (end, AWAY)
        return entries
    sunny = ([(0, MUFFY_BED)] + go(CLOCK(8), bar, MUFFY_BRIDGE, UP) + go(CLOCK(11), MUFFY_BRIDGE, MUFFY_SPRING, UP)
             + go(CLOCK(15), MUFFY_SPRING, bar, UP, MUFFY_BAR))
    rain = [(0, MUFFY_BED)] + go(CLOCK(11, 10), bar, inn, UP, MUFFY_INN) + go(CLOCK(16), inn, bar, UP, MUFFY_BAR)
    to_town = [(0, MUFFY_BED)] + go(CLOCK(8), bar, trail, RIGHT, away=True)
    wed_sunny = to_town + go(CLOCK(16, 10), trail, MUFFY_SPRING, UP) + go(CLOCK(21), MUFFY_SPRING, bar, UP, MUFFY_BED)
    wed_rain = to_town + go(CLOCK(16, 10), trail, inn, UP, MUFFY_INN) + go(CLOCK(21), inn, bar, UP, MUFFY_BED)
    griffin = [(0, GRIFFIN_DAY), (CLOCK(17), GRIFFIN_BAR)]
    # (Wednesdays out two minutes after Muffy: on the same road at the same pace they walked as one, 2026-12-24)
    griffin_wed = [(0, GRIFFIN_BAR)] + go(CLOCK(8, 2), bar, trail, RIGHT, away=True) + go(CLOCK(21, 10), trail, bar, UP, GRIFFIN_BAR)
    # the rest of the day of her black event (15:00-17:00 in the bar, where her day has her from 16:51 only: gone out and
    # in again, no one was at the counter, Seth 2026-12-26): people.c's ds_muffy_bar
    stays = [(0, MUFFY_BAR)]
    return {"Muffy": (sunny, rain, wed_sunny, wed_rain, stays), "Griffin": (griffin, griffin, griffin_wed, [(0, GRIFFIN_BAR)])}


# Carter's and Flora's days (Seth, 2026-12-28). HMDS keeps no list of them its scripts can be asked for; the hours are Seth's
# (2026-12-29, the DS games'; first they were ours, by their talk, HMDS 1116 and 1124): they live in the tent and dig at the
# site. Carter stands before the tent from 7:00 (not in the rain: he goes on about the sun), digs from 8:10 to 18:00; Sundays
# till 17:10, then to the Blue Bar till 22:00. Flora digs from 7:20 to 20:00 and goes to the bridge till about 22:00; Tuesdays off:
# the Goddess Pond by the big tree 10:50-13:10, the bridge till 19:00; in the rain the inn till 18:00
TENT, SITE = interiors.LOCATION[44], mine.HUB_LOCATION
TENT_OUT, CAVE_OUT = (15, 53, 23), (15, 80, 15)  # below the tent's doorway and the cave's
CARTER_SUN = (15, 60, 26)
FLORA_BRIDGE = MUFFY_BRIDGE                      # (Muffy is there in the morning only)
SUNDAY = 0
CARTER_TENT, FLORA_TENT = (TENT, 8 * 12, 8 * 14, DOWN), (TENT, 8 * 19, 8 * 13, DOWN)
def rounds(x, y, facing, *stops):
    """a place in the dig site and the walk about it: stops ("x" or "y", to where, frames waited there, facing), the last back
    at the start. FoMT's own path of the second kind (its townspeople's indoors: 2 is their pace), which the farmer in the way
    holds up; asm/people.c's ds_step shortens the waits by chance"""
    points, at = [], [x, y]
    for axis, to, wait, f in stops:
        at["xy".index(axis)] = to; points.append((to, 2, wait, f | 4 * (axis == "y")))
        assert 32 <= at[0] <= 216 and 80 <= at[1] <= 160 and abs(at[0] - 128) >= 24, at          # on the ground, off the way in
    assert at == [x, y] and len(points) < 32
    return SITE, x, y, facing, points


ROUNDS, DIG_CHANCE = 0x1000, 120                 # asm/people.c's
# Carter left of the way in, Flora right of it: they never meet, nor stop before a doorway (Seth, 2026-12-29: they wander here
# in HMDS; how it moves them was not found in its program, the stops are ours)
CARTER_SITE = rounds(64, 80, UP, ("y", 112, 270, DOWN), ("x", 40, 300, LEFT), ("y", 144, 0, DOWN), ("x", 88, 270, DOWN), ("y", 128, 240, UP),
                     ("x", 104, 270, RIGHT), ("y", 96, 0, UP), ("x", 64, 240, LEFT), ("y", 80, 420, UP))
FLORA_SITE = rounds(192, 104, DOWN, ("y", 136, 270, DOWN), ("x", 208, 270, RIGHT), ("y", 96, 330, UP), ("x", 160, 0, LEFT), ("y", 144, 300, LEFT),
                    ("x", 176, 0, RIGHT), ("y", 120, 240, RIGHT), ("x", 192, 0, RIGHT), ("y", 104, 420, DOWN))
CARTER_BAR = (BAR, 8 * 18, 8 * 16, UP)
FLORA_SPRING = (17, 18, 22)
FLORA_INN = (interiors.LOCATION[25], 8 * 13, 8 * 19, DOWN)


def dig_days():
    """{name: days}: Carter's [dry, rain, Sunday dry, Sunday rain], Flora's [dry, rain, Tuesday dry, Tuesday rain]"""
    for loc, x, y, _ in (CARTER_TENT, FLORA_TENT, CARTER_BAR, FLORA_INN):
        k = [k for k, l in interiors.LOCATION.items() if l == loc][0]
        assert all(interiors.at(k, c, y // 8) in valley.WALKABLE for c in (x // 8 - 1, x // 8)), (k, x, y)
    inn = (interiors.piece_of(2, *INN_MAT)[0], *INN_MAT); bar = (interiors.piece_of(2, *BAR_MAT)[0], *BAR_MAT)
    def go(t, a, b, facing, inside=None):
        entries, end = walk_route(t, way(a, b), facing)
        if inside: entries[-1] = (entries[-1][0], inside)
        return entries
    morning = [(0, CARTER_TENT)] + go(CLOCK(7), TENT_OUT, CARTER_SUN, DOWN) + go(CLOCK(7, 55), CARTER_SUN, CAVE_OUT, UP, CARTER_SITE)
    morning_rain = [(0, CARTER_TENT)] + go(CLOCK(8), TENT_OUT, CAVE_OUT, UP, CARTER_SITE)
    home = go(CLOCK(18), CAVE_OUT, TENT_OUT, UP, CARTER_TENT)
    sunday = go(CLOCK(17, 10), CAVE_OUT, bar, UP, CARTER_BAR) + go(CLOCK(22), bar, TENT_OUT, UP, CARTER_TENT)
    flora = ([(0, FLORA_TENT)] + go(CLOCK(7), TENT_OUT, CAVE_OUT, UP, FLORA_SITE) + go(CLOCK(20), CAVE_OUT, FLORA_BRIDGE, UP)
             + go(CLOCK(22), FLORA_BRIDGE, TENT_OUT, UP, FLORA_TENT))
    off = ([(0, FLORA_TENT)] + go(CLOCK(8, 10), TENT_OUT, FLORA_SPRING, UP) + go(CLOCK(13, 10), FLORA_SPRING, FLORA_BRIDGE, UP)
           + go(CLOCK(19), FLORA_BRIDGE, TENT_OUT, UP, FLORA_TENT))
    off_rain = [(0, FLORA_TENT)] + go(CLOCK(8), TENT_OUT, inn, UP, FLORA_INN) + go(CLOCK(18), inn, TENT_OUT, UP, FLORA_TENT)
    for n, d in (("Carter", morning), ("Carter Sunday", sunday), ("Flora", flora), ("Flora off", off), ("Flora off, rain", off_rain)):
        if "SHOW_DAYS" in __import__("os").environ: print(n, [(f"{(t + 360) // 60}:{(t + 360) % 60:02}", at[0]) for t, at in d])
    # (and 5: gone home to the tent at the end of a scene, for the rest of that day: people.c's ds_dig_tent)
    return {"Carter": (morning + home, morning_rain + home, morning + sunday, morning_rain + sunday, [(0, CARTER_TENT)]),
            "Flora": (flora, flora, off, off_rain, [(0, FLORA_TENT)])}


# --- the beach festivals (Seth's wish, 2026-12-19): HMDS holds most of the valley's festivals on its beach (its news on the
# TV, scripts 189-198, and the morning before, script 623: when and where). On the days HMDS has them there, Lumina,
# Romana and Sebastian walk from the house to the valley's beach (valley piece 12) for HMDS's hours and back, and there say
# HMDS's own festival lines (scripts 37, 48 and 51: Lumina's, Romana's and Sebastian's festival talk; Seth chose HMDS's own
# days and lines). FoMT's own festivals stay in Mineral Town, as they are: the valley's beach has only these three.
SPRING_, SUMMER_, FALL_, WINTER_ = range(4)       # FoMT's seasons
BEACH = valley.LOCATION[12]
# (who, festival, season, day, from, until, where on the beach (DS map 4's cell), facing, [(script, line, expression)])
FESTIVALS = [
    ("Lumina", "Duck Festival", SPRING_, 25, 10, 18, (28, 30), DOWN, [(37, 60, 4)]),
    ("Lumina", "Fireworks", SUMMER_, 24, 18, 21, (30, 54), DOWN, [(37, 67, 0), (37, 72, 4)]),
    ("Romana", "New Year Festival", SPRING_, 1, 18, 24, (33, 32), DOWN, [(48, 4, 1)]),
    ("Sebastian", "New Year Festival", SPRING_, 1, 18, 24, (35, 32), DOWN, [(51, 6, 1)]),
    ("Sebastian", "Harvest Festival", FALL_, 9, 10, 18, (31, 30), DOWN, [(51, 7, 0)]),
    ("Sebastian", "Year End Noodles", WINTER_, 30, 18, 24, (34, 32), DOWN, [(51, 10, 0)]),
]
FESTIVAL_ID = 200                                # Func07E(200 + j): is today festival j (people.c's birthday hook)


def route(start, goal):
    """the cells one walks through from start to goal: each (valley piece, DS column, DS row); through the valley's places,
    over their joins (valley.EAST, valley.NORTH), on open ground a person fits (the cell and the one left of it: a person
    is drawn about the cell's left edge), keeping off walls where it can (and from under them: where the player can't
    stand), and turning as little as it can"""
    import heapq
    @functools.lru_cache(None)                   # (each cell asked for again and again: a search's own answers)
    def fits(i, x, y):
        (k, _), x0, x1, y0, y1 = valley.piece(i)
        return x0 <= x < x1 and y0 <= y < y1 and x - 1 >= x0 and valley.walkable(k, x, y) and valley.walkable(k, x - 1, y)
    @functools.lru_cache(None)
    def near_wall(i, x, y):
        (k, _), x0, x1, y0, y1 = valley.piece(i)
        return not all(x0 <= a < x1 and y0 <= b < y1 and valley.walkable(k, a, b) for a, b in ((x + 1, y), (x - 2, y), (x, y - 1), (x, y + 1)))
    @functools.lru_cache(None)
    def under(i, x, y):                          # something solid just above (FoMT's player reaches into the row above:
        (k, _), x0, x1, y0, y1 = valley.piece(i) # she can't stand there; Lumina walked through a lamp's post on her way
        return y - 1 >= y0 and not all(valley.walkable(k, a, y - 1) for a in (x - 1, x))   # home, Seth 2026-12-24)
    joins = {}                                   # (piece, x, y) -> [(piece, x, y)] over an edge
    for p, q in valley.EAST:
        x1, x0 = valley.piece(p)[2] - 1, valley.piece(q)[1]
        for y in valley.crossing(p, q):
            joins.setdefault((p, x1, y), []).append((q, x0, y)); joins.setdefault((q, x0, y), []).append((p, x1, y))
    for p, q, dx in valley.NORTH:
        sy0, ny1 = valley.piece(p)[3], valley.piece(q)[4] - 1
        for x in valley.passage(p, q, dx):
            joins.setdefault((p, x, sy0), []).append((q, x + dx, ny1)); joins.setdefault((q, x + dx, ny1), []).append((p, x, sy0))
    dist, came = {(start, None): 0}, {}
    todo = [(0, start, (0, 0))]
    while todo:
        d, c, heading = heapq.heappop(todo); heading = heading if heading != (0, 0) else None
        if c == goal: break
        if d > dist.get((c, heading), 1e9): continue
        i, x, y = c
        steps = [((i, x + dx, y + dy), (dx, dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if fits(i, x + dx, y + dy)]
        if heading or c == start: steps += [(n, None) for n in joins.get(c, ())]     # (not straight back over one)
        for n, h in steps:
            cost = d + 1 + (6 if heading and h and h != heading else 0) + (3 if h and near_wall(*n) else 0) + (40 if under(*n) else 0)
            if cost < dist.get((n, h), 1e9):
                dist[n, h] = cost; came[n, h] = (c, heading); heapq.heappush(todo, (cost, n, h or (0, 0)))
    else: raise ValueError(f"no way from {start} to {goal}")
    out, key = [goal], (goal, heading)
    while key in came: key = came[key]; out.append(key[0])
    return out[::-1]


def walk_route(t, cells, facing):
    """entries [(time, (location, x, y, facing, points))] for walking route()'s cells from minute t, then standing at the
    last facing, and the minute one is there. In a place: its straight runs as points (FoMT's: by which minute from the
    entry's start one is at which x (axis 0) or y (axis 1)); at a join the walk ends at the place's edge, and the next
    entry goes on from the next place's edge (as walk())."""
    def local(i, x, y): _, x0, _, y0, _ = valley.piece(i); return 8 * (x - x0), 8 * (y - y0)
    when = lambda d: t + -(-d // SPEED)
    entries, dist, k, last = [], 0, 0, t          # last: the minute of the last point (each a minute on at least: two at
    while k < len(cells):                        # one minute, FoMT never took the second, and she stood 2 cells short of
                                                 # her place at the spring, 2026-12-23)
        i = cells[k][0]; j = k
        while j + 1 < len(cells) and cells[j + 1][0] == i: j += 1
        inside = k > 0 and j > k                 # come over a join: on from a cell inside the edge (on the outer row
        if inside: dist += 8                     # one stands stuck: she did at the courtyard's bottom, coming home)
        began = max(when(dist), last); sx, sy = px, py = local(*cells[k + inside]); points = []
        steps = [local(*c) for c in cells[k + 1 + inside:j + 1]]
        over = j + 1 < len(cells)                 # on over a join: the walk ends a cell short of the place's edge (FoMT
        short = over and bool(steps)
        if short: steps.pop()                    # keeps people off a place's outer row: the walk was never done, and she
                                                  # stood at the courtyard's bottom from 8:10 on, 2026-12-23), the time of
                                                  # the cells left and the join's step counted; the next entry goes on from
                                                  # the next place's edge
        west = 0                                 # and off its first two columns over a join westward: one is drawn about
        while over and len(steps) > 1 and steps[-1][0] < 16 and steps[-2][0] == steps[-1][0] + 8:   # the cell's left edge, half
            steps.pop(); west += 1               # off the place at column 1 (Lumina stuttered there in town, Seth 2026-12-24)
        for nx, ny in steps:
            dist += 8; axis = 0 if nx != px else 1
            same = points and points[-1][2] == axis                  # on along the same line: one point at its end
            last = max(when(dist), last if same else last + 1)
            m = (last - began, nx if axis == 0 else ny, axis)
            if same: points[-1] = m
            else: points.append(m)
            px, py = nx, ny
        # over a join: on in the next place as soon as she is at this one's last cell (counting the cells not walked had her
        # walking on the spot there till the next entry, Lumina at the town's west edge, Seth 2026-12-24)
        f = facing if not points else (RIGHT if points[0][1] > sx else LEFT) if points[0][2] == 0 else (DOWN if points[0][1] > sy else UP)
        entries.append((began, (valley.LOCATION[i], sx, sy, f, points)))
        k = j + 1
    end = max(when(dist), last)
    entries.append((end, (valley.LOCATION[cells[-1][0]], *local(*cells[-1]), facing, [])))
    return entries, end


DOOR_CELL = (7, *FRONT_DOOR)                     # the front door, on the courtyard (valley piece 7)


def to_beach(cell):
    return route(DOOR_CELL, (12, *cell))


def festival_days():
    """[(name, festival index, day entries)]: each festival a day of its own (people.c picks it by the date): the person's
    dry day until they set out from the front door (in time to be on the beach when it starts; a walk in the garden not
    back by then is left out), the festival, the walk back in at the door, then indoors as the dry day has them (or away
    from 22:00)"""
    dry = {name: d[0] for name, d in days().items()}
    outdoors = set(valley.LOCATION.values()) | {LUMINA_INN[0]}                # out of the house: not this day
    out = []
    for j, (name, _, season, day, start, end, cell, facing, _) in enumerate(FESTIVALS):
        there = to_beach(cell)
        trip = walk_route(0, there, facing)[1]
        t_out, t_back = CLOCK(start) - trip, CLOCK(end)
        go, _ = walk_route(t_out, there, facing)
        back, home = walk_route(t_back, there[::-1], UP)
        before = [(t, w) for t, w in dry[name] if t < t_out]
        while before and before[-1][1][0] in outdoors: before.pop()             # out in the garden: not this day
        assert before, name
        if home >= CLOCK(22): after = [(home, AWAY)]
        else:
            inside_ = [w for t, w in dry[name] if t <= home and w[0] not in outdoors and w[0] != AWAY[0]]
            after = [(home, inside_[-1])] + [(t, w) for t, w in dry[name] if t > home and w[0] not in outdoors]
        out.append((name, j, before + go + back[:-1] + after))
    return out


# --- what they say: HMDS's lines (their everyday talk at the villa), by the line's number in their script; a list is said
# in turn. None that call the farmer a young man (she may be the girl), none of HMDS's married or event talk.
C = lambda *ns: [cute.strings(1207)[n] for n in ns]                    # Carter's talk to the girl
LINES = {                                        # each: (HMDS's line numbers, the portrait's HMDS expression)
    "Lumina": {
        "home": [([115], 0), ([116], 0), ([119, 120], 2), ([123, 124], 4), ([125, 126], 5)],
        "room": [([129, 130], 5)],
        # where she is out (Seth, 2026-12-30: at the spring she said her lines of the mansion): HMDS's own for each of its maps
        # (its script's tables: 9 the big tree, 0 and 2 the courtyard and the road, 3, 4 the beach, 25 the inn); 100, 101 it keeps
        # for once she is married to Rock, but they say nothing of him
        "garden": [([131], 1), ([136], 0)], "out": [([131], 1), ([136], 0)], "spring": [([132, 133], 1), ([100, 101], 1)],
        "beach": [([137, 138], 1)], "inn": [([134, 135], 1)],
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
    # Daryl's lab talk (script 1121; not his married talk, not his lines when out with her)
    "Daryl": {"home": [([0], 2), ([13], 0), ([23], 0), ([24, 25], 2), ([26, 27], 0)]},
    # Leia's in the basement (script 1225's 90-98: not her married talk, the boy's wife's, her romance from 99, nor what
    # she says back in the sea)
    "Leia": {"home": [([90, 91], 0), ([92, 93], 5), ([94, 95], 3), ([96, 97], 1), ([98], 1)]},
    # Rock's to the girl (HMDS Cute's script 1330: not his married talk, nor 127-128 and 131-132, his hints of a date), by place
    "Rock": {"home": [([121, 122], 0), ([123, 124], 0), ([129, 130], 1), ([139, 140], 0), ([141, 142], 0), ([143, 144], 1)],
             "beach": [([119, 120], 0), ([125, 126], 0)], "spring": [([133, 134], 0)], "bar": [([135, 136], 1)], "inn": [([137, 138], 0)],
             # (Seth, 2026-12-24) his married talk: to the girl, his wife (Cute's, at home), engaged to her; married to Lumina,
             # by where he is (at the beach, the mansion, elsewhere: Cute's for his life with her)
             "wife": [([70], 5), ([71], 3), ([73, 74], 0), ([75], 0), ([76], 1), ([77, 78], 0), ([79, 80], 0), ([81, 82], 1),
                      ([83], 1), ([84], 1), ([72], 5)],
             "engaged": [([117, 118], 1)],
             "wbeach": [([88, 89], 0), ([125, 126], 0)],
             "wmansion": [([107, 108], 0), ([109], 1), ([110], 2), ([96, 97], 0), ([92, 93], 0)],
             "whome": [([90, 91], 0), ([94, 95], 0), ([98, 99], 0), ([100], 1), ([101], 1), ([102, 103], 0), ([104, 105], 0), ([106], 0)]},
    # Muffy's (HMDS 1232: not her married talk, nor "let's go on a date sometime", nor what she says to a married man), by
    # where she is: the bar, her room, the inn, out (the bridge, the spring, her walks)
    "Muffy": {"bar": [([81], 0), ([85], 0), ([87], 1), ([89, 90], 1), ([91, 92], 1), ([93], 1), ([117, 118], 1), ([119], 1),
                      ([120], 1), ([123, 124], 4)],
              "mine": [([125, 126], 4)], "inn": [([103, 104], 0)],
              # (phase 3) the boy's wife, at the bar; engaged to him; Griffin's wife, by where she is
              "wbar": [([81, 82], 0), ([83], 4), ([74], 4)], "engaged": [([121, 122], 1), ([123, 124], 4)],
              "mbar": [([83, 84], 0), ([85, 86], 1), ([87, 88], 1), ([93, 94], 4)], "mmine": [([95, 96], 0), ([99, 100], 0)],
              "minn": [([103, 104], 0)], "mhome": [([97], 1), ([98], 1), ([101, 102], 0), ([109, 110], 1)],
              "home": [([129, 130], 0), ([131, 132], 1), ([133, 134], 1)]},
    # Griffin's to the girl (HMDS Cute 1216: not his married talk, nor his lines about her husband, nor "You're like the sun"
    # for now: his romance's), at the bar, in his room, out on his Wednesday walks to Mineral Town and back
    "Griffin": {"bar": [([124, 125], 0), ([126, 127], 0), ([128, 129], 0), ([130, 131], 0), ([132, 133], 0), ([134, 135], 0),
                        ([138, 139], 1), ([140, 141], 0), ([115], 0), ([117], 0), ([119], 0)],
                "mine": [([107, 108], 0)],
                # (phase 3) the girl's husband, at home and at the bar; engaged to her; Muffy's husband, by where he is
                "wife": [([84], 1), ([80], 0), ([86], 1), ([87, 88], 4), ([75], 0), ([76], 0), ([78, 79], 0), ([81, 82], 1)],
                "wbar": [([91], 0), ([92, 93], 1), ([125], 0)], "engaged": [([121], 4)],
                "mbar": [([98, 99], 0), ([100, 101], 0), ([102, 103, 104], 3), ([105, 106], 1), ([113, 114], 3), ([96, 97], 0)],
                "mmine": [([107, 108], 0), ([109, 110], 4)], "mhome": [([111], 0), ([112], 4)],
                "home": [([142], 0), ([143], 1), ([144], 0), ([145], 0)]},
    # Carter's (HMDS 1116: not his talk about marrying Flora or having lost her to the farmer), by where he is: the dig site,
    # the tent, the bar, on his way there and back (from 17:00, 22:00), out in the morning
    "Carter": {"site": [([12, 13], 0), ([15, 16], 1), ([17, 18], 3), ([19, 20], 0), ([21, 22], 1)], "tent": [([29, 30], 1)],
               "bar": [([36], 0), ([37], 1)], "late": [([43], 1)], "out": [([42], 1)], "home": [([38, 39], 1), ([40, 41], 1)],
               # (Seth, 2026-12-30) the girl's husband (HMDS Cute's, 1207): at home, digging, on the way; engaged to her; the boy's wife's old
               # professor; about to marry Flora, and married to her, by where he is
               "wife": [(C(74, 75), 0), (C(76, 77), 1), (C(78, 79), 1), (C(80, 81), 1), (C(82, 83), 1), (C(84), 1), (C(85), 1), (C(90), 5)],
               "wsite": [(C(88), 1), (C(126), 1), (C(119, 120), 1), (C(90), 5)], "wlate": [(C(87), 1)], "whome": [(C(86), 1)],
               "engaged": [(C(130, 131), 1), (C(132, 133), 4)], "lost": [([27, 28], 3), ([32, 33], 3), ([12, 13], 3)], "soon": [([23, 24], 3)],
               "msite": [(C(91, 92), 0), (C(93, 94), 5), (C(95, 96), 0), (C(99, 100), 0), (C(101, 102), 0), (C(123, 124), 0)], "mtent": [(C(103, 104), 1)],
               "mbar": [(C(107, 108), 3), (C(105), 1)], "mlate": [([34, 35], 3)], "mout": [([25, 26], 0)], "mhome": [([25, 26], 0), ([38, 39], 1)]},
    # Flora's (HMDS 1124: not her married talk, nor what she says once she is fond of the boy, 120-123: her romance's)
    "Flora": {"site": [([111, 112], 0), ([80, 113], 5), ([82, 114], 1), ([115, 116], 1), ([117], 1), ([118, 119], 5)],
              "off": [([126, 127], 5)], "tent": [([124, 125], 5)], "spring": [([129, 130], 1)], "inn": [([131, 132], 1)], "home": [([128], 0)],
              # (Seth, 2026-12-30) the boy's wife, Tuesdays at the dig site and on the way; engaged to him; the girl's husband's assistant (Cute's,
              # 1215); about to marry Carter, and married to him, by where she is
              "wsite": [([76, 77], 1), ([81], 0), ([85], 0), ([87], 1)], "wback": [([76, 77], 1)], "whome": [([75], 5)], "engaged": [([120, 121], 1), ([122], 4), ([123], 4)],
              "lost": [([cute.strings(1215)[18]], 5), ([cute.strings(1215)[17]], 0), ([cute.strings(1215)[30]], 1)], "soon": [([108, 109], 4)],
              "msite": [([78, 79], 5), ([82, 83], 5), ([84, 85], 1), ([86, 87], 1), ([88, 89], 1), ([90, 91, 92], 4)], "moff": [([95, 96], 5)],
              "mtent": [([93, 94], 1)], "mspring": [([97, 98], 0), ([97, 99], 5)], "minn": [([100, 101], 1)], "mhome": [([78, 79], 5), ([86], 1)]},
}
ROCK_WED_PLACES = {"wbeach": [valley.LOCATION[12]], "wmansion": [HALL, ROMANA_ROOM, SEBASTIAN_ROOM, KITCHEN, LUMINA_ROOM]}
TALK_TEXT = {"Rock": lambda: cute.strings(rock.TALK), "Griffin": lambda: cute.strings(GRIFFIN_TALK)}   # whose lines are HMDS Cute's (the rest HMDS's: dstext)
PLACE_KINDS = {"Lumina": {"spring": [valley.LOCATION[17]], "inn": [LUMINA_INN[0]],
                          "out": [v for k, v in valley.LOCATION.items() if k not in (6, 7, 12, 17)]},
              "Rock": {"beach": [valley.LOCATION[12]], "spring": [valley.LOCATION[17]],
                        "bar": [interiors.LOCATION[k] for k in (22, 23, 24)],
                        "inn": [interiors.LOCATION[k] for k in (25, 27, 32, 28, 29, 30, 31, 26, 33)]},
              "Muffy": {"bar": [BAR, GRIFFIN_ROOM], "mine": [MUFFY_ROOM],
                        "inn": [interiors.LOCATION[k] for k in (25, 27, 32, 28, 29, 30, 31, 26, 33)]},
              "Griffin": {"bar": [BAR, MUFFY_ROOM], "mine": [GRIFFIN_ROOM]},
              # (a text: a condition of its own, in front of the places after it)
              "Carter": {"site": [SITE], "tent": [TENT], "bar": [BAR], "late": [f"Func03E(3) >= 22 || Func03E(3) >= 18 && Func03E(5) != {SUNDAY}"], "out": ["Func03E(3) >= 17"]},
              "Flora": {"site": [SITE], "off": [f"GetEntityLocation(11) == {TENT} && Func03E(5) == {TUESDAY}"], "tent": [TENT],
                        "spring": [valley.LOCATION[17]], "inn": [interiors.LOCATION[k] for k in (25, 27, 32, 28, 29, 30, 31, 26, 33)]}}
# HMDS's expressions (console/face.bin): Lumina 0 as ever, 1 laughing, 2 sulking, 4 glad, 5 shy; Romana 0, 1 laughing,
# 2 cross; Sebastian 0, 1 laughing, 3 worried; Daryl 0, 1 laughing, 2 cross; Leia 0, 1 laughing, 2 cross, 3 sad, 4 glad,
# 5 unsure (the others are a stand-in bear's)
FACE_SECTION = {"Lumina": 6, "Romana": 4, "Sebastian": 5, "Daryl": 23, "Leia": 65,   # face.bin's sections
                "Rock": ("cute", 19), "Nami": ("cute", 3), "Ruby": ("cute", 18),
                "Muffy": 2, "Griffin": ("cute", 26), "Kai": 41, "Vesta": ("cute", 16), "Hardy": ("cute", 20), "Carter": ("cute", 14), "Flora": 15, keira.NAME: 66}      # (HMDS Cute's: Rock 0 as ever, 1 laughing,
                                                 # 2 cross, 3 down, 4 shy, 5 worried; Nami's six; Ruby 0, 1, 3 worried: her 2 is a bear costume;
                                                 # Carter 4 blushing, 5 a hand over his eyes: in HMDS both are the stand-in bear)
FACES_PACK = 0x0852D984                          # FoMT's portraits: a pack, Proc030's number its animation
FACES_REFS = (0xADC7C, 0xADD00, 0xADD3C)         # the code's three words that point at it


def faces_used():
    """[(name, HMDS expression)] in the order they are added to FoMT's portraits"""
    out = []
    for name in [*LINES, *EXTRAS]:
        if name in bar.FOMT and name in EXTRAS: continue                 # Kai: FoMT's own portraits (its "Carter" is the Pastor)
        own = [e for sets in LINES[name].values() for _, e in sets] + [g[1] for g in GIFTS[name].values()] + [BIRTHDAY_LINE[name][1], INTRO[name][1]] \
            if name in LINES else [0]
        for e in own + [e for f in FESTIVALS if f[0] == name for _, _, e in f[8]] + lumina.expressions(name) + rock.expressions(name) + bar.expressions(name) + dig_events.expressions(name) + leia.expressions(name):
            if (name, e) not in out: out.append((name, e))
    return out + [(keira.NAME, e) for e in keira.FACES]


# their answers to a present (HMDS's scripts 1226, 1239, 1242, the unmarried branch): by HMDS's category (gifts.py),
# (line, the portrait's HMDS expression, friendship for the day's first present, for another the same day)
GIFTS = {
    "Lumina": {0: (10, 1, 9, 3), 1: (12, 1, 9, 3), 2: (14, 1, 3, 1), 3: (15, 0, 1, 0), 4: (17, 5, -3, -3), 5: (19, 2, -9, -9),
               6: (20, 2, -20, -20), 8: (22, 0, 1, 1), 10: (25, 1, 3, 1), 11: (28, 1, 3, 1), 12: (31, 0, 9, 3)},
    "Romana": {1: (3, 1, 9, 3), 2: (4, 1, 3, 1), 3: (5, 0, 1, 0), 4: (6, 2, -3, -3), 5: (7, 2, -9, -9), 8: (8, 1, 1, 1),
               9: (9, 2, -3, -3), 10: (10, 1, 3, 1), 11: (11, 1, 3, 1), 12: (12, 1, 9, 3)},
    "Sebastian": {1: (3, 1, 9, 3), 2: (4, 1, 3, 1), 3: (5, 0, 1, 0), 4: (6, 3, -3, -3), 5: (7, 3, -9, -9), 8: (8, 0, 1, 1),
                  10: (9, 1, 3, 1), 11: (10, 1, 3, 1), 12: (11, 1, 3, 1)},
    # Daryl's script gives both amounts itself; he has no answer for HMDS's 0, so a favourite is one he likes (1)
    "Daryl": {0: (3, 1, 9, 3), 1: (3, 1, 9, 3), 2: (4, 1, 3, 1), 3: (5, 0, 1, 0), 4: (6, 0, -3, -3), 5: (7, 2, -9, -9),
              8: (8, 0, 1, 1), 9: (9, 0, -3, -3), 10: (10, 0, -3, -3), 11: (11, 0, -3, -3), 12: (12, 0, -3, -3)},
    # Leia's is built as Lumina's (the second of each two lines the unmarried one), and so are her amounts
    "Leia": {0: (11, 1, 9, 3), 1: (13, 1, 9, 3), 2: (15, 1, 3, 1), 3: (17, 0, 1, 0), 4: (19, 5, -3, -3), 5: (21, 2, -9, -9),
             6: (23, 3, -20, -20), 8: (25, 1, 1, 1), 9: (27, 5, -3, -3), 10: ([29, 30], 1, 9, 3), 11: (32, 1, 3, 1),
             12: (34, 1, 9, 3)},
    # Rock's (Cute's 1330, his unmarried answers; Seth's categories, gifts.SETH): 9 the coloured grasses, 6 Elli Leaves
    "Rock": {0: (9, 1, 9, 3), 1: (12, 1, 9, 3), 2: (14, 1, 3, 1), 3: (15, 0, 1, 0), 4: (18, 5, -3, -3), 5: (20, 3, -9, -9),
             6: (19, 2, -20, -20), 8: (24, 1, 1, 1), 9: (21, 2, -3, -3), 10: (27, 1, 9, 3), 11: (30, 1, 3, 1), 12: (33, 1, 9, 3)},
    # Muffy's (HMDS 1232, built as Lumina's; Seth's categories, gifts.SETH): 21 her "You didn't know I hate small fish the most?"
    "Muffy": {0: (10, 4, 9, 3), 1: (12, 4, 9, 3), 2: (14, 1, 3, 1), 3: (15, 0, 1, 0), 4: (17, 5, -3, -3), 5: (19, 3, -9, -9),
              6: (21, 2, -20, -20), 8: (24, 1, 1, 1), 10: (29, 0, 9, 3), 11: (32, 1, 3, 1), 12: (35, 1, 3, 1)},
    # Griffin's (Cute 1216, built as Rock's, two lines on: Seth's categories); FoMT has neither his favourite (Fish Stew) nor
    # what he hates most (Risotto); the jewellery he would pass on to Muffy, so worth as a thing he thinks fine
    "Griffin": {1: (14, 1, 9, 3), 2: (16, 1, 3, 1), 3: (17, 0, 1, 0), 4: (20, 3, -3, -3), 5: (21, 3, -9, -9), 8: (26, 1, 1, 1),
                10: (29, 0, 1, 0), 11: (32, 1, 1, 0), 12: (35, 1, 3, 1)},
    # Carter's and Flora's: their scripts' own answers and amounts (his second row for another the same day)
    "Carter": {0: (3, 1, 9, 3), 1: (3, 1, 9, 3), 2: (4, 1, 3, 1), 3: (5, 0, 1, 0), 4: (6, 3, -3, -3), 5: (7, 2, -9, -9), 8: (8, 1, 1, 1),
               10: (9, 3, -3, -3), 11: (10, 3, -3, -3), 12: (11, 3, -3, -3)},
    "Flora": {1: (12, 1, 9, 3), 2: (14, 1, 3, 1), 3: (15, 0, 1, 0), 4: (17, 5, -3, -3), 5: (19, 3, -9, -9), 6: (21, 2, -20, -20),
              8: (23, 4, 1, 1), 10: (26, 5, -3, -3), 11: (28, 3, -3, -3), 12: (32, 2, -9, -9)},
}
# on their birthday, for a present they like or think fine (HMDS's categories 0-3, as FoMT's 1-3): then worth 5 times (both
# games). HMDS's own lines, but Sebastian's (his line 2: "For me? Are you sure? Thank you very much.") never says it is his
# birthday, so his is new (Seth's wish, 2026-12-19), in HMDS's way of writing (\x81c its "...")
BIRTHDAY_LINE = {"Lumina": (5, 1), "Romana": (2, 1), "Daryl": (2, 1), "Leia": (7, 4), "Rock": (4, 1), "Muffy": (5, 4), "Griffin": (7, 1), "Carter": (2, 1), "Flora": (5, 1),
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
    # HMDS has none for Daryl: new, as the villa's
    "Daryl": (b"Hmm? Who are you?\nAh, the farmer from\nMineral Town.\x05\x0cI'm Daryl. I'm a scientist,\nand this is my laboratory.\x05\x0c"
              b"Don't touch anything!\nIt's all for my research.\x05", 0),
    # Cute has none for Rock: new, from his own talk (the sea, not working, the inn he stays at)
    "Rock": (b"Hey there! You must be the\nfarmer from Mineral Town.\x05\x0cI'm Rock. I'm staying at the\nInner Inn.\x05\x0c"
             b"Work? Nah. Life's too short.\nI'd rather look at the sea.\x05", 1),
    # neither game has Muffy's or Griffin's: new, from their own talk (the bar, the city, his family's bar)
    "Muffy": (b"Oh, hi! You must be the\nfarmer from Mineral Town.\x05\x0cI'm Muffy. I work at the\nBlue Bar.\x05\x0c"
              b"I came here from the city.\nIt's the countryside, but\nthat's what makes it nice.\x05", 1),
    "Griffin": (b"Hm? You're the farmer from\nMineral Town, aren't you?\x05\x0cI'm Griffin. I run the\nBlue Bar.\x05\x0c"
                b"My family's kept it for\ngenerations. Come by for\na drink sometime.\x05", 0),
    # nor Carter's or Flora's: new, from their own talk (his ancestor's diary, the tent)
    "Carter": (b"Hey there! You must be the\nfarmer from Mineral Town.\x05\x0cI'm Carter. I'm digging up\nthe ruins in this valley.\x05\x0c"
               b"I found them in my\nancestor's diary. We'll\nmake history! Ha-ha-ha!\x05", 1),
    "Flora": (b"Oh, hello. Are you the\nfarmer from Mineral Town?\x05\x0cI'm Flora. I help the\nprofessor with his\nexcavation.\x05\x0c"
              b"We live in the tent by the\nwaterfall. Please come and\nvisit sometime.\x05", 1),
    # Leia's is HMDS's own, from meeting her in the basement (script 281)
    "Leia": ([(281, 0), (281, 2), (281, 3), (281, 6), (281, 8), (281, 13)], 0),
}
NEUTRAL, ANIMAL = 3, 8                           # an item HMDS has not (Honey, Miso Soup...): as one it thinks nothing of;
                                                 # an animal in the farmer's arms (Func041 2, 3): HMDS's for animals
NOT_TAKEN = gifts.NONE                           # HMDS has the item but no answer for it (Butter, Book...): not a present
FOMT_KEPT = [37, 38, 39, *range(59, 79), 80, 82, 84, 93, 94]   # articles FoMT's townspeople never take (vanilla script 1025's
                                                 # var_0 = 6: the jewels, the girls' things, albums, Photo, Invitation...)

GRIFFIN_TALK = 1216                              # his talk to the girl (HMDS Cute's; HMDS's 1233 is to the boy)
ROOM = {"Lumina": LUMINA_ROOM, "Romana": ROMANA_ROOM, "Sebastian": KITCHEN}
HATCH_FRIENDS = 30                               # Daryl's friendship that opens the hatch to the basement (Seth: once a friend)
HATCH_NO = 23                                    # his "Hey you, don't touch anything around here." (script 1121)
WIDTH, NAME_WIDTH, PAGE = 28, 12, 3              # goddess.check's: 28 characters a line (the farmer's name as 12), 3 lines a page


# the DS games' misprints, put right in every line taken from them
MISPRINTS = [(b"After Flora marrying you, I", b"After Flora married you, I"), (b"pretty\nstrict after we married.", b"pretty\nstrict since we got married."),
             (b"assisstant", b"assistant"), (b"So~,\nare doing", b"So,\nare you doing"),
             (b"every once and a while", b"every once in a while"), (b"Even we're a family, It'll still cost gold though.", b"Even if we're family, it'll still cost gold."),
             (b"been my my dream", b"been my dream"), (b"I doesn't show", b"It doesn't show"), (b"After married, I've", b"Since I got married, I've"), (b"after we married,", b"after we got married,"),
             (b"Our before and after marriage life hasn't changed.", b"Our life hasn't changed since before we got married."),
             (b"whether I got happy marrying Muffy", b"whether marrying me made Muffy happy"), (b"bring myself to ask that to Muffy", b"bring myself to ask Muffy that"),
             (b"how the answer would be..", b"what the answer would be..."), (b"all about my past This", b"all about my past. This"),
             (b"I accept everything for what they are.", b"I accept everything for what it is."), (b"for awhile", b"for a while"), (b"gonna' ", b"gonna "),
             (b"Welcome. \xff$. Make", b"Welcome, \xff$. Make"), (b"Welcome \xff$.", b"Welcome, \xff$."), (b"why're you embarrassed", b"why are you embarrassed"),
             (b"What !! What will I do.", b"What!! What will I do?"), (b"Good look on the search", b"Good luck on the search"), (b"to\x81c knockdown\x81c Na\xc7ve\x81c", b"to\x81c knock down\x81c Naive\x81c"),
             (b"I'm asking you not the scary face", b"I'm asking you, not that scary face"), (b"apologize..", b"apologize."),
             # Leia's (leia.py)
             (b"There's no reason that I would be true.", b"There's no way that would be true."), (b"My science give up", b"My science gives up"), (b"it's so fun !", b"it's so fun!"),
             (b"Okay ! As", b"Okay! As"), (b"\x81c !! You're", b"\x81c!! You're"), (b"skeptical\x81c\x81c !", b"skeptical\x81c\x81c!"), (b'Corkscrew" !!!', b'Corkscrew"!!!'),
             (b"worries each time when I", b"worries each time I"), (b"Hey, What's written", b"Hey, what's written"), (b"gottta be", b"gotta be"), (b"So, If you're", b"So, if you're"), (b"Uhhh, Where was", b"Uhhh, where was"),
             (b"I, Thomas, will", b"I, Carter, will")]      # the beach weddings: he marries them, not the mayor (Seth, 2026-12-26)


def words(s):
    """HMDS's line as plain words: its full-width spaces and line breaks become spaces; its pages are kept"""
    # its long wave, a drawl at a sentence's end: FoMT's letters have half of it and a gap ("Arbiter~ .": Seth, 2026-12-29)
    s = re.sub(rb"\x81`(?=[ \n]*(?:[.!?,]|\x81[c\x99\xcd\xf4]))", b"", s)
    s = re.sub(rb"\x81`(?=[ \n]*\xff)", b",", s).replace(b"\x81`", b".").replace(b" \x81c ?", b"\x81c?")
    s = re.sub(rb"([.!?])[ \n]*\x81[\x99\xcd\xf4]", rb"\1", s)      # a heart or star after a sentence's end: dropped (". !")
    s = s.replace(b"\x81@", b" ").replace(b"\x81\x99", b"!").replace(b"\x81\xcd", b"!").replace(b"\x81\xf4", b"!")
    pages, out = [p for p in re.split(rb"\x05\x0c|\x05", s) if p.strip()], []
    for p in pages:
        p = re.sub(rb"\s+", b" ", p.replace(b"\n", b" ")).strip()
        if out and not re.search(rb"([.!?]|\x81c)[\"']?$", out[-1]): out[-1] += b" " + p   # HMDS's page ended mid-sentence
        else: out.append(p)
    for wrong, right in MISPRINTS: out = [p.replace(wrong, right) for p in out]
    return out


def lines_of(text):
    """text's words in lines of WIDTH, the farmer's name counted as NAME_WIDTH"""
    lines, line = [], []
    # any name (HMDS's codes \xff and one more: the farmer's $ and ), ...; Seth, 2026-12-23: ")" counted as 2 and his name
    # ran off the line in "Doing housework for you, Seth, is fulfilling")
    width = lambda ws: sum(NAME_WIDTH + len(w) - 2 if w.startswith(b"\xff") else len(w) for w in ws) + len(ws) - 1
    for w in re.sub(rb"(\xff.)", rb" \1", text).split():
        if line and width(line + [w]) > WIDTH: lines.append(line); line = []
        line.append(w)
    lines.append(line)
    # (a name split off above keeps what follows it: "\xff$," is one word)
    return [re.sub(rb"(\xff.) (?![\w\"'(])", rb"\1", b" ".join(l)) for l in lines]


def wrap(page):
    """a page's text in pages of PAGE lines, a sentence not split between two pages unless it is longer than one"""
    sentences = re.split(rb"(?:(?<=[.!?])(?<!Ms\.)(?<!Mr\.)(?<!Dr\.)|(?<=\x81c)) (?=\S)", page)   # "Ms. Romana" goes on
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
    line = lambda n: strings[n] if isinstance(n, int) else dstext.strings(n[0])[n[1]] if isinstance(n, tuple) else n
    pages = [p for n in numbers for page in words(line(n)) for p in wrap(page)]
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


# Lumina for the boy (Seth, 2026-12-23: he may marry her): her heart by her name while she talks to an unmarried boy, as
# FoMT's bachelorettes', and love (people.c's ds_love_lumina: her record's, by her portraits) for presents, HMDS's amounts
# by her categories (gifts.py; fogu's lists: 800 her favourite, 500, 300, -500, -800, -5000; my guess for the rest), the
# day's first only, 5 times on her birthday, a quarter more wrapped, as the friendship; 100 for the day's first talk (my guess)
LUMINA_LOVE = {0: 800, 1: 500, 2: 300, 3: 100, 4: -500, 5: -800, 6: -5000, 8: 100, 10: 500, 11: 300, 12: 500}
ROCK_LOVE = {**LUMINA_LOVE, 9: -500}             # Rock's for the girl: as Lumina's for the boy (the grasses: disliked)
DIG_LOVE = {"Carter": {**LUMINA_LOVE, 10: -500, 11: -500, 12: -500}, "Flora": {**LUMINA_LOVE, 10: -500, 11: -500, 12: -800}}   # neither
# cares for jewellery nor the beauty things (Seth's lists, 2026-12-29)
BOY_UNWED = "Func03E(568) != 1 && " + " && ".join(f"Func03E({f}) == 0" for f in (76, 85, 95, 103, 111, 371))   # the wives' married flags


def lumina_heart(text, faces):
    """after each portrait of hers, the heart (var_3: an unmarried boy)"""
    return re.sub(r"(?m)^( *)Proc030\((\d+)\)\n", lambda m: m[0] + f"{m[1]}if var_3\n{m[1]}{{\n{m[1]}    Proc032({m[2]})\n{m[1]}}}\n"
                  if int(m[2]) in faces else m[0], text)


def talk(name, place, rec, title, first_face):
    """first_face: the number FoMT's portraits give the first of faces_used(). Holding something they take: their answer
    to it, then the friendship it is worth (FoMT's: a wrapped one a quarter more) and it is theirs (not an animal);
    else what they say that day, which counts as talked to (FoMT's Proc083). The last look at the record (Func07F) puts what
    changed into STORE at once (people.c's ds_sync, before each look)."""
    s = TALK_TEXT[name]() if name in TALK_TEXT else dstext.strings(dict((p[0], p[3]) for p in PEOPLE)[name]); kinds = LINES[name]; used = faces_used()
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
    for c, (line, e, _, _) in GIFTS[name].items(): const(f"GIFT_{c}", line if isinstance(line, list) else [line])
    for j, f in enumerate(FESTIVALS):            # on the beach on a festival: HMDS's line(s) for it
        if f[0] != name: continue
        cases[f"fest{j}"] = []
        for i, (script, n, e) in enumerate(f[8]):
            const(f"FEST{j}_{i}", [dstext.strings(script)[n]]); cases[f"fest{j}"].append((f"FEST{j}_{i}", face(e)))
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
    festival = "".join(f"""            {'if' if i == 0 else 'else if'} Func07E({FESTIVAL_ID + j})
            {{
    {choose(f"fest{j}").replace(chr(10) + "            ", chr(10) + "                ")}            }}
""" for i, j in enumerate(j for j, f in enumerate(FESTIVALS) if f[0] == name))
    if festival: festival += f"""            else
            {{
    {choose("beach" if "beach" in kinds and name == "Lumina" else "home").replace(chr(10) + "            ", chr(10) + "                ")}            }}
"""                                              # on the beach another day (Lumina's Saturdays)
    line, e = BIRTHDAY_LINE[name]; const("BIRTHDAY", [line])
    const("INTRO", INTRO[name][0] if isinstance(INTRO[name][0], list) else [INTRO[name][0]])
    liked = " || ".join(f"var_1 == {c}" for c in (0, 1, 2, 3) if c in GIFTS[name])
    places_ = [([BEACH], festival)] if festival else []
    places_ += [([valley.LOCATION[6]], choose("garden"))] if "garden" in kinds else []
    places_ += [([ROOM[name]], choose("room"))] if "room" in kinds else []
    places_ += [(locs, choose(kind)) for kind, locs in PLACE_KINDS.get(name, {}).items()]
    at = lambda loc: loc if isinstance(loc, str) else f"GetEntityLocation({place}) == {loc}"
    where = "".join(f"""        {'if' if i == 0 else 'else if'} {' || '.join(map(at, locs))}
        {{
{body}        }}
""" for i, (locs, body) in enumerate(places_))
    where += f"""        else
        {{
{choose("home")}        }}
""" if places_ else choose("home")
    if name == "Rock":                           # married or engaged to the girl, or married to Lumina (rock.py's wedding)
        wed = "".join(f"""            {'if' if i == 0 else 'else if'} {' || '.join(f'GetEntityLocation({place}) == {loc}' for loc in locs)}
            {{
    {choose(kind)}            }}
""" for i, (kind, locs) in enumerate(ROCK_WED_PLACES.items())) + f"""            else
            {{
    {choose("whome")}            }}
"""
        import romance
        where = f"""        if Func03E({CHOSEN_FLAG}) == 1 && Func03E({rock.CHOSEN_FLAG}) == 1 && Func03E({romance.FLAG[379]}) == 2
        {{
{choose("wife")}        }}
        else if Func03E({CHOSEN_FLAG}) == 1 && Func03E({rock.CHOSEN_FLAG}) == 1
        {{
{choose("engaged")}        }}
        else if Func03E({rock.RIVAL_FLAG}) == 5
        {{
{wed}        }}
        else
        {{
{where}        }}
"""
    if name in RESIDENTS:                        # the same for Muffy and Griffin (bar_married.py)
        import romance
        kinds_ = PLACE_KINDS[name]; mine = "Func03E(568) != 1" if name == "Muffy" else "Func03E(568) == 1"
        wed = "".join(f"""            {'if' if i == 0 else 'else if'} {' || '.join(f'GetEntityLocation({place}) == {loc}' for loc in locs)}
            {{
    {choose("m" + kind)}            }}
""" for i, (kind, locs) in enumerate(kinds_.items())) + f"""            else
            {{
    {choose("mhome")}            }}
"""
        married = "Func03E(371) == 2" if name == "Muffy" else f"Func03E({romance.FLAG[379]}) == 2"
        at_home = "" if name == "Muffy" else f"""        if {mine} && Func03E({bar_married.CHOSEN_FLAG}) == 1 && {married} && GetEntityLocation(0) < {places.FIRST_PLACE}
        {{
{choose("wife")}        }}
        else """
        where = f"""{at_home or "        "}if {mine} && Func03E({bar_married.CHOSEN_FLAG}) == 1 && {married}
        {{
{choose("wbar")}        }}
        else if {mine} && Func03E({bar_married.CHOSEN_FLAG}) == 1
        {{
{choose("engaged")}        }}
        else if Func03E({bar.RIVAL_FLAG}) == 5
        {{
{wed}        }}
        else
        {{
{where}        }}
"""
    if name in DIGGERS:                          # and for Carter and Flora (dig_married.py): theirs at home, at the dig site (on the way), engaged;
        import romance                           # the other's, married to the farmer; married to each other, or about to be
        mine = "Func03E(568) == 1" if name == "Carter" else "Func03E(568) != 1"; his = f"Func03E(568) == 1 && Func03E({romance.FLAG[379]}) == 2"
        wed, others = (his, "Func03E(568) != 1 && Func03E(371) == 2") if name == "Carter" else ("Func03E(371) == 2", his)
        def by_place(of, kinds_):
            return "".join(f"""            {'if' if i == 0 else 'else if'} {' || '.join(map(at, locs))}
            {{
    {choose(of + kind)}            }}
""" for i, (kind, locs) in enumerate(kinds_)) + f"""            else
            {{
    {choose(of + "home")}            }}
"""
        all_ = list(PLACE_KINDS[name].items()); site = [("late", ["Func03E(3) >= 15"]), ("site", [SITE])] if name == "Carter" else [("site", [SITE]), ("back", ["Func03E(3) >= 15"])]
        at_home = f"""        if {mine} && Func03E({dig_married.CHOSEN_FLAG}) == 1 && {wed} && GetEntityLocation(0) < {places.FIRST_PLACE} && GetEntityLocation(0) != {FARM} && GetEntityLocation(0) != {GOTZ_ROAD}
        {{
{choose("wife")}        }}
        else """ if name == "Carter" else "        "
        where = f"""{at_home}if {mine} && Func03E({dig_married.CHOSEN_FLAG}) == 1 && {wed}
        {{
{by_place("w", site)}        }}
        else if {mine} && Func03E({dig_married.CHOSEN_FLAG}) == 1
        {{
{choose("engaged")}        }}
        else if Func03E({dig_married.CHOSEN_FLAG}) == 1 && {others} && Func03E(3) < 17
        {{
{choose("lost")}        }}
        else if Func03E({dig_events.RIVAL_FLAG}) == 5
        {{
{by_place("m", all_)}        }}
        else if Func03E({dig_events.RIVAL_FLAG}) == 4 && Func03E({dig_married.CHOSEN_FLAG}) == 0
        {{
{choose("soon")}        }}
        else
        {{
{where}        }}
"""
    say_ = lambda c, e: f"            Proc030({face(e)})\n            TalkMessage({c})\n"
    if name == "Leia": where = leia.talk(where, const, say_, face(0))
    where = wedding_guests.talk(name, duck_festival.talk(name, where, const, say_), const, say_)
    worth = lambda k: "".join(f"                case {c}\n                {{\n                    var_2 = {g[k]}\n                }}\n" for c, g in GIFTS[name].items())
    lumina = name == "Lumina"
    romance = name in ("Lumina", "Rock", "Muffy", "Griffin", "Carter", "Flora", "Leia")   # a heart: Lumina's and Muffy's for the boy, Rock's and
    boys = name in ("Lumina", "Muffy", "Flora", "Leia")                         # Griffin's for the girl (Muffy and Griffin: Seth, 2026-12-25)
    table = DIG_LOVE.get(name) or (LUMINA_LOVE if boys else ROCK_LOVE)
    love = lambda indent: "" if not romance else f"""{indent}if var_3 && Func088({rec}) == 0
{indent}{{
{indent}    var_4 = 0
{indent}    switch var_1
{indent}    {{
""" + "".join(f"{indent}    case {c}\n{indent}    {{\n{indent}        var_4 = {v}\n{indent}    }}\n" for c, v in table.items() if c in GIFTS[name]) + f"""{indent}    }}
{indent}    if Func07E({rec})
{indent}    {{
{indent}        var_4 *= 5
{indent}    }}
{indent}    if Func042()
{indent}    {{
{indent}        var_4 = var_4 + var_4 / 4
{indent}    }}
{indent}    Proc08A({face(0)}, var_4)
{indent}}}
"""
    chat = "" if not romance else f"""        if var_3 && Func085({rec}) == 0
        {{
            Proc08A({face(0)}, 100)
        }}
"""
    # and the farmer's own, promised or married (Seth, 2026-12-26: the heart was gone then; and their love still grows)
    theirs = " && ".join((f"Func03E({dict(Lumina=lumina_mod.FLAG, Muffy=bar_married.WIFE_FLAG, Rock=rock.CHOSEN_FLAG, Griffin=bar_married.CHOSEN_FLAG, Carter=dig_married.CHOSEN_FLAG, Flora=dig_married.CHOSEN_FLAG, Leia=leia_married.CHOSEN_FLAG)[name]}) == 1",
                          f"Func03E(568) {'!=' if boys else '=='} 1", *([f"Func03E({bar_married.CHOSEN_FLAG}) == 1"] if name == "Muffy" else []))) if romance else ""
    heart = "" if not romance else f"""    var_3 = 0
    if {BOY_UNWED if boys else f"Func03E(568) == 1 && {king.unwed()}"}{"" if name == "Leia" else f" && Func03E({dict(Muffy=bar, Griffin=bar, Carter=dig_events, Flora=dig_events).get(name, rock).RIVAL_FLAG}) != 5"}
    {{
        var_3 = 1
    }}
""" + (f"""    else if {theirs}
    {{
        var_3 = 1
    }}
""" if theirs else "")
    out = f"""{consts}    var var_0, var_1, var_2, var_3, var_4
{rock.entity(place) if name in ("Rock", *RESIDENTS, *DIGGERS) else ""}    var_0 = GetEntityFacing({place})
    SetEntityFacing({place}, GetOppositeFacing(GetEntityFacing(0)))
{heart}    TalkOpen()
    Proc02D({title})
    var_1 = {NOT_TAKEN}
    if Func086({rec}) == 0{wedding_guests.NOT(name)}
    {{
        Proc030({face(INTRO[name][1])})
        TalkMessage(INTRO)
        TalkClose()
        Proc083({rec})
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
        if ({liked}) && Func07E({rec})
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
        if Func088({rec}) == 0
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
        if Func07E({rec})
        {{
            var_2 *= 5
        }}
        if Func042()
        {{
            var_2 = var_2 + var_2 / 4
        }}
        Proc080({rec}, var_2)
{love("        ")}        TalkClose()
        if var_1 != {ANIMAL}
        {{
            Proc046()
        }}
        Proc087({rec})
    }}
    else if var_1 == {NOT_TAKEN}
    {{
{where}        TalkClose()
{chat}        Proc083({rec})
    }}
    var_2 = Func07F({rec})
    SetEntityFacing({place}, var_0)
"""
    if name in ("Rock", *RESIDENTS, *DIGGERS):   # where he is now: his place in the valley, Lumina's outside it (people.c's rock_out)
        out = out.replace("    var var_0, var_1, var_2, var_3, var_4\n", "    var var_0, var_1, var_2, var_3, var_4, var_5\n")
        out = out.replace(f"GetEntityFacing({place})", "GetEntityFacing(var_5)").replace(f"SetEntityFacing({place},", "SetEntityFacing(var_5,")
    if name in ("Rock", "Griffin", "Carter"):    # the girl's husband, never asked what to call her (nickname.py)
        from . import nickname; import romance
        his = f"Func03E(568) == 1 && Func03E({CHOSEN_FLAG}) == 1 && Func03E({dict(Rock=rock, Griffin=bar_married, Carter=dig_married)[name].CHOSEN_FLAG}) == 1 && Func03E({romance.FLAG[379]}) == 2"
        i = out.index("    TalkOpen()\n")          # once var_3 (the heart shown or not) is set
        out = out[:i] + nickname.at_talk(name, his, "var_5", title, (face(0), face(1))) + out[i:]
        i = out.index("    var var_0"); out = out[:i] + nickname.consts(name, "ASK") + out[i:]
    if name in ("Muffy", "Flora", "Leia"):       # his wife, at home
        import romance
        i = out.index("    var_0 = GetEntityFacing(")
        out = out[:i] + f"    if Func03E({dict(Muffy=bar_married, Flora=dig_married, Leia=leia_married)[name].CHOSEN_FLAG}) == 1 && Func03E(371) == 2 && GetEntityLocation(0) < {places.FIRST_PLACE}{'' if name != 'Flora' else f' && GetEntityLocation(0) != {FARM} && GetEntityLocation(0) != {GOTZ_ROAD}'}\n    {{\n        Proc038({romance.GODDESS})\n        exit\n    }}\n" + out[i:]
    if lumina:                                                            # his wife: the wife's talk (lumina_wife.py's copy of the Goddess's)
        import romance
        i = out.index("    var_0 = GetEntityFacing(")
        out = out[:i] + f"    if Func03E({lumina_mod.FLAG}) == 1 && Func03E(371) == 2\n    {{\n        Proc038({romance.GODDESS})\n        exit\n    }}\n" + out[i:]
    return lumina_heart(out, {face(e) for n, e in used if n == name}) if romance else out


# --- their pictures
def palette_row(b, ext, row):
    """a row of HMDS's OBJ extended palette ext, as the running game builds it in VRAM (checked for 3 by its colours on
    screen; 2 by its first rows, the same way; 4 and 5 by Daryl's and Leia's colours, as their portraits': 3, 4 and 5
    take 14 rows each from 28, 2 the 10 before): rows 0-13 run on from the file's row FIRST[ext], row 14 is the file's
    ext + 9, row 15 its ext + 2"""
    FIRST = {2: 18, 3: 28, 4: 42, 5: 56}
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


KING_EXTRA = ("talk", "hover", "bed", "facing")         # his animations after everyone's standing and walking: 4 facings each
                                                 # ("facing": 4 groups of 4, king.animations)


def king_anim(kind): return ANIM + 8 * len(PEOPLE) + 4 * KING_EXTRA.index(kind)    # "facing" last: 16 of them


LUMINA_BED = ANIM + 8 * len(PEOPLE) + 4 * len(KING_EXTRA) + 12            # after the King's (his "facing" is 16): her 4 in bed
ROCK_BED = LUMINA_BED + 4                        # then Rock's, the girl's husband (Seth, 2026-12-24), made as hers
# pictures only (no place, record or day): HMDS's sprites for Rock's church wedding's pews (Seth, 2026-12-24: Ruby on the left
# (her husband Tim is away in Cute: no sprite), Kate and Hugh on the right; character.bin blocks), standing and walking as everyone's, after his bed
CHURCH = (("Kate", 70), ("Hugh", 72), ("Ruby", 13))     # (Ruby's own, not her place's: a picture of its own colours)
def church_anim(name): return ROCK_BED + 4 + 8 * [n for n, _ in CHURCH].index(name)
MUFFY_ASLEEP = ROCK_BED + 4 + 8 * len(CHURCH)     # then Muffy's and Griffin's in bed, married to the farmer (phase 3)
GRIFFIN_ASLEEP = MUFFY_ASLEEP + 4
CARTER_ASLEEP, FLORA_ASLEEP = GRIFFIN_ASLEEP + 4, GRIFFIN_ASLEEP + 8    # and Carter's and Flora's (dig_married.py)
KEIRA_ASLEEP = FLORA_ASLEEP + 4                  # and Keira's, in the farm's bed (keira_married.py)
LEIA_ASLEEP = KEIRA_ASLEEP + 4                   # and Leia's, at the birth only (leia_married.py)
BRIDES = ("Muffy", "Lumina", "Flora", "Keira", "Leia")                     # then in their wedding dresses (bride.py): standing, walking, kissing
def bride_anim(name): return LEIA_ASLEEP + 4 + 12 * BRIDES.index(name)
GROOMS = ("Griffin", "Rock", "Carter")                     # then in their tuxedos (groom.py), as the brides
def groom_anim(name): return bride_anim(BRIDES[-1]) + 12 + 12 * GROOMS.index(name)
KEIRA_ANIM = groom_anim(GROOMS[-1]) + 12         # then Keira in bed: asleep, waking, back to sleep (keira.py)
SWORD_ANIM = KEIRA_ANIM + 12                     # and the Legendary Sword in its chamber (sword.py)
LEIA_TUB_ANIM = SWORD_ANIM + 4                   # and Leia in her bath, and swimming (leia_tub)
LEIA_SWIM_ANIM = LEIA_TUB_ANIM + 4               # and swimming to the beach and away (leia_swim)
DUCK_ANIM = LEIA_SWIM_ANIM + 4      # then the ducks' (ducks.py)
DARK_ANIM = DUCK_ANIM + 4 * len(ducks.ANIMS)     # and the mines' dark animals' (dark.py)
                                                 # last, the farmer with the Legendary Sword (sword_swing.py)
BED_HEAD = 14                                    # rows of her front view in bed: her hair and face (as king.BED_HEAD)


def lumina_bed(name="Lumina"):
    """Lumina asleep in the farm's bed (the boy's wife, lumina_wife.py): the King's bed (king.bed_rows: the Kappa's bed
    from special.py's picture, its pillow) with the top of her first standing frame facing down on the pillow, HMDS's
    own pixels; colours: 1-8 the bed's, 9-15 hers. (frame, palette)"""
    import special
    b, blocks = chara.blocks(); block = blocks[[p for p in PEOPLE if p[0] == name][0][2]]
    tiles, pal = frames_of(b, block); cell = block[2][DS_FACING[0]][0][0]; t = tiles[cell]
    px = lambda x, y: t[32 * ((y // 8) * 4 + x // 8) + (y % 8) * 4 + (x % 8) // 2] >> (4 * (x & 1)) & 15
    top = min(y for y in range(32) for x in range(32) if px(x, y))
    head = [[px(x, top + y) for x in range(32)] for y in range(BED_HEAD)]
    import collections
    mine = struct.unpack("<16H", pal); rgb = lambda w: (w & 31, w >> 5 & 31, w >> 10 & 31)
    bedding = [(r >> 3) | (g >> 3) << 5 | (b_ >> 3) << 10 for r, g, b_ in special.KAPPA_PALETTE[1:9]]
    count = collections.Counter(v for r in head for v in r if v)
    used = [v for v, _ in count.most_common(7)]                          # her 7 most used; the others the nearest of all 15
    near = lambda w: min(range(15), key=lambda i: sum((a - b_) ** 2 for a, b_ in zip(rgb(w), rgb((bedding + [mine[u] for u in used])[i]))))
    colour = {v: 9 + used.index(v) if v in used else 1 + near(mine[v]) for v in count}
    rows = king.bed_rows()
    rows = [[v if v <= 8 else 0 for v in r] for r in rows]                 # the bed, without his head
    for y, r in enumerate(head):
        for x, v in enumerate(r):
            if v: rows[y][x] = colour[v]
    colours = struct.pack("<16H", 0, *bedding, *[mine[v] for v in used], *[0] * (7 - len(used)))
    out = []
    for ty in range(4):
        for tx in range(4):
            out.append(b"".join(bytes(rows[ty * 8 + y][tx * 8 + x] | rows[ty * 8 + y][tx * 8 + x + 1] << 4 for x in range(0, 8, 2)) for y in range(8)))
    return ([(96, 0x8000 | 0x1FC, 0)], out), colours


def leia_tub(b, block):
    """Leia in the water, her arms on the bath's edge and her fin behind her (HMDS's animation 3, the same whichever way she faces;
    Seth, 2026-12-30: she stood before the bath, on her tail): its cell, in her own colours"""
    cell = block[2][12][0][0]; assert all(a[0][0] == cell for a in block[2][12:16]) and cell == 16
    (_, _, a2), = block[1][cell]; assert a2 >> 12 == block[1][0][0][2] >> 12
    pic = bytearray(512)
    for (x, y), v in chara.cell_pixels(b, block, cell).items():
        x, y = x - 32 - BOX[0], y - 56 - BOX[1]; assert 0 <= x < 32 and 0 <= y < 32 and v >> 4 == 12, (x, y, v)
        pic[32 * ((y // 8) * 4 + x // 8) + (y % 8) * 4 + (x % 8) // 2] |= (v & 15) << (4 * (x & 1))
    return bytes(pic)


def leia_swim(b, block):
    """Leia swimming away from the eye (Seth, 2026-12-31: she popped up on the beach at 20:00; HMDS has her swim towards it only,
    leia_tub's): the steps of her walk seen from behind, HMDS's own pixels, out of the water from the waist up, and behind her
    the fin of its swimming cell"""
    WAIST, SINK, FIN = 46, 4, (-9, 16)                                    # the last row out of the water; how far she lies in it; the fin's way
    fin = {(x, y): v for (x, y), v in chara.cell_pixels(b, block, 16).items() if x >= 37 and y <= 42}
    fin = {(x, y): v for (x, y), v in fin.items() if sum((x + i, y + j) in fin for i in (-1, 0, 1) for j in (-1, 0, 1)) > 2}; assert 20 < len(fin) < 80, len(fin)   # (no lone pixel of her hair)
    tail = set(fin.values())                                              # (and of her own fin, at her side in the walk, nothing)
    out = []
    for cell, _ in block[2][4 + DS_FACING[1]]:
        px = {(x, y + SINK): v for (x, y), v in chara.cell_pixels(b, block, cell).items() if y <= WAIST and not (v in tail and y >= 40 and x < 29)}
        px |= {(x + FIN[0], y + FIN[1]): v for (x, y), v in fin.items()}; pic = bytearray(512)
        for (x, y), v in px.items():
            x, y = x - 32 - BOX[0], y - 56 - BOX[1]; assert 0 <= x < 32 and 0 <= y < 32 and v >> 4 == 12, (x, y, v)
            pic[32 * ((y // 8) * 4 + x // 8) + (y % 8) * 4 + (x % 8) // 2] |= (v & 15) << (4 * (x & 1))
        out.append(bytes(pic))
    return out


def pictures():
    """steps of each animation (frame number, frames shown), the frames (objects (attr0, attr1, first tile), tiles), which
    person's palette each frame takes"""
    b, blocks = chara.blocks(); anims, tiles, pals, owner = [], [], [], []
    one = [(BOX[1] & 255, 0x8000 | BOX[0] & 511, 0)]                     # HMDS's people: one 32 x 32 part
    extra = []
    for who, (name, _, k, _) in enumerate(PEOPLE):
        if name == KING:
            first = len(tiles); tiles += king.pictures(); pals.append(king.palette()); owner += [who] * (len(tiles) - first)
            tiles.append(king.bed_frame()); owner.append(BED_OWNER)          # asleep: its own colours (the bed's), last of pals
            a = king.animations(FRAME + first)
            anims += a["stand"] + a["walk"]; extra += [x for kind in KING_EXTRA for x in a[kind]]
            continue
        block = blocks[k]; cells, ds_anims = block[1], block[2]
        assert len(cells) >= 12 and len(ds_anims) >= 8
        t, p = frames_of(b, block); first = len(tiles); tiles += [(one, [x[32 * i:32 * i + 32] for i in range(16)]) for x in t]
        pals.append(p); owner += [who] * len(t)
        for base in (0, 4):                                                  # standing, walking
            for f in range(4):
                assert all(cell < 12 for cell, _ in ds_anims[base + DS_FACING[f]])
                anims.append([(FRAME + first + cell, shown) for cell, shown in ds_anims[base + DS_FACING[f]]])
    pals.append(king.bed_palette()); owner = [len(pals) - 1 if o == BED_OWNER else o for o in owner]
    frame, colours = lumina_bed(); tiles.append(frame); pals.append(colours); owner.append(len(pals) - 1)
    assert ANIM + len(anims) + len(extra) == LUMINA_BED
    extra += [[(FRAME + len(tiles) - 1, 0)] for _ in range(4)]                   # asleep, whichever way she faces
    frame, colours = lumina_bed("Rock"); tiles.append(frame); pals.append(colours); owner.append(len(pals) - 1)
    assert ANIM + len(anims) + len(extra) == ROCK_BED
    extra += [[(FRAME + len(tiles) - 1, 0)] for _ in range(4)]
    for name, k in CHURCH:
        assert ANIM + len(anims) + len(extra) == church_anim(name)
        block = blocks[k]; t, p = frames_of(b, block); first = len(tiles)
        tiles += [(one, [x[32 * i:32 * i + 32] for i in range(16)]) for x in t]; pals.append(p); owner += [len(pals) - 1] * len(t)
        for base in (0, 4):
            for f in range(4): extra.append([(FRAME + first + cell, shown) for cell, shown in block[2][base + DS_FACING[f]] if cell < 12])
    for name, at in (("Muffy", MUFFY_ASLEEP), ("Griffin", GRIFFIN_ASLEEP), ("Carter", CARTER_ASLEEP), ("Flora", FLORA_ASLEEP), ("Keira", KEIRA_ASLEEP), ("Leia", LEIA_ASLEEP)):
        assert ANIM + len(anims) + len(extra) == at
        frame, colours = lumina_bed(name); tiles.append(frame); pals.append(colours); owner.append(len(pals) - 1)
        extra += [[(FRAME + len(tiles) - 1, 0)] for _ in range(4)]
    for name, kind, at in [(n, bride, bride_anim(n)) for n in BRIDES] + [(n, groom, groom_anim(n)) for n in GROOMS]:
        assert ANIM + len(anims) + len(extra) == at
        dressed, colours = kind.pictures(name, b, blocks[[p for p in PEOPLE if p[0] == name][0][2]], palette_row, BOX); first = len(tiles)
        tiles += [(one, x) for x in dressed]; pals.append(colours); owner += [len(pals) - 1] * len(dressed)
        extra += [[(FRAME + first + f, shown) for f, shown in a] for a in (bride.anims(name) if kind is bride else kind.ANIMS)]
    assert ANIM + len(anims) + len(extra) == KEIRA_ANIM
    drawn, colours = keira.pictures(b, blocks[keira.BLOCK], palette_row); first = FRAME + len(tiles)
    tiles += [([(keira.BOX[1] & 255, 0x8000 | keira.BOX[0] & 511, 0)], x) for x in drawn]; pals.append(colours); owner += [len(pals) - 1] * len(drawn)
    for steps in keira.STEPS: extra += [[(first + c, shown) for c, shown in steps] for _ in range(4)]
    assert ANIM + len(anims) + len(extra) == SWORD_ANIM
    tiles.append(sword.frame()); pals.append(sword.picture()[1]); owner.append(len(pals) - 1); extra += [[(FRAME + len(tiles) - 1, 0)] for _ in range(4)]
    assert ANIM + len(anims) + len(extra) == LEIA_TUB_ANIM
    who = [p[0] for p in PEOPLE].index("Leia"); t = leia_tub(b, blocks[PEOPLE[who][2]])
    tiles.append((one, [t[32 * i:32 * i + 32] for i in range(16)])); owner.append(who); extra += [[(FRAME + len(tiles) - 1, 0)] for _ in range(4)]
    assert ANIM + len(anims) + len(extra) == LEIA_SWIM_ANIM
    down = FRAME + len(tiles) - 1; back = leia_swim(b, blocks[PEOPLE[who][2]]); first = FRAME + len(tiles)
    for t in back: tiles.append((one, [t[32 * i:32 * i + 32] for i in range(16)])); owner.append(who)
    extra += [[(first + i, shown) for i, (_, shown) in enumerate(blocks[PEOPLE[who][2]][2][4 + DS_FACING[1]])] if f == 1 else [(down, 0)] for f in range(4)]
    assert ANIM + len(anims) + len(extra) == DUCK_ANIM
    more, drawn, colours = ducks.pictures(FRAME + len(tiles), DS_FACING)
    extra += more; tiles += drawn; pals.append(colours); owner += [len(pals) - 1] * len(drawn)
    assert ANIM + len(anims) + len(extra) == DARK_ANIM
    more, drawn, whose, colours = dark.pictures(FRAME + len(tiles), DS_FACING)
    extra += more; tiles += drawn; owner += [len(pals) + k for k in whose]; pals += colours
    more, drawn = sword_swing.pictures(FRAME + len(tiles)); assert len(more) == sword_swing.ANIMS and len(drawn) == sword_swing.FRAMES
    extra += more; tiles += drawn; owner += [0] * len(drawn)                     # (their colours are the farmer's: people.c's ds_frame)
    assert FRAME + len(tiles) < 0x10000 and len(pals) < 255
    return anims + extra, tiles, pals, owner
BED_OWNER = 255


def lumina_head(name="Lumina"):
    """her head on the status screen's family page (as king.head: 4 tiles of 16 x 16, then 16 colours): the top of her
    first standing frame facing down, HMDS's own pixels and colours"""
    b, blocks = chara.blocks(); block = blocks[[p for p in PEOPLE if p[0] == name][0][2]]
    tiles, pal = frames_of(b, block)
    cell = block[2][DS_FACING[0]][0][0]; t = tiles[cell]
    px = lambda x, y: t[32 * ((y // 8) * 4 + x // 8) + (y % 8) * 4 + (x % 8) // 2] >> (4 * (x & 1)) & 15
    top = min(y for y in range(32) for x in range(32) if px(x, y))
    v = [[px(8 + x, top + y) if top + y < 32 else 0 for x in range(16)] for y in range(16)]
    out = b"".join(bytes(v[ty * 8 + y][tx * 8 + x] | v[ty * 8 + y][tx * 8 + x + 1] << 4 for x in range(0, 8, 2))
                   for ty in range(2) for tx in range(2) for y in range(8))
    return out + pal


# --- the code
def data_header(anims, tiles, pals, owner, names):
    out = [f"#define DS_ANIMS {len(anims)}\n#define DS_FRAMES {len(tiles)}\n#define DS_PEOPLE {len(PEOPLE)}\n#define DS_HOSTS {len(HOSTS)}\n"]
    out.append("static const u16 ds_steps[] = {" + ", ".join(f"{f}, {n}" for a in anims for f, n in a) + "};\n")
    starts, k = [], 0
    for a in anims: starts.append(k); k += len(a)
    out.append("static const u16 ds_step_at[] = {" + ", ".join(map(str, starts)) + "};\n")
    out.append("static const u8 ds_step_count[] = {" + ", ".join(str(len(a)) for a in anims) + "};\n")
    out.append("static const u8 ds_owner[] = {" + ", ".join(map(str, owner)) + "};\n")
    parts, part_at, tile_at, words = [], [], [], []          # each frame's objects (its tiles counted from its first), tiles
    for objs, ts in tiles:
        part_at.append(len(parts) // 4); tile_at.append(len(words))
        parts += [v for a0, a1, t in objs for v in (a0, a1, t, 0)]; words += struct.unpack(f"<{8 * len(ts)}I", b"".join(ts))
    out.append("static const u16 ds_parts[] __attribute__((aligned(4))) = {" + ", ".join(map(str, parts)) + "};\n")
    out.append("static const u16 ds_part_at[] = {" + ", ".join(map(str, part_at + [len(parts) // 4])) + "};\n")
    out.append("static const u32 ds_tile_at[] = {" + ", ".join(map(str, tile_at + [len(words)])) + "};\n")
    out.append("static const u32 ds_tiles[] __attribute__((aligned(4))) = {" + ", ".join(f"{w:#x}" for w in words) + "};\n")
    out.append("static const u16 ds_pals[][16] __attribute__((aligned(4))) = {\n" + ",\n".join(
        "{" + ", ".join(f"{w:#x}" for w in struct.unpack("<16H", p)) + "}" for p in pals) + "};\n")
    out.append("__attribute__((used)) const char *const ds_names[] = {" + ", ".join(f'"{n}"' for n in names) + "};\n")
    out.append("const u8 ds_king_head[] __attribute__((aligned(4))) = {" + ", ".join(map(str, king.head())) + "};\n")
    out.append("const u8 ds_lumina_head[] __attribute__((aligned(4))) = {" + ", ".join(map(str, lumina_head())) + "};\n")
    for name in ("Rock", "Muffy", "Griffin", "Carter", "Flora", "Keira", "Leia"):
        out.append(f"const u8 ds_{name.lower()}_head[] __attribute__((aligned(4))) = {{" + ", ".join(map(str, lumina_head(name))) + "};\n")
    return "".join(out)


HOME_DAY = {KING: "ds_king_home", "Lumina": "ds_lumina_home", "Rock": "ds_rock_home", "Muffy": "ds_muffy_home", "Griffin": "ds_griffin_home", "Carter": "ds_carter_home", "Flora": "ds_flora_home", "Keira": "ds_keira_home", "Leia": "ds_leia_home"}   # whose day may be the one at the farm


def rom_day(rom, at):
    """a day of the ROM's (Day, Entry): [(minute, its path's address)]"""
    n, e = places.u32(rom, at - 0x08000000), places.u32(rom, at - 0x08000000 + 4) - 0x08000000
    return [(places.u32(rom, e + 8 * i), places.u32(rom, e + 8 * i + 4)) for i in range(n)]


# Out of the farmhouse on foot (Seth, 2026-12-30: "she just is in the house and then not in the house"): from the front door (where FoMT's
# own visitors stand, 228, 145) down the grass between the pond and the big tree, then between the
# barns (240 is their east side) and the field (from 264), over the bridge at the farm's south
# gate, and by the road past Gotz's to where it goes up to the hill. The hill and the trail are not walked: they are more than an hour long.
FARM, GOTZ_ROAD, GOTZ_MAP = 2, 3, 12
FARM_WAY = [(228, 145), (188, 145), (188, 400), (248, 400), (248, 600), (264, 600), (264, 680)]
ROAD_WAY = [(168, 24), (168, 328), (128, 328), (128, 352), (104, 352), (104, 384), (72, 384), (72, 416), (40, 416), (40, 448), (16, 448)]


def town_walk(t, location, corners):
    """(entry, the minute it is over): a walk in one of FoMT's own places, from corner to corner (pixels), as walk_route()'s"""
    dist, last, points = 0, 0, []
    for (ax, ay), (bx, by) in zip(corners, corners[1:]):
        assert (ax == bx) != (ay == by); dist += abs(ax - bx) + abs(ay - by); last = max(last + 1, -(-dist // SPEED))
        points.append((last, bx, 0) if ay == by else (last, by, 1))
    (ax, ay), (bx, by) = corners[:2]
    return (t, (location, ax, ay, (RIGHT if bx > ax else LEFT) if ay == by else DOWN if by > ay else UP, points)), t + last


def farm_walks(rom, out, back):
    """(entries, entries): from the farmhouse at out, and home to it at back"""
    from mapdata import Map
    m = Map(rom, GOTZ_MAP)
    for (ax, ay), (bx, by) in zip(ROAD_WAY, ROAD_WAY[1:]):
        for x in range(min(ax, bx) // 8, max(ax, bx) // 8 + 1):
            for y in range(min(ay, by) // 8, max(ay, by) // 8 + 1):
                assert not (m.terrain[y * m.w + x] | m.terrain[y * m.w + x - 1]) & 1, (x, y)
    farm, t = town_walk(out, FARM, FARM_WAY); road, t = town_walk(t, GOTZ_ROAD, ROAD_WAY)
    farm_back = back - town_walk(0, FARM, FARM_WAY[::-1])[1]; road_back = farm_back - town_walk(0, GOTZ_ROAD, ROAD_WAY[::-1])[1]
    return [farm, road, (t, AWAY)], [town_walk(road_back, GOTZ_ROAD, ROAD_WAY[::-1])[0], town_walk(farm_back, FARM, FARM_WAY[::-1])[0]]


def work_day(rom, name, home):
    """Carter married to the farmer, but on Tuesdays (people.c's ds_off), or Flora, on them: the farm's day (home: its address) till 8:00, by the road
    from Vesta's to the dig site by 10:00, there till 15:00 ("Did you come to pick me up?"), and home again by 17:00 for
    the farm's evening (Seth, 2026-12-30; the DS games have Carter dig till 18:00 and home at 20:10)"""
    theirs = rom_day(rom, home); assert len(theirs) == 4 and theirs[3][0] == CLOCK(20)          # the table, the kitchen, the table, bed
    road = way(trail_cell(), CAVE_OUT); trip = walk_route(0, road, UP)[1]
    stays, back, site = CLOCK(15), CLOCK(17), CARTER_SITE if name == "Carter" else FLORA_SITE; leaves, comes = farm_walks(rom, CLOCK(8), back)
    go, at = walk_route(CLOCK(10) - trip, road, UP); go[-1] = (at, site); assert go[0][0] > leaves[-1][0], trip
    ret, end = walk_route(stays, road[::-1], RIGHT); ret[-1] = (end, AWAY); assert end < comes[0][0], (end, comes)
    if "SHOW_DAYS" in __import__("os").environ: print(name, "married", [(f"{(t + 360) // 60}:{(t + 360) % 60:02}", at[0]) for t, at in go + ret])
    evening = [(back, theirs[1][1]), *theirs[2:]]
    return [e for e in theirs if e[0] < CLOCK(8)] + leaves + go + ret + comes + evening


def routines_header(rom, talks):
    out, all_days, fests = ["static int ds_king_home(const u8 *g);\nstatic int ds_lumina_home(const u8 *g);\nstatic int ds_rock_home(const u8 *g);\n"
                            "static int ds_rock_lumina(const u8 *g);\nstatic int ds_muffy_bar(const u8 *g);\nstatic int ds_griffin_bar(const u8 *g);\nstatic int ds_ruby_inn(const u8 *g);\nstatic int ds_leia_sea(const u8 *g);\nstatic int ds_dig_tent(const u8 *g, int carter);\nstatic int ds_muffy_home(const u8 *g);\nstatic int ds_carter_home(const u8 *g);\nstatic int ds_flora_home(const u8 *g);\nstatic int ds_keira_home(const u8 *g);\nstatic int ds_leia_home(const u8 *g);\nstatic int ds_off(const u8 *g);\nstatic int ds_griffin_home(const u8 *g);\n"], days(), festival_days()
    wife = re.search(r"goddess_days\[2\] = \{ 0, (0x[0-9a-f]+) \}", (places.ROOT / "build/obj/husband_data.h").read_text())[1]
    for who, (name, place, _, _) in enumerate(PEOPLE):
        theirs = [(j, day) for n, j, day in fests if n == name]
        # FoMT's routine 1 on dry days, 2 when it rains or snows, 3 on their festivals (whatever the weather)
        own = len(all_days[name])                # dry, rain (and Lumina's Saturday)
        home = name in HOME_DAY                  # married: the wives' day at home (the Goddess's: by the table till 11:00 and from 18:00, the kitchen
        at_home = wife if home else None         # between, in bed from 20:00), the husbands' too (Seth, 2026-12-28; before, the Kappa's: the kitchen all day)
        pond = [[(0, (FARM, *leia_married.POND, DOWN))]] if name == "Leia" else []      # (Leia's home: the pond, day and night)
        works = pond + ([work_day(rom, name, int(wife, 16))] if name in ("Carter", "Flora") else [])      # and at the dig site
        for r, day in enumerate(list(all_days[name]) + [day for _, day in theirs] + works, 1):
            paths = []
            for i, (t, at) in enumerate(day):
                if isinstance(at, int): paths.append(f"{{ {t}, (const Path *){at:#x} }}"); continue      # the ROM's own
                loc, x, y, facing, *walking = at
                pts = walking[0] if walking else []
                if pts:
                    out.append(f"static const short points_{who}_{r}_{i}[] = {{ " + ", ".join(", ".join(map(str, p)) if len(p) == 4 else "%d, %d, %d, 0" % p for p in pts) + " };\n")
                out.append(f"static const Path path_{who}_{r}_{i} = {{ {f'points_{who}_{r}_{i}' if pts else 0}, {len(pts)}, {x}, {y}, {loc | facing << 10 | (ROUNDS if pts and len(pts[0]) == 4 else 0)} }};\n")
                paths.append(f"{{ {t}, &path_{who}_{r}_{i} }}")
            out.append(f"static const Entry entries_{who}_{r}[] = {{ {', '.join(paths)} }};\n")
            out.append(f"static const Day day_{who}_{r} = {{ {len(day)}, entries_{who}_{r} }};\n")
        n = own + 1 + len(theirs); last = n + len(works)
        out.append(f"static const Day *const days_{who}[{last + home}] = {{ 0, " + ", ".join(f"&day_{who}_{r}" for r in range(1, last))
                   + (f", (const Day *){at_home}" if home else "") + " };\n")
        # their day by the date (the date's byte 0x11 & 0x7F: season | day - 1 << 2, as the birthdays) and the weather
        tests = "".join(f" if (d == {FESTIVALS[j][2] | (FESTIVALS[j][3] - 1) << 2}) return {own + 1 + r};" for r, (j, _) in enumerate(theirs))
        if name == "Lumina": tests += f" if (!*(const u32 *)(g + 8) && ds_weekday(g) == {SATURDAY}) return 3;"   # a fine Saturday
        if name == "Rock": tests += (f" if (ds_rock_lumina(g)) return ds_weekday(g) == {TUESDAY} ? 5 : 4;"      # married to Lumina
                                     f" if (ds_weekday(g) == {TUESDAY}) return 3;")                             # Tuesdays, any weather
        if name == "Muffy": tests += f" if (ds_muffy_bar(g)) return 5; if (ds_weekday(g) == {WEDNESDAY}) return *(const u32 *)(g + 8) ? 4 : 3;"   # (rain: 4)
        if name == "Carter": tests += f" if (ds_dig_tent(g, 1)) return 5; if (ds_weekday(g) == {SUNDAY}) return *(const u32 *)(g + 8) ? 4 : 3;"     # the Blue Bar
        if name == "Flora": tests += f" if (ds_dig_tent(g, 0)) return 5; if (ds_weekday(g) == {TUESDAY}) return *(const u32 *)(g + 8) ? 4 : 3;"     # her day off
        if name == "Leia": tests += " if (ds_leia_sea(g)) return 3;"
        if name == "Ruby": tests += " if (ds_ruby_inn(g)) return 3;"
        if name == "Griffin": tests += f" if (ds_griffin_bar(g)) return 4; if (ds_weekday(g) == {WEDNESDAY}) return 3;"
        if home: tests = f" if ({HOME_DAY[name]}(g)) return {n if pond else f'ds_off(g) ? {last} : {n}' if works else last};" + tests
        out.append(f"static u32 ds_select_{who}(const u8 *g) {{ u32 d = g[0x11] & 0x7F;{tests} return ds_select(g); }}\n")
    out.append(f"#define DS_DIG_SITE {SITE}\n#define DS_DIG_CHANCE {DIG_CHANCE}\n")
    out.append("static const Routines ds_routines[DS_PEOPLE] = {" + ", ".join(f"{{ ds_select_{w}, {len(all_days[p[0]]) + 1 + sum(n == p[0] for n, _, _ in fests) + (p[0] in HOME_DAY) + (p[0] in ("Carter", "Flora", "Leia"))}, days_{w} }}" for w, p in enumerate(PEOPLE)) + "};\n")
    out.append("const u8 ds_festival[DS_FESTIVALS] = {" + ", ".join(str(f[2] | (f[3] - 1) << 2) for f in FESTIVALS) + "};\n")
    out.append("static const u16 ds_talk[DS_PEOPLE] = {" + ", ".join(map(str, talks)) + "};\n")
    out.append("static const u8 ds_place[DS_PEOPLE] = {" + ", ".join(str(p[1]) for p in PEOPLE) + "};\n")
    names = [p[0] for p in PEOPLE]               # a guest's host, and where the guest is in the place instead (two locations)
    out.append("static const u8 ds_host[DS_PEOPLE] = {" + ", ".join(str(names.index(GUESTS[n][0]) if n in GUESTS else 255 if n in BORROWED else i) for i, n in enumerate(names)) + "};\n")
    out.append("static const u16 ds_where[DS_PEOPLE][2] = {" + ", ".join("{%d, %d}" % ((GUESTS[n][1] * 2)[:2] if n in GUESTS else (0xFFFF, 0xFFFF)) for n in names) + "};\n")
    out.append("const u8 ds_birthday[DS_PEOPLE] = {" + ", ".join(str(s | (d - 1) << 2) for s, d in birthdays()) + "};\n")
    return "".join(out)


# whom the farmer can't walk through: 0802CDCC, his own walking (a scene's walks don't look), goes by a list of places, the
# townspeople's 1 to 35 and some more, but not those the game leaves empty (Seth, 2026-12-28: through Romana and Sebastian, not
# Ruby or Muffy): ours too, and More Friends' Gourmet and Kappa (special.py). On horseback it is another list, without people
SOLID_LIST, SOLID_COUNT, SOLID_AT, SOLID_N = 0xF0E88, 0x2CED8, 0x2CEE4, 60
CARTER_UPDATE = 0xE6C94                          # slot 15 of Pastor Carter's own table (080E6C58): 08034F00
PLACE_SONG = 0x1DB58                             # FoMT starts the music of the place the farmer is in
SOLID_TOO = (94, 95, 96, 97, 98)
def solid(rom, space):
    old = struct.unpack_from(f"<{SOLID_N}I", rom, SOLID_LIST); assert old[:35] == tuple(range(1, 36)) and not set(old) & set(SOLID_TOO)
    assert struct.unpack_from("<H", rom, SOLID_COUNT)[0] == 0x2300 | SOLID_N and places.u32(rom, SOLID_AT) == 0x08000000 + SOLID_LIST
    at = space.put(struct.pack(f"<{SOLID_N + len(SOLID_TOO)}I", *old, *SOLID_TOO), 4)
    struct.pack_into("<H", rom, SOLID_COUNT, 0x2300 | SOLID_N + len(SOLID_TOO)); struct.pack_into("<I", rom, SOLID_AT, at)


BOTTLE_CAUGHT = 0xA4288                          # fishing (080A3F4C): the bottle's own test, whether one was caught before
PUPPY_JUMP = 0x37BB8                             # husband.py's: puppy_hook behind ldr r3, [pc] / bx r3
ANIM_JUMP, FRAME_JUMP = 0x5E760, 0x5E790         # build.py's: anim_data_hook, frame_data_hook, the same way
NAME_FUNC = 0x9FE3C                              # 0809FE3C: a name by number, 0-42
NAME_OLD = bytes.fromhex("00b500222a2900d8")


def hatch(rom):
    """pressing A at the lab's hatch: down to the basement once Daryl is a friend, else his word about touching things"""
    first_face = struct.unpack_from("<H", rom, FACES_PACK - 0x08000000)[0]
    name = [p[0] for p in PEOPLE].index("Daryl"); face = first_face + faces_used().index(("Daryl", 0))
    names = [p[0] for p in PEOPLE]
    consts, down = leia.down(interiors.down_hatch(), lambda n, e: first_face + faces_used().index((n, e)), lambda n: NAME + names.index(n), lambda n: PEOPLE[names.index(n)][1])
    return f"""{consts}    const NO = "{fomt_text(dstext.strings(1121), [HATCH_NO])}"
    var var_6, var_7, var_8
    if Func07F({RECORD["Daryl"]}) >= {HATCH_FRIENDS}
    {{
{down}    }}
    else
    {{
        TalkOpen()
        Proc02D({NAME + name})
        Proc030({face})
        TalkMessage(NO)
        TalkClose()
    }}
"""


interiors.PRESS[interiors.LAB] = {cell: hatch for cell in interiors.HATCH}
# the Blue Bar's counter (Seth, 2026-12-24): FoMT's shopkeepers are talked to over their counters by a press-A script on the
# counter's tiles; so here, Muffy's and Griffin's talk on its rows (DS map 22's 12-14: they stand on row 11; FoMT looks two
# tiles ahead, so the front row alone was never asked, 2026-12-24), the
# one in front first (Griffin columns 1-10, Muffy 11-20), the other if only they are there; TALK(name) is their talk
# script, filled in by add_people (the press scripts are made before the talk)
COUNTER_ROWS = (12, 13, 14)
INN_COUNTER = [(x, y) for x in range(16, 30) for y in COUNTER_ROWS]    # the inn's (DS map 25): Ruby's, the days she is there
def counter(*names, at=BAR):
    place = lambda n: [p[1] for p in PEOPLE if p[0] == n][0]
    return lambda rom: "".join(f"""    {'if' if i == 0 else 'else if'} GetEntityLocation({place(n)}) == {at}
    {{
        Proc038(TALK({n}))
    }}
""" for i, n in enumerate(names))
interiors.PRESS[25] = {cell: counter("Ruby", at=interiors.LOCATION[25]) for cell in INN_COUNTER}
interiors.PRESS[22] = {(x, y): counter(*(("Griffin", "Muffy") if x <= 10 else ("Muffy", "Griffin"))) for x in range(1, 21) for y in COUNTER_ROWS}


TALKS = {}                                       # each one's talk script (mine.py's Keira, from her bed)
def add_people(rom, b):
    """b: places.Builder (after the mansion's). Their talk scripts now, the code when the places are put in."""
    first_face = struct.unpack_from("<H", rom, FACES_PACK - 0x08000000)[0]      # after FoMT's portraits
    names = [p[0] for p in PEOPLE]; used = faces_used()
    face = lambda who, e: first_face + used.index((who, e) if (who, e) in used else (who, 0))
    talks = [b.script(keira.talk(face, NAME + i, RECORD[name]) if name == keira.NAME else king.talk(place, RECORD[name], NAME + i, king_face(rom)) if name == KING else
                      (rock.extra_talk if name in ("Nami", "Ruby") else bar.extra_talk)(name, place, NAME + i, face) if name in EXTRAS else talk(name, place, RECORD[name], NAME + i, first_face))
             for i, (name, place, _, _) in enumerate(PEOPLE)]
    TALKS.update(zip(names, talks))
    for body, n in interiors.MADE.items():                                 # the bar's counter (COUNTER_ROWS)
        if "TALK(" in body: b.scripts[n] = re.sub(r"TALK\((\w+)\)", lambda m: str(talks[names.index(m.group(1))]), body)
    k = [p[0] for p in PEOPLE].index(KING)                                # his scene at the spring (valley.PRESS_WATER)
    b.scripts[valley.SCRIPTS[17, "water", "spring"]] = king.spring(
        PEOPLE[k][1], RECORD[KING], NAME + k, king_face(rom), king_anim("facing"))
    global FEATHER_SCRIPT                                                 # the Blue Feather used on it (people.c's ds_feather_hook)
    FEATHER_SCRIPT = b.script(king.spring(PEOPLE[k][1], RECORD[KING], NAME + k, king_face(rom), king_anim("facing"), feather=True))
    names = [p[0] for p in PEOPLE]; used = faces_used()
    face = lambda who, e: first_face + used.index((who, e) if (who, e) in used else (who, 0))
    # married to her (Seth, 2026-12-22): the King's, or Rock's (Seth, 2026-12-24), each scene the one she has chosen
    import romance
    kings = king_scenes.add(b, PEOPLE[k][1], king_face(rom), NAME + k, ANIM + 8 * k, None)
    r = names.index("Rock")
    rocks = king_scenes.add(b, PEOPLE[k][1], face("Rock", 0), NAME + r, ANIM + 8 * r, None, rock.SCENE_LINES,
                            lambda sid, text: rock.church(sid, text, face, NAME), name="Rock", glad=face("Rock", 1), worried=face("Rock", 5))
    j = names.index("Griffin")                                            # and Griffin's (Seth, 2026-12-26, phase 3)
    griffins = king_scenes.add(b, PEOPLE[k][1], face("Griffin", 0), NAME + j, ANIM + 8 * j, None, bar_married.SCENE_LINES,
                               lambda sid, text: rock.church(sid, text, face, NAME, "Griffin", bar_married.PEWS, "Muffy"), name="Griffin", glad=face("Griffin", 1), worried=face("Griffin", 5))
    j = names.index("Carter")                                             # and Carter's (Seth, 2026-12-30)
    carters = king_scenes.add(b, PEOPLE[k][1], face("Carter", 0), NAME + j, ANIM + 8 * j, None, dig_married.SCENE_LINES,
                              lambda sid, text: rock.church(sid, text, face, NAME, "Carter", dig_married.PEWS, "Flora"), name="Carter", glad=face("Carter", 1), worried=face("Carter", 3))
    picks = {}
    for sid in (*king_scenes.STARTED, *king_scenes.SHARED.values(), *festivals.SCENES):
        pick = picks[sid] = b.script(f"    if Func03E({bar_married.CHOSEN_FLAG}) == 1\n    {{\n        Proc038({griffins[sid]})\n    }}\n"
                        f"    else if Func03E({rock.CHOSEN_FLAG}) == 1\n    {{\n        Proc038({rocks[sid]})\n    }}\n"
                        f"    else if Func03E({dig_married.CHOSEN_FLAG}) == 1\n    {{\n        Proc038({carters[sid]})\n    }}\n"
                        f"    else\n    {{\n        Proc038({kings[sid]})\n    }}\n")
        if sid in king_scenes.STARTED: b.wraps[romance.SCRIPT[sid]] = (CHOSEN_FLAG, pick)   # (SHARED: below, after the wives')
    global LUMINA_FEATHER, ROCK_FEATHER                                   # Lumina for the boy (Seth, 2026-12-23): lumina.py
    who = (face, lambda who: NAME + names.index(who), lambda who: PEOPLE[names.index(who)][1])
    # her second: the morning dispatcher's (and Rock's and Lumina's wedding, rock.py, in front of it: the same flag says either)
    wc, wbody = rock.wedding(*who); wc2, wbody2 = bar_married.wedding(*who); wc += wc2; wbody += wbody2
    wc3, wbody3 = dig_married.wedding(*who); wc += wc3; wbody += wbody3     # Carter's and Flora's
    visit = lumina.visit(*who, "MOVED(983)")
    i = visit.index("    var var_0, var_9\n") + len("    var var_0, var_9\n")
    b.wraps[983] = (lumina.VISIT_FLAG, b.script(wc + visit[:i] + wbody + visit[i:]))
    ROCK_FEATHER = b.script(rock.feather(*who))
    global BAR_FEATHERS
    m, g = (b.script(bar.feather(n, *who)) for n in ("Muffy", "Griffin"))
    BAR_FEATHERS = (m, g, b.script(bar.counter_feather(m, g, who[2])))
    global DIG_FEATHERS
    DIG_FEATHERS = [b.script(bar.feather(n, *who)) for n in ("Carter", "Flora")]
    global KEIRA_FEATHER
    KEIRA_FEATHER = b.script(keira_married.feather(who[0], who[1](keira.NAME)))
    global LEIA_FEATHER
    LEIA_FEATHER = b.script(leia_married.feather(who[0], who[1]))
    k = names.index("Lumina")                                             # her wedding, their life: the Goddess's, with her
    m, g = names.index("Muffy"), names.index("Griffin")                   # or Muffy (Seth, 2026-12-26, phase 3)
    f, c = names.index("Flora"), names.index("Carter")                    # or Flora (Seth, 2026-12-30)
    p = names.index("Keira")                                              # or Keira (the same day)
    a = names.index("Leia")                                               # or Leia (the same day)
    lumina_wife.add(b, rom, dict(faces={56: face("Lumina", 0), 57: face("Lumina", 1), 58: face("Lumina", 3)}, title=NAME + k, place=PEOPLE[k][1],
                            stand=ANIM + 8 * k, walk=ANIM + 8 * k + 4, bed=LUMINA_BED,
                         change=lambda n, src: bar_married.church(src, "Lumina", face("Romana", 0), NAME + names.index("Romana"), face("Lumina", 1)) if n == "wedding"
                         else lumina_wife.birth("Lumina", (face("Romana", 0), face("Romana", 0)), NAME + names.index("Romana")) if n == "birth" else src),
                    dict(faces={56: face("Muffy", 0), 57: face("Muffy", 1), 58: face("Muffy", 3)}, title=NAME + m, place=PEOPLE[k][1],
                         stand=ANIM + 8 * m, walk=ANIM + 8 * m + 4, bed=MUFFY_ASLEEP, of=bar_married, person=RECORD["Muffy"],
                         change=lambda n, src: bar_married.church(src, "Muffy", face("Griffin", 1), NAME + g, face("Muffy", 1)) if n == "wedding"
                         else lumina_wife.birth("Muffy", (face("Griffin", 0), face("Griffin", 1)), NAME + g) if n == "birth"
                         else bar_married.bedtime(src) if n == "bed" else src),
                    dict(faces={56: face("Flora", 0), 57: face("Flora", 1), 58: face("Flora", 3)}, title=NAME + f, place=PEOPLE[k][1],
                         stand=ANIM + 8 * f, walk=ANIM + 8 * f + 4, bed=FLORA_ASLEEP, of=dig_married, person=RECORD["Flora"],
                         change=lambda n, src: bar_married.church(src, "Flora", face("Carter", 1), NAME + c, face("Flora", 4)) if n == "wedding"
                         else lumina_wife.birth("Flora", (face("Carter", 0), face("Carter", 1)), NAME + c) if n == "birth"
                         else dig_married.visit(src) if n == "talk"
                         else bar_married.bedtime(src) if n == "bed" else src),
                    dict(faces={56: face("Keira", 0), 57: face("Keira", 1), 58: face("Keira", 3)}, title=NAME + p, place=PEOPLE[k][1],
                         stand=ANIM + 8 * p, walk=ANIM + 8 * p + 4, bed=KEIRA_ASLEEP, of=keira_married, person=RECORD["Keira"],
                         change=lambda n, src: keira_married.change(n, src, face, who[1])),
                    dict(faces={56: face("Leia", 0), 57: face("Leia", 1), 58: face("Leia", 3)}, title=NAME + a, place=PEOPLE[k][1],
                         stand=ANIM + 8 * a, walk=ANIM + 8 * a + 4, bed=LEIA_ASLEEP, of=leia_married, person=RECORD["Leia"],
                         change=lambda n, src: leia_married.change(n, src, face, who[1])))
    wedding_guests.carter(b)
    duck_festival.wife(b, PEOPLE[k][1], NAME + k, lambda e: face("Lumina", e))
    chokers = {}
    for (i, kind, to), n in valley.SCRIPTS.items():                       # her third: the ways into the big tree's place
        if kind in ("water", "rocks", "step", "trail") or to[0] != 17: continue
        text = valley.body(i, kind, to); assert text.endswith("}\n")
        head, body = lumina.choker(*who, text[:-2]); b.scripts[n] = head + body + "}\n"; chokers[n] = (head, body)
    extra = bar.add(b, *who); extra["inn"] += dig_events.add(b, *who)   # and Flora's and Carter's (Seth, 2026-12-29): dig_events.py
    leia.add(b, *who)                                                     # and Leia's (Seth, 2026-12-30)
    #                                           # Muffy's and Griffin's (Seth, 2026-12-25): bar.py
    rock.add(b, *who, chokers, {k: bar.chained(v) for k, v in extra.items()})   # Rock's (Seth, 2026-12-23): rock.py
    b.wraps[358] = (bar.DATE_FLAG, b.script(bar.date(*who, "MOVED(358)")))   # Muffy's yellow: the boy out of the farmhouse
    for here, sid in king_scenes.SHARED.items(): b.wrap(here, CHOSEN_FLAG, picks[sid])
    festivals.add(b, CHOSEN_FLAG, picks, PEOPLE[names.index(KING)][1])     # his moon festival and fireworks
    said = ((bar_married.CHOSEN_FLAG, rock.CHOSEN_FLAG, dig_married.CHOSEN_FLAG, None), (bar_married.LEAVING, rock.LEAVING, dig_married.LEAVING, king_scenes.LEAVING),
            (face("Griffin", 0), face("Rock", 0), face("Carter", 0), king_face(rom)), [NAME + names.index(n) for n in ("Griffin", "Rock", "Carter", KING)])
    b.wrap(358, bar_married.WIFE_FLAG, b.script(king_scenes.leaving(      # and the boy, from his wife (the Goddess spoke; the bath: 341's copies)
        bar_married.WIFE_FLAG, (bar_married.CHOSEN_FLAG, dig_married.CHOSEN_FLAG, keira_married.CHOSEN_FLAG, leia_married.CHOSEN_FLAG, None), (*("\\xFF),\\r\\nwhere are you going?\\x05",) * 2, keira_married.LEAVING, leia_married.LEAVING, "\\xFF),\\r\\nwhere are you going?\\x05"), (face("Muffy", 0), face("Flora", 0), face("Keira", 0), face("Leia", 0), face("Lumina", 0)),
        (NAME + names.index("Muffy"), NAME + names.index("Flora"), NAME + p, NAME + a, NAME + names.index("Lumina")), "MOVED(358)", False, (372,))))
    b.wrap(983, CHOSEN_FLAG, b.script(town_husband.fall(CHOSEN_FLAG, [(bar_married.CHOSEN_FLAG, griffins[town_husband.FALL]), (rock.CHOSEN_FLAG, rocks[town_husband.FALL]), (dig_married.CHOSEN_FLAG, carters[town_husband.FALL])], "MOVED(983)")))
    b.wrap(343, CHOSEN_FLAG, b.script(town_husband.bed(CHOSEN_FLAG, list(zip(said[0], ("Griffin", "Rock", "Carter", "King"), said[2], said[3])), PEOPLE[names.index(KING)][1], "MOVED(343)")))
    for here, night in ((358, False), (341, True)):                       # out of the house while he waits for her answer
        b.wrap(here, CHOSEN_FLAG, b.script(king_scenes.leaving(CHOSEN_FLAG, *said, f"MOVED({here})", night)))
    for here in (358, 982):                                               # his line after the child's first steps (town_husband.AFTER) his own talk again
        b.wrap(here, CHOSEN_FLAG, b.script(f"    if Func03E({romance.FLAG[387]}) == 1\n    {{\n        Proc08D({PEOPLE[names.index(KING)][1]})\n    }}\n    Proc038(MOVED({here}))\n"))   # once she goes out, or the night
    door = places.step(mansion.UP, mansion.go(15, *mansion.room_in(15), mansion.UP))   # her fourth: the door to her room
    head, body = lumina.van_night(*who, door[:-2], mansion.room_in(15)); b.scripts[mansion.MADE[door]] = head + body + "}\n"
    for xy in mansion.FRONT_MAT:                                          # her first heart event, at the mansion's door
        head, body = lumina.quarrel(face, lambda who: NAME + names.index(who), lambda who: PEOPLE[names.index(who)][1],
                                    mansion.go(mansion.HALL, *mansion.HALL_IN, mansion.UP))
        b.scripts[valley.SCRIPTS[mansion.COURTYARD, "step", xy]] = head + places.step(mansion.UP, body)
    LUMINA_FEATHER = b.script(lumina.feather(face, lambda who: NAME + names.index(who), lambda who: PEOPLE[names.index(who)][1]))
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
    for name, e in faces_used() + [(KING, 0)]:
        objects, tiles, palette = king.portrait() if name == KING else faces.fomt_face(FACE_SECTION[name], e)
        pack[0].append(struct.pack("<HH", 1, len(pack[6]))); pack[6].append(struct.pack("<HH", len(pack[1]), 0))
        pack[1].append(struct.pack("<8H", len(objects), len(pack[2]), len(tiles), len(pack[3]), 1, len(pack[4]), 0, 0))
        pack[2] += [struct.pack("<4H", a0, a1, t, 0) for a0, a1, t in objects]; pack[3] += tiles; pack[4].append(palette)
    blob = b"".join(struct.pack("<HH", len(part), 0) + b"".join(part) for part in pack)
    at = space.put(blob)
    for ref in FACES_REFS:
        assert places.u32(rom, ref) == FACES_PACK, hex(ref); struct.pack_into("<I", rom, ref, at)
    return len(faces_used()) + 1


def king_face(rom):
    """Proc030's number for his portrait (after FoMT's and the HMDS people's: add_faces)"""
    return struct.unpack_from("<H", rom, FACES_PACK - 0x08000000)[0] + len(faces_used())


SYMBOLS = {}                                     # people.c's, once made (bath.py)


def install(rom, space, talks):
    d = places.ROOT / "build/obj"
    king_n = king_face(rom)                                               # before add_faces counts the new ones in
    lumina_n = struct.unpack_from("<H", rom, FACES_PACK - 0x08000000)[0]  # Lumina's portraits: the first of ours (LINES' order)
    lumina_faces = sum(n == "Lumina" for n, _ in faces_used()); assert all(n == "Lumina" for n, _ in faces_used()[:lumina_faces])
    assert lumina_n + lumina_faces <= 255 and king_n <= 255                          # people.c compares them as cmp's 8 bits
    rock_faces = [i for i, (n, _) in enumerate(faces_used()) if n == "Rock"]
    assert rock_faces == list(range(rock_faces[0], rock_faces[0] + len(rock_faces)))                 # people.c: one run
    rock_n = lumina_n + rock_faces[0]
    res = {}                                                              # Muffy's and Griffin's (bar.py's love): one run each
    for who in ("Muffy", "Griffin", "Carter", "Flora"):
        run = [i for i, (n, _) in enumerate(faces_used()) if n == who]; assert run == list(range(run[0], run[0] + len(run)))
        res[who] = (lumina_n + run[0], len(run))
    run = [i for i, (n, _) in enumerate(faces_used()) if n == keira.NAME]; assert run == list(range(run[0], run[0] + len(run)))
    res[keira.NAME] = (lumina_n + run[0], len(run))
    run = [i for i, (n, _) in enumerate(faces_used()) if n == leia.NAME]; assert run == list(range(run[0], run[0] + len(run)))
    res[leia.NAME] = (lumina_n + run[0], len(run))
    assert leia.REC == RECORD[leia.NAME] and leia.PLACE == dict((p[0], p[1]) for p in PEOPLE)[leia.NAME]
    import special
    assert rock.STORE > special.LAST and rock.STORE + 2 <= 1074                                    # STORE's last 3, after special.py's
    n_faces = add_faces(rom, space)
    anims, tiles, pals, owner = pictures()
    (d / "people_data.h").write_text(data_header(anims, tiles, pals, owner, [p[0] for p in PEOPLE]))
    (d / "people_routines.h").write_text(routines_header(rom, talks))
    (d / "people_spring.h").write_text(spring_header())
    old = {}
    assert [p[0] for p in PEOPLE][-2:] == ["Rock", KING]            # people.c: the last one is the King (his love, his name), Rock before him
    for name, at in (("OLD_PUPPY", PUPPY_JUMP), ("OLD_ANIM", ANIM_JUMP), ("OLD_FRAME", FRAME_JUMP), ("OLD_FRIEND", FRIEND_FUNC), ("OLD_LOVE", LOVE_FUNC),
                     ("OLD_GET", GET_FLAG), ("OLD_SET", SET_FLAG), ("OLD_SPOUSE", SPOUSE_FUNC), ("OLD_ENGAGED", ENGAGED_FUNC), ("OLD_PAGE", PAGE_JUMP), ("OLD_FEATHER", FEATHER_JUMP), ("OLD_PERSON", PERSON_JUMP)):
        assert struct.unpack_from("<HH", rom, at) == (0x4B00, 0x4718), hex(at); old[name] = places.u32(rom, at + 4)
    assert rom[NAME_FUNC:NAME_FUNC + 8] == NAME_OLD
    assert rom[BIRTHDAY_FUNC:BIRTHDAY_FUNC + 8] == BIRTHDAY_OLD
    old["OLD_CARTER"] = places.u32(rom, CARTER_UPDATE); assert old["OLD_CARTER"] & 1
    old["OLD_SCENE_END"] = places.u32(rom, SCENE_END); assert old["OLD_SCENE_END"] == 0x080179CD
    old["OLD_MAP_FRAME"] = places.u32(rom, MAP_FRAME); assert old["OLD_MAP_FRAME"] & 1 and old["OLD_MAP_FRAME"] != 0x080A64B9
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    husband = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "husband.elf").splitlines() if len(l.split()) == 3}
    wife_select = husband["goddess_routines"] - 0x08000000              # the main build's Goddess at the farm: her day's chooser
    old["OLD_WIFE_SELECT"] = places.u32(rom, wife_select); assert old["OLD_WIFE_SELECT"] == husband["goddess_select"] | 1
    code_at = places.BASE + ((len(space.data) + 15) & ~15)
    defs = [f"-D{k}={v:#x}" for k, v in old.items()] + [f"-DDS_ANIM={ANIM}", f"-DDS_FRAME={FRAME:#x}", f"-DSWINGS={sword_swing.ANIMS}", f"-DSWING_FRAMES={sword_swing.FRAMES}", f"-DSWORD={sword.TOOL}", f"-DDS_NAME={NAME}",
            f"-DDS_RECORDS={RECORDS:#x}", f"-DDS_STORE={STORE_AT}", f"-DDS_KING_STORE={KING_STORE}", f"-DDS_RESIDENTS={RESIDENTS_STORE}", f"-DDS_RESIDENTS_END={RESIDENTS_END}", f"-DDS_TAIL={savetail.STORE_AT}", f"-DDS_TAIL_AT={savetail.SIZE:#x}", f"-DDS_KING_FACE={king_n}", f"-DDS_LUMINA_FACE={lumina_n}", f"-DDS_LUMINA_FLAG={lumina.FLAG}", f"-DDS_EVENTS_FLAG={lumina.EVENTS_FLAG}", f"-DDS_VISIT_FLAG={lumina.VISIT_FLAG}", f"-DDS_SCENE_FLAG={lumina.SCENE_FLAG}", f"-DDS_AGAIN_FLAG={lumina.AGAIN_FLAG}", f"-DDS_LUMINA_FEATHER={LUMINA_FEATHER}", f"-DDS_ROCK_FEATHER={ROCK_FEATHER}", f"-DDS_MUFFY_FEATHER={BAR_FEATHERS[0]}", f"-DDS_GRIFFIN_FEATHER={BAR_FEATHERS[1]}", f"-DDS_CARTER_FEATHER={DIG_FEATHERS[0]}", f"-DDS_FLORA_FEATHER={DIG_FEATHERS[1]}", f"-DDS_KEIRA_FEATHER={KEIRA_FEATHER}", f"-DDS_LEIA_FEATHER={LEIA_FEATHER}", f"-DDS_COUNTER_FEATHER={BAR_FEATHERS[2]}", f"-DDS_BAR={BAR}", f"-DDS_BEACH={BEACH}", f"-DDS_COUNTER_ROW={COUNTER_ROWS[0]}", f"-DDS_COUNTER_ROWS={len(COUNTER_ROWS)}", f"-DDS_WEDDING_FLAG={rock.WEDDING_FLAG}", f"-DDS_ROCK_CHOSEN_FLAG={rock.CHOSEN_FLAG}", f"-DDS_LUMINA_FACES={lumina_faces}", f"-DDS_ROCK_FACE={rock_n}", f"-DDS_ROCK_FACES={len(rock_faces)}", f"-DDS_ROCK_STORE={rock.STORE}", f"-DDS_ROCK_EVENTS_FLAG={rock.EVENTS_FLAG}", f"-DDS_ROCK_RIVAL_FLAG={rock.RIVAL_FLAG}", f"-DDS_MUFFY_FACE={res['Muffy'][0]}", f"-DDS_MUFFY_FACES={res['Muffy'][1]}", f"-DDS_GRIFFIN_FACE={res['Griffin'][0]}", f"-DDS_GRIFFIN_FACES={res['Griffin'][1]}",  f"-DDS_CARTER_FACE={res['Carter'][0]}", f"-DDS_CARTER_FACES={res['Carter'][1]}", f"-DDS_FLORA_FACE={res['Flora'][0]}", f"-DDS_FLORA_FACES={res['Flora'][1]}", f"-DDS_LEIA_K={[q[0] for q in PEOPLE].index(leia.NAME)}", f"-DDS_DARYL_K={[q[0] for q in PEOPLE].index(leia_married.FAMILY)}", f"-DDS_LEIA_FACE={res[leia.NAME][0]}", f"-DDS_LEIA_FACES={res[leia.NAME][1]}", f"-DDS_LEIA_EVENTS_FLAG={leia.EVENTS_FLAG}", f"-DDS_LEIA_HUMAN_FLAG={leia.HUMAN_FLAG}", f"-DDS_KEIRA_FACE={res[keira.NAME][0]}", f"-DDS_KEIRA_FACES={res[keira.NAME][1]}", f"-DDS_RES_EVENTS_FLAG={bar.EVENTS_FLAG}", f"-DDS_RES_RIVAL_FLAG={bar.RIVAL_FLAG}", f"-DDS_RES_DATE_FLAG={bar.DATE_FLAG}", *king_defines(), f"-DDS_FIRST={PEOPLE[0][1]}", f"-DDS_EXTRA={EXTRA}", f"-DDS_FESTIVAL_ID={FESTIVAL_ID}", f"-DDS_FESTIVALS={len(FESTIVALS)}", f"-DDS_BOX_Y={BOX[1] & 255:#x}", f"-DDS_BOX_X={BOX[0] & 511:#x}"]
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-nostdlib", f"-I{d}", *defs,
        f"-Wl,-Ttext={code_at:#x},-e,0,--build-id=none", places.ROOT / "mod/ds/asm/people.c", "-lgcc", "-o", d / "people.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "people.elf", d / "people.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "people.elf").splitlines() if len(l.split()) == 3}
    assert space.put((d / "people.bin").read_bytes(), 16) == code_at; SYMBOLS.update(sym)
    for at, name in ((PUPPY_JUMP, "ds_people_hook"), (ANIM_JUMP, "ds_anim_hook"), (FRAME_JUMP, "ds_frame_hook"), (FRIEND_FUNC, "ds_friend_hook"), (LOVE_FUNC, "ds_love_hook"),
                     (GET_FLAG, "ds_get_flag_hook"), (SET_FLAG, "ds_set_flag_hook"), (SPOUSE_FUNC, "ds_spouse_hook"), (ENGAGED_FUNC, "ds_engaged_hook"), (PAGE_JUMP, "ds_page_hook"), (FEATHER_JUMP, "ds_feather_hook"), (PERSON_JUMP, "ds_person_hook")):
        struct.pack_into("<I", rom, at + 4, sym[name] | 1)
    struct.pack_into("<HHI", rom, NAME_FUNC, 0x4B00, 0x4718, sym["ds_name_hook"] | 1)
    struct.pack_into("<I", rom, wife_select, sym["ds_wife_select"] | 1)
    struct.pack_into("<I", rom, MAP_FRAME, sym["ds_map_frame"] | 1)
    struct.pack_into("<I", rom, SCENE_END, sym["ds_end"] | 1)
    struct.pack_into("<HHI", rom, BIRTHDAY_FUNC, 0x4B00, 0x4718, sym["ds_birthday_hook"] | 1)
    struct.pack_into("<I", rom, CARTER_UPDATE, sym["ds_carter_update"] | 1)
    assert rom[PLACE_SONG:PLACE_SONG + 8] == bytes.fromhex("30b583b0051c6846")
    struct.pack_into("<HHI", rom, PLACE_SONG, 0x4B00, 0x4718, sym["ds_song_hook"] | 1)
    # the sea's Message in a Bottle (people.c's ds_bottle): ldr r3, [pc, #4] / bl 080D3918 (bx r3) / b past / .word, for the count of those caught
    assert rom[BOTTLE_CAUGHT:BOTTLE_CAUGHT + 8] == bytes.fromhex("b22080014844" "0321") and rom[0xD3918:0xD391A] == b"\x18\x47"
    bl = 0xD3918 - (BOTTLE_CAUGHT + 2) - 4
    struct.pack_into("<HHHHI", rom, BOTTLE_CAUGHT, 0x4B01, 0xF000 | bl >> 12 & 0x7FF, 0xF800 | bl >> 1 & 0x7FF, 0xE001, sym["ds_bottle"] | 1)
    solid(rom, space)
    print(f"people: {', '.join(p[0] for p in PEOPLE)}; {len(anims)} animations, {len(tiles)} frames, {n_faces} portraits, {len((d / 'people.bin').read_bytes())} bytes")
