"""Harvest Moon DS's portraits (console/face.bin), worked out 2026-12-19. The file: u32 offsets of 90 sections, one a
character. A section: 32 colours (two 16-colour palettes), then 18 u32 file offsets: 6 expressions, each (tiles, cells,
end). Tiles: LZ77 (type 0x10), 4bpp, 1D. Cells: u32 size, a u16 offset (from there) for each, then each cell a u16 count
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
    first = struct.unpack_from("<H", b, at + 4)[0]; out = []
    for off in struct.unpack_from(f"<{first // 2}H", b, at + 4):
        p = at + 4 + off; c = struct.unpack_from("<H", b, p)[0]
        out.append([struct.unpack_from("<3H", b, p + 2 + 6 * j) for j in range(c)])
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
# Portraits made the cleaner way (Seth, 2026-12-25: Muffy's looked rough): the 15 colours are HMDS's own, chosen for the
# whole character at once (so a colour is the same in every expression) and keeping the small ones (the eyes, a blush)
# that a count of pixels gives up to the hair; scaled down without the edges' transparency darkening them
CLEAN = {2: [(0, 96, 0)]}                        # face.bin's sections (Muffy's), each with colours always kept (her eyes' green)


def fomt_face(k, expression, scale=SCALE):
    """fomt_face_at() at the largest scale up to SCALE that needs no more than TILES tiles"""
    while True:
        out = fomt_face_at(k, expression, scale)
        if len(out[1]) <= TILES: return out
        scale -= 0.01


def scaled(k, expression, scale):
    from PIL import Image
    im = image(k, expression)
    s = min(scale, WIDTH / im.width); size = (round(im.width * s), round(im.height * s))
    if k not in CLEAN: im = im.resize(size, Image.LANCZOS)
    else: im = im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    return im.crop((0, 0, im.width, min(HEIGHT, im.height)))


def fomt_face_at(k, expression, scale):
    """(objects: (attr0, attr1, first tile), tiles: 32 bytes each, palette: 32 bytes) of a FoMT portrait frame: HMDS's
    portrait scaled down, in 15 colours, its top HEIGHT rows (the text box hides the rest in FoMT too)"""
    return pack(scaled(k, expression, scale), clean_palette(k) if k in CLEAN else None)


def distance(a, b):
    """how far apart two colours look (the "redmean" weighting of RGB)"""
    r = (a[0] + b[0]) / 2; dr, dg, db = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return ((2 + r / 256) * dr * dr + 4 * dg * dg + (2 + (255 - r) / 256) * db * db) ** 0.5


_PALETTES = {}


def clean_palette(k):
    """15 of HMDS's own colours for all of a character's portraits: from all the colours they use, the one whose loss
    costs least is dropped till 15 are left; a colour's cost is its distance to the nearest one kept, times the fourth
    root of how many pixels have it once scaled down (so a small part, the eyes, still counts)"""
    if k in _PALETTES: return _PALETTES[k]
    from collections import Counter
    rgb = lambda c: ((c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3)
    used = Counter()
    for e in range(6):
        px, pal = picture(k, e); used.update(rgb(pal[v]) for v in px.values())
    source = list(used)
    counts = Counter()
    for e in range(6):
        im = scaled(k, e, SCALE)
        for c in im.getdata():
            if c[3] >= 128: counts[min(source, key=lambda s: distance(s, c[:3]))] += 1
    weight = {c: (counts[c] + 1) ** 0.25 for c in source}
    keep = [c for c in source if counts[c]] or source
    must = [c for c in CLEAN.get(k, []) if c in source]
    keep += [c for c in must if c not in keep]
    cost = lambda kept: sum(weight[c] * min(distance(c, s) for s in kept) for c in source)
    while len(keep) > 15:
        keep.remove(min((c for c in keep if c not in must), key=lambda c: cost([s for s in keep if s != c])))
    _PALETTES[k] = keep
    return keep


def pack(im, colours=None):
    """an RGBA picture (at most WIDTH x HEIGHT; alpha 128 on is drawn) as a FoMT portrait: (objects, tiles, palette); with
    colours (up to 15 (r, g, b)), each pixel the nearest of them"""
    from PIL import Image
    w, h = im.size
    assert w <= WIDTH and h <= HEIGHT, im.size
    fixed = colours
    alpha = [im.getpixel((x, y))[3] >= 128 for y in range(h) for x in range(w)]
    rgb = im.convert("RGB")
    opaque = [rgb.getpixel((i % w, i // w)) for i in range(w * h) if alpha[i]]
    strip = Image.new("RGB", (len(opaque), 1)); strip.putdata(opaque)
    pal_img = strip.quantize(15, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    colours = pal_img.getpalette()[:45]
    index = rgb.quantize(palette=pal_img, dither=Image.Dither.NONE)
    pic = [[index.getpixel((x, y)) + 1 if alpha[y * w + x] else 0 for x in range(w)] for y in range(h)]
    if fixed:
        near = {}
        for y in range(h):
            for x in range(w):
                if alpha[y * w + x]:
                    c = rgb.getpixel((x, y))
                    if c not in near: near[c] = min(range(len(fixed)), key=lambda i: distance(fixed[i], c))
                    pic[y][x] = near[c] + 1
        colours = [v for c in fixed for v in c] + [0] * (45 - 3 * len(fixed))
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
