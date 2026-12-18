"""A stone shed on the farm: smashed rocks go there as chopped wood goes to the woodbin, and come out as an item of their own,
Fine Stone. Put on the field it is a piece of fence that never rots, and Gotz builds with half as many stones as lumber. Pictures: stone_art.py; code: mod/asm/stone.c
and Gotz's side in mod/asm/gotz.s. basement.py calls everything here: both live in the same spare bytes of the save."""
import re, struct
import fishpond
import stone_art as art

STONE, BOULDER, BIG_BOULDER = 1, 3, 6              # stones from a small stone, a boulder, a big one (a stump gives 6 lumber)
FINE_STONE, ARTICLE, FIELD, STONES = 40, 49, 0x9DC, 1008      # scripts see Fine Stone as Stones (49), see stone.c
NAME, TEXT = "Fine Stone", "Fine Stone\r\nUse for construction or\r\nFences. Never crumbles."
BYTES = [(FIELD + 4 * (STONES + k) + 3, 0, 255) for k in (0, 1)]
COUNT = 2
half = lambda lumber: (lumber + 1) // 2

def sources(number, low):
    """The shed's and its sign's scripts, after the woodbin's (156, 160); low: the variable with the count's low byte"""
    head, high = '#include "tools/mary/goodies/lib_fomt.txt"\nscript {0} Stone_{0}\n{{\n', low + 1
    count = f"Func03E({low}) + Func03E({high}) * 256"
    say = lambda key: f"TalkOpen()\nProc024({key})\nTalkClose()\n"
    return [head.format(number) + f"""
    const NAME = "Stone Shed\\x05"
    const EMPTY = "There is no Fine Stone\\r\\nin the Stone Shed.\\x05"
    const FULL = "The Stone Shed is full.\\x05"
    var var_0
    var_0 = {count}
    if Func064()
    {{
        {say("NAME")}
        exit
    }}
    if Func040()
    {{
        if var_0 == 0
        {{
            {say("EMPTY")}
        }}
        else
        {{
            Proc049({FINE_STONE})
            if Func03E({low}) == 0
            {{
                Proc03F({high}, Func03E({high}) - 1)
                Proc03F({low}, 255)
            }}
            else
            {{
                Proc03F({low}, Func03E({low}) - 1)
            }}
        }}
    }}
    else if Func041() == 1 && Func044() == {ARTICLE}
    {{
        if Func042() == 1
        {{
            exit
        }}
        if var_0 >= 999
        {{
            {say("FULL")}
            exit
        }}
        Proc046()
        if Func03E({low}) == 255
        {{
            Proc03F({low}, 0)
            Proc03F({high}, Func03E({high}) + 1)
        }}
        else
        {{
            Proc03F({low}, Func03E({low}) + 1)
        }}
    }}
    else
    {{
        {say("NAME")}
    }}
}}
""", head.format(number + 1) + f"""
    const SIGN = "Pieces of Fine Stone\\r\\n\\x81@\\r\\n\\x81@\\x81@\\x81@\\x81@\\x81@\\x81@\\x81@\\xFF% pieces\\x05"
    TalkOpen()
    Proc03A(0, {count}, 3)
    Proc024(SIGN)
    TalkClose()
}}
"""]

def with_fence(rom, img):
    """A basement room's picture with the fence's tiles: stones can be put in its beds too."""
    a, b = 32 * art.FENCE[0], 32 * art.FENCE[-1] + 32; assert not any(img[a:b])
    return img[:a] + b"".join(art.fence(rom)) + img[b:]

def maps(rom, table, scripts, put, pack):
    """The farm's two maps with the shed and the fish pond's script, into our copy of the map table."""
    for n in (0, 1):
        img, layers, numbers, codes, used = art.farm(rom, n, scripts, scripts + 1)
        at = 40 * n; numbers, codes = fishpond.water(numbers, codes, struct.unpack_from("<H", table, at + 32)[0], scripts + COUNT)
        struct.pack_into("<I", table, at, put(pack(img)))
        for k, l in enumerate(layers): struct.pack_into("<I", table, at + 12 + 4 * k, put(pack(struct.pack(f"<{len(l)}H", *l))))
        struct.pack_into("<2I", table, at + 24, put(struct.pack(f"<{len(codes)}I", *codes)), put(numbers))

def header():
    t = art.FENCE
    return f"#define FINE_PICTURE {PICTURE:#x}\nenum {{ STONE = {STONE}, BOULDER = {BOULDER}, BIG_BOULDER = {BIG_BOULDER} }};\n#define FENCE_TILES {', '.join(hex(art.PALETTE << 12 | n) for n in t)}\n"

HOOKS = [(0xA134, "30b5051c141c8900", "put_hook"), (0xA6F4, "30b5041c0d1cfff7", "place_hook"), (0xA238, "10b5031c0a1c1968", "hammer_hook"), (0xAF5C, "f0b5051c0f1c161c", "picture_hook"),
         (0xA6C8, "00b500680005000f", "can_place_hook"), (0xA4A4, "30b582b0051c0b1c", "pick_hook"),
         (0x9A48, "f0b5061c0d1c281c", "new_farm_hook")]

