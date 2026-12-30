"""Harvest Moon DS's dark animals in the valley's mines (Seth, 2026-12-28): its own sprites (chara/enemy.bin) and its own
table of which live on a floor; asm/dark.c moves them, in FoMT's engine.

enemy.bin: ten blocks as character.bin's (chara.py), one a kind, then ten rows of 16 colours, one a kind. Kinds 0-3 fly (the
butterflies left and right, the beetles up and down: two animations), the chick has 8 (standing, walking), the others 12 (and
what they do as they touch the farmer), by facing."""
import struct
from . import chara, nds

BLOCKS = [0x0, 0x23C, 0x678, 0x8B4, 0xCF0, 0x16B4, 0x2A18, 0x3D7C, 0x76A4, 0xAA1C]
COLOURS = 0xD918
FLYING = 16                                      # the bugs' height (0x1000 in HMDS)
# dark butterfly, dark beetle, evil butterfly, evil beetle, dark chick, dark chicken, dark duck, dark sheep, dark cow, dark hero
KINDS = len(BLOCKS)
GROUPS = 3                                       # animations of each kind: standing, walking, touching; 4 facings each
ROWS = 29


def pixels(b, s, cell):
    """{(x, y): colour} of a cell from the feet (chara.cell_pixels, and the hero's: his are 4bpp)"""
    px = {}; t = chara.parse(b, s)[2][0]
    for a0, a1, a2 in reversed(cell):
        w, h = chara.SHAPES[a0 >> 14][a1 >> 14]; y = (a0 & 255) - (256 if a0 & 128 else 0); x = (a1 & 511) - (512 if a1 & 256 else 0)
        assert not a1 >> 13 & 1; at = t + 32 * (a2 & 1023)
        for yy in range(h):
            for xx in range(w):
                sx = w - 1 - xx if a1 >> 12 & 1 else xx; n = yy // 8 * (w // 8) + sx // 8
                v = b[at + 64 * n + yy % 8 * 8 + sx % 8] & 15 if a0 >> 13 & 1 else b[at + 32 * n + yy % 8 * 4 + sx % 8 // 2] >> 4 * (sx & 1) & 15
                if v: px[x + xx, y + yy] = v
    return px


def frame(px):
    """(objects, tiles) of a picture, as people.pictures: the smallest object that holds it"""
    x0, x1, y0, y1 = min(x for x, _ in px), max(x for x, _ in px), min(y for _, y in px), max(y for _, y in px)
    w, h, shape, size = next(s for s in ((16, 16, 0, 1), (32, 32, 0, 2), (64, 32, 1, 3)) if x1 - x0 < s[0] and y1 - y0 < s[1])
    left = -w // 2 if x0 >= -w // 2 and x1 < w // 2 else x0; top = y1 + 1 - h; pic = bytearray(w * h // 2)
    for (x, y), v in px.items():
        x -= left; y -= top; pic[32 * (y // 8 * (w // 8) + x // 8) + y % 8 * 4 + x % 8 // 2] |= v << 4 * (x & 1)
    return [(shape << 14 | top & 255, size << 14 | left & 511, 0)], [bytes(pic[i:i + 32]) for i in range(0, len(pic), 32)]


def pictures(first, facing):
    """(animations: GROUPS x 4 a kind, frames, which kind's each frame is, the kinds' colours), from frame first"""
    b = nds.files()["chara/enemy.bin"]; anims, frames, owner = [], [], []
    for k, s in enumerate(BLOCKS):
        cells, ds, _, _ = chara.parse(b, s); at = {}; assert len(ds) == (2 if k < 4 else 8 if k == 4 else 12)
        for group in range(GROUPS):
            for f in range(4):                   # (FoMT's facings: down, up, left, right)
                a = ds[f & 1 if k % 2 == 0 else 1 - (f & 1)] if k < 4 else ds[4 * (group if 4 * group < len(ds) else 0) + facing[f]]
                for cell, _ in a:
                    if cell in at: continue
                    at[cell] = first + len(frames); px = pixels(b, s, cells[cell])
                    frames.append(frame({(x, y - FLYING): v for (x, y), v in px.items()} if k < 4 else px)); owner.append(k)
                anims.append([(at[cell], shown) for cell, shown in a])
    return anims, frames, owner, [b[COLOURS + 32 * k:][:32] for k in range(KINDS)]


def rows():
    """HMDS's table (0215D3D8): for each kind of floor the least and the most of each kind (a most below the least: the least)"""
    a = nds.arm9()[0x15D3D8:][:ROWS * KINDS * 2]; out = bytearray(a)
    for i in range(0, len(out), 2): out[i + 1] = max(out[i], out[i + 1])
    r = lambda n: list(out[20 * n:20 * n + 20])
    assert not any(r(0)) and r(2)[8:10] == [1, 1] and r(22)[18:] == [5, 5], "HMDS's table is elsewhere"
    return bytes(out)
