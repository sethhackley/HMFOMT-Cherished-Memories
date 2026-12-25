#!/usr/bin/env python3
"""Build build/fomt-plus.gba (with --ds: build/fomt-plus-ds.gba, mod/ds added): the matching FoMT ROM plus replacement event scripts.

Scripts in mod/scripts/NNNN_name.mary replace vanilla script NNNN. They are
placed in expanded ROM space (0x800000+), and the script table is repointed.
"""
import hashlib, pathlib, re, resource, struct, subprocess, sys, tempfile
import ds, basement, flashback, girl_text, goddess, husband, puppies, rings, romance, special, stone, title, translate, typos
assert special.KAPPA_ASLEEP == goddess.ASLEEP + 8

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = "--ds" in sys.argv                                         # the DS build: build/fomt-plus-ds.gba
MARY = ROOT / "tools/mary/target/release/mary"
BASE_SHA1 = "a2fc3574f0a65a4fcf7682fb274b9d7eebdef963"
SCRIPT_TABLE, SCRIPT_COUNT = 0xF89D4, 1328
OLD_SIZE, NEW_SIZE = 0x800000, 0x1000000

# Mirror outfits: replacements for the farmer's four blues, dark to light.
# Order must match OUTFITS in gen_scripts.py (outfit 0 is the original blue).
HOOK_BASE, OUTFIT_PALS, MIRROR_LOW = 0x08900000, 0x08910000, 0x08908000
BLUES = {2: "1050b8", 7: "1080e8", 9: "40b8f0", 11: "80d8f8"}
OUTFITS = {
    "Red":    ("981820", "d03030", "f06858", "f8a898"),
    "Green":  ("186830", "289848", "60c868", "a8e8a0"),
    "Yellow": ("a87000", "d8a010", "f0d040", "f8f090"),
    "Purple": ("502888", "7848b8", "a880e0", "d0b8f8"),
    "Orange": ("a84000", "e07010", "f8a040", "f8d090"),
    "Pink":   ("b03070", "e060a0", "f898c8", "f8c8e0"),
    "Black":  ("181820", "383840", "606070", "9898a8"),
    "White":  ("8088a0", "b0b8c8", "d8e0e8", "f8f8f8"),
}

def bgr(h):
    r, g, b = (int(h[i:i + 2], 16) >> 3 for i in (0, 2, 4))
    return r | g << 5 | b << 10

# The girl: More Friends has her in exactly the boy's animation, frame and palette slots. GIRL_PACK is a
# copy of the pack that holds every person, with her in those slots; mod/asm/hooks.s switches packs.
PEOPLE, MFOMT_PEOPLE, MFOMT_SHA1 = 0x58BA28, 0x522C48, "3aa4d46cbbf152e440942acd5f5d37ddc7b05e1d"
GIRL_OUTFITS, GIRL_PACK = 0x08918000, 0x08920000
HEADS, MFOMT_HEADS = 0x7537D0, 0x6F950C  # small icons, with the farmer's head
GIRL_BLUES = {6: 0x5D42, 3: 0x7602, 8: 0x7EE8}  # dark, middle, light
DRESS = 17  # her pack's palette for the wedding dress

def read_pack(rom, at):
    out = []
    for size in (4, 16, 8, 32, 32, 8, 4):  # animations, frames, objects, tiles, palettes, affine, steps
        n = struct.unpack_from("<H", rom, at)[0]
        out.append([bytes(rom[at + 4 + i * size:at + 4 + (i + 1) * size]) for i in range(n)])
        at += 4 + n * size
    return out

def write_pack(rom, at, pack):
    """Writes a sprite pack and a ready-made sprite object {vtable, 7 pointers, 7 counts} for it."""
    blob, ptrs = b"", []
    for part in pack:
        assert len(part) < 65536
        blob += struct.pack("<HH", len(part), 0); ptrs.append(at + len(blob)); blob += b"".join(part)
    sprite = at + len(blob)
    blob += struct.pack("<8I7H", 0x080E79C8, *ptrs, *map(len, pack))
    o = at - 0x08000000
    assert rom[o:o + len(blob)] == b"\xff" * len(blob) and o + len(blob) < 0xC00000
    rom[o:o + len(blob)] = blob
    return sprite, ptrs, at + len(blob)

