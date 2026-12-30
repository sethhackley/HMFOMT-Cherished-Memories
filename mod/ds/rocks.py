"""The rock piles by the valley's waterfall (Seth, 2026-12-29), broken with the Legendary Sword in hand and A, as in HMDS (its scripts 644, map 7's, east
of the waterfall, and 643, map 9's, by the big tree): the farmer's eyes across the screen, four blows from all round, the ground shakes, the pile
bursts and is gone for good. Behind them the bank leads to a doorway by the waterfall and HMDS's cave (its map 47), with a field nothing grows
on yet. The pictures are HMDS's own: the band of streaks and the boy's eyes (sconmap/sconmap_E.bin), the girl's (HMDS Cute's sconmap.bin),
the burst (item/break.bin); asm/rocks.c draws them."""
import struct
from . import chara, ducks, lumina, maps, nds, places, rock, trail, valley
from .lz import lz10

FLAG = 13                                        # mine.py's FLAG +: read: whether the sword is in hand; set: asm/rocks.c's rocks_do
DOWN, UP, LEFT, RIGHT = 0, 1, 2, 3
CODE, SIDE = 0x42, 6                             # the piles' cells in HMDS's maps; each a block of 6 x 6 on layer 1
PILES = {15: (24, 15), 17: (87, 15)}             # {valley.PIECES': the block's corner}
DOORWAY, CAVE = [(11, 13), (12, 13)], 47         # map 7's cells behind the waterfall
CAVE_IN = (128, 272)
RUN, WIND, SWING = 454, 358, 394                 # the farmer: at a run, the sword held back, swung (sword_swing.py's in FoMT's sickle)
HOLD = 16


def location(): from . import mine; return mine.KEIRA_ROOM + 1


def set_ways():
    """the doorway behind the waterfall: a way in (valley.STEPS, before the valley is made)"""
    for c in DOORWAY: valley.STEPS.setdefault(15, {})[c] = places.step(UP, places.warp(location(), *CAVE_IN, UP))


# --- pictures
def colours(data): return struct.unpack(f"<{len(data) // 2}H", data)


def section(b, k):
    """(colours, tiles, map) of a section of a sconmap file"""
    o = struct.unpack_from("<I", b, 4 * k)[0]; p, t, m, _ = struct.unpack_from("<4I", b, o)
    return colours(b[p:t]), lz10(b, t)[0], lz10(b, m)[0]


