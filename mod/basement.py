"""A basement under the farmhouse, as in Harvest Moon DS: Gotz builds it, and it has a spring, a summer and a fall
greenhouse and a room with four stands for logs on which mushrooms grow. Rooms: basement_art.py; code: mod/asm/basement.c;
Gotz's side: mod/asm/gotz.s. romance.py calls sources() and build.py add()."""
import pathlib, struct, subprocess
import basement_art as art
import fishpond, rings, stone
from mapdata import Map, TABLE, pack, unpack

ROOT = pathlib.Path(__file__).resolve().parent.parent
# What can be changed freely. Mushrooms: nights until they show and until they are ripe, nights between two harvests,
# harvests from one log, and chances in 64ths for what a ripe log bears
DAYS_SMALL, DAYS_RIPE, REGROW, HARVESTS, TRUFFLES, POISONOUS = 3, 5, 3, 5, 4, 8
# Gotz's jobs, one after the other: name in his list, what it is, gold, lumber
LEGEND = 100                                      # one ripe log in so many bears the Lv99 mushroom: see ending()
LEVELS = [("Spring Basement", "Level 1: spring greenhouse", 12500, 100), ("Summer Basement", "Level 2: summer greenhouse", 12500, 100),
          ("Fall Basement", "Level 3: fall greenhouse", 12500, 100), ("Mushroom Cellar", "Level 4: mushroom logs", 12500, 100)]

LOCATION, FIRST_MAP, MAPS = 576, 66, 66           # 564 is the game's "nowhere"
BASE = 0x08760000
HOUSE, HOUSE_MAP, STAIRS_X, STAIRS_Y, STAIRS_W, STAIRS_H, SHOP_MAP = 29, 43, 1, 15, 5, 6, 45
STANDS, FIELD = 694, 0x9DC                        # see basement.c
BYTES = [(FIELD + 4 * (STANDS + 4 * n + k) + 3, 0, 255) for n in range(4) for k in range(3)]
# The Lv99 Poison Mushroom is a poisonous one whose bonus to stamina, a byte that goes wherever the item goes, is -99.
# Script variables: two bytes that say the credits are the last thing to happen, and that byte of the item in hand
STONES_AT = len(BYTES) + 3
BYTES += [(FIELD + 4 * 711 + 3, 0, 255), (FIELD + 4 * 712 + 3, 0, 255), (0x1BD8 + 0x57, 0, 255)]
BYTES += stone.BYTES
FISH_AT = len(BYTES); BYTES += fishpond.BYTES
MARK, THE_END = 256 - 99, (76, 57)
LUMBER_ITEM, MUSHROOM, POISON, TRUFFLE = 89, 44, 45, 46                     # one article, three foods

HEAD = '#include "tools/mary/goodies/lib_fomt.txt"\nscript {0} Basement_{0}\n{{\n'
# from, facing, to, x, y: the house, then down and up again
UP_X, DOWN_X, ARRIVE_Y = 8 * (art.UP + 2), 8 * (art.DOWN + 2), 8 * (art.FLOOR + 2)
WAYS = [(0, LOCATION, UP_X, ARRIVE_Y, 0), (1, HOUSE, 8 * (STAIRS_X + 2), 8 * STAIRS_Y + 8, 1),
        (1, LOCATION + 1, UP_X, ARRIVE_Y, 0), (1, LOCATION, DOWN_X, ARRIVE_Y, 0),
        (1, LOCATION + 2, UP_X, ARRIVE_Y, 0), (1, LOCATION + 1, DOWN_X, ARRIVE_Y, 0),
        (1, LOCATION + 3, UP_X, ARRIVE_Y, 0), (1, LOCATION + 2, DOWN_X, ARRIVE_Y, 0)]
SHED = len(WAYS) + 4
COUNT = SHED + stone.COUNT + fishpond.COUNT                             # scripts: the ways, then the stands

