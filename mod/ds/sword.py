"""Harvest Moon DS's Legendary Sword (Seth, 2026-12-29): behind the boulder of mine 2's floor 25 (Seth; HMDS's: the last, 255), for a farmer who knows one
tool through and through (HMDS's script 646). In FoMT a tool of its own, number 82, used as the sickle is, with HMDS's own swing (sword_swing.py), but for what it does:
nothing to the field, no stamina spent (Seth; mine.c's farmer_change), and to the mines' dark animals twice the harm of any other, over a wider reach (asm/dark.c; HMDS: 020ECD58).
Its picture is HMDS's own (item/item.bin 8), in the bag, in the farmer's hand and in its chamber."""
import struct
from . import bar, lumina, nds, places, rock

TOOL, NONE = 82, 81                              # FoMT's tools are 0-80, 81 is an empty place
SCRIPT, PICTURE = 646, 8
INFO, ROW = 0x080EAB0C, 12                       # FoMT's table of tools: name, icon (u16), what it says
INFO_REFS = (0xDB5C, 0xDB88, 0xDBB4)
LIMITS = {0xDB3A: 0x2A50, 0xDB66: 0x2A50, 0xDB92: 0x2A50, 0x2C9C6: 0x2850}      # cmp r2/r0, #80: name, icon, words; a tool used
ADD = {0xB5B0: "502e01dd", 0xFED2: "502e01dd"}   # cmp r6, #80 / ble: put in the tool chest, in the rucksack
USES, USES_REF, UNKNOWN = 0x2C9DC, 0x2C9D8, 0x0802CC8A      # what each tool does (81 of code), as the sickle's; an unknown one
PLACE = 14                                       # HMDS's feet of what lies at (128, 122): FoMT's animations stand on them
AT = (128, 122)
FLAG = 11                                        # mine.c's (mine.FLAG +): 0 not good enough, 1 it is the farmer's, 2 and it goes to the Tool
                                                 # Box (no room), 3 has it, 4 no room there either; set: given
WORDS = b"With it you will be able\nto face the dark creatures\nof the mines.\x05"      # (HMDS's own second page, "to cultivate new land", is for
                                                 # its farm's cursed ground, which FoMT has not: ours)

# with a full Rucksack (Seth, 2026-12-29: HMDS sends one away without it): ours
BOXED = b"Your Rucksack is full, so\nthe sword was sent to your\nTool Box at home.\x05"


def picture():
    """(tiles, colours) of it, 16 x 16"""
    b = nds.files()["item/item.bin"]; return b[160 * PICTURE:][:128], b[160 * PICTURE + 128:][:32]


def frame(facing=None):
    """for people.pictures: (objects, tiles), its middle over the feet"""
    t, _ = picture(); return [(-PLACE & 255, 1 << 14 | -8 & 511, 0)], [t[i:i + 32] for i in range(0, 128, 32)]


def icon(rom):
    """it in FoMT's pack of items' pictures (husband.py's, after ducks.py's): its number"""
    from . import ducks, people
    pack = people.read_pack(rom, ducks.PACK - 0x08000000); o = ducks.PACK - 0x08000000
    step = lambda k: struct.unpack("<HH", pack[6][struct.unpack("<HH", pack[0][k])[1]])
    f = struct.unpack("<8H", pack[1][step(403)[0]]); tiles, colours = picture()          # where the sickle's (403) is drawn
    out = len(pack[0]); pack[0].append(struct.pack("<HH", 1, len(pack[6]))); pack[6].append(struct.pack("<HH", len(pack[1]), step(403)[1]))
    pack[1].append(struct.pack("<8H", f[0], f[1], 4, len(pack[3]), 1, len(pack[4]), 0, 0))
    pack[3] += [tiles[i:i + 32] for i in range(0, 128, 32)]; pack[4].append(colours)
    new = b"".join(struct.pack("<HH", len(p), 0) + b"".join(p) for p in pack); assert len(new) <= ducks.PACK_END - ducks.PACK, len(new)
    rom[o:ducks.PACK_END - 0x08000000] = new + b"\xff" * (ducks.PACK_END - ducks.PACK - len(new))
    return out


def install(rom, space, hook):
    """hook: mine.c's sword_hook (the use of a tool on what is ahead: none of the sickle's)"""
    text = lambda s: space.put(s.encode("latin1") + b"\0")
    o = INFO - 0x08000000; table = bytearray(rom[o:o + ROW * NONE])
    table += struct.pack("<3I", text("Broken Tool"), 457, 0)
    table += struct.pack("<3I", text("Legendary Sword"), icon(rom), text("Legendary Sword\r\nA very sharp sword found\r\ndeep within the mine."))
    at = space.put(bytes(table), 4)
    for r in INFO_REFS: assert places.u32(rom, r) == INFO; struct.pack_into("<I", rom, r, at)
    for a, was in LIMITS.items(): assert struct.unpack_from("<H", rom, a)[0] == was, hex(a); struct.pack_into("<H", rom, a, was & 0xFF00 | TOOL)
    for a, was in ADD.items():                   # every number but the empty place's
        assert rom[a:a + 4].hex() == was, (hex(a), rom[a:a + 4].hex()); rom[a] = NONE; rom[a + 3] = 0xD1
    assert places.u32(rom, USES_REF) == 0x08000000 + USES
    uses = rom[USES:USES + 4 * NONE] + struct.pack("<I", UNKNOWN) + rom[USES:USES + 4]
    struct.pack_into("<I", rom, USES_REF, space.put(uses, 4))
    # 0802FD9A: ldrb r0, [r7] / cmp r0, #13 / bls / bl: ldr r1, [pc, #4] / bx r1 / nop / .word
    assert rom[0x2FD9A:0x2FDA0].hex() == "38780d2801d9"; struct.pack_into("<3HI", rom, 0x2FD9A, 0x4901, 0x4708, 0x46C0, hook)


