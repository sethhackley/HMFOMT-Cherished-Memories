"""The valley's buildings inside (Seth's wish, 2026-12-21): HMDS's own indoor maps, one FoMT place each, behind the
doors of the valley's outdoor places (valley.py). Lumina's mansion is mansion.py's.

Which room is behind which door is a guess, by what is in the rooms (Seth: "build them all with your guesses and I'll
correct them"): the DS game keeps that in its code, not its map files, and its doors stay shut in the emulator. To
correct one, change BUILDINGS (a building's rooms, its first being the one its door leads into) or LINKS.

The ways in and out are FoMT's (step-on scripts), as the mansion's: one goes in walking up onto a door's mat, and out
walking off a room's way out (the DS map's 0x10 cells: at the bottom, down; under stairs or a ladder, up).
"""
from . import maps, places, trail, valley

LIKE, INDOORS = 40, 1                            # the music: as FoMT's houses; FoMT's map flag for indoors
DOWN, UP = 0, 1
FIRST = valley.VALLEY + len(valley.PIECES) + valley.MANSION_ROOMS      # 605: after the valley's places and the mansion's

# (what it is, its door: (DS outdoor map, the door's left column, its threshold row: attribute 0x12/0x16), its rooms)
BUILDINGS = [
    ("the Witch Princess's hut", (0, 8, 14), [16]),     # the blue-roofed hut beside the mansion (Seth, 2026-12-23: her hut, not
                                                   # a greenhouse; 47, the field under glass first guessed here, is HMDS's farm's)
    ("the house west on the road", (2, 60, 22), [17, 18]),           # dumbbells upstairs: Wally, Chris and Hugh?
    ("the house in the middle of the road", (2, 81, 22), [19, 20]),  # a teddy bear upstairs: a little girl's family?
    ("the doctor's house, east on the road", (2, 103, 22), [21]),    # (Seth, 2026-12-21: not 23 and 24, which are the bar's)
    ("the Blue Bar", (2, 81, 53), [22, 23, 24]),                     # behind it Griffin's room, up its ladder Muffy's (Seth)
    ("the Inner Inn", (2, 124, 57), [25, 27, 32, 28, 29, 30, 31, 26, 33]),   # upstairs 28 and 29 (Seth: 28 was missing)
    ("Cody's trailer", (3, 106, 14), [35]),
    ("Gustafa's yurt", (3, 169, 28), [38]),         # (Seth: not 44, the archaeologist's tent, nor 34, the fireworks brothers')
    ("Daryl's lab", (3, 67, 60), [36]),
    ("the house on the hill", (6, 64, 28), [42]),                    # Galen and Nina's?
    ("Vesta's house", (8, 61, 25), [39, 40]),
    ("Vesta's storehouse", (8, 75, 25), [41]),
    ("Carter's tent", (7, 52, 21), [44]),          # by the mine's way in, north of Vesta's farm (Seth, 2026-12-21): no mat,
                                                   # its doorway (0x10, row 23) where a house's mat is
]
# 37, the lab's basement (Leia's), behind the hatch HMDS opens in the lab once Daryl is a friend (Seth remembers): the
# metal hatch left of the lab's desk (36's cells 6-9, 8-11, solid), right over the basement's stairs (7-9, 7). Pressing A
# at it is people.py's (it asks Daryl's friendship): PRESS. Up the stairs one comes out below it.
BASEMENT, LAB, HATCH = 37, 36, [(x, y) for y in range(8, 12) for x in range(6, 10)]
BELOW_HATCH = (8, 13)
# ways between rooms, both directions: (map, a way's top-left cell): a way out (0x10) or a door's mat (0x20)
LINKS = [
    ((17, (27, 11)), (18, (27, 12))), ((19, (27, 11)), (20, (27, 12))),
    ((22, (26, 7)), (23, (14, 23))), ((23, (14, 6)), (24, (14, 25))),           # the bar's back door, Griffin's ladder
    ((39, (14, 11)), (40, (14, 14))),
    ((25, (11, 7)), (27, (14, 27))), ((25, (33, 7)), (32, (14, 29))),
    ((25, (40, 19)), (28, (28, 22))), ((28, (26, 0)), (29, (38, 29))),           # the inn's stairs; upstairs, 28's corridor to 29
    ((28, (8, 15)), (26, (14, 23))), ((28, (8, 32)), (31, (14, 23))),           # 31 Rock's (HMDS Cute's 216 leaves the
    ((29, (11, 15)), (30, (14, 23))), ((29, (32, 15)), (33, (14, 29))),           # farmer below 28's door at row 32)
]
# their locations, from FIRST in this order: as first made (605-626), then the rooms Seth's corrections added (605: first the greenhouse 47, now the hut 16)
ROOMS = [16, 17, 18, 19, 20, 23, 24, 22, 25, 27, 32, 29, 30, 31, 35, 34, 36, 42, 39, 40, 41, BASEMENT, 21, 28, 26, 33, 38, 44]
assert sorted(ROOMS) == sorted([k for _, _, rooms in BUILDINGS for k in rooms] + [BASEMENT, 34])   # 34: the fireworks hut (ROPE)
PRESS = {}                                       # {map: {cell: f(rom) -> press-A script body}}: people.py's hatch
LOCATION = {k: FIRST + i for i, k in enumerate(ROOMS)}
assert len(set(ROOMS)) == len(ROOMS)


