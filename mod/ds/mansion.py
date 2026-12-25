"""Lumina's mansion inside (Seth's wish, 2026-12-18): HMDS's own maps, one FoMT place each, behind the front door
of the courtyard (valley.py's place 588).

  - map 10, the hall: the front door at the bottom, the stairs up at the top, three doors (left, right, and in the
    middle at the back);
  - map 14, upstairs: the stairs down in the middle, one door at the top (the doors drawn either side are shut:
    the DS map makes them walls);
  - the rooms, each with its way out at the bottom: 11 (a fireplace and a big bed), 12 (a bedroom), 13 (the
    kitchen), 15 (a pink bed, a round table: upstairs).

Which door leads to which room is a guess (the running DS game keeps the doors shut at the time it was tried):
11 behind the middle door, 12 the left, 13 the right, 15 upstairs.

The ways in and out are FoMT's (step-on scripts), not the DS game's (A at a door): one goes in walking up onto a
door's mat, and out walking down off a room's bottom (the DS map's exit tiles, 0x10).
"""
from . import maps, places, trail, valley

HALL, UPSTAIRS = 10, 14
ROOMS = [HALL, UPSTAIRS, 11, 12, 13, 15]
FIRST = valley.VALLEY + valley.FIRST_BATCH       # 590, after the valley's first places (the rest come after the rooms)
LOCATION = {k: FIRST + i for i, k in enumerate(ROOMS)}
assert len(ROOMS) == valley.MANSION_ROOMS
LIKE = 40                                        # the music: as FoMT's houses (location 40, Gotz's)
INDOORS = 1                                      # FoMT's map flag for indoors (its maps 18-65)
DOWN, UP = 0, 1
COURTYARD = 7                                    # valley.PIECES: the courtyard, with the front door
FRONT_MAT = [(31, 24), (32, 24)]                 # DS map 0: the front door's mat (below the door, rows 20-23)
OUTSIDE = (31, 25)                               # where one comes out (DS map 0), below the mat
# the doors: (map, the mat's row, its columns): the room behind
DOORS = {(HALL, 22, (22, 23)): 11, (HALL, 9, (4, 5)): 12, (HALL, 9, (40, 41)): 13, (UPSTAIRS, 8, (22, 23)): 15}
HALL_IN = (22, 38)                               # arriving from outside, facing up
HALL_TOP = (22, 3)                               # arriving down the stairs, facing down
UPSTAIRS_IN = (22, 24)                           # arriving up the stairs, facing up


def size(k): return maps.size(maps.sections(k))


def at(k, x, y):
    s = maps.sections(k); w = size(k)[0]; return s["attr"][y * w + x]


def go(k, x, y, facing):
    """a warp to (x, y) of map k, facing"""
    return places.warp(LOCATION[k], 8 * x, 8 * y, facing)


def room_in(k):
    w, h = size(k); return (15, h - 1 - valley.ARRIVE)


def exits(k):
    """{(x, y): step-on script body} of map k"""
    w, h = size(k); out = {}
    for (m, row, cols), room in DOORS.items():
        if m == k:
            for x in cols: out[x, row] = places.step(UP, go(room, *room_in(room), UP))
    for y in range(h):
        for x in range(w):
            if at(k, x, y) != 0x10: continue
            if k == HALL and y == h - 1:
                ox, oy = OUTSIDE; y0 = valley.piece(COURTYARD)[3]
                body = places.step(DOWN, places.warp(valley.LOCATION[COURTYARD], 8 * ox, 8 * (oy - y0), DOWN))
            elif k == HALL: body = places.step(UP, go(UPSTAIRS, *UPSTAIRS_IN, UP))
            elif k == UPSTAIRS: body = places.step(DOWN, go(HALL, *HALL_TOP, DOWN))
            else:
                (m, row, cols), = [d for d, room in DOORS.items() if room == k]
                body = places.step(DOWN, go(m, cols[0], row + 1, DOWN))
            out[x, y] = body
    return out


def check():
    """every arrival is open ground with open ground above (FoMT's player reaches into the row above)"""
    spots = [(HALL, *HALL_IN), (HALL, *HALL_TOP), (UPSTAIRS, *UPSTAIRS_IN)]
    spots += [(room, *room_in(room)) for room in DOORS.values()] + [(m, cols[0], row + 1) for m, row, cols in DOORS]
    for k, x, y in spots:
        for z in (y - 1, y):
            assert at(k, x, z) in valley.WALKABLE and at(k, x + 1, z) in valley.WALKABLE, (k, x, y)
    for x, y in FRONT_MAT + [OUTSIDE]: assert valley.walkable(0, x, y), (x, y)


valley.STEPS.setdefault(COURTYARD, {}).update({xy: places.step(UP, go(HALL, *HALL_IN, UP)) for xy in FRONT_MAT})


def terrain(k, script):
    w, h = size(k); ways = exits(k); out = []
    for y in range(h):
        for x in range(w):
            if (x, y) in ways: out.append(script((x, y), ways[x, y]) << 2); continue
            edge = x in (0, w - 1) or y in (0, h - 1)
            out.append(valley.SOLID if edge or at(k, x, y) not in valley.WALKABLE else 0)
    return out


MADE = {}                                        # {step-on script body: its number} (people.py's Lumina adds to some)


def add_mansion(rom, b):
    """b: places.Builder (after the valley's)"""
    check(); made = MADE
    def script(key, body):
        if body not in made: made[body] = b.script(body)
        return made[body]
    for k in ROOMS:
        w, h = size(k)
        img, day, night, layers, frames = valley.convert(k, 0, w, None, 0, h); assert day == night
        codes, index = trail.codes_of(terrain(k, script))
        i, p = b.space.put(places.pack(img)), b.space.put(places.pack(day))
        record = places.record(b.space, i, p, p, layers, codes, index, w, h, INDOORS)
        assert b.place([record, record], LIKE, [tuple(frames)] * 2) == LOCATION[k]
