"""Harvest Moon DS's character sprites (chara/character.bin and others), worked out 2026-12-18. A file is blocks one
after the other, one a character:
  u16 animations offset, u16 tiles offset (from the block's start);
  at 4: u16 offsets (from 4) of the cells, each a count then that many sprites (OAM attr0, attr1, attr2: 8bpp,
  attr2's low 10 bits the first 32-byte tile);
  at the animations offset: u16 offsets (from there) of the animations, each a u16 count (bit 15 set) then frames,
  u16 each: the cell in the high byte, frames shown in the low;
  at the tiles offset: the 8bpp tiles."""
import struct
from . import nds


def parse(b, o):
    """(cells, animations, tiles, end) of the block at o"""
    ao, to = struct.unpack_from("<2H", b, o)
    first = struct.unpack_from("<H", b, o + 4)[0]; n = first // 2
    cells = []
    for i in range(n):
        p = o + 4 + struct.unpack_from("<H", b, o + 4 + 2 * i)[0]; c = struct.unpack_from("<H", b, p)[0]
        cells.append([struct.unpack_from("<3H", b, p + 2 + 6 * j) for j in range(c)])
    first = struct.unpack_from("<H", b, o + ao)[0]; m = first // 2
    anims = []
    for i in range(m):
        p = o + ao + struct.unpack_from("<H", b, o + ao + 2 * i)[0]; c = struct.unpack_from("<H", b, p)[0] & 0x7FFF
        anims.append([(v >> 8, v & 255) for v in struct.unpack_from(f"<{c}H", b, p + 2)])
    units = 0
    for cell in cells:
        for a0, a1, a2 in cell:
            shape, size = a0 >> 14, a1 >> 14
            w, h = [[(8, 8), (16, 16), (32, 32), (64, 64)], [(16, 8), (32, 8), (32, 16), (64, 32)], [(8, 16), (8, 32), (16, 32), (32, 64)]][shape][size]
            units = max(units, (a2 & 1023) + w * h // 32)
    return cells, anims, (o + to, 32 * units), o + to + 32 * units


SHAPES = [[(8, 8), (16, 16), (32, 32), (64, 64)], [(16, 8), (32, 8), (32, 16), (64, 32)], [(8, 16), (8, 32), (16, 32), (32, 64)]]


def is_block(b, o):
    """a block's header at o (offsets in order, an animation table that starts where it should)"""
    if o + 8 > len(b): return False
    ao, to, f = struct.unpack_from("<3H", b, o)
    if not (0x20 < ao < to < 0x2000 and 4 <= f < ao and f % 2 == 0): return False
    if o + ao + 2 > len(b): return False
    offs = struct.unpack_from(f"<{f // 2}H", b, o + 4)
    if list(offs) != sorted(offs) or offs[-1] >= ao: return False
    a0 = struct.unpack_from("<H", b, o + ao)[0]
    return 2 <= a0 < 0x200 and a0 % 2 == 0


PALETTES = 95                                     # 16-colour rows at the file's end


def blocks(name="chara/character.bin"):
    """the file and its blocks: (start, cells, animations, (tiles at, bytes)); a block's tiles run to the next block
    (or the palettes)"""
    b = nds.files()[name]; end = len(b) - 32 * PALETTES; starts = [0]
    while True:
        o = parse(b, starts[-1])[3]
        o = next((p for p in range(o, end, 4) if is_block(b, p)), None)
        if o is None: break
        starts.append(o)
    out = []
    for i, o in enumerate(starts):
        cells, anims, (t, _), _ = parse(b, o); e = starts[i + 1] if i + 1 < len(starts) else end
        out.append((o, cells, anims, (t, e - t)))
    return b, out


def cell_pixels(b, block, c, size=64):
    """{(x, y): palette index} of cell c of a block, drawn around (size/2, size - 8)"""
    _, cells, _, (t, _) = block; px = {}
    for a0, a1, a2 in reversed(cells[c]):                                         # the first of its parts is drawn over the others
        w, h = SHAPES[a0 >> 14][a1 >> 14]
        y = (a0 & 255) - (256 if a0 & 128 else 0); x = (a1 & 511) - (512 if a1 & 256 else 0)
        hf, vf = a1 >> 12 & 1, a1 >> 13 & 1; tile = a2 & 1023
        for yy in range(h):
            for xx in range(w):
                sx, sy = (w - 1 - xx) if hf else xx, (h - 1 - yy) if vf else yy
                n = tile + (sy // 8) * (w // 8) + sx // 8                         # 1D mapping, 8bpp: 2 units a tile
                v = b[t + 32 * tile + 64 * ((sy // 8) * (w // 8) + sx // 8) + (sy % 8) * 8 + sx % 8]
                if v: px[size // 2 + x + xx, size - 8 + y + yy] = v
    return px