def sources(number, first):
    """The scripts' source, for script numbers from number and script variables from first."""
    out = [HEAD.format(number + i) + f"""    if GetEntityFacing(0) == {facing}
    {{
        Proc034(2, 1)
        Proc016({to}, {x}, {y})
        SetEntityPosition(0, {x}, {y}, {look})
        Proc035(2, 1)
    }}
}}
""" for i, (facing, to, x, y, look) in enumerate(WAYS)]
    say = lambda key: f"TalkOpen()\nProc024({key})\nTalkClose()\n"
    for n in range(4):
        state, age, taken = range(first + 3 * n, first + 3 * n + 3)
        out.append(HEAD.format(number + len(WAYS) + n) + f"""
    const EMPTY = "A stand for growing\\r\\nmushrooms. It needs a piece\\r\\nof Lumber.\\x05"
    const READY = "You set the log on the\\r\\nstand.\\x05"
    const LOG = "The log is nice and damp.\\r\\nNothing has sprouted yet.\\x05"
    const SMALL = "Tiny mushrooms are\\r\\nsprouting on the log!\\x05"
    const FULL = "The mushrooms are ready, but\\r\\nyour hands are full.\\x05"
    const LEGEND = "It gives off an aura of\\r\\npure evil...\\x05\\x0CYou found a\\r\\nLv99 Poison Mushroom!\\x05"
    const SPENT = "The old log crumbled away.\\x05"
    var var_0
    var_0 = Func03E({state})
    if var_0 == 0
    {{
        if Func064() == 0 && Func041() == 1 && Func044() == {LUMBER_ITEM}
        {{
            if Func042() == 1
            {{
                exit
            }}
            Proc046()
            Proc03F({age}, 0)
            Proc03F({taken}, 0)
            Proc03F({state}, 1)
            {say("READY")}
        }}
        else
        {{
            {say("EMPTY")}
        }}
    }}
    else if var_0 == 1
    {{
        {say("LOG")}
    }}
    else if var_0 == 2
    {{
        {say("SMALL")}
    }}
    else if Func064() == 0 && Func040()
    {{
        if Func03E({taken}) >= {HARVESTS - 1}
        {{
            Proc03F({state}, 0)
        }}
        else
        {{
            Proc03F({taken}, Func03E({taken}) + 1)
            Proc03F({age}, {max(0, DAYS_RIPE - REGROW)})
            Proc03F({state}, 1)
        }}
        if var_0 == 5
        {{
            Proc048({TRUFFLE})
        }}
        else if var_0 == 4
        {{
            Proc048({POISON})
        }}
        else if var_0 == 6
        {{
            Proc048({POISON})
            Proc03F({first + 14}, {MARK})
            {say("LEGEND")}
        }}
        else
        {{
            Proc048({MUSHROOM})
        }}
        if Func03E({state}) == 0
        {{
            {say("SPENT")}
        }}
    }}
    else
    {{
        {say("FULL")}
    }}
}}
""")
    return out + stone.sources(number + SHED, first + STONES_AT) + [fishpond.source(number + SHED + stone.COUNT, first + FISH_AT)]

def ending(patched, first):
    """The Harvest Festival's pot: with the Lv99 mushroom in the stew, the credits roll and the game starts over."""
    a, b, mark = range(first + 12, first + 15)
    patched(1236, "pot", ("                    Proc034(2, 1)\n                    Proc046()\n", f"""                    Proc03F({a}, 0)
                    Proc03F({b}, 0)
                    if Func043() == {POISON} && Func03E({mark}) == {MARK}
                    {{
                        Proc03F({a}, {THE_END[0]})
                        Proc03F({b}, {THE_END[1]})
                    }}
                    Proc034(2, 1)
                    Proc046()
"""))
    patched(1241, "stew", ("        Proc037(36)\n        Proc034(2, 1)\n", f"""        Proc037(36)
        Proc034(2, 1)
        if Func03E({a}) == {THE_END[0]} && Func03E({b}) == {THE_END[1]}
        {{
            Proc037(60)
            Proc0AB()
            exit
        }}
"""))

