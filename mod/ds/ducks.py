"""Ducks to raise (Seth, 2026-12-26: the valley has a Duck Festival, and the farmer had no way to have a duck).

As in HMDS they share the hens' house, are bought where the hens are (the Poultry Farm's counter), hatch from their own
eggs, and are fed, held, healed and sold as hens. A duck is one of the coop's chickens, marked in the save's tail
(asm/ducks.c), so nothing of FoMT's record changes and a save from before has none. Pictures: HMDS's own (chara/animal.bin
blocks 35 and 36; its item.bin's eggs 422-424). The eggs are three foods after FoMT's 171 (number 171 itself is its
"none"), and so are their mayonnaise and the one boiled in the hot spring (Seth, 2026-12-27); scripts take each as the
hen's. A duck lays every other day, and what comes of its eggs ships at twice the hen's price (Seth, 2026-12-27). One that
won the Duck Festival (duck_festival.py) lays golden ones, as FoMT's champion hens do: they and their mayonnaise come last."""
import re, struct, subprocess
from . import nds, chara, places, savetail

AT = savetail.SIZE + 0x400                       # asm/ducks.c's bytes in the save's tail (the residents' are at its start)
FLAGS = 2100                                     # scripts: +0-7 is that spot's a duck; +8 set: buy one, read: 1 + its spot (0:
                                                 # room); +9 free spots; +10 a duck's egg hatches today; +11 the
                                                 # egg a script last asked about was a duck's; +12-16: the festival's
BOUGHT, ROOM, HATCHING, HELD = FLAGS + 8, FLAGS + 9, FLAGS + 10, FLAGS + 11
PRICE = 1500                                     # as a hen
FOODS, EGG, MAYO, SPA = 171, 172, 175, 178        # the eggs and their mayonnaise by size, the boiled one
GOLD, GOLD_MAYO, LAST = 179, 182, 184            # FoMT's three better ones (Golden, P, X) and theirs
HENS = {food + i: hens + i for food, hens, n in ((EGG, 15, 3), (MAYO, 22, 3), (SPA, 21, 1), (GOLD, 18, 3), (GOLD_MAYO, 25, 3)) for i in range(n)}   # asm/ducks.c's as_hens
FOOD_INFO = 0x080EDCD8
EGG_ICONS = (12, 436, 476)                       # the unused suns' pictures (rings.py has its own for The Summer Sun)
HEADS = 452                                      # item.bin's duckling and duck, for the lists
DUCKLING, DUCK = 35, 36                          # animal.bin's blocks
ANIMS = [(DUCKLING, 0), (DUCKLING, 4), (DUCK, 0), (DUCK, 4), (DUCK, 8), (DUCK, 12), (DUCK, 16)]   # (standing, walking; and pecking, flapping, sitting), 4 facings each
COLOURS = -2                                     # their row of 16 colours, from the file's end (the hens' is the last)
PACK, PACK_END = 0x08BB0000, 0x08BD0000          # husband.py's ICON_BASE, BASE


def blocks():
    """{number: (start, cells, animations, (tiles at, bytes))} of animal.bin"""
    b = nds.files()["chara/animal.bin"]; out = []; o = 0
    while o < len(b) - 704:
        if chara.is_block(b, o):
            try: cells, anims, (t, n), e = chara.parse(b, o)
            except (struct.error, IndexError): o += 4; continue
            out.append((o, cells, anims, (t, n))); o = e
        else: o += 4
    assert len(out) == 39 and len(out[DUCK][1]) == 46 and len(out[DUCKLING][1]) == 20, len(out)
    return b, out


HENS_ROW = 0x677810                              # FoMT's hens' 16 colours, the same for chicks and eggs


def in_hens(colours):
    """each of 16 colours (15 bits) as a number of the nearest in FoMT's hens' row, and that row: the game keeps one row for all
    of the coop's, on the floor and about, whoever came last bringing it, so a duck's own took the red out of the hens' combs
    (Seth, 2026-12-29); HMDS's are close to them, the bill a little yellower"""
    row = (places.ROOT / "roms/fomt.gba").read_bytes()[HENS_ROW:][:32]; assert row[:8].hex() == "e0031f00af2d320a", row.hex()
    rgb = lambda b: [(c & 31, c >> 5 & 31, c >> 10 & 31) for c in struct.unpack("<16H", b)]; have = rgb(row)
    return [0] + [min(range(1, 16), key=lambda n: sum(w * (a - b) ** 2 for w, a, b in zip((2, 4, 1), have[n], c))) for c in rgb(colours)[1:]], row


