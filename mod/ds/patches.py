"""The valley's yellow patches (Seth's wish, 2026-12-22): in HMDS, plots of the valley where weeds, branches, stones and
stumps lie about. Here FoMT's own: the farm's weeds, small stones, branches, stumps, boulders and big boulders, which
FoMT's own tools clear as on the farm (the sickle, the hammer and the axe, at their levels, the stones and lumber they
give). Debris only: the plots are not tilled or sown (no room in the save for that: a farmed plot needs 3 bytes).

The spots are picked here, once, the same in every game (seeded): about one yellow plot in four, never where it would
shut a way, and only on plain ground whose upper layers are empty. The save keeps one bit a spot: cleared. Each night a
cleared spot may grow back (weeds soonest, stumps and boulders seldom). Weeds, stones and branches the farmer carries
can be put down on any such yellow plot, as on the farm's field (Seth, 2026-12-22: they vanished off the spots); the save
keeps up to DROPS of them (3 bytes each: the place and kind, the plot), and a spot does not grow back under one.

How it works in the game (mod/ds/asm/patches.c): FoMT's tools work on the farm's field (43 x 25 plots), and after one is
used the game redraws the field's plots above and below by their field place. So while the farmer is in a valley place
with spots, a 43 x 25 window of that place's plots is put in the field (the farm's own plots wait in IWRAM, and go back
before any other map is loaded and before the night), and the window follows where the tools are used. The game's
drawing of a plot is ours there: the debris tiles are each place's own copy of the farm's (FoMT's tiles 0x302-0x348,
palettes 10 and 11: in every place with spots, at tiles 0x3B7-0x3FD and palettes 14 and 15, which valley.convert keeps
free), and a cell with debris on it is solid (weeds are not)."""
import random, struct
from . import valley

MAPS = (2, 3, 6, 7, 9)                           # the DS maps with yellow patches (8, Vesta's, has her fields there)
WINTER = tuple(k + 79 for k in MAPS)
YELLOW = (320, 321, 352, 353)                    # a yellow plot's four layer-0 tiles (DS), top left, top right, ...
WEED, STONE, BRANCH, STUMP, BOULDER, BIG = 0x15, 0x16, 0x17, 0x1B, 0x1F, 0x23   # FoMT's field kinds (2x2: 4 in a row)
KINDS = [(WEED, 40), (STONE, 22), (BRANCH, 20), (STUMP, 9), (BOULDER, 6), (BIG, 3)]   # how often, of 100
DENSITY = 0.25                                   # of a patch's plots, about so many get something
MARGIN = 4                                       # tiles kept clear from a place's sides (one arrives there)
REGROW = {WEED: 20, STONE: 40, BRANCH: 40, STUMP: 80, BOULDER: 80, BIG: 120}     # a cleared spot: 1 in so many a night
SEED = 2026
# the farm's debris tiles and palettes (FoMT): tiles 0x302-0x348, palettes 10 and 11; ours in each place with spots
FOMT_FIRST, FOMT_TILES, FOMT_PALS = 0x302, 71, (10, 11)
TILE0, PAL0 = 0x3FE - FOMT_TILES, 14             # 0x3B7: ours; palettes 14, 15
CROPS, CROP_COLOURS = 0xA80D4, (0xA97F0, 0xA981C) # pointers to the farm's field tiles (from 0x2FE), palettes 9-11 (winter's last)
STORE_AT = 740                                   # STORE 740, 741: "YP"; 742 on: a bit a spot (1: cleared); then
MAGIC = b"YP"                                    # "YD" and the things put down, DROPS of them
DROP_MAGIC, DROPS = b"YD", 60                  # (45 for a day, 2026-12-24, while the valley's new residents had the last
                                                 # 15's STORE: theirs is the save's tail now, savetail.py)
KING_AT = 983                                    # people.KING_STORE: the things put down end before it
HELD = (0x30, 0x31, 0x32)                        # FoMT's articles Weeds, Stones, Branches: as the field's 0x15-0x17
IWRAM = 0x03001000                               # the farm's plots while a valley place is in the field (3 bytes each)


