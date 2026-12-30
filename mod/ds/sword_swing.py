"""The farmer with the Legendary Sword (Seth, 2026-12-29: FoMT's sickle was in the hand instead): HMDS's own pictures, the boy's
from HMDS (chara/boy.bin), the girl's from Cute (there too boy.bin: girl.bin is Cute's other heroine). Both are FoMT's and More
Friends' farmers pixel for pixel, their colours in FoMT's order. Block 20 is the sword held back, three stages, block 21 the
swing with its burst of fire; FoMT's wind-up (animations 358-369) and swing (394-397) of the sickle are the same in number and
order, and people.c's ds_anim_hook gives these instead while the sword is in hand.
  Colours: FoMT's three for a charged swing (its people's pack 5-7: the farmer's, so the mirror's clothes hold; the tool's, which
FoMT paints as the tool's picture; the fire's). HMDS draws the cap of some side views in the fire's palette with colours FoMT's
has not: those come from the farmer's own part of the swing's last picture instead."""
import struct
from . import chara, nds

HOLD, SWING = 20, 21
ANIMS, FRAMES = 32, 88                           # both farmers' (people.c: SWINGS, SWING_FRAMES)
TILES = 64                                       # as many as FoMT keeps for the farmer
CAP = {7, 9, 10, 11, 13, 14, 15}                 # HMDS's fire palette: the farmer's own colours in it
LAST = 7                                         # the swing's last picture of a facing: the farmer whole, no fire
FACING = (2, 0, 3, 1)                            # FoMT's facings in HMDS's order of animations
SIZES = {(w, h): (s, z) for s, row in enumerate(chara.SHAPES) for z, (w, h) in enumerate(row)}


def blocks(b):
    """every block of a farmer's file, one right after another: (start, cells, animations); its tiles are 4bpp"""
    o, out = 0, []
    while o < len(b) - 512:
        cells, anims, _, _ = chara.parse(b, o); at = o + struct.unpack_from("<H", b, o + 2)[0]
        out.append((at, cells, anims))
        o = at + 32 * max((a2 & 1023) + w * h // 64 for c in cells for a0, a1, a2 in c for w, h in [chara.SHAPES[a0 >> 14][a1 >> 14]])
    return out


def pixels(b, at, part):
    """{(x, y): colour} of a part, from the feet"""
    a0, a1, a2 = part; w, h = chara.SHAPES[a0 >> 14][a1 >> 14]; x = (a1 & 511) - (a1 & 256) * 2; y = (a0 & 255) - (a0 & 128) * 2; out = {}
    for yy in range(h):
        for xx in range(w):
            sx, sy = w - 1 - xx if a1 >> 12 & 1 else xx, h - 1 - yy if a1 >> 13 & 1 else yy
            v = b[at + 32 * ((a2 & 1023) + sy // 8 * (w // 8) + sx // 8) + sy % 8 * 4 + sx % 8 // 2] >> 4 * (sx & 1) & 15
            if v: out[x + xx, y + yy] = v
    return out


def cut(px, room):
    """a picture as parts [(x, y, w, h)] of no more than room tiles in all: the fewest, found by covering its 8 x 8 squares"""
    best = None
    for oy in range(8):
        for ox in range(8):
            todo = {((x - ox) // 8, (y - oy) // 8) for x, y in px}
            if len(todo) > room or best and len(todo) > best[0] + 2: continue
            full, parts, spare = set(todo), [], room - len(todo)
            while todo:
                pick = None
                for (w, h) in SIZES:
                    tw, th = w // 8, h // 8
                    for cx, cy in {(x - i, y - j) for x, y in todo for i in range(tw) for j in range(th)} if tw * th <= 8 else {(x, y) for x, y in todo}:
                        s = {(cx + i, cy + j) for i in range(tw) for j in range(th)}; n = len(s & todo); waste = tw * th - n
                        if waste <= spare and (pick is None or (n - 1.5 * waste, -waste) > pick[0]): pick = (n - 1.5 * waste, -waste), s, (cx * 8 + ox, cy * 8 + oy, w, h), waste
                todo -= pick[1]; spare -= pick[3]; parts.append(pick[2])
            key = sum(w * h // 64 for _, _, w, h in parts), len(parts)
            if best is None or (key[1], key[0]) < (best[1], best[0]): best = (*key, parts)
    return best[2]


def frame(b, at, cells, c, whole=None):
    """(objects, tiles) of a picture, for people.pictures; whole: the cell its cap comes from"""
    parts, out, tiles = [], [], []
    for p in cells[c]:
        px = pixels(b, at, p); bank, prio = p[2] >> 12, p[2] & 0xC00
        if bank == 2 and whole is not None and CAP & set(px.values()): px = {k: v for k, v in px.items() if v not in CAP}
        parts.append((bank, prio, px))
    if whole is not None:
        cap = [p for p in cells[whole] if p[2] >> 12 == 0 and p not in cells[c]]
        if any(p[2] >> 12 == 2 and CAP & set(pixels(b, at, p).values()) for p in cells[c]): parts = [(0, p[2] & 0xC00, pixels(b, at, p)) for p in cap] + parts
    cuts = {}
    for i, (bank, _, px) in enumerate(parts):
        if bank != 2 and px: cuts[i] = cut(px, 24)
    left = TILES - sum(w * h // 64 for c_ in cuts.values() for *_, w, h in c_)
    fires = [i for i, (bank, _, px) in enumerate(parts) if bank == 2 and px]
    for i in sorted(fires, key=lambda i: len(parts[i][2])):
        cuts[i] = cut(parts[i][2], left if i == fires[-1] and len(fires) == 1 else min(left, 40)); left -= sum(w * h // 64 for *_, w, h in cuts[i])
    for i, (bank, prio, px) in enumerate(parts):
        for x, y, w, h in cuts.get(i, ()):
            s, z = SIZES[w, h]; out.append((s << 14 | y & 255, z << 14 | x & 511, bank << 12 | prio | len(tiles)))
            for ty in range(0, h, 8):
                for tx in range(0, w, 8):
                    tiles.append(bytes(px.get((x + tx + k, y + ty + r), 0) | px.get((x + tx + k + 1, y + ty + r), 0) << 4 for r in range(8) for k in range(0, 8, 2)))
    assert left >= 0 and len(tiles) <= TILES, (c, len(tiles))
    return out, tiles


def pictures(first):
    """(animations, frames) of the boy, then the girl: the three stages held back by FoMT's facings, then the swing"""
    anims, frames = [], []
    for files in (nds.files, nds.cute_files):
        b = files()["chara/boy.bin"]; all_ = blocks(b)
        for k in (HOLD, SWING):
            at, cells, steps = all_[k]; base = first + len(frames)
            for c in range(len(cells)): frames.append(frame(b, at, cells, c, c // 8 * 8 + LAST if k == SWING else None))
            anims += [[(base + c, shown) for c, shown in steps[i + f]] for i in range(0, len(steps), 4) for f in FACING]
    return anims, frames
