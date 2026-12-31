"""Married life for the girl: More Friends' daily routines for the five husbands, added after this game's routines for
the same men, and the code that chooses between them (mod/asm/husband.c)."""
import pathlib, struct, subprocess, sys
import goddess, rings, romance, special, stone

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = 0x08BD0000                                 # routines, then code; must end before FLASH_DATA
NOWHERE = {570: 564}                              # place number: the same in both games up to 57
# name, number, partner, routines here and in More Friends, sprite class here, "at home today" (byte, bit), weekday off,
# More Friends' routine numbers (see Man in husband.c), More Friends' animations: standing, asleep
MEN = [
    ("Rick", 2, 19, 0xF1A80, 0xFA2A8, 0xE7158, (1, 3), 2, (6, 10, 9, 11, 12, 12, 13, 14, 5, 7), (0x213, 0x22F)),
    ("Kai", 26, 3, 0xF6FF8, 0xFF6B8, 0xE6B18, (0, 5), 0, (5, 7, 6, 8, 9, 10, 11, 11, 0, 0), (0x93E, 0x956)),
    ("Cliff", 23, 25, 0xF2AF8, 0xFB3E0, 0xE6C18, (0, 7), 6, (7, 10, 9, 5, 11, 11, 12, 12, 6, 8), (0x287, 0x2AF)),
    ("Gray", 7, 12, 0xF7294, 0xFFB88, 0xE7018, (1, 5), 255, (11, 14, 13, 15, 16, 16, 16, 16, 10, 12), (0x9D1, 0x9E9)),
    ("Doctor", 20, 21, 0xF3010, 0xFBC28, 0xE6CD8, (1, 1), 3, (2, 5, 4, 7, 8, 9, 10, 10, 1, 3), (824, 848)),
    # special.py: his love record is kept by special.c; no days at home; More Friends' 0803E834 picks among his days
    ("Won", 29, 29, 0xF597C, 0xFE1B0, 0xE6A58, (255, 0), 255, (3, 4, 2, 2, 5, 5, 5, 5, 0, 0), (2183, 2191)),
]
# The wives: name, number, routines, a day at home (in the kitchen from 11:00 to 18:00, out of sight from the table; see add)
WIVES = [("Popuri", 3, 0xF1FC0, 6), ("Mary", 12, 0xF4D74, 11), ("Ann", 25, 0xF43DC, 8), ("Karen", 19, 0xF35E4, 11), ("Elli", 21, 0xF5D94, 9)]
HEADS = (0x6F7068, 0x6F8E08, 0x6F71A8, 0x6F9128, 0x6F7568, 0x6F7BA8,   # heads of the five husbands, and hers, in More Friends' status screen
         0x6F8AE8, 0x6F7CE8, 0x6F8A48)                                  # ... Won, the Gourmet, the Kappa (its table at 0x06545C)
# The Gourmet's days in More Friends (1: the Inn in the evening, 2: at home); the Kappa has only the second (special.c)
GOURMET_DAYS = 0xFC344
# hooks of romance.s that special.c goes in front of: (where, name of ours)
WRAPPED = ((0xA0878, "special_love_hook", "OLD_LOVE"), (0xA0490, "special_spouse_hook", "OLD_SPOUSE"), (0xA041C, "special_engaged_hook", "OLD_ENGAGED"),
           (0x4590C, "special_flag_hook", "OLD_FLAG"))
SYM = {}
# items 100-104 in More Friends, 59-63 here: a watch, a lucky charm, a necklace, a brooch, the Doctor's present
ITEMS, KEEPSAKES = 0xF8AF8 - 12 * 100, (100, 101, 102, 103, 104)
ICONS, THEIR_ICONS, ICON_BASE, ICON_REFS = 0x6678A0, 0x607DDC, 0x08BB0000, 105
# Time stands still indoors, so a husband on his way home when she comes in would stay away all evening. More Friends has
# some of them out until 20:03-23:04; here they are home by 19:22. {name: (routines, [(from, until, minutes earlier)])}
CLOCK = lambda h, m=0: (h - 6) * 60 + m
EARLIER = {"Kai": ((11,), [(CLOCK(19), CLOCK(21), 90)]), "Cliff": ((11, 12), [(CLOCK(19), CLOCK(21), 90)]), "Doctor": ((10,), [(CLOCK(19), CLOCK(21), 60)]),
           "Rick": ((8, 12, 13, 14), [(CLOCK(19), CLOCK(22), 130), (CLOCK(22), CLOCK(23, 10), 222)])}   # his tavern visit: 18:11-18:30