def add_girl(rom):
    """Writes the girl's pack and outfit palettes; returns the assembler symbols for hooks.s."""
    other = (ROOT / "roms/mfomt.gba").read_bytes()
    if hashlib.sha1(other).hexdigest() != MFOMT_SHA1:
        sys.exit("roms/mfomt.gba is not the expected US version")
    boy, girl = read_pack(rom, PEOPLE), read_pack(other, MFOMT_PEOPLE)
    def used(pack):
        return {struct.unpack("<HH", pack[6][s + k])[0] for a in range(26, 514) for n, s in [struct.unpack("<HH", pack[0][a])] for k in range(n)}
    def shape(pack):
        return [[pack[6][s + k] for k in range(n)] for a in range(26, 514) for n, s in [struct.unpack("<HH", pack[0][a])]]
    frames = used(boy); assert frames == used(girl) and shape(boy) == shape(girl)
    pals = set()
    for f in frames:
        no, o, nt, t, np, p, na, a = struct.unpack("<8H", girl[1][f]); assert na == 0
        boy[1][f] = struct.pack("<8H", no, len(boy[2]), nt, len(boy[3]), np, p, 0, 0)
        boy[2] += girl[2][o:o + no]; boy[3] += girl[3][t:t + nt]; pals |= set(range(p, p + np))
    others = {struct.unpack("<HH", boy[6][s + k])[0] for a in range(len(boy[0])) if not 26 <= a < 514 for n, s in [struct.unpack("<HH", boy[0][a])] for k in range(n)}
    for f in others:  # nobody else may use her palettes
        data = boy[1][f]
        np, p = struct.unpack("<4x4x2H4x", data)
        assert not pals & set(range(p, p + np)) or all(boy[4][i] == girl[4][i] for i in range(p, p + np)), f
    for p in pals: boy[4][p] = girl[4][p]
    # The wedding dress (her animations 126-137, palette 17 alone): More Friends draws her face in its colour 14,
    # which there is the light blue of a dot on the veil, so the bride had a blue face (Seth, 2026-12-23). Her skin
    # colour 14 of her other palettes; the dot becomes skin-coloured too.
    dress = list(struct.unpack("<16H", boy[4][DRESS])); assert dress[14] == 0x730A and DRESS in pals
    dress[14] = struct.unpack("<16H", boy[4][3])[14]; boy[4][DRESS] = struct.pack("<16H", *dress)
    assert len(boy[0]) == romance.FIRST_ANIM
    for a in romance.ANIM_SOURCES:  # the bachelors asleep in bed, only in More Friends
        n, s = struct.unpack("<HH", girl[0][a]); boy[0].append(struct.pack("<HH", n, len(boy[6])))
        for k in range(n):
            f, rest = struct.unpack("<HH", girl[6][s + k]); boy[6].append(struct.pack("<HH", len(boy[1]), rest))
            no, o, nt, t, np, p, na, af = struct.unpack("<8H", girl[1][f]); assert na == 0
            boy[1].append(struct.pack("<8H", no, len(boy[2]), nt, len(boy[3]), np, len(boy[4]), 0, 0))
            boy[2] += girl[2][o:o + no]; boy[3] += girl[3][t:t + nt]; boy[4] += girl[4][p:p + np]
    sprite, ptrs, end = write_pack(rom, GIRL_PACK, boy)
    heads = read_pack(other, MFOMT_HEADS)
    assert all(a == b for k, (a, b) in enumerate(zip(read_pack(rom, HEADS), heads)) if k not in (3, 4))
    head, _, end = write_pack(rom, (end + 3) & ~3, heads)
    changed = 0
    for n, colors in enumerate(OUTFITS.values()):
        block = list(boy[4][3:3 + 0xEE0 // 32])
        for i, data in enumerate(block):
            pal = list(struct.unpack("<16H", data))
            if all(pal[k] == v for k, v in GIRL_BLUES.items()) and 3 + i != DRESS:  # not the wedding dress
                for k, c in zip(GIRL_BLUES, colors): pal[k] = bgr(c)
                block[i] = struct.pack("<16H", *pal); changed += 1
        at = GIRL_OUTFITS - 0x08000000 + n * 0xEE0
        rom[at:at + 0xEE0] = b"".join(block)
    print(f"girl: {len(frames)} frames, {end - GIRL_PACK >> 10} KB, {changed // len(OUTFITS)} palettes per outfit")
    return [f"--defsym=GIRL_OUTFITS={GIRL_OUTFITS}", f"--defsym=GIRL_PALS={ptrs[4] + 3 * 32}", f"--defsym=GIRL_SPRITE={sprite}", f"--defsym=GIRL_HEADS={head}"]

def add_mirror_outfits(rom, girl):
    start, size = 0x661E20, 0xEE0
    for n, colors in enumerate(OUTFITS.values()):
        block = bytearray(rom[start:start + size]); changed = 0
        for o in range(0, size, 0x20):
            pal = list(struct.unpack_from("<16H", block, o))
            if all(pal[i] == bgr(c) for i, c in BLUES.items()):
                for i, c in zip(BLUES, colors): pal[i] = bgr(c)
                struct.pack_into("<16H", block, o, *pal); changed += 1
        assert changed == 23, changed
        at = OUTFIT_PALS - 0x08000000 + n * size
        rom[at:at + size] = block
    # 3x1 strip of wall that runs script 350, placed just below the mirror
    at = MIRROR_LOW - 0x08000000
    rom[at:at + 0x20] = struct.pack("<BBHIIIII", 3, 1, 0, 0, 0, 0, MIRROR_LOW + 0x18, MIRROR_LOW + 0x1C) + struct.pack("<II", 350 << 17 | 1, 0)
    tool = ["distrobox", "enter", "fomt-dev", "--"]
    d = ROOT / "build/obj"; d.mkdir(exist_ok=True); (d / "goddess_bed.bin").write_bytes(goddess.bed()); (d / "kappa_bed.bin").write_bytes(special.bed())
    run = lambda *a: subprocess.run([*tool, *map(str, a)], check=True, capture_output=True, text=True).stdout
    run("arm-none-eabi-as", "-mcpu=arm7tdmi", *girl, f"--defsym=OUTFIT_PALS={OUTFIT_PALS}", f"--defsym=MIRROR_LOW={MIRROR_LOW}", f"--defsym=BED_ANIM={goddess.ASLEEP}", f"-I{d}", ROOT / "mod/asm/hooks.s", "-o", d / "hooks.o")
    run("arm-none-eabi-ld", f"-Ttext={HOOK_BASE:#x}", "-e", "0", d / "hooks.o", "-o", d / "hooks.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", d / "hooks.elf", d / "hooks.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "hooks.elf").splitlines()}
    code = (d / "hooks.bin").read_bytes(); assert HOOK_BASE + len(code) <= BEACH_BASE
    rom[HOOK_BASE - 0x08000000:HOOK_BASE - 0x08000000 + len(code)] = code
    # ldr r3, [pc]; bx r3 -- r3 is free here
    assert rom[0x5E790:0x5E798] == bytes.fromhex("f0b54f464646c0b4")
    rom[0x5E790:0x5E798] = bytes.fromhex("004b1847") + struct.pack("<I", sym["frame_data_hook"] | 1)
    assert rom[0x5E760:0x5E768] == bytes.fromhex("10b5041c0b1c188c")
    rom[0x5E760:0x5E768] = bytes.fromhex("004b1847") + struct.pack("<I", sym["anim_data_hook"] | 1)
    assert rom[0x3EEEC:0x3EEF4] == bytes.fromhex("f0b5474680b485b0")
    rom[0x3EEEC:0x3EEF4] = bytes.fromhex("004b1847") + struct.pack("<I", sym["load_hook"] | 1)
    # ldr r1, [pc]; bx r1
    assert rom[0xA6660:0xA6668] == bytes.fromhex("f0b557464e464546")
    rom[0xA6660:0xA6668] = bytes.fromhex("00490847") + struct.pack("<I", sym["map_hook"] | 1)
    # bx pc; nop; (ARM) ldr pc, [pc, #-4] -- no free low register, so go through an ARM veneer
    assert rom[0xA5BD8:0xA5BE4] == bytes.fromhex("f0b557464e464546e0b487b0")
    rom[0xA5BD8:0xA5BE4] = bytes.fromhex("7847c046") + struct.pack("<II", 0xE51FF004, sym["furniture_veneer"])

# Kai and Popuri in the beach house: new schedules appended after the vanilla ones (mod/asm/beach.s)
BEACH_BASE = 0x08904000

def check_routes(text):
    """Each step of a walk must take at least a minute (0 freezes the walker while the player watches), at a normal pace,
    and the next thing on the schedule must come when the walk ends."""
    routes = {}
    for name, steps, count, x, y in re.findall(r"walk_(\w+): \.hword (.*)\n\w+: \.word .*\n\s*\.hword (\d+), (\d+), (\d+),", text):
        v = [int(t) for t in steps.split(",")]; at, then = [int(x), int(y)], 0; assert len(v) == 4 * int(count), name
        for i in range(0, len(v), 4):
            t, to, axis = v[i:i + 3]; assert t > then, f"{name}: a step of {t - then} minutes"
            far = abs(to - at[axis]); assert abs(far / 24 - (t - then)) <= 1, f"{name}: {far} pixels in {t - then} minutes"
            at[axis], then = to, t
        routes[name] = then
    plan = [(int(h) * 60 + int(m), what) for h, m, what in re.findall(r"at (\d+), (\d+), (\w+)", text)]
    for (t, what), (after, _) in zip(plan, plan[1:]):
        if what in routes: assert after == t + routes[what], f"{what} takes {routes[what]} minutes, not {after - t}"
    assert len(routes) == 8, len(routes)

def add_beach_house(rom):
    check_routes((ROOT / "mod/asm/beach.s").read_text())
    d = ROOT / "build/obj"; d.mkdir(exist_ok=True)
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    run("arm-none-eabi-as", "-mcpu=arm7tdmi", ROOT / "mod/asm/beach.s", "-o", d / "beach.o")
    run("arm-none-eabi-ld", f"-Ttext={BEACH_BASE:#x}", "-e", "0", d / "beach.o", "-o", d / "beach.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", d / "beach.elf", d / "beach.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "beach.elf").splitlines()}
    code = (d / "beach.bin").read_bytes(); at = BEACH_BASE - 0x08000000
    assert rom[at:at + len(code)] == b"\xff" * len(code)
    rom[at:at + len(code)] = code
    for info, old, count, extra, sel, table in ((0xF6FF8, 0x0803EB41, 5, 4, "kai_select", "kai_table"),
                                                (0xF1FC0, 0x0803DA7D, 24, 3, "popuri_select", "popuri_table")):
        was = struct.unpack_from("<III", rom, info); assert was[:2] == (old, count)
        src, dst = was[2] - 0x08000000, sym[table] - 0x08000000
        rom[dst:dst + 4 * count] = rom[src:src + 4 * count]
        struct.pack_into("<III", rom, info, sym[sel] | 1, count + extra, sym[table])

# The beach house in Gotz's project list, and the three days he needs for it (mod/asm/gotz.s)
GOTZ_BASE, GOTZ_TEXTS = 0x08905000, 0x0890A000

def add_gotz_project(rom, cellar):
    d = ROOT / "build/obj"; d.mkdir(exist_ok=True)
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    u32 = lambda a: struct.unpack_from("<I", rom, a)[0]
    def bl(a):  # target of a Thumb bl
        hi, lo = struct.unpack_from("<HH", rom, a); assert hi >> 11 == 0x1E and lo >> 11 == 0x1F
        off = (hi & 0x7FF) << 12 | (lo & 0x7FF) << 1
        return 0x08000000 + a + 4 + off - (off >> 22 << 23)
    run("arm-none-eabi-as", "-mcpu=arm7tdmi", f"--defsym=GET_HOUSE_LEVEL={bl(0x83DF4) | 1:#x}",
        f"--defsym=GET_LOCATION={bl(0x9EC52) | 1:#x}", f"-I{d}",
        *(f"--defsym={n.upper()}={cellar[n] | 1:#x}" for n in ("can_build", "is_house_big", "finish", "pay_question", "pay_menu", "pay_answer", "pay")), ROOT / "mod/asm/gotz.s", "-o", d / "gotz.o")
    run("arm-none-eabi-ld", f"-Ttext={GOTZ_BASE:#x}", "-e", "0", d / "gotz.o", "-o", d / "gotz.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", d / "gotz.elf", d / "gotz.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "gotz.elf").splitlines()}
    code = (d / "gotz.bin").read_bytes(); at = GOTZ_BASE - 0x08000000
    assert rom[at:at + len(code)] == b"\xff" * len(code)
    rom[at:at + len(code)] = code
    off = lambda name: sym[name] - 0x08000000
    # tables: copy the vanilla entries in front of ours, then point the game at the copy
    def move(name, size, pointers):
        for p in pointers:
            assert u32(p) == u32(pointers[0]), hex(p)
        src = u32(pointers[0]) - 0x08000000
        rom[off(name):off(name) + size] = rom[src:src + size]
        for p in pointers:
            struct.pack_into("<I", rom, p, sym[name])
    move("project_table", 20 * 20, (0x83F70, 0x84154, 0x84314, 0x8458C, 0x84E74, 0x84F9C, 0x852F8, 0x8541C))
    t = off("project_table"); rom[t + 21 * 20:t + 25 * 20] = rom[off("cellar_item"):off("cellar_item") + 4 * 20]
    rom[t + 20 * 20:t + 21 * 20] = rom[t + 2 * 20:t + 3 * 20]
    rom[t + 2 * 20:t + 3 * 20] = rom[off("beach_item"):off("beach_item") + 20]
    move("confirm_table", 11 * 4, (0x84590,))
    move("describe_table", 20 * 4, (0x84158,))
    move("finish_table", 14 * 4, (0x11220,))
    move("work_table", 14 * 4, (0x3ED2C,)); struct.pack_into("<I", rom, off("work_table") + 4 * 15, u32(off("work_table") + 4))     # as for the house
    assert u32(0xF7B44) == 15
    move("gotz_table", 15 * 4, (0xF7B48,)); struct.pack_into("<I", rom, 0xF7B44, 16)
    # table limits, and the first extension's new item number
    for a, old, new in ((0x84578, "0a2b", "182b"), (0x8413E, "132d", "182d"), (0x111F0, "0d28", "0f28"),
                        (0x3ED1A, "0d28", "0f28"), (0x83CFE, "0220", "1420")):
        assert rom[a:a + 2] == bytes.fromhex(old), (hex(a), rom[a:a + 2].hex()); rom[a:a + 2] = bytes.fromhex(new)
    # map overlays by map number: 8 = the beach
    assert u32(0xA685C + 4 * 8) == 0x080A6954
    struct.pack_into("<I", rom, 0xA685C + 4 * 8, sym["beach_case"])
    # ldr rN, [pc]; bx rN; .word hook
    for a, old, r, name in ((0x83DEC, "b868fa235b00c018", 3, "list_hook"), (0x83FF4, "d900c9188904f869", 2, "name_hook"), (0x8426C, "5746fd0055446c01", 1, "draw_name_hook"),
                            (0x851B8, "bf00c01900680728", 1, "verb_hook"), (0x9EC48, "10b582b0041c6846", 1, "site_hook"),
                            (0x36AB4, "30b5041c0549064d", 1, "tools_hook"),
                            (0x8494C, "081c143085f7d2f8", 3, "question_a"), (0x84E80, "081c143084f738fe", 3, "question_b"), (0x8534C, "084a002000900190", 3, "menu_b_hook"),
                            (0x8522C, "8246012802d00228", 3, "answer_a_hook"), (0x85390, "012802d002284dd0", 3, "answer_b_hook"),
                            (0x8527C, "1430a16884f794fc", 3, "pay_a_hook"), (0x853DC, "1430a16884f7e4fb", 3, "pay_b_hook")):
        assert a % 4 == 0 and rom[a:a + 8] == bytes.fromhex(old), (hex(a), rom[a:a + 8].hex())
        struct.pack_into("<HHI", rom, a, 0x4800 | r << 8, 0x4700 | r << 3, sym[name] | 1)

    # the projects' descriptions name both prices
    texts = bytearray()
    for i in range(2, 25):
        _, _, lumber, _, p = struct.unpack_from("<5I", rom, t + 20 * i)
        if lumber:
            p -= 0x08000000; text = bytes(rom[p:rom.index(0, p)]).decode("latin1")
            struct.pack_into("<I", rom, t + 20 * i + 16, GOTZ_TEXTS + len(texts)); texts += stone.price(text, lumber).encode("latin1") + b"\0"
    place(rom, GOTZ_TEXTS, texts)

# The boy or girl page in front of the naming pages: mod/asm/gender.c
GENDER_BASE = 0x08906000

# The girl's flashback (mod/flashback.py). Words are copied to unused IWRAM for the farmer in play:
# (code words that point at the original, room, boy, girl)
FLASH_DATA, FLASH_WORDS_RAM = 0x08BE0000, 0x03000D00
FLASH_WORDS = [
    ((0x5F9F4, 0x5FA30, 0x5FA54, 0x5FB14, 0x5FB50), 8, "Girl", "Boy"),
    ((0x5F840,), 160, "\x0cHey, young man. \r\nWhy are you crying?\r\nDid you get lost?\x05\r\nWhat's this? Is that your\r\nphone number on your bag?\x05\r\nLet's call your parents.\x05",
                      "\x0cHey, young lady. \r\nWhy are you crying?\r\nDid you get lost?\x05\r\nWhat's this? Is that your\r\nphone number on your bag?\x05\r\nLet's call your parents.\x05"),
    ((0x5F86C,), 64, "\x0cThank you so much for \r\nhelping us find our son!\x05", "\x0cThank you so much for \r\nhelping us find our\r\ndaughter!\x05"),
    ((0x5F8A8,), 96, "\x0cWe live in the city, but we\r\nwanted to show our son the\r\ncountry on this trip.\x05",
                     "\x0cWe live in the city, but we\r\nwanted to show our daughter\r\nthe country on this trip.\x05"),
]

def add_flashback(rom):
    """Writes the girl's flashback; returns compiler flags for gender.c."""
    tiles, maps = flashback.build(rom, read_pack(rom, PEOPLE))
    words, ram = [b"", b""], FLASH_WORDS_RAM
    for refs, room, *texts in FLASH_WORDS:
        for a in refs:
            p = struct.unpack_from("<I", rom, a)[0] - 0x08000000
            assert rom[p:rom.index(0, p)] == texts[0].encode(), hex(a)
            struct.pack_into("<I", rom, a, ram)
        for k in (0, 1):
            assert len(texts[k]) < room; words[k] += texts[k].encode().ljust(room, b"\0")
        ram += room
    flags, at = [f"-DFLASH_WORDS_RAM={FLASH_WORDS_RAM:#x}", f"-DFLASH_WORDS_SIZE={len(words[0])}", f"-DFLASH_TILES_SIZE={len(tiles)}"], FLASH_DATA
    for name, data in (("TILES", tiles), ("MAPS", b"".join(maps)), ("WORDS", words[0] + words[1])):
        o = at - 0x08000000
        assert rom[o:o + len(data)] == b"\xff" * len(data) and len(data) % 4 == 0
        rom[o:o + len(data)] = data
        flags.append(f"-DFLASH_{name}={at:#x}"); at += len(data)
    return flags

# The girl's dialogue (mod/girl_text.py), and lines outside the scripts that map_hook copies to unused IWRAM:
# (code words that point at the original, boy, girl). The girl's are More Friends' own.
GIRL_SCRIPTS, FARMER_WORDS, FARMER_WORDS_RAM = 0x08AA0000, 0x08A9F000, 0x03000E80
FARMER_LINES = [
    ((0x83520,), "A man doesn't change\r\nhis mind, you know.\x05", "A woman doesn't change\r\nher mind, you know.\x05"),
    ((0x91EFC, 0x92480), "A real man doesn't change\r\nhis mind, you know.\x05", "A real woman doesn't change\r\nher mind, you know.\x05"),
]

def add_girl_text(rom):
    """Writes the girl's dialogue; returns assembler symbols for hooks.s."""
    words = [b"", b""]
    for refs, *texts in FARMER_LINES:
        for a in refs:
            p = struct.unpack_from("<I", rom, a)[0] - 0x08000000
            assert rom[p:rom.index(0, p)] == texts[0].encode(), hex(a)
            struct.pack_into("<I", rom, a, FARMER_WORDS_RAM + len(words[0]))
        for k in (0, 1):
            assert len(texts[k]) < 64; words[k] += texts[k].encode().ljust(64, b"\0")
    vanilla = (ROOT / "fomt/fomt.gba").read_bytes()
    hers, new = romance.scripts((ROOT / "roms/mfomt.gba").read_bytes())
    for at, data in ((FARMER_WORDS, words[0] + words[1]), (GIRL_SCRIPTS, girl_text.build(vanilla, rom, SCRIPT_TABLE, GIRL_SCRIPTS - 0x08000000, hers, romance.in_laws()))):
        o = at - 0x08000000
        assert rom[o:o + len(data)] == b"\xff" * len(data) and o + len(data) < 0xC00000
        rom[o:o + len(data)] = data
    add_romance(rom, GIRL_SCRIPTS + len(data), new)
    print(f"girl's dialogue: {len(girl_text.LINES)} lines, {len(data) >> 10} KB")
    return [f"--defsym=GIRL_SCRIPTS={GIRL_SCRIPTS}", f"--defsym=FARMER_WORDS={FARMER_WORDS}", f"--defsym=FARMER_WORDS_RAM={FARMER_WORDS_RAM}", f"--defsym=FARMER_WORDS_SIZE={len(words[0])}"]

# The girl's romance (mod/romance.py, mod/asm/romance.s): the longer script table, and hooks in the engine
ROMANCE_BASE, NEW_TABLE = 0x08A9F400, 0x08BF0000
TABLE_REFS = (0x3F89C, 0xDFD20, 0xE0534)

def add_romance(rom, at, new):
    table = rom[SCRIPT_TABLE:SCRIPT_TABLE + 4 * romance.FIRST_NEW]
    for data in new:
        if isinstance(data, int): table += table[4 * data:4 * data + 4]; continue       # the same script under another number
        at = (at + 3) & ~3; table += struct.pack("<I", at); place(rom, at, data); at += len(data)
    table = bytearray(table); assert len(table) == 4 * romance.COUNT
    for sid, here in [*romance.STAND_INS.items(), *((s, h) for s, (h, _) in romance.TALKS.items())]: table[4 * sid:4 * sid + 4] = table[4 * here:4 * here + 4]
    assert at <= FLASH_DATA; place(rom, NEW_TABLE, table)
    for a in TABLE_REFS:
        assert struct.unpack_from("<I", rom, a)[0] == 0x08000000 + SCRIPT_TABLE; struct.pack_into("<I", rom, a, NEW_TABLE)
    d = ROOT / "build/obj"
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    flags = romance.flag_table(); (d / "flags.bin").write_bytes(flags)
    run("arm-none-eabi-as", "-mcpu=arm7tdmi", f"--defsym=EXTRA_FLAGS={ROMANCE_BASE}", f"--defsym=KAPPA_WEDDING={romance.FLAG[379]}", ROOT / "mod/asm/romance.s", "-o", d / "romance.o")
    base = ROMANCE_BASE + len(flags)
    run("arm-none-eabi-ld", f"-Ttext={base:#x}", "-e", "0", d / "romance.o", "-o", d / "romance.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", d / "romance.elf", d / "romance.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "romance.elf").splitlines()}
    code = (d / "romance.bin").read_bytes(); assert base + len(code) <= GIRL_SCRIPTS
    place(rom, ROMANCE_BASE, flags + code)
    for a, old, name in ((0xA0878, "00b5021cc81e1c28", "love_hook"), (0xA041C, "10b5041c9830fef7", "engaged_hook"), (0xA0490, "10b5041c9830fef7", "spouse_hook"),
                         (0x4590C, "30b5454620b483b0", "get_flag_hook"), (0x48FFC, "f0b54f464646c0b4", "set_flag_hook")):
        assert a % 4 == 0 and rom[a:a + 8] == bytes.fromhex(old), (hex(a), rom[a:a + 8].hex())
        struct.pack_into("<HHI", rom, a, 0x4B00, 0x4718, sym[name] | 1)  # ldr r3, [pc]; bx r3

# heart events and weddings of the bachelorettes
LADIES = {16, 20, 24, 29, 34, 36, 37, 38, 39, 44, 46, 49, 51, 52, 55, 57, 59, 61, 62, 64, 66, 69, 72, 76, 78}

def check_scripts(rom):
    """The processor misreads the tables of a script whose chunks are not word-aligned."""
    heads = [struct.unpack_from("<I", rom, NEW_TABLE - 0x08000000 + 4 * i)[0] for i in range(romance.COUNT)]
    at = GIRL_SCRIPTS - 0x08000000
    while struct.unpack_from("<I", rom, at)[0]: heads.append(struct.unpack_from("<I", rom, at + 4)[0]); at += 8
    for p in heads:
        p -= 0x08000000; q = p + 12
        if rom[p:p + 4] != b"RIFF": continue
        for name, d in girl_text.chunks(rom, p):
            assert name == b"CODE" or (q + 8) % 4 == 0, (hex(p), name)
            q += 8 + len(d)
    # what she runs must start each of her new scenes, and none of the ladies' events or weddings
    swap, at, started = {}, GIRL_SCRIPTS - 0x08000000, {}
    while struct.unpack_from("<I", rom, at)[0]: swap.update([struct.unpack_from("<II", rom, at)]); at += 8
    for i in range(romance.COUNT):
        p = struct.unpack_from("<I", rom, NEW_TABLE - 0x08000000 + 4 * i)[0]; p = swap.get(p, p) - 0x08000000
        if i in LADIES or rom[p:p + 4] != b"RIFF": continue
        code = dict(girl_text.chunks(rom, p))[b"CODE"][4:]; pc, last = 0, None
        while pc < len(code):
            op = code[pc]; size = translate.SIZE.get(op, 0); arg = int.from_bytes(code[pc + 1:pc + 1 + size], "little")
            if op == 0x21 and arg in (0x37, 0x89): started.setdefault(last, []).append(i)    # start / plan a script
            last = arg if op in (0x17, 0x22, 0x23) else None; pc += 1 + size
    for here in [*romance.STAND_INS.values(), *(h for h, _ in romance.TALKS.values())]: started[here] = [0]                                 # under the number of the original too
    started |= {romance.BASEMENT + i: [0] for i in range(basement.COUNT)}                                          # by the basement's floor and stands
    started[romance.PET] = started[romance.GODDESS] = [0]                                                           # by husband.c
    started[romance.SCRIPT[857]] = started[romance.SCRIPT[1075]] = started[romance.KAPPA_TALK] = [0]                # special.c: the feather at the lake, their talk
    bad = {i: started[i] for i in LADIES if i in started}; assert not bad, bad
    lost = {i for i in range(romance.FIRST_NEW, romance.COUNT) if i not in started}
    assert lost <= {romance.SCRIPT[45], romance.SCRIPT[51]}, lost                             # not used in More Friends either
    check_endings(rom, swap)
    print(f"{len(heads)} scripts checked")

def check_endings(rom, swap):
    """A scene can run until she leaves (Proc0F2) with its flag at 1; every way out must set it to 2 and release
    everyone (Proc0F3), or the game stays stuck. Each way out that ends one in More Friends must do so in her game."""
    def ends(data, table, count, names, swap):
        opened, closed = set(), set(); cmd = {v[0] if isinstance(v, tuple) else v: k for k, v in names.items()}
        for i in range(count):
            p = struct.unpack_from("<I", data, table + 4 * i)[0]; p = swap.get(p, p) - 0x08000000
            if not 0 <= p < len(data) - 4 or data[p:p + 4] != b"RIFF": continue
            code = dict(girl_text.chunks(data, p))[b"CODE"][4:]; pc, args, sets, calls = 0, [], [], set()
            while pc < len(code):
                op = code[pc]; size = translate.SIZE.get(op, 0); arg = int.from_bytes(code[pc + 1:pc + 1 + size], "little")
                if op in (0x17, 0x22, 0x23): args.append(arg)
                else:
                    if op == 0x21:
                        calls.add(arg)
                        if arg == cmd["Proc03F"] and len(args) > 1: sets.append(args[-2:])
                    args = []
                pc += 1 + size
            if cmd["Proc0F2"] in calls: opened |= {(i, f) for f, v in sets if v == 1}
            if cmd["Proc0F3"] in calls: closed |= {(i, f) for f, v in sets if v == 2}
        return opened, closed
    other = (ROOT / "roms/mfomt.gba").read_bytes()
    opened, closed = ends(other, translate.MF_TABLE, romance.MF_SCRIPTS, translate.MF, {})
    _, hers = ends(rom, NEW_TABLE - 0x08000000, romance.COUNT, {v: k for k, v in translate.FO.items()}, swap)
    scenes = {f for i, f in opened if i in romance.NEW}
    bad = {(romance.SCRIPT.get(i), romance.FLAG[f]) for i, f in closed if f in scenes} - hers
    assert not bad, f"ways out that leave a scene running (script, flag): {bad}"

def place(rom, at, data):
    o = at - 0x08000000
    assert rom[o:o + len(data)] == b"\xff" * len(data) and o + len(data) < 0xC00000, hex(at)
    rom[o:o + len(data)] = data

def add_gender_page(rom):
    d = ROOT / "build/obj"
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-nostdlib", "-fno-toplevel-reorder",
        f"-DGIRL_PACK={GIRL_PACK:#x}", *add_flashback(rom), f"-Wl,-Ttext={GENDER_BASE:#x},-e,0,--build-id=none", ROOT / "mod/asm/gender.c", "-lgcc", "-o", d / "gender.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "gender.elf", d / "gender.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "gender.elf").splitlines()}
    code = (d / "gender.bin").read_bytes(); at = GENDER_BASE - 0x08000000
    assert at + len(code) <= MIRROR_LOW - 0x08000000 and rom[at:at + len(code)] == b"\xff" * len(code), len(code)
    rom[at:at + len(code)] = code
    assert rom[0x4CB4:0x4CBA] == bytes.fromhex("301c8c495246")
    struct.pack_into("<HHI", rom, 0x4CB4, 0x4B00, 0x4718, sym["gender_hook"] | 1)  # ldr r3, [pc]; bx r3
    assert rom[0x5174:0x5176] == rom[0x517A:0x517C] == bytes.fromhex("301c")
    struct.pack_into("<HHI", rom, 0x5174, 0x4B00, 0x4718, sym["summary_hook"] | 1)
    assert rom[0x5FC98:0x5FCA0] == bytes.fromhex("01b070bc01bc0047")
    struct.pack_into("<HHI", rom, 0x5FC98, 0x4B00, 0x4718, sym["flashback_hook"] | 1)

# The A Wonderful Life farmer is Connor, married to Muffy
TEXT = {
    0xFD38C: ("Mother's Hill\r\nThe Harvest Goddess is said\r\nto live in the spring.", "Mother's Hill\r\nThe Harvest Goddess's\r\nspring is here."),
    0x111478: ("Introducing <cp>", "Introducing Connor"),
    0x111490: ("He lives with his wife and", "He lives with Muffy and"),
    0x111494: ("3 sons.", "their 3 sons."),
    0x10E6F0: ("<cp>.", "Connor."),
    0x10E6FC: ("<cp>'s father. ", "Connor's father."),
    0x1105D4: ("She is popular, but ", "She married Connor, the"),
    0x1105D8: ("actually lonely. She's ", "farmer who works with"),
    0x1105DC: ("looking for a friend she ", "Takakura. They have"),
    0x1105E0: ("can open up to. ", "three sons."),
    # speaker labels: the translation calls Van "Lou" and Ruby "Lu"
    0x104360: ("Lou", "Van"),
    0x104368: ("Lu", "Ruby"),
}

# Van (Wednesday) and Ruby (Thursday) visit the Inn from Year 2, without the GameCube link.
# offset -> (expected original, new bytes)
VISITORS = {
    # Schedule selectors: "met flag == 2" becomes "year >= 2"; Ruby moves from Sunday to Thursday.
    #   nop; nop; ldrb r0, [r4, #0x10]; nop; nop; cmp r0, #2; blo fail; cmp r1, #weekday
    0x3EA70: ("05482418 20784006 800f0228 06d10329", "c046c046 207cc046 c0460228 06d30329"),
    0x3E420: ("05482418 2078c006 800f0228 06d10029", "c046c046 207cc046 c0460228 06d30429"),
    # func_080A6660 puts Van's stall in the Inn hallway: same change (ldrb r0, [r1, #0x10])
    0xA69FC: ("00784006800f022821d1", "087cc046c046022821d3"),
    # Script 358 (leaving the farmhouse): "link letter read" becomes "year > 1" for both introductions
    0x2E087F: ("22ff01", "220000"), 0x2E088A: ("1b", "1e"),
    0x2E0920: ("220002", "220000"), 0x2E092B: ("1b", "1e"), 0x2E093F: ("2300", "2304"),
    # func_0809EEA4: all ten of Van's rare items are unlocked (cmp r1, r3 -> cmp r1, #10)
    0x9EEAC: ("9942", "0a29"),
    # The TV (script 356) at 4:44, AM or PM: the English version lost the call of script 1032 and showed an empty box for ever
    # ... and a minute lasts less than half a second outdoors, so it runs whenever the clock shows 4:40:
    #   push 44; cmp; beq; push 0; jmp; push 1  ->  nops; push 10; div; push 4; sub; not
    0x2DE2A9: ("232c121b4c0000002300184e0000002301", "00" * 10 + "230a0a23040811"),
    0x2DE2C0: ("231021fc00000018f6030000", "220804213700000020000000"),
}

def deep():
    """The compiler needs more stack for the longest chains of conditions."""
    top = resource.getrlimit(resource.RLIMIT_STACK)[1]; resource.setrlimit(resource.RLIMIT_STACK, (512 << 20 if top < 0 else min(512 << 20, top), top))

def main():
    rom = bytearray((ROOT / "fomt/fomt.gba").read_bytes())
    if hashlib.sha1(rom).hexdigest() != BASE_SHA1:
        sys.exit("fomt/fomt.gba is not the matching build; run make compare first")
    rom += b"\xff" * (NEW_SIZE - OLD_SIZE)
    if DS: rom += b"\xff" * NEW_SIZE                               # the DS build: 32 MB, the GBA's most (the valley's maps)
    cursor = OLD_SIZE
    subprocess.run([sys.executable, str(ROOT / "mod/gen_scripts.py")], check=True)
    for src in sorted([*(ROOT / "mod/scripts").glob("*.mary"), *(ROOT / "mod/gen").glob("*.mary")], key=lambda p: p.name):
        sid = int(src.name[:4])
        if not 1 <= sid <= SCRIPT_COUNT:
            sys.exit(f"{src.name}: bad script id")
        text = subprocess.run(["cpp", "-P", "-I", str(ROOT), str(src)],
                              check=True, capture_output=True).stdout
        with tempfile.TemporaryDirectory() as tmp:
            inp, out = pathlib.Path(tmp, "in.mary"), pathlib.Path(tmp, "out.bin")
            inp.write_bytes(text)
            subprocess.run([str(MARY), "compile", str(inp), "-o", str(out), "--binary"], check=True, preexec_fn=deep)
            data = out.read_bytes()
        if data[:4] != b"RIFF" or data[8:12] != b"SCR ":
            sys.exit(f"{src.name}: compiler did not produce a script")
        rom[cursor:cursor + len(data)] = data
        struct.pack_into("<I", rom, SCRIPT_TABLE + sid * 4, 0x08000000 + cursor)
        print(f"script {sid}: {len(data)} bytes at 0x{0x08000000 + cursor:08X}")
        cursor = (cursor + len(data) + 3) & ~3
    # Spelling (typos.py): the scripts with corrected lines move to the new space
    places = [q - 0x08000000 for q in struct.unpack_from(f"<{SCRIPT_COUNT}I", rom, SCRIPT_TABLE)]
    for sid in range(1, SCRIPT_COUNT):
        p = struct.unpack_from("<I", rom, SCRIPT_TABLE + sid * 4)[0] - 0x08000000
        if not 0 < p < len(rom) or rom[p:p + 4] != b"RIFF": continue
        parts = girl_text.chunks(rom, p); before = [d for _, d in parts]; typos.fix("fomt", sid, parts); parts = goddess.raw(sid, parts); parts = rings.raw(sid, parts, romance.compile_text, romance.RINGS)
        if [d for _, d in parts] == before: continue
        data = translate.pack(parts)
        if len(data) <= struct.unpack_from("<I", rom, p + 4)[0] and places.count(p) == 1: rom[p:p + len(data)] = data; continue     # no longer than it was
        rom[cursor:cursor + len(data)] = data
        struct.pack_into("<I", rom, SCRIPT_TABLE + sid * 4, 0x08000000 + cursor); cursor = (cursor + len(data) + 3) & ~3
    print(f"corrected scripts end at {0x08000000 + cursor:#x}"); assert 0x08000000 + cursor <= HOOK_BASE - 0x8000, hex(cursor)
    for m in list(re.finditer(rb"(?<=[\0\x99 ])Broach(?=[\0\r]|es made)", rom)): rom[m.start():m.end()] = b"Brooch"    # item name, hints, TV
    # func_0807A2AC hides resident book sections until the GameCube link reports
    # enough friendship. Only those books call it: make it always return 0.
    assert rom[0x7A2AC:0x7A2B0] == bytes.fromhex("70b5041c")
    rom[0x7A2AC:0x7A2B0] = bytes.fromhex("00207047")  # movs r0, #0; bx lr
    # Text lines reached through a pointer: pointer offset -> (expected original, new text)
    for off, (old, new) in TEXT.items():
        p = struct.unpack_from("<I", rom, off)[0] - 0x08000000
        assert rom[p:rom.index(0, p)] == old.encode(), hex(off)
        assert max(map(len, new.split("\r\n"))) <= 28, new
        rom[cursor:cursor + len(new) + 1] = new.encode() + b"\0"
        struct.pack_into("<I", rom, off, 0x08000000 + cursor)
        cursor = (cursor + len(new) + 4) & ~3
    for off, (old, new) in VISITORS.items():
        old, new = bytes.fromhex(old), bytes.fromhex(new)
        assert len(old) == len(new) and rom[off:off + len(old)] == old, (hex(off), rom[off:off + len(old)].hex())
        rom[off:off + len(new)] = new
    # Barley's visits about the dog (puppies.py) start from the boy's 358; hers gets them in romance.py
    p = struct.unpack_from("<I", rom, SCRIPT_TABLE + 358 * 4)[0] - 0x08000000
    data = translate.pack(puppies.start(girl_text.chunks(rom, p), romance.PUPPIES))
    rom[cursor:cursor + len(data)] = data; struct.pack_into("<I", rom, SCRIPT_TABLE + 358 * 4, 0x08000000 + cursor)
    cursor = (cursor + len(data) + 3) & ~3; assert 0x08000000 + cursor <= HOOK_BASE - 0x8000
    girl = add_girl(rom)
    title.add(rom, int(next(s for s in girl if "GIRL_SPRITE" in s).split("=")[-1]), place)
    add_mirror_outfits(rom, girl + add_girl_text(rom))
    add_beach_house(rom)
    husband.add(rom, (ROOT / "roms/mfomt.gba").read_bytes(), place, FLASH_DATA, (read_pack, write_pack))
    add_gotz_project(rom, basement.add(rom, romance.BASEMENT, place, ds.BASEMENT if DS else ()))
    add_gender_page(rom)
    if DS: ds.add(rom, place)                                     # Harvest Moon DS content: only in the DS build (mod/ds)
    check_scripts(rom)
    out = ROOT / ("build/fomt-plus-ds.gba" if DS else "build/fomt-plus.gba")
    out.write_bytes(rom)
    print(f"wrote {out} ({len(rom) >> 20} MB)")

main()
