"""Harvest Moon DS's portraits (console/face.bin), worked out 2026-12-19. The file: u32 offsets of 90 sections, one a
character. A section: 32 colours (two 16-colour palettes), then 18 u32 file offsets: 6 expressions, each (tiles, cells,
end). Tiles: LZ77 (type 0x10), 4bpp, 1D. Cells: u32 size, u16 cell count, u16 a cell's bytes, then each cell a u16 count
and that many sprites (OAM attr0, attr1, attr2: attr2's low 10 bits the first tile, its top 4 bits the palette; tiles counted in 128 bytes, the DS's 1D mapping of 128K)."""
import struct
from . import nds, lz
from .chara import SHAPES

SECTIONS = 90


def section(k):
    """k: a section of HMDS's face.bin, or ("cute", k) of HMDS Cute's (Rock's six expressions: HMDS has three of his)"""
    if isinstance(k, tuple): b = nds.cute_files()["console/face.bin"]; k = k[1]
    else: b = nds.files()["console/face.bin"]
    o = struct.unpack_from("<I", b, 4 * k)[0]
    pal = [struct.unpack_from("<H", b, o + 2 * i)[0] for i in range(32)]
    tab = struct.unpack_from("<18I", b, o + 0x40)
    return b, pal, [tab[3 * e:3 * e + 3] for e in range(6)]


def cells(b, at):
    n, size = struct.unpack_from("<2H", b, at + 4); out = []; p = at + 8
    for _ in range(n):
        c = struct.unpack_from("<H", b, p)[0]
        out.append([struct.unpack_from("<3H", b, p + 2 + 6 * j) for j in range(c)]); p += size
    return out


def picture(k, expression=0, cell=0):
    """{(x, y): colour index 0-31} of a portrait, around (0, 0)"""
    b, pal, exps = section(k); t, c, _ = exps[expression]
    tiles = lz.lz10(b, t)[0]; px = {}
    for a0, a1, a2 in cells(b, c)[cell]:
        w, h = SHAPES[a0 >> 14][a1 >> 14]
        y = (a0 & 255) - (256 if a0 & 128 else 0); x = (a1 & 511) - (512 if a1 & 256 else 0)
        hf, vf = a1 >> 12 & 1, a1 >> 13 & 1; tile, p = a2 & 1023, a2 >> 12
        for yy in range(h):
            for xx in range(w):
                sx, sy = (w - 1 - xx) if hf else xx, (h - 1 - yy) if vf else yy
                o = 128 * tile + 32 * ((sy // 8) * (w // 8) + sx // 8) + (sy % 8) * 4 + (sx % 8) // 2
                if o >= len(tiles): continue
                v = tiles[o] >> 4 * (sx & 1) & 15
                if v: px[x + xx, y + yy] = 16 * p + v
    return px, pal


# --- as FoMT's portraits (Seth's choice, 2026-12-19: scaled down to FoMT's size, not HMDS's full size)
SCALE = 0.68                                     # HMDS's portraits are about 100 x 112, FoMT's at most 84 x 80
WIDTH, HEIGHT = 84, 80                           # FoMT's: parts from x -42, y -80 to the text box (y 0)


def image(k, expression):
    """the portrait as an RGBA picture"""
    from PIL import Image
    px, pal = picture(k, expression)
    x0, y0 = min(x for x, y in px), min(y for x, y in px)
    im = Image.new("RGBA", (max(x for x, y in px) - x0 + 1, max(y for x, y in px) - y0 + 1), (0, 0, 0, 0))
    for (x, y), v in px.items():
        c = pal[v]; im.putpixel((x - x0, y - y0), ((c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3, 255))
    return im


TILES = 96                                       # the most any FoMT portrait has: a face needing more is made smaller


def fomt_face(k, expression, scale=SCALE):
    """fomt_face_at() at the largest scale up to SCALE that needs no more than TILES tiles"""
    while True:
        out = fomt_face_at(k, expression, scale)
        if len(out[1]) <= TILES: return out
        scale -= 0.01


def fomt_face_at(k, expression, scale):
    """(objects: (attr0, attr1, first tile), tiles: 32 bytes each, palette: 32 bytes) of a FoMT portrait frame: HMDS's
    portrait scaled down, in 15 colours, its top HEIGHT rows (the text box hides the rest in FoMT too)"""
    from PIL import Image
    im = image(k, expression)
    s = min(scale, WIDTH / im.width)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return pack(im.crop((0, 0, im.width, min(HEIGHT, im.height))))


def pack(im):
    """an RGBA picture (at most WIDTH x HEIGHT; alpha 128 on is drawn) as a FoMT portrait: (objects, tiles, palette)"""
    from PIL import Image
    w, h = im.size
    assert w <= WIDTH and h <= HEIGHT, im.size
    alpha = [im.getpixel((x, y))[3] >= 128 for y in range(h) for x in range(w)]
    rgb = im.convert("RGB")
    opaque = [rgb.getpixel((i % w, i // w)) for i in range(w * h) if alpha[i]]
    strip = Image.new("RGB", (len(opaque), 1)); strip.putdata(opaque)
    pal_img = strip.quantize(15, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    colours = pal_img.getpalette()[:45]
    index = rgb.quantize(palette=pal_img, dither=Image.Dither.NONE)
    pic = [[index.getpixel((x, y)) + 1 if alpha[y * w + x] else 0 for x in range(w)] for y in range(h)]
    bgr = [0] + [(colours[3 * i] >> 3) | (colours[3 * i + 1] >> 3) << 5 | (colours[3 * i + 2] >> 3) << 10 for i in range(15)]
    palette = struct.pack("<16H", *bgr)
    # parts: columns of 32 (the last 8, 16 or 32 wide), rows of 32 (the last 16 or 32 tall), empty ones left out
    x_at, y_at = -(w // 2), -h
    sizes = lambda n: [32] * (n // 32) + ([next(z for z in (8, 16, 32) if z >= n % 32)] if n % 32 else [])
    shape = {(32, 32): (0, 2), (16, 16): (0, 1), (8, 8): (0, 0), (32, 16): (1, 2), (32, 8): (1, 1), (16, 8): (1, 0),
             (16, 32): (2, 2), (8, 32): (2, 1), (8, 16): (2, 0)}
    objects, tiles = [], []
    oy = 0
    for ph in sizes(h):
        ox = 0
        for pw in sizes(w):
            get = lambda x, y: pic[y][x] if y < h and x < w else 0
            if any(get(ox + x, oy + y) for y in range(ph) for x in range(pw)):
                sh, sz = shape[pw, ph]
                objects.append((((y_at + oy) & 255) | sh << 14, ((x_at + ox) & 511) | sz << 14, len(tiles)))
                for ty in range(ph // 8):
                    for tx in range(pw // 8):
                        t = bytearray(32)
                        for y in range(8):
                            for x in range(8):
                                t[4 * y + x // 2] |= get(ox + 8 * tx + x, oy + 8 * ty + y) << 4 * (x & 1)
                        tiles.append(bytes(t))
            ox += pw
        oy += ph
    return objects, tiles, palette