def pictures(first, facing):
    """(animations: steps of (frame, frames shown), frames: (objects, tiles), colours): as people.pictures, from frame first"""
    b, bl = blocks(); anims, tiles, at = [], [], {}; as_, row = in_hens(b[len(b) + 32 * COLOURS:][:32])
    for k, base in ANIMS:
        for f in range(4):
            steps = []
            for cell, shown in bl[k][2][base + facing[f]]:
                if (k, cell) not in at:
                    at[k, cell] = first + len(tiles)
                    px = {(x - 32, y - 56): v for (x, y), v in chara.cell_pixels(b, bl[k], cell).items()}
                    assert {v >> 4 for v in px.values()} == {4}
                    x0, x1, y0, y1 = min(x for x, _ in px), max(x for x, _ in px), min(y for _, y in px), max(y for _, y in px)
                    w, h = (16 if x1 - x0 < 16 else 32), (16 if y1 - y0 < 16 else 32)
                    left = -8 if w == 16 and x0 >= -8 and x1 < 8 else x0 if w == 16 else -16
                    top = y1 + 1 - h; assert left <= x0 and x1 < left + w and top <= y0
                    pic = bytearray(w * h // 2)
                    for (x, y), v in px.items():
                        x -= left; y -= top; pic[32 * ((y // 8) * (w // 8) + x // 8) + (y % 8) * 4 + (x % 8) // 2] |= as_[v & 15] << 4 * (x & 1)
                    shape, size = {(16, 16): (0, 1), (16, 32): (2, 2), (32, 16): (1, 2), (32, 32): (0, 2)}[w, h]
                    tiles.append(([(shape << 14 | top & 255, size << 14 | left & 511, 0)], [bytes(pic[i:i + 32]) for i in range(0, len(pic), 32)]))
                steps.append((at[k, cell], shown))
            anims.append(steps)
    return anims, tiles, row


# --- the counter (FoMT's 466: Lillia's) and the morning an egg hatches (984). HMDS's lines (937, 939) where it has them
ASK = r"A Duck is 1500G.\r\nWould you like one?\x05"
FULL = r"If there's no room in your\r\nChicken Coop, I can't sell\r\nyou a Duck. Sorry.\x05"
POOR = r"I'm sorry...\r\nYou don't have enough gold.\x05"
NAME = r"All right!\r\nGive it a cute name.\x05"
SENT = r"I'll ask Rick to bring it\r\nto your Chicken Coop.\x05\x0CThanks! Come again.\x05"
BORN = r"A Duckling has been born.\r\nGive it a name for this \r\nlife.\x05"


def fomt(k):
    """FoMT's script k, its body only"""
    text = (places.ROOT / f"analysis/scripts/fomt/{k:04}.mary").read_text(encoding="latin1")
    return text[text.index("{\n") + 2:text.rindex("}")]


def counter():
    src = fomt(466); shop = "            Proc034(3, 1)\n            Proc098()\n            Proc035(3, 1)\n"
    assert src.count(shop) == 1 and "var " not in src
    consts = "".join(f'    const {n} = "{t}"\n' for n, t in (("DUCK_ASK", ASK), ("DUCK_FULL", FULL), ("DUCK_POOR", POOR), ("DUCK_NAME", NAME), ("DUCK_SENT", SENT),
                     ("DUCK_SHOP", "Chickens and Feed"), ("DUCK_DUCK", "Ducks"), ("DUCK_NONE", "Nothing"), ("DUCK_YES", "Yes"), ("DUCK_NO", "No")))
    say = lambda t, i: "".join(f"{i}{l}\n" for l in ("TalkOpen()", "Proc030(14)", "Proc02D(1)", f"TalkMessage({t})", "TalkClose()"))
    i = " " * 20
    duck = f"""            TalkOpen()
            var_0 = TalkChoice3(DUCK_SHOP, DUCK_DUCK, DUCK_NONE)
            TalkClose()
            if var_0 == 1
            {{
{re.sub("^", "    ", shop.rstrip(), flags=re.M)}
            }}
            else if var_0 == 2
            {{
                if Func03E({ROOM}) == 0
                {{
{say("DUCK_FULL", i)}                }}
                else
                {{
{say("DUCK_ASK", i)}                    TalkOpen()
                    var_0 = TalkChoice2(DUCK_YES, DUCK_NO)
                    TalkClose()
                    if var_0 == 1
                    {{
                        if Func0EF() < {PRICE}
                        {{
{say("DUCK_POOR", i + "        ")}                        }}
                        else
                        {{
{say("DUCK_NAME", i + "        ")}                            Proc0F1({PRICE})
                            Proc03F({BOUGHT}, 1)
                            Proc034(3, 1)
                            Proc0A6(3, Func03E({BOUGHT}) - 1)
                            Proc035(3, 1)
{say("DUCK_SENT", i + "        ")}                        }}
                    }}
                }}
            }}
"""
    src = src.replace(shop, duck); k = src.index("    if ")
    return src[:k] + consts + "    var var_0\n" + src[k:]


def hatching():
    src = fomt(984); line = "                TalkMessage(MESSAGE_1)\n"; anim = "                SetEntityAnim(70, 1845)\n"
    assert src.count(line) == 1 and src.count(anim) == 1
    pick = lambda duck, hen: f"                if Func03E({FLAGS} + var_1) == 1\n                {{\n    {duck}                }}\n                else\n                {{\n    {hen}                }}\n"
    from . import people
    src = src.replace(line, pick(line.replace("MESSAGE_1", "DUCK_BORN"), line)).replace(anim, pick(anim.replace("1845", str(people.DUCK_ANIM)), anim))
    k = src.index("    var "); return src[:k] + f'    const DUCK_BORN = "{BORN}"\n' + src[k:]


def maker():
    """FoMT's 220, the Mayonnaise Maker: a duck's egg makes a duck's"""
    src = fomt(220)
    for i in range(6):
        give = f"                Proc048({22 + i})\n"; assert src.count(give) == 1
        src = src.replace(give, f"                if Func03E({HELD}) == 1\n                {{\n                    Proc048({MAYO + i if i < 3 else GOLD_MAYO + i - 3})\n                }}\n                else\n                {{\n    {give}                }}\n")
    return src


def add_ducks(rom, b):
    """b: places.Builder (after the people's, whose pictures hold the ducks')"""
    import romance
    from . import duck_festival
    b.wrap(466, romance.TRUE, b.script(counter()))
    b.wrap(220, romance.TRUE, b.script(maker()))
    b.wrap(984, HATCHING, b.script(hatching()))
    duck_festival.add(rom, b)
    b.extra.append(install)


# --- the eggs' pictures, names and the code
def icons(rom):
    """HMDS's three duck eggs in the unused suns' places of husband.py's icon pack; after its own pictures their mayonnaise
    (FoMT's bottles with the duck egg's colours, the cap of HMDS's ketchup, item 431) and the boiled one (HMDS's M egg,
    coloured as FoMT's hen's is by the spring). Returns {food: picture}"""
    from . import people
    item = nds.files()["item/item.bin"]; pack = people.read_pack(rom, PACK - 0x08000000); assert len(pack[0]) == 505, len(pack[0])
    colours = lambda b: [(c & 31, c >> 5 & 31, c >> 10 & 31) for c in struct.unpack("<16H", b)]
    row = lambda cs: struct.pack("<16H", *(r | g << 5 | b << 10 for r, g, b in cs))
    step = lambda k: struct.unpack("<HH", pack[6][struct.unpack("<HH", pack[0][k])[1]])
    frame = lambda k: struct.unpack("<8H", pack[1][step(k)[0]])
    def picture(like, tiles, palette):                                          # a new frame, drawn where like's is; its number
        f = frame(like); pack[1].append(struct.pack("<8H", f[0], f[1], 4, len(pack[3]), 1, len(pack[4]), 0, 0))
        pack[3].extend(tiles[i:i + 32] for i in range(0, 128, 32)); pack[4].append(palette); return len(pack[1]) - 1
    out = {}
    ds = lambda i: (item[160 * i:][:128], item[160 * i + 128:][:32])
    # the eggs lying about and the hens share one row of colours, the last one's to come (FoMT's are the same): so a duck's egg is
    # drawn in the hens' own, each of its colours by the nearest there (in_hens; till 2026-12-29 both eggs had a row with the duck's
    # colours in it, which took the red out of the hens' combs: Seth)
    at_, hens = in_hens(ds(422)[1]); assert hens == pack[4][frame(125)[5]] and len(set(at_[:7])) == 7, at_
    for i, k in enumerate(EGG_ICONS):
        tiles, own_ = ds(422 + i); assert own_[2:14] == ds(422)[1][2:14] and max(max(b & 15, b >> 4) for b in tiles) <= 6
        tiles = bytes(at_[b & 15] | at_[b >> 4] << 4 for b in tiles)
        n, at = struct.unpack("<HH", pack[0][k]); pack[6][at] = struct.pack("<HH", picture(125, tiles, hens), step(k)[1]); out[EGG + i] = k
    egg = colours(ds(423)[1])[:7]; cap = colours(ds(431)[1])
    own = lambda k: (b"".join(pack[3][frame(k)[3]:][:4]), colours(pack[4][frame(k)[5]]))
    def add(food, like, tiles, palette):
        out[food] = len(pack[0]); rest = step(like)[1]
        pack[0].append(struct.pack("<HH", 1, len(pack[6]))); pack[6].append(struct.pack("<HH", picture(like, tiles, row(palette)), rest))
    ramp = [tuple(round(egg[1 + k * 5 // 11][c] + (egg[min(6, 2 + k * 5 // 11)][c] - egg[1 + k * 5 // 11][c]) * (k * 5 % 11) / 11) for c in range(3)) for k in range(12)]
    for i, k in enumerate((284, 285, 286)):                                     # its colours: 1 under it, 2-3 the cap, 4-15 the bottle, dark to light
        add(MAYO + i, k, own(k)[0], [(0, 31, 0), tuple(v - 5 for v in egg[1]), cap[2], cap[3], *ramp])
    for i in range(3):                                                          # the better ones: HMDS's M egg and FoMT's own bottles, in FoMT's colours for them
        assert own(128 + i)[0] == own(126)[0]
        add(GOLD + i, 128 + i, ds(423)[0], [egg[0]] + [own(128 + i)[1][k] for k in (2, 4, 8, 10, 12, 14)] + [(0, 0, 0)] * 9)
        add(GOLD_MAYO + i, 287 + i, own(287 + i)[0], [*own(287 + i)[1][:2], cap[2], cap[3], *own(287 + i)[1][4:]])
    raw, boiled = own(126)[1], own(131)[1]; assert own(126)[0] == own(131)[0]
    add(SPA, 131, ds(423)[0], [egg[0]] + [tuple(max(0, v + b - a) for v, a, b in zip(e, raw[k], boiled[k])) for e, k in zip(egg[1:], (2, 4, 8, 10, 12, 14))] + [(0, 0, 0)] * 9)
    new = b"".join(struct.pack("<HH", len(p), 0) + b"".join(p) for p in pack); o = PACK - 0x08000000; assert len(new) <= PACK_END - PACK, len(new)
    rom[o:PACK_END - 0x08000000] = new + b"\xff" * (PACK_END - PACK - len(new))
    return out


def foods(rom, space, pictures):
    """FoMT's table of foods with 171 (what a number too high was before) and the ducks', and the code that reads it"""
    o = FOOD_INFO - 0x08000000; table = bytearray(rom[o:o + 16 * FOODS])
    text = lambda s: space.put(s.encode("latin1") + b"\0")
    names = {EGG + i: (f"Duck Egg {z}", f"Duck Egg {z}\r\nLaid by a Duck.\r\nCan be eaten or shipped.") for i, z in enumerate("SML")}
    names |= {MAYO + i: (f"Duck Mayonnaise ({z})", f"Duck Mayonnaise ({z})\r\nPlace Duck Eggs in the \r\nMayonnaise Maker.") for i, z in enumerate("SML")}
    names |= {GOLD + i: (f"{z} Duck Egg", f"{z} Duck Egg\r\nLaid by a champion Duck.\r\nCan be eaten or shipped.") for i, z in enumerate(("Golden", "P", "X"))}
    names |= {GOLD_MAYO + i: (f"Duck Mayonnaise ({z})", f"Duck Mayonnaise ({z})\r\nPlace Duck Eggs in the \r\nMayonnaise Maker.") for i, z in enumerate("GPX")}
    names[SPA] = ("Spa-Boiled Duck Egg", "Spa-Boiled Duck Egg\r\nBoiled in the Hot Spring.\r\nCan be eaten or shipped.")
    table += struct.pack("<IIII", text("Broken Food"), 0, 457, text("No Explanation"))
    for k in range(EGG, LAST + 1):
        _, gains, _, _ = struct.unpack_from("<4I", table, 16 * HENS[k])                # fills as the hen's
        table += struct.pack("<IIII", text(names[k][0]), gains, pictures[k], text(names[k][1]))
    at = space.put(table); refs = [a for a in range(0, 0x800000, 4) if places.u32(rom, a) == FOOD_INFO]
    assert len(refs) == 8, [hex(a) for a in refs]
    changed = 0
    for a in refs:
        struct.pack_into("<I", rom, a, at)
        limit = [p for p in range(a - 48, a, 2) if rom[p] == 0xAA and rom[p + 1] in (0x28, 0x29, 0x2B)]
        if limit: rom[limit[-1]] = LAST; changed += 1               # (the name's and the text's are husband.c's now, their old ones never run)
    assert changed == 6, changed
    for a in (0xDD74, 0xDD94, 0xDE1C): assert rom[a] == 0xAA; rom[a] = LAST         # what it was cooked with: these three don't read the table


# is there anything there (171 in a save is still nothing): the rucksack's, the hand's three: ldrb r0, [r, #n]; cmp r0, #170
THERE = {0xF084: 0x7848, 0xF1CA: 0x7890, 0xF21C: 0x78A0, 0xF2A4: 0x78A8}
THERE_AT = 0xC9D0                                # after the ways: each one's ldrb, then: 171: cmp r0, #170; else cmp r0, #LAST
KITCHEN = (0x96A02, 0x96FE6, 0x9703A, 0x970BA, 0x97142, 0x97194, 0x97200, 0x97258)   # its numbers after 171 are goods: a duck's egg cooks as a hen's
# --- the quack: HMDS's DUCK_CACKLE (its sound_data.sadl's 179; a duckling's is FoMT's chick's: HMDS has none of its own)
# and two for the rock piles (rocks.py): the DS's SHAKI_N (204: a blade's ring) and FANFARE (197). FoMT's own numbers from 132 on are
# not the DS's (its 204 and 197 are hens: Seth heard them, 2026-12-29): compare the recordings before a number is taken over
SONGS, SONG_COUNT, QUACK, RING, FANFARE = 0x0813ABF0, 211, 211, 212, 213
WAVES = 47                                       # the DS's archive of recordings; ours: {song: (recording, ticks it lasts, 32 a second)}
OURS = {QUACK: (20, 24), RING: (53, 42), FANFARE: (24, 144)}
MIX = 13379                                      # FoMT mixes at this rate, and plays its hen's recording as it is
IMA = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253,
       279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026,
       4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767]


def recording(wave):
    """(rate, samples of 16 bits) of one of the DS's sounds (IMA ADPCM, not looped)"""
    s = nds.files()["sound/sound_data.sdat"]; u = lambda b, o: struct.unpack_from("<I", b, o)[0]
    info, fat = u(s, 0x18), u(s, 0x20); waves = info + u(s, info + 8 + 12)
    entry = fat + 12 + 16 * (u(s, info + u(s, waves + 4 + 4 * WAVES)) & 0xFFFFFF); arc = s[u(s, entry):][:u(s, entry + 4)]
    at = u(arc, 0x3C + 4 * wave); kind, loop, rate, _, first, rest = struct.unpack_from("<BBHHHI", arc, at)
    data = arc[at + 12:][:4 * (first + rest)]; assert arc[:4] == b"SWAR" and (kind, loop, rate) == (2, 0, 16000), (kind, loop, rate)
    v, i = struct.unpack_from("<hH", data); out = []
    for b in data[4:]:
        for n in (b & 15, b >> 4):
            step = IMA[i]; d = (step >> 3) + (step >> 2) * (n & 1) + (step >> 1) * (n >> 1 & 1) + step * (n >> 2 & 1)
            v = max(-32767, v - d) if n & 8 else min(32767, v + d); i = max(0, min(88, i + (-1, -1, -1, -1, 2, 4, 6, 8)[n & 7])); out.append(v)
    return rate, out


def resampled(wave):
    """a recording at FoMT's rate, 8 bits a sample"""
    from math import ceil, cos, floor, pi, sin
    rate, pcm = recording(wave); ratio, cut, reach = rate / MIX, MIX / rate * 0.95, 16; out = []
    for k in range(int(len(pcm) / ratio)):
        x = k * ratio; total = 0.0
        for j in range(max(0, ceil(x - reach)), min(len(pcm), floor(x + reach) + 1)):
            t = x - j; total += pcm[j] * (cut if abs(t) < 1e-9 else sin(pi * cut * t) / (pi * t)) * (0.5 + 0.5 * cos(pi * t / reach))
        out.append(max(-128, min(127, round(total / 256))))
    return struct.pack(f"{len(out)}b", *out)


def sounds(rom, space):
    """FoMT's table of songs moved, with ours after them: each one recording, one voice, one track, as its hen's (166)"""
    o = SONGS - 0x08000000; hens = struct.unpack_from("<I", rom, o + 8 * 166)[0] - 0x08000000
    assert bytes(rom[hens:hens + 4]) == bytes((1, 0, 64, 128)) and list(OURS) == [SONG_COUNT + i for i in range(len(OURS))]
    rows = bytes(rom[o:o + 8 * SONG_COUNT])
    for wave, ticks in OURS.values():
        wave = resampled(wave); at = space.put(struct.pack("<4I", 0, MIX * 1024, 0, len(wave)) + wave + bytes(1))
        voice = space.put(struct.pack("<4BI4B", 8, 60, 0, 0, at, 255, 0, 255, 0))
        note = {24: "e73c7f 98", 42: "ed3c7f 9e", 144: "cf3c7f b0 a0"}[ticks]      # as loud as the hens; the longest: held, 96 + 48
        track = space.put(bytes.fromhex(f"bc00 bb28 bd00 be7f c040 {note} b1"))
        rows += struct.pack("<I", space.put(struct.pack("<4B2I", 1, 0, 64, 128, voice, track))) + bytes(rom[o + 8 * 166 + 4:][:4])
    table = space.put(rows)
    refs = [a for a in range(0, 0xE4000, 4) if places.u32(rom, a) == SONGS]; assert len(refs) == 11, [hex(a) for a in refs]
    for a in refs: struct.pack_into("<I", rom, a, table)


JUMPS = {0x22980: ("duck_anim", "30b50c1c064d406b"), 0x2A714: ("duck_carried_hook", "201ce4f715fe011c"), 0xC8BC: ("duck_insert", "70b5051c0e1c0021"),
         0xC9EC: ("duck_day", "f0b557464e464546"), 0xC9B8: ("duck_egg_gone", "30b5051c0c1cfff7"), 0xE0FC: ("duck_product", "10b581b0041c0091"),
         0xE198: ("duck_price", "00b5017800206629"), 0xC994: ("duck_incubate", "30b5051c0c1cfff7"), 0xCBCC: ("duck_hatch", "f0b54f464646c0b4")}
CALLS = {"duck_food_asked": (0xDCB4, (0x41402,)), "duck_food_plain": (0xDCB4, (0x1EF16, 0x1EF2A) + KITCHEN), "duck_egg_food": (0xDCA8, (0x2E71E, 0x348CA)), "duck_spa": (0xDCA8, (0x1EF48,)),
         "duck_egg_icon_hook": (0xD3918, (0x37D44,)), "duck_row_hook": (0x63EB8, (0x643A8,)), "duck_title_hook": (0x7078, (0xA3D68,)),
         "duck_page_hook": ("0348d060", "2748d860", (0x6B650, 0x6B66A)), "duck_sell_hook": ("4c480690", (0x7B416,)), "duck_sound": (0x200C4, (0x22A6A, 0x22B20)), "duck_held_sound_hook": (0x31D74, (0x2F7E2,))}
BY_R2 = ("duck_egg_icon_hook", "duck_row_hook")   # r3 is in use there
PICKER = {0x6C5B8: (0x0806C8B0, "pick_asks_hook"), 0x6C5C0: (0x0806CAA4, "pick_answered_hook"), 0x6C5C4: (0x0806CB98, "pick_leaves_hook")}     # FoMT's picker of an animal for a festival: its jump table
WAYS = [*range(0x22988, 0x229A0, 8), *range(0xC99C, 0xC9B0, 8), *range(0xC9C0, 0xC9D0, 8), 0x2A71C, 0x2A724, 0x2A72C]   # the rest of four functions ours replace: the calls' ways there


def install(rom, space):
    from . import people
    pictures = icons(rom); foods(rom, space, pictures); sounds(rom, space); hens = ",".join(map(str, (HENS[k] for k in range(EGG, LAST + 1))))
    d = places.ROOT / "build/obj"; old = {}
    for name, at in (("OLD_GET", people.GET_FLAG), ("OLD_SET", people.SET_FLAG)):
        assert struct.unpack_from("<HH", rom, at) == (0x4B00, 0x4718), hex(at); old[name] = places.u32(rom, at + 4)
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    heads = space.put(nds.files()["item/item.bin"][160 * HEADS:][:320], 4)
    code_at = places.BASE + ((len(space.data) + 15) & ~15)
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-fno-tree-loop-distribute-patterns", "-nostdlib", *(f"-D{k}={v:#x}" for k, v in old.items()),
        f"-DDUCKS_AT={AT:#x}", f"-DDUCK_FLAGS={FLAGS}", f"-DDUCK_EGG={EGG}", f"-DDUCK_SPA={SPA}", f"-DDUCK_GOLD={GOLD}", f"-DDUCK_AS_HENS={hens}", f"-DQUACK={QUACK}", f"-DDUCK_ANIM={people.DUCK_ANIM}",
        *(f"-DDUCK_ICON_{size}={k}" for size, k in zip("SML", EGG_ICONS)), f"-Wl,--defsym=duck_heads={heads:#x}",
        f"-Wl,-Ttext={code_at:#x},-e,0,--build-id=none", places.ROOT / "mod/ds/asm/ducks.c", "-lgcc", "-o", d / "ducks.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "ducks.elf", d / "ducks.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "ducks.elf").splitlines() if len(l.split()) == 3}
    code = (d / "ducks.bin").read_bytes(); assert space.put(code, 16) == code_at
    for a, (name, was) in JUMPS.items():
        assert rom[a:a + 8].hex() == was, (hex(a), rom[a:a + 8].hex()); struct.pack_into("<HHI", rom, a, 0x4B00, 0x4718, sym[name] | 1)

    def bl(a, to): o = to - a - 4 >> 1; return struct.pack("<HH", 0xF000 | o >> 11 & 0x7FF, 0xF800 | o & 0x7FF)
    assert len(CALLS) <= len(WAYS)
    for way, (name, (*was, sites)) in zip(WAYS, CALLS.items()):
        struct.pack_into("<HHI", rom, way, *((0x4A00, 0x4710) if name in BY_R2 else (0x4B00, 0x4718)), sym[name] | 1)
        for i, a in enumerate(sites):
            old_ = was[i % len(was)]; assert rom[a:a + 4] == (bytes.fromhex(old_) if isinstance(old_, str) else bl(a, old_)), hex(a); rom[a:a + 4] = bl(a, way)
    for a, (was, name) in PICKER.items(): assert places.u32(rom, a) == was; struct.pack_into("<I", rom, a, sym[name] & ~1)      # (mov pc: no mark)
    for at, name in ((people.GET_FLAG, "duck_get_flag_hook"), (people.SET_FLAG, "duck_set_flag_hook")): struct.pack_into("<I", rom, at + 4, sym[name] | 1)
    for i, (a, load) in enumerate(THERE.items()):
        to = THERE_AT + 4 * i; assert struct.unpack_from("<HH", rom, a) == (load, 0x28AA), hex(a); rom[a:a + 4] = bl(a, to)
        struct.pack_into("<HH", rom, to, load, 0xE000 | max(4 - 2 * i, 0))     # b to the last one's end (which itself is written over next)
    struct.pack_into("<6H", rom, THERE_AT + 14, 0x28AB, 0xD001, 0x2800 | LAST, 0x4770, 0x28AA, 0x4770)
    # a product's number (0800E194), without the mark that says it is a duck's: b to the rest of the price's function, which ours replaces
    assert rom[0xE194:0xE198].hex() == "00787047"; struct.pack_into("<H", rom, 0xE194, 0xE004)
    struct.pack_into("<4H", rom, 0xE1A0, 0x7800, 0x0640, 0x0E40, 0x4770)
    for a, was in ((0xB820, 0x2FAA), (0xFD5E, 0x29AA)): assert places.u32(rom, a) & 0xFFFF == was; rom[a] = LAST      # so many put in the fridge, the rucksack
    print(f"ducks: {len(code)} bytes of code")