ARTICLES, SPRING_SUN, GOLDEN_LUMBER, TEXTS = 0xEFED4, 426, 210, 0x087FF000
PICTURE, GOLD_TILES, GOLD_COLOURS = TEXTS + 0x100, 0x66F06C, 0x677110     # for the earnings: the same grey picture, then its colours
def item(rom, place):
    """The unused article 40, The Spring Sun, becomes Fine Stone."""
    place(rom, TEXTS, (NAME + "\0" + TEXT + "\0").encode("latin1"))
    colours = rom[GOLD_COLOURS:GOLD_COLOURS + 32]; assert colours[:4] == bytes.fromhex("e0036c2d")
    place(rom, PICTURE, art.stone(rom[GOLD_TILES:GOLD_TILES + 128], struct.unpack("<16H", colours)) + colours)
    at = ARTICLES + 12 * FINE_STONE; assert struct.unpack_from("<I", rom, at + 4)[0] == SPRING_SUN
    struct.pack_into("<3I", rom, at, TEXTS, SPRING_SUN, TEXTS + len(NAME) + 1)

def icon(pack):
    """Its picture is golden lumber's in grey. pack: animations, frames, objects, tiles, palettes, affine, steps"""
    def frame(anim):
        n, step = struct.unpack("<HH", pack[0][anim]); assert n == 1
        return struct.unpack_from("<H", pack[6][step])[0]
    gold = list(struct.unpack("<8H", pack[1][frame(GOLDEN_LUMBER)])); n, t, colours = gold[2], gold[3], pack[4][gold[5]]
    grey = art.stone(b"".join(pack[3][t:t + n]), struct.unpack("<16H", colours))
    gold[3] = len(pack[3]); pack[1][frame(SPRING_SUN)] = struct.pack("<8H", *gold)
    pack[3] += [grey[k:k + 32] for k in range(0, 32 * n, 32)]

def hooks(rom, sym, far):
    assert rom[0x41470:0x41478] == bytes.fromhex("041c2a1c2432da23"); struct.pack_into("<HHI", rom, 0x41470, 0x4900, 0x4708, sym["article_hook"] | 1)
    for at, old, name in HOOKS:
        assert rom[at:at + 8] == bytes.fromhex(old), (hex(at), rom[at:at + 8].hex()); struct.pack_into("<HHI", rom, at, 0x4B00, 0x4718, sym[name] | 1)
    # what the farmer does with it: puts it down, never throws it away; Stones he may drop. By way of the rest of the function place_hook replaced
    for a, via, name in ((0x2A8CA, 0xA6FC, "as_stone"), (0x2AA38, 0xA704, "kept_in_hand")):
        struct.pack_into("<HHI", rom, via, 0x4900, 0x4708, sym[name] | 1)
        assert rom[a:a + 4] == far(a, 0xDF54); rom[a:a + 4] = far(a, via)
    # the earnings' first page, by the same way
    struct.pack_into("<HHI", rom, 0xA70C, 0x4B00, 0x4718, sym["earnings_hook"] | 1)
    assert rom[0x62E7C:0x62E80] == far(0x62E7C, 0x75E24); rom[0x62E7C:0x62E80] = far(0x62E7C, 0xA70C)
    # rocks on other maps: both kinds (r0) to one place
    assert rom[0x17572:0x17576] == bytes.fromhex("14280fd0") and rom[0x17592:0x1759C] == bytes.fromhex("062000e0092041464860")
    rom[0x17574] -= 2; struct.pack_into("<HHHI", rom, 0x17592, 0x46C0, 0x4B00, 0x4718, sym["rock_hook"] | 1)
    # all four registers of this one are in use: push r4; ldr r4, [pc, #8]; mov ip, r4; pop r4; bx ip; nop; .word
    assert rom[0x9D9B4:0x9D9C4] == bytes.fromhex("70b5051c00264900d000801ac0000918"), rom[0x9D9B4:0x9D9C4].hex()
    struct.pack_into("<6HI", rom, 0x9D9B4, 0xB410, 0x4C02, 0x46A4, 0xBC10, 0x4760, 0x46C0, sym["mine_hook"] | 1)
    # where a storm looks for room: by way of the rest of the function put_hook replaced
    stop = 0xA13C; struct.pack_into("<HHI", rom, stop, 0x4900, 0x4708, sym["storm_hook"] | 1)
    asks = [a for a in range(0x9D00, 0x10E00, 2) if rom[a:a + 4] == far(a, 0xA78C)]; assert len(asks) == 32, len(asks)
    for a in asks: rom[a:a + 4] = far(a, stop)

def price(text, lumber):
    """A project's description: its price in lumber or stones"""
    new, n = re.subn(r"Lumber +\d+ pieces", f"Lumber {lumber} or Fine Stone {half(lumber)}", text); assert n == 1, text
    assert max(map(len, new.replace("\x05\x0c", "\r\n").split("\r\n"))) <= 28, new
    return new
