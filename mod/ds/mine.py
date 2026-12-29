"""Forget-Me-Not Valley's mine (Seth, 2026-12-28): Harvest Moon DS's dig site with its four mines, dug as FoMT's own.

The dig site (HMDS's map 57) is a place of ours behind the cave door by Carter's tent; its four doorways lead into mines of
10, 255, 999 and 9,999 floors (HMDS's fourth has 65,535: Seth chose one that can be finished). A floor is one of FoMT's spring
mine's locations (52-307), so FoMT's own engine digs, breaks, saves and redraws it; which mine it is and how deep is ours
(asm/mine.c, in the save's tail): the location stands for the depth, by a floor of the same shape. HMDS's floors are cut to
FoMT's sizes, with the DS game's own rocks, holes and stairs (its stamps) in the place of FoMT's.
"""
import struct, subprocess
from . import maps, places, savetail, trail, valley

FLOORS = (10, 255, 999, 9999)
AT = savetail.SIZE + 0x600                       # asm/mine.c's bytes in the save's tail (the ducks' are at +0x400)
FLAG = 2200                                      # mine.c's script flags: +0 which mine one is in (0: none), +1 its depth, +2 how many are
                                                 # open, +3 how many floors the next way down goes, +4-7 the deepest been to in each
CAVE = 7                                         # HMDS's map outdoors with the cave door (its cells DOOR)
DOOR = [(79, 14), (80, 14)]
# FoMT's floors: 0 the first (30x26, 13x6 cells), 1 every fifth (60x70, 28x28), 2 every third (30x42, 13x14), 3 the rest (as 0)
KINDS = [(58, 13, 6), (63, 28, 28), (61, 13, 14), (60, 13, 6)]
HUB, SITE = 1000, 57                             # maps.MADE: the dig site with 0-4 doorways open (HUB + n), then the floors
FLOOR = HUB + 5
MATS = [3, 11, 19, 27]                           # the doorways' columns in HMDS's map 57 (2 wide, code 0x13)
ROCK, DUG, PIT, UP_, DOWN_, TUNNEL = range(6)    # HMDS's stamps
STATES = [None, DUG, DOWN_, UP_, ROCK, PIT]      # a cell's state (FoMT's 0-4, and ours: 5 a hole): the stamp that shows it
WALL_P = 14                                      # layers 1 and 2's palette 0 is the wall's (layer 0's 2), put where none is


def stamps():
    s = dict(maps.sections(SITE)); s["s7"] = s["s6"]
    return valley.crop_stamps(s)