def grid(tiles, words, w, h, deep):
    """the colour of each point of a picture w x h tiles"""
    px = {}
    for i in range(w * h):
        e = struct.unpack_from("<H", words, 2 * i)[0]; n = e & 1023
        for y in range(8):
            for x in range(8):
                v = tiles[64 * n + 8 * y + x] if deep else tiles[32 * n + 4 * y + x // 2] >> 4 * (x & 1) & 15
                px[i % w * 8 + (7 - x if e & 0x400 else x), i // w * 8 + (7 - y if e & 0x800 else y)] = v
    return px


def numbered(pictures, pal):
    """their points numbered 1-15 by colour, and the colours (0: none)"""
    used = sorted({v for px in pictures for v in px.values() if v is not None}); assert len(used) <= 15, len(used)
    at = {v: i + 1 for i, v in enumerate(used)}
    return [{p: at[v] for p, v in px.items() if v is not None} for px in pictures], [0] + [pal[v] & 0x7FFF for v in used] + [0] * (15 - len(used))


def objects(px, x0, y0, w, h):
    """4bpp tiles of an object of w x h points from x0, y0"""
    get = lambda x, y: px.get((x0 + x, y0 + y), 0)
    return b"".join(bytes(get(tx + x, ty + y) | get(tx + x + 1, ty + y) << 4 for y in range(8) for x in range(0, 8, 2)) for ty in range(0, h, 8) for tx in range(0, w, 8))


def art():
    """(the band's tiles, the faces', the burst's, the four rows of colours, the band's white, where the burst's pictures are from its middle)"""
    b = nds.files()["sconmap/sconmap_E.bin"]; pal, t, m = section(b, 1)
    (band,), row = numbered([grid(t, m, 32, 4, False)], pal); rows = [row]
    out = [b"".join(objects(band, 64 * i, 0, 64, 32) for i in range(4))]; faces = b""
    for b in (b, nds.cute_files()["sconmap/sconmap.bin"]):
        pal, t, m = section(b, 2); px = {p: v & 31 if v else None for p, v in grid(t, m, 32, 4, True).items()}
        px = {p: v for p, v in px.items() if v is not None}; assert min(x for x, _ in px) >= 64 and max(x for x, _ in px) < 176
        (px,), row = numbered([px], pal); rows.append(row)
        faces += objects(px, 64, 0, 64, 32) + objects(px, 128, 0, 32, 32) + objects(px, 160, 0, 16, 32)
    out.append(faces)
    a, b = nds.arm9(), nds.files()["item/break.bin"]; cells = []
    for kind in (10, 7):                         # (their table: 02160250; colours: row 14 of the maps' third set of objects')
        o = struct.unpack_from("<I", a, 0x160250 + 8 * kind)[0]; parts, anims, tiles, _ = chara.parse(b, o)
        cells.append([chara.cell_pixels(b, (o, parts, anims, tiles), c, 160) for c in (0, 1)])
    pal = colours(maps.sections(7)["pals"][0x440 - 2 * 96:0x460]); flat, row = numbered(sum(cells, []), pal); rows.append(row); burst, corners = b"", []
    for k, side in enumerate((64, 32)):
        two = flat[2 * k:2 * k + 2]; xs, ys = [x for px in two for x, _ in px], [y for px in two for _, y in px]
        x0, y0 = min(xs), min(ys); assert max(xs) - x0 < side and max(ys) - y0 < side, (k, x0, max(xs), y0, max(ys)); corners.append((x0 - 80, y0 - 152))
        burst += b"".join(objects(px, x0, y0, side, side) for px in two)
    white = max(range(1, 16), key=lambda i: sum(rows[0][i] >> s & 31 for s in (0, 5, 10)))
    return out[0], out[1], burst, b"".join(struct.pack("<16H", *r) for r in rows), white, corners


# --- the scene (644, 643)
# each side: the camera, the way to where the farmer starts, the run up (or none), then the four blows' places
SIDES = {15: [dict(at=(296, 154), walk=[("X", 270), ("y", 154), ("x", 296)], face=LEFT, run=("x", 260), blows=[(248, 154, LEFT), (224, 168, DOWN), (232, 128, UP), (248, 154, LEFT)]),
              dict(at=(138, 145), walk=[("y", 145), ("x", 138)], face=RIGHT, run=("x", 176), blows=[(184, 145, RIGHT), (184, 153, RIGHT), (192, 128, UP), (184, 145, RIGHT)])],
         17: [dict(at=(750, 128), walk=[("x", 750), ("y", 128)], face=LEFT, run=None, blows=[(744, 144, LEFT), (752, 160, LEFT), (736, 128, LEFT), (744, 144, LEFT)]),
              dict(at=(688, 200), walk=[("x", 688), ("y", 224)], face=UP, run=("y", 176), blows=[(688, 160, RIGHT), (712, 172, DOWN), (692, 136, UP), (688, 160, RIGHT)])]}
SPLIT = {15: 200, 17: 744}                       # from here east: the first (HMDS: 231, 740; ours can't be got wrong from below)
RUMBLE = [118, 122, 120, 124, 119, 121, 123, 118]     # (HMDS: at random)


def scene(i):
    """pressing A at pile i. As in HMDS the music stops for it, and the place's own comes back after"""
    from . import mine
    p = list(PILES).index(i); flag = mine.FLAG + FLAG; do = lambda n: f"Proc03F({flag}, {n})\n"
    walk, stand = rock.FARMER[2], rock.FARMER[1]; anim = lambda n: f"SetEntityAnim(0, {n})\n"; wait = lambda n: f"Proc037({n})\n"; sound = lambda n: f"PlaySong(0, {n})\n"
    camera = lambda x, y, speed: f"Proc017({x}, {y}, {speed})\nProc018()\n"
    def go(axis, to, speed=1, how=walk):
        get, move, (less, more) = ("GetEntityX", "Proc008", (LEFT, RIGHT)) if axis in "xX" else ("GetEntityY", "Proc00A", (UP, DOWN))
        line = lambda way: f"SetEntityFacing(0, {way})\n{anim(how)}{move}(0, {to}, {speed})\nProc00C(0)\n{anim(stand)}"
        east = f"if {get}(0) < {to}\n{{\n{line(more)}}}\n"; return east if axis == "X" else east + f"else if {get}(0) > {to}\n{{\n{line(less)}}}\n"
    def side(s, mirrored):
        out = camera(*s["at"], 2) + "".join(go(*w) for w in s["walk"]) + f"SetEntityFacing(0, {s['face']})\n" + wait(30)
        if s["run"]: out += go(*s["run"], 4, RUN)
        out += f"SetEntityFacing(0, {s['face']})\n" + anim(WIND) + wait(10) + sound(ducks.RING) + do(1 + mirrored) + wait(6) + "Proc034(0, 1)\n" + wait(30)
        if i == 17: out += camera(718, 148, 128)
        for n, (x, y, f) in enumerate(s["blows"]):
            put = f"SetEntityPosition(0, {x}, {y}, {f})\nSetEntityFacing(0, {f})\n"
            out += put + anim(stand) + "".join(sound(ducks.RING) + wait(w) for w in ((5, 3, 6) if n == 3 else (10,))) + (sound(ducks.RING) if n == 3 else "") + anim(SWING)
            out += "Proc035(1, 1)\n" + wait(16) + ("Proc034(0, 1)\n" + wait(12) if n < 3 else "")
        return out
    shake = "".join(sound(n) + "".join(f"Proc017(var_8, var_9 + {d}, 8)\nProc037(1)\nProc017(var_8, var_9 - {d}, 8)\nProc037(1)\n" for d in (4, 3) * 5) for n in RUMBLE)
    x, y = PILES[i]; end = {15: [(296, 154), (138, 145)], 17: [(718, 148)] * 2}[i]
    return f"""var var_7, var_8, var_9
if Func03E({flag})
{{
StopBGM()
{anim(stand)}if GetEntityX(0) >= {SPLIT[i]}
{{
var_8 = {end[0][0]}
var_9 = {end[0][1]}
{side(SIDES[i][0], 0)}}}
else
{{
var_8 = {end[1][0]}
var_9 = {end[1][1]}
{side(SIDES[i][1], 1)}}}
{anim(stand)}{wait(60)}{sound(117)}{wait(30)}{shake}{camera("var_8", "var_9", 8)}{do(4 + p)}{wait(1)}{do(6 + p)}Proc034(1, 1)
{camera("GetEntityX(0)", "GetEntityY(0)", 128)}{sound(ducks.FANFARE)}{wait(240)}Proc035(1, 1)
{do(8)}{lumina.AGAIN("")}}}
"""


def cave(b):
    """HMDS's map 47: ours, the last of the places"""
    w, h = maps.size(maps.sections(CAVE)); attr = maps.sections(CAVE)["attr"]
    out = b.script(places.step(DOWN, places.warp(valley.LOCATION[15], 8 * DOORWAY[1][0], 8 * (DOORWAY[0][1] + 2), DOWN)))
    codes = [out << 2 if attr[i] == 0x10 else 0 if attr[i] in valley.WALKABLE and i % w not in (0, w - 1) else valley.SOLID for i in range(w * h)]
    img, day, night, layers, frames = valley.convert(CAVE, 0, w, None, 0, h); assert day == night
    from . import interiors, mine
    words, index = trail.codes_of(codes); i, p = b.space.put(places.pack(img)), b.space.put(places.pack(day))
    record = places.record(b.space, i, p, p, layers, words, index, w, h, interiors.INDOORS)
    at = b.place([record, record], mine.LIKE, [tuple(frames)] * 2); assert at == location(), at


def add(b):
    """b: places.Builder, after the mine's: the piles' scripts, the cave"""
    for i in PILES: b.scripts[valley.SCRIPTS[i, "rocks", None]] = scene(i)
    cave(b)


def defines(space):
    """for asm/rocks.c, in mine.c"""
    band, faces, burst, pals, white, corners = art(); put = {n: space.put(d, 4) for n, d in (("rocks_band", band), ("rocks_faces", faces), ("rocks_burst", burst), ("rocks_pals", pals))}
    piles = ",".join(f"{{{valley.LOCATION[i]},{x},{y},{valley.width(i)},{8 * x + 24},{8 * y + 32}}}" for i, (x, y) in PILES.items())
    bits = [(0, 0, 0, 0), (4, 1, 8, 8), (4, 1, 0, 0), (9, 1, -8, -8), (9, 1, 0, 0), (12, 1, 8, 8), (12, 1, -8, -8)]
    return [f"-DPILES={piles}", "-DBURST=" + ",".join("{%d,%d,%d,%d}" % e for e in bits), "-DBURST_AT=" + ",".join("{%d,%d}" % c for c in corners), "-DBURST_END=24", f"-DROCKS_WHITE={white}",
            "-DROCK_SCRIPTS=" + ",".join(str(valley.SCRIPTS[i, "rocks", None]) for i in PILES), "-Wl," + ",".join(f"--defsym={n}={a:#x}" for n, a in put.items())]