def stairs(rom):
    """The stairwell of a house's upper floor (map 45), made for a room's left wall, for the farmhouse's
    corner -> image, palette, patch (three layers, terrain numbers)."""
    shop, house = Map(rom, SHOP_MAP), Map(rom, HOUSE_MAP); w, h = STAIRS_W, STAIRS_H
    img, pal = bytearray(house.img), bytearray(house.pal); used = {e & 0x3FF for n in (41, 42, 43) for l in Map(rom, n).layers for e in l}
    free = iter(t for t in range(600, 1023) if t not in used and not any(img[32 * t:32 * t + 32])); known = {}
    steps = art.piece(shop, 0, 1, 12, w, h)                        # only the opening in the floor
    for y, r in enumerate(steps.px): r[:] = [c if 16 <= y < 40 and x < 32 else None for x, c in enumerate(r)]
    rail, post = art.piece(shop, 1, 1, 12, w, h), art.piece(shop, 2, 1, 12, w, h)
    for y, r in enumerate(rail.px): r[:] = [None if y >= 44 or c and c & 31 <= (c >> 10) + 6 and x > 35 and y > 34 else c for x, c in enumerate(r)]    # a lamp stands below
    mat = art.piece(Map(rom, 47), 1, 25, 12, 4, 2)                 # the beige mat of the same stairs in map 47
    for y in range(16): rail.px[y][:32] = mat.px[y]
    pictures = [art.Picture(8 * w, 8 * h).put(steps, 0, 0).put(rail, 0, 0), post]
    index, row = art.reduce(pictures)                              # row 15 is the only colour row the house leaves free
    pal[32 * 14:32 * 15] = struct.pack("<16H", *row)
    def entry(p, x, y):
        px = [index.get(p.px[8 * y + j][8 * x + i], 0) for j in range(8) for i in range(8)]
        if not any(px): return None
        tile = bytes(a | b << 4 for a, b in zip(px[::2], px[1::2]))
        if tile not in known: known[tile] = next(free); img[32 * known[tile]:32 * known[tile] + 32] = tile
        return known[tile] | 15 << 12
    layers = []
    for k in range(3):
        floor = lambda x, y: house.layers[k][(STAIRS_Y + y) * house.w + STAIRS_X + x]
        layers.append([(entry(pictures[k - 1], x, y) if k else None) or floor(x, y) for y in range(h) for x in range(w)])
    solid = [0, 0, 0, 0, 1] * 2 + [2, 2, 2, 2, 1] + [1] * (w * (h - 3))
    return bytes(img), bytes(pal), layers, solid