def size(k): return maps.size(maps.sections(k))


def at(k, x, y):
    s = maps.sections(k); w = size(k)[0]; return s["attr"][y * w + x]


UNMARKED = {}                                    # {map: cells}: ways out a map has but does not mark

# The fireworks brothers' hut on stilts (map 3; Seth, 2026-12-21: the building with the rope coming out of the bottom):
# no door; one climbs the rope from under the hut (walking up onto row 14 between its stilts) and comes down it through
# the hole in its floor (34's cells 14-17, 13-15, 0x43, where the rope goes down: stepped into, any way)
ROPE, ROPE_UP, ROPE_OUT = 34, [(3, x, 14) for x in (26, 27, 28)], (3, 27, 16)
ROPE_HOLE, ROPE_IN = [(x, y) for y in range(13, 16) for x in range(14, 18)], (16, 17)


def ways(k):
    """{top-left cell: cells} of map k's ways out (0x10, and UNMARKED) and doors' mats (0x20), each a row of cells"""
    w, h = size(k); out = {}
    for code in (0x10, 0x20):
        cells = sorted((y, x) for y in range(h) for x in range(w) if at(k, x, y) == code or (code == 0x10 and (x, y) in UNMARKED.get(k, ())))
        for y, x in cells:
            key = next((c for c in out if c[1] == y and (x - 1, y) in out[c]), (x, y))
            out.setdefault(key, []).append((x, y))
    return out


def kind(k, cell):
    """how one walks onto a way, and where one arrives at it: (facing, (x, y), facing on arrival)"""
    x, y = cell
    if (x, y) in UNMARKED.get(k, ()): return DOWN, (x + 1, y - valley.ARRIVE), UP
    if at(k, x, y) == 0x20: return UP, (x, y + 1), DOWN                                   # a door's mat
    if y + 1 < size(k)[1] and at(k, x + 1, y + 1) in valley.WALKABLE:                     # stairs or a ladder above it
        return UP, (x + 1, y + valley.ARRIVE), DOWN
    return DOWN, (x + 1, y - valley.ARRIVE), UP


def piece_of(m, x, y):
    for i in (i for i in range(len(valley.PIECES)) if i not in valley.JOINED):
        ks, x0, x1, y0, y1 = valley.piece(i)
        if ks[0] == m and x0 <= x < x1 and y0 <= y < y1: return i, x0, y0
    raise ValueError((m, x, y))


def outside(door):
    """(piece, its location's warp to just below the door's mat, the mat's DS cells): one arrives centred under the 2-wide
    door, as in the rooms (at its left edge, as first, one stood half in the wall beside Carter's tent's narrow doorway,
    and FoMT walked her off through the tent: 2026-12-21)"""
    m, x, y = door; i, x0, y0 = piece_of(m, x, y + 3)
    return i, places.warp(valley.LOCATION[i], 8 * (x + 1 - x0), 8 * (y + 3 - y0), DOWN), [(x, y + 2), (x + 1, y + 2)]


def go(k, cell):
    _, (x, y), facing = kind(k, cell); return places.warp(LOCATION[k], 8 * x, 8 * y, facing)


def bottom(k):
    """the way out at the bottom of map k"""
    h = size(k)[1]; (cell,) = [c for c in ways(k) if c[1] == h - 1 or c in UNMARKED.get(k, ())]; return cell