def made(k, cols, rows, put=()):
    """HMDS's map k's columns and rows in the order given (a list; None: an empty row), with stamps put on it: (number, layer, x, y)"""
    s = maps.sections(k); W, H = maps.size(s); w, h = len(cols), len(rows)
    wall = lambda e: e | WALL_P << 12 if e and not e >> 12 else e
    layers = [[(maps.entry(s, L, x, y) if not L else wall(maps.entry(s, L, x, y))) if y is not None else 0 for y in rows for x in cols] for L in range(3)]
    attr = [s["attr"][y * W + x] if y is not None else 3 for y in rows for x in cols]
    st = stamps()
    for n, L, x, y in put:
        sw, sh, words = st[n]
        for i, e in enumerate(words):
            layers[L][(y + i // sw) * w + x + i % sw] = wall(e)
    pals = bytearray(s["pals"]); assert len(pals) == 4 * maps.PALSET             # one set (valley.pal16's indoors)
    at = 2 * (maps.PALSET + (WALL_P - 1) * 16); assert not any(pals[at + 2:at + 32]) or pals[at:at + 32] == pals[:32]
    pals[at:at + 32] = pals[:32]
    return dict(s, head=(w | h << 8, *s["head"][1:]), pals=bytes(pals), map=struct.pack(f"<{3 * w * h}H", *sum(layers, [])), attr=bytes(attr))


def make():
    """maps.MADE's: the dig site with n doorways open, the four floors (their stamps in rows below them: words())"""
    W, H = maps.size(maps.sections(SITE))
    for n in range(5): maps.MADE[HUB + n] = made(SITE, list(range(W)), [*range(H), None, None], [(TUNNEL, 1, x - 1, 2) for x in MATS[:n]] + [(DUG, 1, 2, H)])
    for i, (k, cw, ch) in enumerate(KINDS):
        W, H = maps.size(maps.sections(k)); floor = [y for y in range(8, H - 6)]
        cols = [x for x in range(W) if not 2 + 2 * cw <= x < W - 2]
        rows = [*range(1, 8), *floor[:2 * ch], H - 6, *range(H - 6, H)]
        assert (len(cols), len(rows)) == ((60, 70) if i == 1 else (30, 7 + 2 * ch + 7)), (i, len(cols), len(rows))
        maps.MADE[FLOOR + i] = made(k, cols, rows + [None] * 2, [(n, 1, 2 * j, len(rows)) for j, n in enumerate(STATES) if n is not None])


make()


def convert(k):
    """valley.convert of a made map, without its rows of stamps: (picture, palette, layers, size, the states' words)"""
    w, h = maps.size(maps.sections(k)); img, day, night, layers, frames = valley.convert(k, 0, w, None, 0, h); assert day == night and not frames
    h -= 2; words = [[0x3FF, 0x3FF] + [layers[1][(h + r) * w + 2 * j + c] for r in (0, 1) for c in (0, 1)] for j in range(len(STATES))]
    return img, day, [l[:w * h] for l in layers], (w, h), words


# --- the scripts
LIKE = 52                                        # the music: FoMT's mines'
IN, NOTE, NEXT = FLAG + 8, FLAG + 9, FLAG + 10   # one is in the mine; what the Goddess comes for (1 a last floor, else its number); Carter may find the next
DOWN, UP = 0, 1
AT_DOOR = (128, 208)                             # the first floor's way in, and out to the dig site
SITE_IN = (128, 200)
TA_DA = "Tadaaaaa!!\\x05\\x0C"
GODDESS = {"LAST": TA_DA + "You reached the\\r\\nlowest level!\\x05\\x0CThat's all. I don't have\\r\\nanything for you.\\r\\nNo special presents.\\x05",     # HMDS's 808 (its lines
           "LAST_ALL": TA_DA + "You reached the\\r\\nlowest level!\\x05\\x0CYou've worked really hard.\\r\\nThat's all.\\x05\\x0CI don't have\\r\\nanything for you.\\r\\nNo special presents.\\x05",   # broken for FoMT's box), 811
           "ROUND": TA_DA + "You're at level \\xFF%\\r\\nunderground. That's all!\\x05\\x0CIt keeps going down from\\r\\nhere. Good luck and\\r\\nkeep digging!\\x05"}    # 812 on


def fomt(n): return (places.ROOT / f"analysis/scripts/fomt/{n:04d}.mary").read_text()


def going_down():
    """FoMT's 978 (the stairs down) from its choice on: (its consts and vars, the floor gone down with the minute it takes and the
    morning that may come, ours after it: the Goddess at a last or a round floor, else the level's number)"""
    src = fomt(978); body = src[src.index("    const "):src.rindex("}")]
    a, b = body.index("            Proc034(3, 1)"), body.index("            var_1 = GetEntityLocation(0)")
    after = f"""            var_1 = Func03E({NOTE})
            if var_1 >= 1
            {{
                Proc036(1, 0)
                Proc034(1, 1)
                PlaySong(0, 190)
                TalkOpen()
                Proc02D(31)
                Proc030(57)
                if var_1 >= 2
                {{
                    Proc039(0, var_1)
                    Proc024(ROUND)
                }}
                else if Func03E({FLAG}) == 4
                {{
                    TalkMessage(LAST_ALL)
                }}
                else
                {{
                    TalkMessage(LAST)
                }}
                TalkClose()
                Proc035(1, 1)
            }}
            else
            {{
                Proc039(0, Func03E({FLAG + 1}))
                TalkOpen()
                Proc024(LEVEL)
                TalkClose()
            }}
"""
    consts = "".join(f'    const {k} = "{v}"\n' for k, v in {**GODDESS, "LEVEL": "Underground in the valley's\\r\\nmine, level \\xFF%\\x05",
                     "FELL": "You fell down the hole!\\x05\\x0CYou fell \\xFF% floors.\\x05", "FELL_ONE": "You fell down the hole!\\x05"}.items())
    head = "".join(l + "\n" for l in body[:a].splitlines() if l.lstrip().startswith(("const", "var "))).replace("    var var_0", consts + "    var var_0", 1)
    return head, body[body.index("    TalkOpen()"):a], body[a:b], after


def stairs():
    head, asked, down, after = going_down()
    return head + asked + down + after + "        }\n        case 2\n        {\n        }\n    }\n"


def hole():
    """stepping into a hole: down as many floors as FLAG + 3 says, which costs as much stamina (HMDS's; never the last of it)"""
    head, _, down, after = going_down(); head = head.replace("var var_0", "var var_7, var_8, var_0", 1)
    return head + f"    var_7 = Func03E({FLAG + 3})\n" + down + f"""            var_8 = Func03E(10) - 1
            if var_7 < var_8
            {{
                var_8 = var_7
            }}
            Proc05C(0 - var_8, 0)
            TalkOpen()
            if var_7 >= 2
            {{
                Proc039(0, var_7)
                Proc024(FELL)
            }}
            else
            {{
                TalkMessage(FELL_ONE)
            }}
            TalkClose()
""" + after


def surface():
    """FoMT's 977 in our mine: back to the dig site, below the mine's doorway"""
    return f"""    var var_0
    var_0 = Func03E({FLAG}) * 64 - 32
    Proc034(2, 1)
    Proc016({HUB_LOCATION}, var_0, 72)
    SetEntityPosition(0, var_0, 72, 0)
    Proc035(2, 1)
"""


def enter(n):
    return places.step(UP, f"Proc034(2, 1)\nProc03F({FLAG}, {n})\nProc138(0, 0)\nProc016(52, {AT_DOOR[0]}, {AT_DOOR[1] - 16})\n"
                           f"SetEntityPosition(0, {AT_DOOR[0]}, {AT_DOOR[1] - 16}, 1)\nProc035(2, 1)\n")


HAMMER, BLOWS, CRASH = 186, (125, 131), (129, 125, 128)   # FoMT's hammer swung; HMDS's sounds of it and of the wall (FoMT's numbers are the same)


def opening(carter, title, face):
    """(consts, the body of the way into the dig site): HMDS's 638-641: early in the morning or late at night, before he works
    there or after, Carter comes in behind the farmer, who has a hammer (as in HMDS nothing happens without one): he has found a
    tunnel, the farmer breaks the wall by him, and the next mine is open. HMDS's places, by the doorway that comes"""
    from . import people, dstext, lumina, rock
    s = dstext.strings(638); k = [p[0] for p in people.PEOPLE].index("Carter"); stand = people.ANIM + 8 * k; walk = stand + 4
    s[5] = s[5].replace(b"I'll try to find more!\x05\x0cWell then,\nI'm going home.", b"I'll try to find more!\x05\x0cWell then, I'm going home.")
    consts = "".join(f'const DIG_{n} = "{people.fomt_text(s, [n])}"\n' for n in range(6)) + "var var_7, var_8, var_9, var_6, var_5, var_4, var_3\n"  # var_4: the way to the doorway, var_3: back
    say = lambda n, e: f"TalkOpen()\nProc02D({title})\nProc030({face(e)})\nTalkMessage(DIG_{n})\nTalkClose()\n"
    def go(who, face, x=None, y=None):           # (Proc008 and Proc00A turn nobody: Seth saw them slide sideways, 2026-12-29)
        anim = (walk, stand) if who else (rock.FARMER[2], rock.FARMER[1])
        return f"SetEntityFacing({who}, {face})\nSetEntityAnim({who}, {anim[0]})\n" + (f"Proc008({who}, {x}, 1)\n" if y is None else f"Proc00A({who}, {y}, 1)\n") + f"Proc00C({who})\nSetEntityAnim({who}, {anim[1]})\n"
    turn = lambda who, f: f"SetEntityFacing({who}, {f})\n"
    put = lambda who, x, y, f: f"SetEntityPosition({who}, {x}, {y}, {f})\nSetEntityFacing({who}, {f})\n" + (f"SetEntityAnim({who}, {stand})\n" if who else "")
    LEFT, RIGHT = 2, 3; c = carter
    scene = (f"Proc034(2, 1)\nProc016({HUB_LOCATION}, 104, 128)\n" + lumina.EVENT("") + put(0, 104, 128, UP) + f"Proc037({rock.SWAPPED})\n" + lumina.AGAIN("")
             + put(c, 128, 208, UP) + "Proc037(2)\nProc035(2, 1)\nProc037(60)\n" + say(0, 0) + "Proc037(30)\n" + turn(0, DOWN) + "Proc037(30)\n" + go(c, UP, y=128) + turn(0, RIGHT) + turn(c, LEFT)
             + "Proc037(30)\n" + say(1, 0) + "SetEntityAnim(0, 510)\nProc037(60)\nSetEntityAnim(0, 402)\nProc037(30)\n" + say(2, 1)
             + f"var_7 = Func03E({FLAG + 2}) + 1\nvar_8 = var_7 * 64 - 32\nvar_9 = var_8 + 24\nvar_6 = {LEFT}\nvar_5 = {RIGHT}\nvar_4 = {LEFT}\nvar_3 = {RIGHT}\nif var_7 >= 3\n{{\nvar_4 = {RIGHT}\nvar_3 = {LEFT}\n}}\nif var_7 == 4\n{{\nvar_9 = var_8 - 24\nvar_6 = {RIGHT}\nvar_5 = {LEFT}\n}}\n" + go(c, UP, y=104) + turn(0, UP) + "Proc017(var_8, 104, 2)\n" + go(c, "var_4", x="var_9") + go(c, UP, y=72) + turn(c, DOWN) + "Proc017(var_8, 72, 2)\nProc018()\nProc037(30)\n" + say(3, 0) + "Proc037(30)\n"
             + go(0, UP, y=88) + go(0, "var_4", x="var_8") + turn(0, "var_5") + say(4, 0) + go(0, UP, y=72) + turn(0, UP) + turn(c, "var_6") + "Proc037(60)\n"
             + "".join(f"SetEntityAnim(0, {HAMMER})\nPlaySong(0, {n})\nProc037(30)\nSetEntityAnim(0, 402)\nProc037(15)\n" for n in BLOWS) + "Proc034(2, 1)\n" + "".join(f"PlaySong(0, {n})\nProc037(30)\n" for n in CRASH)
             + f"Proc03F({FLAG + 2}, var_7)\nProc016({HUB_LOCATION}, var_8, 80)\n" + put(0, "var_8", 80, UP) + f"SetEntityAnim(0, 402)\nProc037({rock.SWAPPED})\n" + lumina.AGAIN("")
             + put(c, "var_9", 80, "var_6") + "Proc037(2)\nProc035(2, 1)\nProc037(60)\n" + turn(0, "var_5") + say(5, 1) + "Proc037(30)\n"
             + go(c, DOWN, y=112) + go(c, "var_3", x=128) + go(c, DOWN, y=208) + f"Proc00F({c})\nProc037(30)\nProc017(GetEntityX(0), GetEntityY(0), 2)\nProc018()\n" + lumina.AGAIN(""))
    return consts, f"if Func03E({NEXT}) == 2 && (Func03E(3) < 8 || Func03E(3) >= 21)\n{{\n{scene}}}\nelse\n{{\n{places.warp(HUB_LOCATION, *SITE_IN, UP)}}}\n"


def door():
    """(the piece outdoors with the cave door, x0, y0 of it)"""
    from . import interiors
    return interiors.piece_of(CAVE, DOOR[0][0], DOOR[0][1] + 1)


HUB_LOCATION = None                              # set below: the last of the DS build's places


def out_of_site():
    i, x0, y0 = door(); return places.step(DOWN, places.warp(valley.LOCATION[i], 8 * (DOOR[1][0] - x0), 8 * (DOOR[0][1] + 2 - y0), DOWN))


def set_door():
    """the cave door outdoors: a way in (valley.STEPS, before the valley is made)"""
    global HUB_LOCATION
    from . import interiors
    HUB_LOCATION = max(interiors.LOCATION.values()) + 1; i, _, _ = door()
    for c in DOOR: valley.STEPS.setdefault(i, {})[c] = places.step(UP, places.warp(HUB_LOCATION, *SITE_IN, UP))


set_door()


def terrain(k, b, scripts):
    w, h = maps.size(maps.sections(k)); attr = maps.sections(k)["attr"]; out = []; h -= 2
    for y in range(h):
        for x in range(w):
            c = attr[y * w + x]; mat = next((n + 1 for n, m in enumerate(MATS) if k < FLOOR and n < k - HUB and m - 1 <= x < m + 3), None)      # the doorway's whole width
            if c == 0x10: out.append(scripts["out" if k < FLOOR else "up"] << 2)
            elif mat and y == 7: out.append(scripts[mat] << 2)
            else: out.append(0 if c in valley.WALKABLE else valley.SOLID)
    return out


MADE = {}                                        # what install() needs: the hole's script, the floors' words, the maps' numbers


def add_mine(rom, b):
    """b: places.Builder (the last of the places: its numbers come after all the others')"""
    import romance
    scripts = {"out": b.script(out_of_site()), "up": b.script(places.step(DOWN, "Proc038(977)\n")), **{n: b.script(enter(n)) for n in range(1, 5)}}
    MADE["hole"] = b.script(hole()); MADE["words"] = []; MADE["site"] = []; records = {}
    from . import people
    names = [p[0] for p in people.PEOPLE]; k = names.index("Carter"); used = people.faces_used()
    first = struct.unpack_from("<H", rom, people.FACES_PACK - 0x08000000)[0]
    head, body = opening(people.PEOPLE[k][1], people.NAME + k, lambda e: first + used.index(("Carter", e)))
    for c in DOOR: b.scripts[valley.SCRIPTS[door()[0], "step", c]] = head + places.step(UP, body)
    b.wrap(978, IN, b.script(stairs())); b.wrap(977, IN, b.script(surface()))
    for k in (*range(HUB, HUB + 5), *range(FLOOR, FLOOR + 4)):
        img, pal, layers, (w, h), words = convert(k); codes, index = trail.codes_of(terrain(k, b, scripts))
        i, p = b.space.put(places.pack(img)), b.space.put(places.pack(pal))
        records[k] = places.record(b.space, i, p, p, layers, codes, index, w, h, 1)
        MADE["words" if k >= FLOOR else "site"].append(words)
    first = b.place([records[HUB + n] for n in range(4)], LIKE); assert first == HUB_LOCATION, first
    b.place([records[FLOOR + n] for n in range(4)], LIKE); b.place([records[HUB + 4]] * 2, LIKE)   # maps only: nobody goes there
    at = places.FIRST_MAP + 4 * (first - places.FIRST_PLACE); MADE["maps"] = at
    b.extra.append(install)


def finds():
    """what the hoe finds at the dig site: HMDS's own table (0215E50C): six rows (the seasons of years 1-4, year 5, from year 6
    on: 02100F38), in each the least and the most of its ten finds: Bracelet, Necklace, Earrings, Brooch, Dress, Facial
    Pack, Skin Lotion, Sunblock, Perfume, coins (their numbers: 0215E4F8, the map's: 0215E4F4)"""
    from . import nds
    a = nds.arm9(); at = 0x15E50C; assert a[at - 24:at] == struct.pack("<12H", SITE, 0, 0x48, 0x4D, 0x4B, 0x49, 0x4A, 0x4C, 0x4F, 0x50, 0x4E, 0x1B)
    return a[at:at + 120]


JUMPS = {0x15E64: ("mine_next_hook", "501c8046161c333e"), 0x17128: ("mine_placed_hook", "002150463538fe28"), 0xD8120: ("mine_warped_hook", "002150463538fe28"), 0x3A8D0: ("mine_map_hook", "002c01d1382027e1"),
         0xA6808: ("mine_redraw_hook", "5a683d2a01d900f0"), 0x9E0AC: ("mine_cell", "00b5d3009b1adb00"), 0x9DA00: ("mine_item", "f0b5474680b484b0"),
         0x1C198: ("mine_at", "f0b54f464646c0b4"), 0x25B64: ("mine_give_hook", "70b58ab0061c2229")}
LONG = {0x9D168: ("mine_fill", "f0b557464e464546e0b48ab082460091"), 0x9D8E8: ("mine_dig", "f0b557464e464546e0b482b0061c9246")}
BY = {"mine_cell": 3, "mine_item": 3, "mine_map_hook": 1, "mine_at": 3, "mine_give_hook": 2}                    # the register for the jump where r0 holds something


def install(rom, space):
    from . import people
    d = places.ROOT / "build/obj"; old = {"OLD_LOCATION": places.u32(rom, 0x3A90C)}; assert old["OLD_LOCATION"] & 1
    for name, at in (("OLD_GET", people.GET_FLAG), ("OLD_SET", people.SET_FLAG)):
        assert struct.unpack_from("<HH", rom, at) == (0x4B00, 0x4718), hex(at); old[name] = places.u32(rom, at + 4)
    words = space.put(b"".join(struct.pack("<6H", *w) for floor in MADE["words"] for w in floor), 4); at = MADE["maps"]
    site = space.put(b"".join(struct.pack("<6H", *w) for m in MADE["site"] for w in m[:2]), 4); odds = space.put(finds(), 4)
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    code_at = places.BASE + ((len(space.data) + 15) & ~15)
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-fno-tree-loop-distribute-patterns", "-nostdlib", *(f"-D{k}={v:#x}" for k, v in old.items()),
        f"-DMINE_AT={AT:#x}", f"-DMINE_FLAG={FLAG}", f"-DHUB_LOCATION={HUB_LOCATION}", f"-DHOLE_SCRIPT={MADE['hole']}", "-DMINE_FLOORS=" + ",".join(map(str, FLOORS)),
        "-DMINE_MAPS=" + ",".join(str(at + 4 + i) for i in range(4)), "-DHUB_MAPS=" + ",".join(map(str, [*range(at, at + 4), at + 8])), f"-Wl,--defsym=mine_words={words:#x},--defsym=site_words={site:#x},--defsym=site_odds={odds:#x}",
        f"-Wl,-Ttext={code_at:#x},-e,0,--build-id=none", places.ROOT / "mod/ds/asm/mine.c", "-lgcc", "-o", d / "mine.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "mine.elf", d / "mine.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "mine.elf").splitlines() if len(l.split()) == 3}
    code = (d / "mine.bin").read_bytes(); assert space.put(code, 16) == code_at
    for a, (name, was) in JUMPS.items():
        assert rom[a:a + 8].hex() == was, (hex(a), rom[a:a + 8].hex()); struct.pack_into("<HHI", rom, a, 0x4800 | BY.get(name, 0) << 8, 0x4700 | BY.get(name, 0) << 3, sym[name] | 1)
    for a, (name, was) in LONG.items():          # push {r4} / ldr r4, [pc, #8] / mov r12, r4 / pop {r4} / bx r12 / nop / .word (as savetail.py's)
        assert rom[a:a + 16].hex() == was, (hex(a), rom[a:a + 16].hex()); struct.pack_into("<6HI", rom, a, 0xB410, 0x4C02, 0x46A4, 0xBC10, 0x4760, 0x46C0, sym[name] | 1)
    struct.pack_into("<I", rom, 0x3A90C, sym["mine_hub_hook"] | 1)
    # whether a tool falls on a mine's ground (a location of 52-563): the dig site's too
    # (ldr r0, [pc, #4] / bx r0 / nop / .word, off a word's bounds)
    assert rom[0x2FC3A:0x2FC46].hex() == "332a03dd15488242" "00dc0123"; struct.pack_into("<3HIH", rom, 0x2FC3A, 0x4801, 0x4700, 0x46C0, sym["mine_ground_hook"] | 1, 0x46C0)
    for a, name in ((people.GET_FLAG, "mine_get_hook"), (people.SET_FLAG, "mine_set_hook")): struct.pack_into("<I", rom, a + 4, sym[name] | 1)
    # a cell's sixth state: FoMT's switch over five made one over six
    assert places.u32(rom, 0xAA5D8) == 0x080AA5DC and rom[0xAA5C8:0xAA5CC].hex() == "042856d8"
    table = space.put(rom[0xAA5DC:0xAA5F0] + struct.pack("<I", sym["mine_hole"] & ~1), 4)       # (mov pc: no mark)
    struct.pack_into("<I", rom, 0xAA5D8, table); rom[0xAA5C8] = 5
    print(f"mine: {len(code)} bytes of code, the dig site at {HUB_LOCATION}")


def preview(path):
    from PIL import Image
    from mapdata import draw
    shots = []
    for k in (HUB, HUB + 4, FLOOR, FLOOR + 3, FLOOR + 2, FLOOR + 1):
        img, day, layers, (w, h), words = convert(k); layers = [list(l) for l in layers]
        if k >= FLOOR:
            for j in range(1, 6):
                for i in range(4): layers[1][(9 + i // 2) * w + 2 + 4 * j + i % 2] = words[j][2 + i]
        shots.append(draw(img, day, layers, w, h))
    out = Image.new("RGB", (sum(s.width + 8 for s in shots), max(s.height for s in shots)), (120, 0, 0)); x = 0
    for s in shots: out.paste(s, (x, 0)); x += s.width + 8
    out.save(path)