def scene(here, out, floor, thing, flag):
    """(consts, before, after) of coming into its chamber: HMDS's 646, then back on the floor before it (HMDS: out of the cave, from the
    mine's last floor; here half of it is still to come), out of the cave only if refused. here, out, floor: (location, x, y);
    thing: (entity, standing animation) that shows it; flag: mine.FLAG + FLAG"""
    from . import people
    s = [t for t in bar.HMDS.strings(SCRIPT)]; s[5] = s[5].split(b"\x0c")[0]
    c = {f"SWORD_{n}": people.fomt_text(s, [n]) for n in (0, 1, 4, 5, 6, 7)}; c["SWORD_WORDS"], c["SWORD_BOXED"] = people.fomt_text(s, [WORDS]), people.fomt_text(s, [BOXED])
    c["TAKE"], c["LEAVE"] = "Take the Legendary Sword.", "Don't take it."; assert max(len(c["TAKE"]), len(c["LEAVE"])) <= bar.CHOICE_MAX
    consts = "".join(f'const {k} = "{v}"\n' for k, v in c.items()) + "var var_7, var_8, var_9\n"
    say = lambda *ns: "TalkOpen()\n" + "".join(f"TalkMessage(SWORD_{n})\n" for n in ns) + "TalkClose()\n"
    walk = lambda y, speed=1: f"SetEntityAnim(0, {rock.FARMER[2]})\nProc00A(0, {y}, {speed})\nProc017({AT[0]}, {y}, {speed})\nProc00C(0)\nSetEntityAnim(0, {rock.FARMER[1]})\nProc018()\n"
    e, anim = thing; (x, y), UP, DOWN = AT, 1, 0
    put = lambda px, py: f"SetEntityPosition({e}, {px}, {py}, {DOWN})\n"
    flash = lambda a, b: f"Proc034({a}, {b})\nProc035({a}, {b})\n"
    # its flight: up, round and into the farmer's hands (HMDS's 1154-1588, a step a frame)
    path = [(x + 2 - 2 * i, y - 1 + i) for i in range(1, 12)] + [(104 + i, 134 + i) for i in range(1, 17)]
    fly = "".join(put(*p) + "Proc037(1)\n" for p in path) + "Proc037(30)\n"
    before = (f"var_7 = Func03E({flag})\n" + lumina.EVENT("") + f"SetEntityPosition(0, {here[1]}, {here[2]}, {UP})\nSetEntityFacing(0, {UP})\nProc037({rock.SWAPPED})\n"
              + lumina.AGAIN("") + f"if var_7 != 3\n{{\n{put(x, y)}SetEntityFacing({e}, {DOWN})\nSetEntityAnim({e}, {anim})\n}}\nProc037(2)\n")
    given = (f"PlaySong(0, 189)\nProc037(60)\n{fly}Proc00F({e})\n" + say(5, "WORDS") + f"SetEntityFacing(0, {DOWN})\nPlaySong(0, 191)\nSetEntityAnim(0, 66)\n"
             + put("GetEntityX(0)", "GetEntityY(0) - 26") + f"SetEntityAnim({e}, {anim})\n" + "Proc037(90)\n" + f"Proc03F({flag}, 1)\nProc00F({e})\nSetEntityAnim(0, {rock.FARMER[1]})\nProc037(30)\nif var_7 == 2\n{{\n{say('BOXED')}}}\n")
    refused = f"{walk(150)}PlaySong(0, 205)\n" + flash(1, 5) + f"Proc00A(0, 168, 5)\nProc00C(0)\n{say(4)}"
    away = lambda to: f"Proc016({to[0]}, {to[1]}, {to[2]})\nSetEntityPosition(0, {to[1]}, {to[2]}, {DOWN})\n"
    after = f"""Proc037(30)
var_9 = 0
if var_7 == 3
{{
{say(0)}}}
else
{{
{walk(168)}Proc011(0, {bar.BALLOON[2]}, 0)
Proc037(60)
{walk(156)}Proc011(0, {bar.BALLOON[3]}, 0)
Proc037(60)
TalkOpen()
TalkMessage(SWORD_1)
var_8 = TalkChoice2(TAKE, LEAVE)
TalkClose()
if var_8 != 1
{{
{say(7)}}}
else if var_7 == 0
{{
{refused}var_9 = 1
}}
else if var_7 == 4
{{
{say(6)}}}
else
{{
{given}}}
}}
Proc034(2, 1)
if var_9
{{
{away(out)}}}
else
{{
{away(floor)}}}
SetEntityAnim(0, {rock.FARMER[1]})
Proc035(2, 1)
{lumina.AGAIN("")}"""
    return consts, before, after