# Out of the farmhouse on foot (Seth, 2026-12-30). More Friends' husbands are in the house, then on the road past the farm: here they
# cross it, as this game's own visitors do (from the front door to the north gate, 11 minutes), or to the hill by the south gate
# (between the pond and the big tree, the barns and the field). Points of a path: (the minute, x or y, which: 0 x, 1 y)
HOME, FARM, HILL, AWAY = 29, 2, 0, 564
NORTH_OUT, NORTH_IN = (228, 145, [(5, 340, 0), (11, 0, 1)]), (340, 0, [(6, 145, 1), (11, 228, 0)])
SOUTH_OUT = (228, 145, [(2, 188, 0), (13, 400, 1), (15, 248, 0), (24, 600, 1), (25, 264, 0), (29, 680, 1)])

def cross_farm(entries, put, read):
    """entries [(minute, path)] with the farm's part of each way from home and back; read(path): (place, minutes it takes)"""
    walk = lambda way: put(struct.pack("<IHhhH", put(b"".join(struct.pack("<4h", *p, 0) for p in way[2])), len(way[2]), *way[:2], FARM))
    out, late = [], 0
    for k, (t, p) in enumerate(entries):
        place = read(p)[0]; before = read(entries[k - 1][1])[0] if k else place
        if before == HOME and place not in (HOME, FARM, AWAY):
            way = SOUTH_OUT if place == HILL else NORTH_OUT; start = t - way[2][-1][0]
            assert start > entries[k - 1][0], (t, start); out.append((start, walk(way)))
        elif place == HOME and before not in (HOME, FARM, AWAY):      # at the gate once the road's walk is over, and in at the door
            start = max(t - 11, entries[k - 1][0] + read(entries[k - 1][1])[1]); out.append((start, walk(NORTH_IN))); t = start + 11
            assert t < CLOCK(20), t
        out.append((t, p))
    assert all(a[0] < b[0] for a, b in zip(out, out[1:])), out
    return out

GODDESS_CASE, GODDESS_JUMP = 0x1B2A4, 0x1A924 + 4 * 31             # where the game makes her, and the table that leads there
PUPPY_JUMP, PUPPY_OLD = 0x37BB8, bytes.fromhex("10b581b0041c064b")      # a constructor for a second cat, which nothing calls
u32 = lambda d, o: struct.unpack_from("<I", d, o)[0]

def routines(other, info, data, name):
    """Copies More Friends' routines of one man to the end of data; returns their new addresses."""
    start = info - 0x08000000 if info >= 0x08000000 else info
    def put(b):
        while len(data) % 4: data.append(0)
        at = BASE + len(data); data.extend(b); return at
    paths, out = {}, []
    def path(p):
        if p not in paths:
            points, n, x, y, where = struct.unpack_from("<IHhhH", other, p - 0x08000000)
            place = where & 0x3FF; assert place < 58 or place in NOWHERE, place
            at = put(other[points - 0x08000000:points - 0x08000000 + 8 * n]) if points and n else 0
            paths[p] = put(struct.pack("<IHhhH", at, n, x, y, where & ~0x3FF | NOWHERE.get(place, place)))
        return paths[p]
    for i in range(u32(other, start + 4)):
        s = u32(other, u32(other, start + 8) - 0x08000000 + 4 * i)
        if not s: out.append(0); continue
        n, e = struct.unpack_from("<II", other, s - 0x08000000); e -= 0x08000000
        entries = [(u32(other, e + 8 * k), path(u32(other, e + 8 * k + 4))) for k in range(n)]
        numbers, changes = EARLIER.get(name, ((), ()))
        if i in numbers:
            old = entries
            entries = [(t - sum(by for a, b, by in changes if a <= t < b), w) for t, w in entries]
            assert entries != old and all(x[0] < y[0] for x, y in zip(entries, entries[1:])), (name, i)
        # in bed from 20:00, as the wives are (More Friends: 21:00-23:34); Seth's rule
        entries = [(CLOCK(20) if CLOCK(20) < t < CLOCK(24) and struct.unpack_from("<hhH", other, u32(other, e + 8 * k + 4) - 0x08000000 + 6) == (440, -48, 29) else t, w) for k, (t, w) in enumerate(entries)]
        assert all(x[0] < y[0] for x, y in zip(entries, entries[1:])), (name, i)
        def read(p):
            points, n, _, _, where = struct.unpack_from("<IHhhH", data, p - BASE)
            return where & 0x3FF, struct.unpack_from("<h", data, points - BASE + 8 * n - 8)[0] if points and n else 0
        entries = cross_farm(entries, put, read)
        out.append(put(struct.pack("<II", len(entries), put(b"".join(struct.pack("<II", *x) for x in entries)))))
    return out, put