def reserves(k):
    """whether converting DS map k keeps tiles TILE0 on and palettes PAL0 on free for the debris"""
    return k in MAPS or k in WINTER


def pieces():
    return [i for i in range(len(valley.PIECES)) if i not in valley.JOINED and valley.piece(i)[0][0] in MAPS and spots(i)]


def plots(i, cols=None):
    """{(plot x, plot y) in piece i (2 tiles a plot): True} of its yellow plots one may put something on (cols: of those
    DS columns only, kept clear of their sides as of the piece's)"""
    (k, kw), x0, x1, y0, y1 = valley.piece(i); c0, c1 = cols or (x0, x1)
    from . import maps
    s = maps.sections(k); W = maps.size(s)[0]
    codes = codes_of(i)
    w = x1 - x0
    out = {}
    for y in range(y0, y1 - 1, 2):
        for x in range(x0, x1 - 1, 2):
            if (x - x0) % 2 or (y - y0) % 2: continue
            if tuple(maps.entry(s, 0, x + dx, y + dy) & 0x3FF for dy in (0, 1) for dx in (0, 1)) != YELLOW: continue
            if not (MARGIN <= x - c0 and x + 2 <= c1 - MARGIN and MARGIN <= y - y0 and y + 2 <= y1 - MARGIN): continue
            if any(codes[(y + dy - y0) * w + x + dx - x0] for dy in (0, 1) for dx in (0, 1)): continue
            out[(x - x0) // 2, (y - y0) // 2] = True
    return out


def _upper_clear(i, cells):
    """the plots of cells whose converted layers 1 and 2 are empty in every season's map"""
    (k, kw), x0, x1, y0, y1 = valley.piece(i); w = x1 - x0; ok = set(cells)
    for kk, season in ([(k, valley.SPRING)] if (k in valley.CROPS or valley.has_trees(k)) else [(k, None)]) + [(kw, None)]:
        _, _, _, layers, _ = valley.convert(kk, x0, x1, season, y0, y1)
        for px, py in list(ok):
            for dy in (0, 1):
                for dx in (0, 1):
                    at = (2 * py + dy) * w + 2 * px + dx
                    if layers[1][at] & 0x3FF != 0x3FF or layers[2][at] & 0x3FF != 0x3FF: ok.discard((px, py)); break
    return ok


def _ways(i, blocked):
    """the number of separate open areas of piece i, one standing 2 wide with the row above open, blocked: tiles"""
    (k, kw), x0, x1, y0, y1 = valley.piece(i); w, h = x1 - x0, y1 - y0
    codes = codes_of(i)
    open_ = lambda x, y: 0 <= x < w and 0 <= y < h and codes[y * w + x] != valley.SOLID and codes[y * w + x] != valley.WATER_CODE and (x, y) not in blocked
    stand = {(x, y) for y in range(1, h) for x in range(w - 1) if open_(x, y) and open_(x + 1, y) and open_(x, y - 1) and open_(x + 1, y - 1)}
    seen, n = set(), 0
    for c in stand:
        if c in seen: continue
        n += 1; todo = [c]; seen.add(c)
        while todo:
            x, y = todo.pop()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + d[0], y + d[1])
                if q in stand and q not in seen: seen.add(q); todo.append(q)
    return n


_CODES = {}
def codes_of(i):
    if i not in _CODES: _CODES[i] = valley.terrain(i, lambda kind, to: 1)
    return _CODES[i]


# a piece valley.JOINED made of two: its spots picked in each as they were when it was two places (the same seeds, the
# same count: the save has room for no more, and a save's cleared spots stay the same ones), {piece: [(its DS columns,
# the piece they were)]}
PARTS = {15: [((0, 58), 15), ((58, 96), 16)]}


_SPOTS = {}
def spots(i):
    """[(plot x, plot y, kind)] of piece i: a 2x2 kind's top left plot"""
    if i in _SPOTS: return _SPOTS[i]
    out, used, blocked = [], set(), set()
    base = _ways(i, blocked)
    for cols, seed in PARTS.get(i, [(None, i)]): _pick(i, cols, seed, out, used, blocked, base)
    assert len(out) < 255, (i, len(out))
    _SPOTS[i] = out
    return out