def add(rom, scripts, place, defines=()):
    """scripts: the number of the first one. defines: more -D for basement.c (the DS build's WIPE_END)."""
    # the stairs' corner is kept free: a child's round in the afternoon, and Gotz at work in the house
    for at, old in ((0xF2AA6, 56), (0xF2ACC + 24, 56), (0xF7E4E, 32), (0xF7E5A, 32), (0xF7E66, 32)):
        assert struct.unpack_from("<H", rom, at)[0] == old; struct.pack_into("<H", rom, at, 80)
    data = bytearray()
    def put(b):
        while len(data) % 4: data.append(0)
        at = BASE + len(data); data.extend(b); return at
    hw = lambda l: struct.pack(f"<{len(l)}H", *l)
    rooms, stands, used, wall = art.build(rom); records = []
    for n, (img, pal, layers, solid) in enumerate(rooms):
        img = stone.with_fence(rom, img)
        # tile codes: 0 floor, 1 wall, 2 water, then stairs up and down, the four stands
        codes = [0, 1, 2, scripts + [1, 3, 5, 7][n] << 2, scripts + [2, 4, 6, 0][n] << 2] + [(scripts + len(WAYS) + k) << 17 | 1 for k in range(4)]
        t = bytearray(solid); w = art.W
        if n < 3:
            bx, by, bw, bh = art.BASIN
            for y in range(bh):
                for x in range(bw): t[(by + y) * w + bx + x] = 2
        else:
            for k, (sx, sy) in enumerate(art.STANDS):
                for y in range(1, art.STAND_H):
                    for x in range(art.STAND_W): t[(sy + y) * w + sx + x] = 3 + 2 + k
        for code, x0 in ((3, art.UP), (4, art.DOWN))[:2 if n < 3 else 1]:
            for x in range(4):
                for y in range(5): t[(art.FLOOR - 5 + y) * w + x0 + x] = code if y == 4 else 1
        p = put(pack(pal))
        records.append(struct.pack("<8I2HI", put(pack(img)), p, p, *(put(pack(hw(l))) for l in layers), put(struct.pack("<9I", *codes)), put(t), art.W, art.H, 1))
    himg, hpal, hlayers, hsolid = stairs(rom)
    table = bytearray(rom[TABLE:TABLE + 40 * MAPS]); stone.maps(rom, table, scripts + SHED, put, pack); p = put(pack(hpal))
    struct.pack_into("<3I", table, 40 * HOUSE_MAP, put(pack(himg)), p, p)
    table = put(bytes(table) + b"".join(records))
    patch = put(struct.pack("<4B5I", STAIRS_W, STAIRS_H, 0, 0, *(put(hw(l)) for l in hlayers), put(struct.pack("<3I", 0, 1, scripts << 2)), put(bytes(hsolid))))
    # the bare wall where the stairs down will be, until the next level is built
    bare = put(struct.pack("<4B5I", 4, 5, 0, 0, *(put(hw(l)) for l in wall), put(struct.pack("<I", 1)), put(bytes(20))))
    d = ROOT / "build/obj"
    (d / "cellar_items.inc").write_text("".join(f"    .word s_cellar{n}, {g}, {l}, 15, s_cellar_desc{n}\n" for n, (_, _, g, l) in enumerate(LEVELS)))
    (d / "cellar_names.inc").write_text("".join(f's_cellar{n}: .asciz "{a}"\ns_cellar_desc{n}: .asciz "{b}\\r\\nGold {g:>10,}G\\r\\nLumber {l:>4} pieces"\n' for n, (a, b, g, l) in enumerate(LEVELS)))
    rows = lambda s: ", ".join("{" + ", ".join(f"{e:#x}" for e in r) + "}" for r in s)
    (d / "basement_data.h").write_text(f"""enum {{ LOCATION = {LOCATION}, FIRST_MAP = {FIRST_MAP}, WIDTH = {art.W}, DAYS_SMALL = {DAYS_SMALL}, DAYS_RIPE = {DAYS_RIPE},
    LEGEND = {LEGEND}, MARK = {MARK}, END_A = {THE_END[0]}, END_B = {THE_END[1]}, POISON = {POISON}, TRUFFLES = {TRUFFLES}, POISONOUS = {POISONOUS}, STAIRS_X = {STAIRS_X}, STAIRS_Y = {STAIRS_Y}, DOWN_X = {art.DOWN}, DOWN_Y = {art.FLOOR - 5} }};
static const u8 stand_at[4][2] = {{ {", ".join(f"{{{x}, {y}}}" for x, y in art.STANDS)} }};
static const u16 stand_tiles[4][4][6] = {{ {", ".join("{" + rows(s) + "}" for s in stands)} }};
#define stairs (*(const u8 *){patch:#x})
#define bare_wall (*(const u8 *){bare:#x})
{stone.header()}{fishpond.header()}{rings.header()}""")
    while len(data) % 16: data.append(0)
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-nostdlib", "-fno-toplevel-reorder", "-masm-syntax-unified", f"-I{d}",
        *defines, f"-Wl,-Ttext={BASE + len(data):#x},-e,0,--build-id=none", ROOT / "mod/asm/basement.c", "-lgcc", "-o", d / "basement.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "basement.elf", d / "basement.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "basement.elf").splitlines()}
    data += (d / "basement.bin").read_bytes(); assert BASE + len(data) <= stone.TEXTS
    place(rom, BASE, data)
    u32 = lambda a: struct.unpack_from("<I", rom, a)[0]
    assert u32(0xA46A8) == 0x08000000 + TABLE; struct.pack_into("<I", rom, 0xA46A8, table)
    for at, old, name in ((0xE8328, 0x080A64B9, "frame_hook"), (0xE8330, 0x080A6641, "load_hook"), (0xE833C, 0x080A6661, "overlay_hook")):
        assert u32(at) == old; struct.pack_into("<I", rom, at, sym[name] | 1)
    import husband                                                                  # (husband.py imports romance, which imports this)
    nxt = sym["special_next"] - 0x08000000; assert u32(nxt) == 0xFFFFFFFF; struct.pack_into("<I", rom, nxt, husband.SYM["special_sync"] | 1)
    for at, name in ((0xE6B54, "kai_update"), (0xE7154, "popuri_update")):          # in front of whatever is there (husband.py)
        nxt = sym[name.split("_")[0] + "_next"] - 0x08000000
        assert u32(nxt) == 0xFFFFFFFF; struct.pack_into("<I", rom, nxt, u32(at)); struct.pack_into("<I", rom, at, sym[name] | 1)
    for at, old, r, name in ((0x9C6C, "f0b557464e464546", 3, "day_hook"), (0x1C0F8, "f0b5061c0b1c141c", 3, "plot_hook"), (0x3A908, "332d00d90be1a800", 0, "location_hook"),
                             (0x1A068, "814507d900203860", 1, "terrain_hook"),
                             (0x77C58, "296800202860a160", 3, "credits_hook"), (0xDCB8, "00b501780020aa29", 3, "food_name"), (0xDDD4, "00b501780020aa29", 3, "food_text")):
        assert rom[at:at + 8] == bytes.fromhex(old), (hex(at), rom[at:at + 8].hex())
        struct.pack_into("<HHI", rom, at, 0x4800 | r << 8, 0x4700 | r << 3, sym[name] | 1)
    # "is this the farm?": the tools ask with a bl, which only reaches as far as the rest of the function replaced above
    stop = 0x1C100; struct.pack_into("<HHI", rom, stop, 0x4900, 0x4708, sym["farm_hook"] | 1)
    far = lambda a, to: struct.pack("<HH", 0xF000 | (to - a - 4) >> 12 & 0x7FF, 0xF800 | (to - a - 4) >> 1 & 0x7FF)
    asks = [a for a in range(0x1C6EC, 0x1DEB4, 2) if rom[a:a + 4] == far(a, 0xD3910) and rom[a + 4:a + 6] == b"\x02\x28"]
    for a in asks: rom[a:a + 4] = far(a, stop)
    # the fridge screen's comparisons of foods, by way of the rest of the name's old function
    stop = 0xDCC0; struct.pack_into("<HHI", rom, stop, 0x4900, 0x4708, sym["food_kind"] | 1)
    same = [a for a in range(0x88688, 0x89B80, 2) if rom[a:a + 4] == far(a, 0xDCB4)]; assert len(same) == 16
    for a in same: rom[a:a + 4] = far(a, stop)
    stone.hooks(rom, sym, far); fishpond.keep(rom); stone.item(rom, place); rings.hooks(rom, sym, far); rings.art(rom, (ROOT / "roms/mfomt.gba").read_bytes(), place)
    print(f"basement: {len(data) >> 10} KB, {used} tiles, location asked {len(asks)} times")
    return sym
