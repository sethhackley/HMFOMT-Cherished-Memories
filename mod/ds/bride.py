"""Muffy and Lumina in wedding dresses. Muffy (Seth, 2026-12-26: her wedding as FoMT's own brides', who all wear one). HMDS has no picture of her
in one; made of the games' own pixels: FoMT's blonde bride Karen's gown, veil and shoes (animations 1717-1728) with Muffy's
own head (HMDS's standing cells) on it, moved as Karen's is from frame to frame; her black hair band white. 15 colours:
Muffy's hair and skin, Karen's whites. Lumina (Seth, 2026-12-26: "do the same"): her own head, golden band and all, on FoMT's
Mary's gown (2103-2114, no veil): their faces are the same to the pixel, so Mary's closed eyes serve for the kiss. Flora (2026-12-30): her
own head and glasses on FoMT's Popuri's gown and long veil (591-602), without its garland. Keira (2026-12-30): her own head and headband
on Mary's gown, her hair down over it to the ground, as she always wears it. Leia (2026-12-30): her
own head, shells and all, on Elli's gown with its sky-blue front, which reaches the ground: no feet to be seen, nor her tail."""
import collections, struct
from . import chara

PEOPLE_PACK = 0x58BA28                           # FoMT's people (mod/build.py's PEOPLE)
STAND, WALK, KISS = 0, 4, 8                      # from people.BRIDE: 4 facings each, as FoMT's brides' 12
FIRST, COUNT = {"Muffy": 1990, "Lumina": 2474, "Flora": 961, "Keira": 2474, "Leia": 2582}, 9   # Karen's frames, Mary's, Popuri's, Elli's
# her frame: (Muffy's cell, how far her head is moved in it, the way she faces)
FRAMES = [(0, 0, 0, "front"), (1, 0, 0, "back"), (2, 0, 0, "left"), (3, 0, 0, "right"), (0, 0, 1, "front"), (0, 0, 1, "front"),
          (0, 0, 0, "front"), (2, 0, 0, "left"), (2, -1, 1, "left")]
ANIMS = [[(0, 0)], [(1, 0)], [(2, 0)], [(3, 0)]] + [[(4, 12), (6, 12), (5, 12), (6, 12)]] * 4 + [[(2, 30), (7, 30), (8, 30)]] * 4   # as 1717-1728
BACK_WALK = {"Leia": [(9, 12), (1, 12), (10, 12), (1, 12)]}   # seen from behind, two more frames (from_behind): up the beach; the others only walk down the church's aisle
PARTS = {(0, 0): (1, 1), (0, 1): (2, 2), (0, 2): (4, 4), (0, 3): (8, 8), (1, 0): (2, 1), (1, 1): (4, 1), (1, 2): (4, 2), (1, 3): (8, 4),
         (2, 0): (1, 2), (2, 1): (1, 4), (2, 2): (2, 4), (2, 3): (4, 8)}
c15 = lambda r, g, b: r >> 3 | g >> 3 << 5 | b >> 3 << 10
rgb = lambda p: (p & 31, p >> 5 & 31, p >> 10 & 31)
HAIR = [c15(*c) for c in ((128, 104, 48), (168, 120, 40), (200, 160, 72), (232, 200, 48), (248, 240, 112))]
SKIN = [c15(*c) for c in ((176, 104, 64), (224, 152, 112), (248, 192, 144), (248, 224, 184))]
WHITE = [c15(v, v, v) for v in (136, 184, 208, 232, 248)]
BAND = c15(56, 72, 72)
COLOURS = HAIR + SKIN + WHITE + [BAND]