def scripts():
    """{map: {cell: step-on script body}}, and valley.STEPS's doors"""
    out = {k: {} for k in ROOMS}
    for _, door, rooms in BUILDINGS:
        first = rooms[0]; i, back, mat = outside(door)
        for c in ways(first)[bottom(first)]: out[first][c] = places.step(DOWN, back)
        for xy in mat: valley.STEPS.setdefault(i, {})[xy] = places.step(UP, go(first, bottom(first)))
    for (a, ca), (b, cb) in LINKS:
        for (k, c), (k2, c2) in (((a, ca), (b, cb)), ((b, cb), (a, ca))):
            facing = kind(k, c)[0]
            for cell in ways(k)[c]: out[k][cell] = places.step(facing, go(k2, c2))
    m, x, y = ROPE_OUT; i, x0, y0 = piece_of(m, x, y)          # the rope: up into the hut, down through its floor
    for c in ROPE_HOLE: out[ROPE][c] = places.warp(valley.LOCATION[i], 8 * (x - x0), 8 * (y - y0), DOWN)
    for m, x, y in ROPE_UP: valley.STEPS.setdefault(i, {})[x, y] = places.step(UP, places.warp(LOCATION[ROPE], 8 * ROPE_IN[0], 8 * ROPE_IN[1], DOWN))
    up, = ways(BASEMENT)                         # the basement's stairs: up to below the hatch
    for cell in ways(BASEMENT)[up]: out[BASEMENT][cell] = places.step(UP, places.warp(LOCATION[LAB], 8 * BELOW_HATCH[0], 8 * BELOW_HATCH[1], DOWN))
    return out


def down_hatch():
    """the warp down the hatch: to below the basement's stairs"""
    up, = ways(BASEMENT); return go(BASEMENT, up)


def check():
    """every arrival is open ground with open ground above (FoMT's player reaches into the row above), 2 wide"""
    for (a, ca), (b, cb) in LINKS:
        assert ca in ways(a) and cb in ways(b), ((a, ca), (b, cb))
    spots = [(k, kind(k, c)[1]) for pair in LINKS for k, c in pair] + [(rooms[0], kind(rooms[0], bottom(rooms[0]))[1]) for _, _, rooms in BUILDINGS]
    for k, (x, y) in spots:
        for z in (y - 1, y):
            assert at(k, x, z) in valley.WALKABLE and at(k, x + 1, z) in valley.WALKABLE, (k, x, y)
    x, y = ROPE_IN
    for z in (y - 1, y): assert at(ROPE, x, z) in valley.WALKABLE and at(ROPE, x + 1, z) in valley.WALKABLE
    m, x, y = ROPE_OUT
    for c in (x, x + 1): assert valley.walkable(m, c, y) and valley.walkable(m, c, y - 1)
    assert all(valley.walkable(m, x, y) for m, x, y in ROPE_UP) and all(at(ROPE, x, y) == 0x43 for x, y in ROPE_HOLE)
    x, y = BELOW_HATCH
    for z in (y - 1, y): assert at(LAB, x, z) in valley.WALKABLE and at(LAB, x + 1, z) in valley.WALKABLE
    assert all(at(LAB, x, y) == 0x43 for x, y in HATCH) and kind(BASEMENT, *ways(BASEMENT))[0] == UP
    for _, (m, x, y), _ in BUILDINGS:
        for c in (x, x + 1):
            assert (at(m, c, y), at(m, c, y + 2)) in {(0x12, 0x20), (0x16, 0x20), (0x12, 0x24), (0x16, 0x24), (0x02, 0x10)}, (m, x, y)
            assert valley.walkable(m, c, y + 3) and valley.walkable(m, c, y + 2), (m, x, y)


check()
SCRIPTS = scripts()


def terrain(k, script, rom):
    w, h = size(k); here = SCRIPTS[k]; press = PRESS.get(k, {}); out = []
    for y in range(h):
        for x in range(w):
            if (x, y) in here: out.append(script(here[x, y]) << 2); continue
            if (x, y) in press: out.append(script(press[x, y](rom)) << 17 | valley.SOLID); continue
            edge = x in (0, w - 1) or y in (0, h - 1)
            out.append(valley.SOLID if edge or at(k, x, y) not in valley.WALKABLE else 0)
    return out


MADE = {}                                        # {step-on body: its script} (rock.py wraps his room's door)


def add_interiors(rom, b):
    """b: places.Builder (after the valley's and the mansion's)"""
    made = MADE
    def script(body):
        if body not in made: made[body] = b.script(body)
        return made[body]
    for k in ROOMS:
        w, h = size(k)
        img, day, night, layers, frames = valley.convert(k, 0, w, None, 0, h); assert day == night
        codes, index = trail.codes_of(terrain(k, script, rom))
        i, p = b.space.put(places.pack(img)), b.space.put(places.pack(day))
        record = places.record(b.space, i, p, p, layers, codes, index, w, h, INDOORS)
        assert b.place([record, record], LIKE, [tuple(frames)] * 2) == LOCATION[k]