def add_icons(rom, other, place, read_pack, write_pack):
    """Copies the item icons and adds the keepsakes'; returns their numbers."""
    mine, theirs, numbers = read_pack(rom, ICONS), read_pack(other, THEIR_ICONS), []
    for k in KEEPSAKES:
        numbers.append(len(mine[0]))
        n, s = struct.unpack("<HH", theirs[0][struct.unpack_from("<H", other, ITEMS + 12 * k + 4)[0]])
        mine[0].append(struct.pack("<HH", n, len(mine[6])))
        for step in theirs[6][s:s + n]:
            f, rest = struct.unpack("<HH", step); mine[6].append(struct.pack("<HH", len(mine[1]), rest))
            no, o, nt, t, np, p, na, _ = struct.unpack("<8H", theirs[1][f]); assert na == 0
            mine[1].append(struct.pack("<8H", no, len(mine[2]), nt, len(mine[3]), np, len(mine[4]), 0, 0))
            mine[2] += theirs[2][o:o + no]; mine[3] += theirs[3][t:t + nt]; mine[4] += theirs[4][p:p + np]
    stone.icon(mine); rings.icons(mine, other)
    _, _, end = write_pack(rom, ICON_BASE, mine); assert end <= BASE
    old, new, refs = struct.pack("<I", 0x08000000 + ICONS), struct.pack("<I", ICON_BASE), 0
    for a in range(0, 0x100000, 4):
        if rom[a:a + 4] == old: rom[a:a + 4] = new; refs += 1
    assert refs == ICON_REFS, refs
    return numbers

def keepsakes(other, icons):
    text = lambda p: '"' + "".join(f"\\{b:03o}" if b < 32 or b in (34, 92) or b > 126 else chr(b) for b in other[p - 0x08000000:other.index(0, p - 0x08000000)]) + '"'
    rows = [struct.unpack_from("<III", other, ITEMS + 12 * k) for k in KEEPSAKES]
    return "static const Item keepsakes[5] = { " + ", ".join(f"{{ {text(n)}, {i}, {text(d)} }}" for (n, _, d), i in zip(rows, icons)) + " };\n"