def gowns(rom, first, count=COUNT, at=PEOPLE_PACK):
    """a game's frames from first: {(x, y) from the feet: colour}; at: its people"""
    pack = []
    for size in (4, 16, 8, 32, 32):
        n = struct.unpack_from("<H", rom, at)[0]; pack.append((at + 4, size)); at += 4 + n * size
    item = lambda k, i: rom[pack[k][0] + i * pack[k][1]:pack[k][0] + (i + 1) * pack[k][1]]
    out = []
    for f in range(first, first + count):
        parts, o, _, t, _, p, _, _ = struct.unpack("<8H", item(1, f)); px = {}
        for k in range(parts)[::-1]:
            a0, a1, a2, _ = struct.unpack("<4H", item(2, o + k)); w, h = PARTS[a0 >> 14, a1 >> 14]
            y0 = (a0 & 255) - (256 if a0 & 128 else 0); x0 = (a1 & 511) - (512 if a1 & 256 else 0)
            pal = struct.unpack("<16H", item(4, p + (a2 >> 12)))
            for n in range(w * h):
                tile = item(3, t + (a2 & 1023) + n)
                for q in range(64):
                    v = tile[q // 2] >> (4 * (q & 1)) & 15; x = n % w * 8 + q % 8
                    if v: px[x0 + (w * 8 - 1 - x if a1 & 0x1000 else x), y0 + n // w * 8 + q // 8] = pal[v]
        out.append(px)
    return out


def dressed(gown, head, dx, dy, side):
    near = lambda p: min(COLOURS, key=lambda q: sum((a - b) ** 2 for a, b in zip(rgb(p), rgb(q)))); out = {}
    for q, p in gown.items():                    # the gown, the veil and, below the neck, her skin
        if p in WHITE or near(p) in SKIN and q[1] >= dy - (11 if side == "front" else 6): out[q] = near(p)
    for (x, y), p in head.items():
        if y <= (-9 if side == "front" else -10) and p in COLOURS: out[x + dx, y + dy] = WHITE[3] if p == BAND and y < -15 else p
    if side in ("left", "right"):                # her neck: where Karen's lock of hair was
        for q in [q for q, p in out.items() if p in SKIN and not any((q[0] + a, q[1] + b) in out for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]: del out[q]
        for x in range(-3, 4):
            X = (x if side == "left" else -1 - x) + dx; ys = [y for a, y in out if a == X]
            for y in range(dy - 13, dy - 6):
                if (X, y) not in out and any(v < y for v in ys) and any(v > y for v in ys): out[X, y] = SKIN[2 if x > -3 else 1]
    for q, p in gown.items():                    # the veil over the back of her hair
        if p in WHITE and (side == "back" or side == "left" and q[0] >= 4 or side == "right" and q[0] <= -5): out[q] = p
    return out


def lumina(frames, heads):
    out = []
    for i, (gown, (c, dx, dy, side)) in enumerate(zip(frames, FRAMES)):
        neck = -12 if side == "back" else -11
        px = {q: p for q, p in gown.items() if q[1] > neck + dy}
        px.update({(x + dx, y + dy): p for (x, y), p in heads[c].items() if y <= neck})
        if i >= 7:                               # the kiss: her eyes closed, as Mary's
            px.update({(x, y): p for (x, y), p in gown.items() if -20 < y - dy <= -12 and x - dx < 0 and frames[2].get((x - dx, y - dy), p) != p})
        out.append(px)
    count = collections.Counter(p for px in out for p in px.values()); keep = [p for p, _ in count.most_common(15)]
    near = {p: min(keep, key=lambda q: sum((a - b) ** 2 for a, b in zip(rgb(p), rgb(q)))) for p in count}   # (four of 19, 5 pixels a frame at most: the nearest)
    return [{q: near[p] for q, p in px.items()} for px in out], keep


def fewer(drawn, n=15):
    """drawn with its n most used colours, the others the nearest of them; and those"""
    count = collections.Counter(p for px in drawn for p in px.values()); keep = [p for p, _ in count.most_common(n)]
    near = {p: min(keep, key=lambda q: sum((a - b) ** 2 for a, b in zip(rgb(p), rgb(q)))) for p in count}
    return [{q: near[p] for q, p in px.items()} for px in drawn], keep


def flora(frames, heads):
    """the gown below the neck, her head on it, and the veil (the near-white above the neck, but in front) over the back of her hair"""
    white = lambda p: min(rgb(p)) >= 22 and max(rgb(p)) - min(rgb(p)) <= 4; out = []
    for gown, (c, dx, dy, side) in zip(frames, FRAMES):
        px = {q: p for q, p in gown.items() if q[1] > -12 + dy}
        px.update({(x + dx, y + dy): p for (x, y), p in heads[c].items() if y <= -12})
        if side != "front": px.update({q: p for q, p in gown.items() if white(p) and (side == "back" or q[0] >= 2 + dx and side == "left" or q[0] <= -3 + dx and side == "right")})
        else: px.update({q: p for q, p in gown.items() if white(p) and q not in px and q[1] >= -15 + dy and not -5 < q[0] < 4})   # (over her shoulders)
        out.append(px)
    return fewer(out)


def keira(frames, heads):
    """the gown below the neck, her head on it, and her long hair (her three greys) over the gown"""
    grey = lambda p: max(rgb(p)) <= 16 and max(rgb(p)) - min(rgb(p)) <= 2; out = []
    for i, (gown, (c, dx, dy, side)) in enumerate(zip(frames, FRAMES)):
        neck = -11 if side == "front" else -12
        px = {q: p for q, p in gown.items() if q[1] > neck + dy}
        px.update({(x + dx, y + dy): p for (x, y), p in heads[c].items() if y <= neck or grey(p) and (side != "front" or abs(x + .5) > 4)})
        if i >= 7:                               # the kiss: her eye (the one dark dot in her face) closed, a brown line
            for x, y in [q for q in px if q[0] < 0 and grey(px[q]) and all(r in px and not grey(px[r]) for r in ((q[0] - 1, q[1]), (q[0] + 1, q[1]), (q[0], q[1] - 1), (q[0], q[1] + 1))) and q[1] - dy > -18]:
                px[x, y] = px[x + 1, y] = 0x19F6
        out.append(px)
    return fewer(out)


def from_behind(back):
    """two steps of a walk seen from behind, of the standing frame: as the front's, a pixel lower, the skirt swaying to either side (FoMT's gowns have none)"""
    out = []
    for sway in (-1, 1):
        px = {}
        for (x, y), p in sorted(back.items(), key=lambda v: v[0][1]):
            if y + 1 <= max(b for _, b in back): px[x + (sway if y >= -7 else 0), y + 1] = p
        for (x, y), p in back.items():
            if y == max(b for _, b in back): px[x + sway, y] = p             # (the hem stays on the ground)
        out.append(px)
    return out


def anims(name):
    return ANIMS[:5] + [BACK_WALK[name]] + ANIMS[6:] if name in BACK_WALK else ANIMS


def standing(b, block, ext_row):
    """her (or his: groom.py) four standing cells, as gowns' frames"""
    heads = {}
    for c in range(4):
        ext, = {a2 >> 12 for _, _, a2 in block[1][c]}; px = chara.cell_pixels(b, block, c); row, = {v >> 4 for v in px.values()}
        pal = struct.unpack("<16H", ext_row(b, ext, row)); heads[c] = {(x - 32, y - 56): pal[v & 15] & 0x7FFF for (x, y), v in px.items()}
    return heads


def pictures(name, b, block, ext_row, box):
    """(tiles of each frame: 16 of 32 bytes, the palette): name, b, block: whose, character.bin and hers; ext_row: people.palette_row; box: people.BOX"""
    from . import places
    rom = (places.ROOT / "roms/fomt.gba").read_bytes(); frames = gowns(rom, FIRST[name]); heads = standing(b, block, ext_row)
    if name in ("Lumina", "Flora", "Keira", "Leia"): drawn, colours = {"Lumina": lumina, "Leia": lumina, "Flora": flora, "Keira": keira}[name](frames, heads)
    else: drawn, colours = [dressed(gown, heads[c], dx, dy, side) for gown, (c, dx, dy, side) in zip(frames, FRAMES)], COLOURS
    if name in BACK_WALK: drawn = drawn + from_behind(drawn[1])
    return packed(drawn, colours, box)


def packed(drawn, colours, box):
    out = []
    for px in drawn:
        pic = bytearray(512)
        for (x, y), p in px.items():
            x -= box[0]; y -= box[1]; assert 0 <= x < 32 and 0 <= y < 32, (x, y)
            pic[32 * ((y // 8) * 4 + x // 8) + (y % 8) * 4 + (x % 8) // 2] |= colours.index(p) + 1 << (4 * (x & 1))
        out.append([bytes(pic[32 * i:32 * i + 32]) for i in range(16)])
    return out, struct.pack("<16H", 0, *colours)