def _pick(i, cols, seed, out, used, blocked, base):
    free = _upper_clear(i, plots(i, cols))
    rnd = random.Random(SEED * 100 + seed)
    order = sorted(free); rnd.shuffle(order)
    want = len(out) + round(DENSITY * len(free))
    total = sum(n for _, n in KINDS)
    for px, py in order:
        if len(out) >= want: break
        if (px, py) in used: continue
        r = rnd.randrange(total); kind = next(k for k, n in KINDS if (r := r - n) < 0)
        cells = [(px, py)] if kind < STUMP else [(px + dx, py + dy) for dy in (0, 1) for dx in (0, 1)]
        if any(c not in free or c in used for c in cells):
            if kind < STUMP: continue
            kind = STONE; cells = [(px, py)]
            if (px, py) in used: continue
        tiles = {(2 * cx + dx, 2 * cy + dy) for cx, cy in cells for dx in (0, 1) for dy in (0, 1)}
        if kind != WEED and _ways(i, blocked | tiles) != base: continue          # never shut a way
        if kind != WEED: blocked |= tiles
        used |= set(cells); out.append((px, py, kind))


def debris_art(rom, winter=False):
    """(FOMT_TILES tiles, 4bpp; 2 palettes of 16 colours) of the farm's debris, from the FoMT ROM"""
    part = lambda a, n: (lambda p: rom[p:p + n])(struct.unpack_from("<I", rom, a)[0] - 0x08000000)
    tiles = part(CROPS, 115 * 32)[32 * (FOMT_FIRST - 0x2FE):32 * (FOMT_FIRST - 0x2FE + FOMT_TILES)]
    pal = part(CROP_COLOURS[winter], 96)
    return tiles, [list(struct.unpack_from("<16H", pal, 32 * (p - 9))) for p in FOMT_PALS]


def night_of(pairs, k=4):
    """f(colour) -> its night colour: as the place's own nearest day colours (pairs: (day, night)) go, channel by
    channel (FoMT works out the farm's debris by night in code; the DS places have their own night colours)"""
    ch = lambda c: [c >> 5 * n & 31 for n in range(3)]
    pairs = [(ch(d), ch(e)) for d, e in pairs if d]
    def night(c):
        cc = ch(c)
        near = sorted(pairs, key=lambda p: sum((a - b) ** 2 for a, b in zip(p[0], cc)))[:k]
        out = []
        for n in range(3):
            r = sum((e[n] + 1) / (d[n] + 1) for d, e in near) / len(near)
            out.append(max(0, min(31, round((cc[n] + 1) * r - 1))))
        return out[0] | out[1] << 5 | out[2] << 10
    return night