def add(rom, other, place, end, packs):
    d = ROOT / "build/obj"; data = bytearray(); men, sel, upd, cre, infos = [], [], [], [], []
    for name, who, partner, here, there, vtable, (byte, bit), off, numbers, anims in MEN:
        chooser, count, table = struct.unpack_from("<III", rom, here)
        new, put = routines(other, there, data, name)
        both = [u32(rom, table - 0x08000000 + 4 * i) for i in range(count)] + new
        infos.append((here, len(both), put(struct.pack(f"<{len(both)}I", *both))))
        stand, sleep = (romance.ANIM[a] for a in anims)
        men.append("{" + ", ".join(map(str, (who, partner, byte, bit, off, count, *numbers, stand, sleep))) + "}")
        sel.append(chooser); cre.append(u32(rom, vtable + 0x30)); upd.append(u32(rom, vtable + 0x3C))
    assert upd[0] == 0x08034F01 and upd[2] == 0x080367AD
    (d / "husband_data.h").write_text(f"static const Man men[{len(MEN)}] = {{\n    " + ",\n    ".join(men) + "\n};\n"
        + "".join(f"static {r} (*const original_{n}[{len(MEN)}])({a}) = {{ {', '.join(f'({r} (*)({a}))0x{x:08X}' for x in v)} }};\n"
                  for r, n, a, v in (("u32", "select", "const u8 *", sel), ("void", "update", "void *, int", upd), ("void *", "create", "void *", cre))))
    homes, wife_tables = [], []                   # one more routine each: in the main room all day, in bed from 20:00
    for _, _, here, home in WIVES:
        _, count, table = struct.unpack_from("<III", rom, here); table -= 0x08000000
        n, e = struct.unpack_from("<II", rom, u32(rom, table + 4 * home) - 0x08000000); assert n == 4
        steps = struct.unpack_from("<8I", rom, e - 0x08000000); assert steps[0::2] == (0, CLOCK(11), CLOCK(18), CLOCK(20)) and steps[1] == steps[5]
        new = put(struct.pack("<II", 2, put(struct.pack("<4I", *steps[:2], *steps[6:]))))
        homes.append(count); wife_tables.append((count + 1, put(bytes(rom[table:table + 4 * count]) + struct.pack("<I", new))))
    with open(d / "husband_data.h", "a") as f:
        f.write("static const Wife wives[5] = { " + ", ".join(f"{{{w[1]}, {home}}}" for w, home in zip(WIVES, homes)) + " };\n"
            + "static u32 (*const wife_select[5])(const u8 *) = { " + ", ".join(f"(u32 (*)(const u8 *))0x{u32(rom, here):08X}" for _, _, here, _ in WIVES) + " };\n")
    # The Harvest Goddess, the boy's wife: the same days as Mary's at home
    _, _, table = struct.unpack_from("<III", rom, WIVES[1][2]); day = u32(rom, table - 0x08000000 + 4 * WIVES[1][3])
    assert u32(rom, GODDESS_CASE + 0x18) == 0x1038 and u32(rom, GODDESS_JUMP) == 0x08000000 + GODDESS_CASE
    with open(d / "husband_data.h", "a") as f: f.write(f"static const u32 goddess_days[2] = {{ 0, {day:#x} }};\n#define GODDESS_RECORD {u32(rom, GODDESS_CASE + 0x1C):#x}\n")
    days, _ = routines(other, GOURMET_DAYS, data, "Gourmet"); assert len(days) == 3 and not days[0]
    with open(d / "husband_data.h", "a") as f: f.write(f"static const u32 special_days[3] = {{ {', '.join(map(hex, days))} }};\n")
    a = romance.ANIM
    poses = [f"-DGOURMET_STAND={a[1693]}", f"-DGOURMET_WALK={a[1697]}", f"-DGOURMET_ASLEEP={a[1705]}", f"-DKAPPA_STAND={a[2094]}", f"-DKAPPA_WALK={a[2098]}",
             f"-DKAPPA_ASLEEP={special.KAPPA_ASLEEP}", f"-DGOURMET_TALK={romance.SCRIPT[1075]}", f"-DKAPPA_TALK={romance.KAPPA_TALK}", f"-DKAPPA_PROPOSAL={romance.SCRIPT[857]}",
             *special.defines(), *(f"-D{old}={u32(rom, at + 4):#x}" for at, _, old in WRAPPED)]
    (d / "keepsakes.h").write_text(keepsakes(other, add_icons(rom, other, place, *packs)))
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    while len(data) % 16: data.append(0)
    heads = BASE + len(data); data += b"".join(other[h:h + 0xA0] for h in HEADS)
    base = BASE + len(data)
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-nostdlib", f"-I{d}", f"-Wl,--defsym=HEADS={heads:#x}", f"-DPET_SCRIPT={romance.PET}", f"-DRING_HELD={rings.HELD}", f"-DSNOW_CONE={rings.SNOW_CONE}", f"-DSNOW_CONE_ICON={rings.SNOW_CONE_ICON}", f"-DRING_ANIM={rings.ANIM}", f"-DRING_NOW={rings.FIELD + 4 * rings.NOW + 3}", f"-DGODDESS_SCRIPT={romance.GODDESS}", f"-DASLEEP={goddess.ASLEEP}", *poses, "-DGET_LOVE=0x0809E498", "-DBUILTIN_NEW=0x080005D4",
        f"-Wl,-Ttext={base:#x},-e,0,--build-id=none", ROOT / "mod/asm/husband.c", "-lgcc", "-o", d / "husband.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "husband.elf", d / "husband.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "husband.elf").splitlines()}; SYM.update(sym)
    data += (d / "husband.bin").read_bytes(); assert BASE + len(data) <= end
    place(rom, BASE, data)
    for i, (here, count, table) in enumerate(infos):
        struct.pack_into("<III", rom, here, sym[f"select_{i}"] | 1, count, table)
        struct.pack_into("<I", rom, MEN[i][5] + 0x30, sym[f"create_{i}"] | 1)
        struct.pack_into("<I", rom, MEN[i][5] + 0x3C, sym[f"update_{i}"] | 1)
    for i, (_, _, here, _) in enumerate(WIVES): struct.pack_into("<III", rom, here, sym[f"wife_{i}"] | 1, *wife_tables[i])
    for at, old, name in ((0xC024, "00b5031c1a789007", "upgrade_house"), (0x9BBA8, "10b5041c2d342178", "dog_day"), (0x168D4, "f0b5474680b482b0", "return_hook"), (0x12134, "00b54068a8300068", "where_is")):
        assert rom[at:at + 8] == bytes.fromhex(old), rom[at:at + 8].hex()
        struct.pack_into("<HHI", rom, at, 0x4B00, 0x4718, sym[name] | 1)
    struct.pack_into("<I", rom, GODDESS_JUMP, sym["goddess_case"] & ~1)         # reached by mov pc, which keeps the Thumb state
    at = 0x1A914; old = 0x1B464                          # bl: too far for our code, so through 8 bytes the game never reaches
    far = lambda a, to: struct.pack("<HH", 0xF000 | (to - a - 4) >> 12 & 0x7FF, 0xF800 | (to - a - 4) >> 1 & 0x7FF)
    assert rom[at:at + 4] == far(at, old), rom[at:at + 4].hex()
    assert rom[PUPPY_JUMP:PUPPY_JUMP + 8] == PUPPY_OLD; struct.pack_into("<HHI", rom, PUPPY_JUMP, 0x4B00, 0x4718, sym["puppy_hook"] | 1)
    rom[at:at + 4] = far(at, PUPPY_JUMP)
    assert rom[0xA01F8:0xA0200] == bytes.fromhex("00b5021cc81e1c28")
    struct.pack_into("<HHI", rom, 0xA01F8, 0x4B00, 0x4718, sym["record_hook"] | 1)
    assert rom[0x61644:0x6164C] == bytes.fromhex("03381c2800d983e0") or sys.exit(rom[0x61644:0x6164C].hex())
    struct.pack_into("<HHI", rom, 0x61644, 0x4B00, 0x4718, sym["page_hook"] | 1)
    assert rom[0x612FC:0x61304] == bytes.fromhex("a8601048e860719f")
    struct.pack_into("<HHI", rom, 0x612FC, 0x4B00, 0x4718, sym["farmer_head_hook"] | 1)
    for a, old, name in ((0xDF58, "00b5027800205e2a", "item_name"), (0xDF84, "00b5027800205e2a", "item_icon"), (0xDFD4, "00b5027800205e2a", "item_text")):
        assert rom[a:a + 8] == bytes.fromhex(old), (hex(a), rom[a:a + 8].hex())
        struct.pack_into("<HHI", rom, a, 0x4B00, 0x4718, sym[name] | 1)
    # special.c
    for at, name, _ in WRAPPED:
        assert rom[at:at + 4] == bytes.fromhex("004b1847"); struct.pack_into("<I", rom, at + 4, sym[name] | 1)
    for at, old, name in ((0xA06B0, "00b5021c481e2928", "special_person_hook"), (0x2FBE0, "022801d002f093f9", "feather_hook"),
                          (0x3D7E4, "30b5041c0d1c7030", "special_schedules"), (0x2FAF0, "031c581e292821d8", "feather_person_hook")):
        assert rom[at:at + 8] == bytes.fromhex(old), (hex(at), rom[at:at + 8].hex())
        struct.pack_into("<HHI", rom, at, 0x4B00, 0x4718, sym[name] | 1)
    print(f"husbands: {len(data)} bytes")