def header(store_at=STORE_AT):
    """patches_data.h for patches.c"""
    lines, grids, spot_rows, first = [], [], [], 0
    assert len(pieces()) < 15
    ps = pieces()
    for i in ps:
        (k, kw), x0, x1, y0, y1 = valley.piece(i); gw, gh = (x1 - x0) // 2, (y1 - y0) // 2
        grid = [0] * (gw * gh); sp = spots(i)
        for n, (px, py, kind) in enumerate(sp):
            for dy in ((0, 1) if kind >= STUMP else (0,)):
                for dx in ((0, 1) if kind >= STUMP else (0,)): grid[(py + dy) * gw + px + dx] = n + 1
        grids.append(f"static const u8 grid_{i}[{gw * gh}] = {{{', '.join(map(str, grid))}}};")
        assert gw < 256 and gh < 256
        bits = [0] * ((gw * gh + 7) // 8)            # the plots one may put something down on
        for px, py in _upper_clear(i, plots(i)): bits[(py * gw + px) // 8] |= 1 << ((py * gw + px) & 7)
        grids.append(f"static const u8 open_{i}[{len(bits)}] = {{{', '.join(map(str, bits))}}};")
        spot_rows += [f"{{{px}, {py}, {kind:#x}}}" for px, py, kind in sp]
        lines.append(f"    {{{valley.LOCATION[i]}, {first}, {len(sp)}, {gw}, {gh}, grid_{i}, open_{i}}},")
        first += len(sp)
    drop_at = store_at + 2 + (first + 7) // 8
    assert DROPS <= 64                               # patches.c's State.shown
    assert first <= 1024 and drop_at + 2 + 3 * DROPS <= KING_AT, first    # then the Harvest King's (people.py)
    assert IWRAM + 3 * 1075 + 4 + 12 + 128 + 3 * DROPS < 0x03004000        # special.py's from there
    return "\n".join([
        f"enum {{ PIECES = {len(ps)}, SPOTS = {first}, STORE_AT = {store_at}, BITS_AT = {store_at + 2}, TILE0 = {TILE0:#x}, "
        f"FOMT_FIRST = {FOMT_FIRST:#x}, PAL_SHIFT = {PAL0 - FOMT_PALS[0]}, MAGIC_A = {MAGIC[0]}, MAGIC_B = {MAGIC[1]}, "
        f"DROP_AT = {drop_at}, DROPS = {DROPS}, DROP_A = {DROP_MAGIC[0]}, DROP_B = {DROP_MAGIC[1]}, HELD_FIRST = {HELD[0]:#x}, HELD_LAST = {HELD[-1]:#x} }};",
        f"#define BACKUP ((u8 *){IWRAM:#x})",
        f"#define STATE ((State *){IWRAM + 3 * 1075 + 3 & ~3:#x})",
        *grids,
        f"static const Spot spot_at[{max(first, 1)}] = {{{', '.join(spot_rows) or '{0}'}}};",
        "static const Piece piece_at[PIECES] = {", *lines, "};",
        f"static const u8 regrow[6] = {{{', '.join(str(REGROW[k]) for k in (WEED, STONE, BRANCH, STUMP, BOULDER, BIG))}}};",
        ""])


def summary():
    return {i: len(spots(i)) for i in pieces()}


# --- into the ROM: the code and its hooks, each in front of what is there (basement.c's, people.c's)
PLOT_JUMP, FARM_STUB, DAY_JUMP, FRAME_SLOT, LOAD_SLOT, OVERLAY_SLOT, DRAW_FUNC = 0x1C0F8, 0x1C100, 0x9C6C, 0xE8328, 0xE8330, 0xE833C, 0xAA6D0
DRAW_OLD = bytes.fromhex("f0b557464e464546e0b483b0071c0091")
SWEEPS = (("OLD_HAMMER_SWEEP", 0xE5FB0, 0x0801CBB1, "patches_hammer_sweep"), ("OLD_AXE_SWEEP", 0xE5FB4, 0x0801CFB9, "patches_axe_sweep"))
EFFECTS = (0x1C982, 0x1C9A2, 0x1C9C2, 0x1C9E2, 0x1CA02, 0x1CEAE, 0x1CEE0)   # the hammer's and axe's, by the farm's places
JUMP_ASKED, JUMP_FUNC = 0x2566E, 0x25294         # the farmer running into something solid
EFFECT_STUB = 0x1C108                            # in the plot lookup's old body (basement.py jumps from its start)


def add_patches(rom, b):
    """b: places.Builder (after the valley's and the people's): the code when the places are put in"""
    b.extra.append(install)


def install(rom, space):
    import subprocess
    from . import places
    d = places.ROOT / "build/obj"
    (d / "patches_data.h").write_text(header())
    u32 = lambda a: struct.unpack_from("<I", rom, a)[0]
    old = {}
    for name, at, ins in (("OLD_PLOT", PLOT_JUMP, (0x4B00, 0x4718)), ("OLD_FARM", FARM_STUB, (0x4900, 0x4708)), ("OLD_DAY", DAY_JUMP, (0x4B00, 0x4718))):
        assert struct.unpack_from("<HH", rom, at) == ins, (name, rom[at:at + 4].hex()); old[name] = u32(at + 4)
    old["OLD_FRAME"], old["OLD_LOAD"], old["OLD_OVERLAY"] = u32(FRAME_SLOT), u32(LOAD_SLOT), u32(OVERLAY_SLOT)
    for name, at, was, _ in SWEEPS:
        assert u32(at) == was, (name, hex(u32(at))); old[name] = was
    assert all(v & 1 and v >= 0x08000000 for v in old.values()), old
    far = lambda a, to: struct.pack("<HH", 0xF000 | (to - a - 4) >> 12 & 0x7FF, 0xF800 | (to - a - 4) >> 1 & 0x7FF)
    for a in EFFECTS: assert rom[a:a + 4] == far(a, 0xAB68C), hex(a)
    base = (places.ROOT / "fomt/baserom.gba").read_bytes()
    assert rom[EFFECT_STUB:EFFECT_STUB + 16] == base[EFFECT_STUB:EFFECT_STUB + 16]
    assert rom[DRAW_FUNC:DRAW_FUNC + 16] == DRAW_OLD, rom[DRAW_FUNC:DRAW_FUNC + 16].hex()
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    code_at = places.BASE + ((len(space.data) + 15) & ~15)
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-nostdlib", f"-I{d}",
        *[f"-D{k}={v:#x}" for k, v in old.items()],
        f"-Wl,-Ttext={code_at:#x},-e,0,--build-id=none", places.ROOT / "mod/ds/asm/patches.c", "-lgcc", "-o", d / "patches.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "patches.elf", d / "patches.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "patches.elf").splitlines() if len(l.split()) == 3}
    assert space.put((d / "patches.bin").read_bytes(), 16) == code_at
    for at, name in ((PLOT_JUMP, "patches_plot"), (FARM_STUB, "patches_farm"), (DAY_JUMP, "patches_day")):
        struct.pack_into("<I", rom, at + 4, sym[name] | 1)
    struct.pack_into("<I", rom, FRAME_SLOT, sym["patches_frame"] | 1)
    struct.pack_into("<I", rom, LOAD_SLOT, sym["patches_load"] | 1)
    struct.pack_into("<I", rom, OVERLAY_SLOT, sym["patches_overlay"] | 1)
    for _, at, _, name in SWEEPS: struct.pack_into("<I", rom, at, sym[name] | 1)
    struct.pack_into("<6HI", rom, EFFECT_STUB, 0xB410, 0x4C02, 0x46A4, 0xBC10, 0x4760, 0x46C0, sym["patches_effect"] | 1)
    for a in EFFECTS: rom[a:a + 4] = far(a, EFFECT_STUB)
    # 08025294, may one jump over what is ahead: asked everywhere, not on the farm alone (08025670: ldr r2, [sp, #0x50] / cmp r2, #2 /
    # bne), and answered by patches_jump: bx pc / nop / ldr r12, [pc] / bx r12 / .word
    assert rom[JUMP_ASKED:JUMP_ASKED + 6].hex() == "149a022a79d1", rom[JUMP_ASKED:JUMP_ASKED + 6].hex()
    assert rom[JUMP_FUNC:JUMP_FUNC + 16] == base[JUMP_FUNC:JUMP_FUNC + 16]
    struct.pack_into("<H", rom, JUMP_ASKED + 2, 0x4292)                   # cmp r2, r2
    struct.pack_into("<2H3I", rom, JUMP_FUNC, 0x4778, 0x46C0, 0xE59FC000, 0xE12FFF1C, sym["patches_jump"] | 1)
    # 080AA6D0: push {r4} / ldr r4, [pc, #8] / mov r12, r4 / pop {r4} / bx r12 / nop / .word patches_draw
    struct.pack_into("<6HI", rom, DRAW_FUNC, 0xB410, 0x4C02, 0x46A4, 0xBC10, 0x4760, 0x46C0, sym["patches_draw"] | 1)
    print(f"patches: {sum(summary().values())} spots in {len(pieces())} places, {len((d / 'patches.bin').read_bytes())} bytes")
