"""New outdoor places of the DS build: location numbers, maps, hooks, and the scripts that walk between them.

A place is a location number from FIRST_PLACE with two maps, spring-to-fall and winter, after the basement's (maps 66-69).
DS content lives from BASE (the main build's last 4 MB, empty there) to the DS build's end (32 MB).
"""
import pathlib, re, struct, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "mod"))
import basement, romance
from mapdata import pack

BASE, END = 0x08C00000, 0x0A000000              # the DS build is 32 MB (build.py): its last 20 MB
FIRST_PLACE = basement.LOCATION + 4            # 580: after the basement's 576-579
FIRST_MAP = basement.FIRST_MAP + 4             # 70
MAP_TABLE_REF = 0xA46A8
SCRIPT_TABLE_REFS = (0x3F89C, 0xDFD20, 0xE0534)
HEAD = '#include "tools/mary/goodies/lib_fomt.txt"\nscript {0} DS_{0}\n{{\n'


class Space:
    """Data for the ROM's last 4 MB, put in place at the end."""
    def __init__(s): s.data = bytearray()
    def put(s, b, align=4):
        while len(s.data) % align: s.data.append(0)
        at = BASE + len(s.data); s.data.extend(b); return at
    def write(s, rom):
        o = BASE - 0x08000000; assert len(rom) >= o + len(s.data) and BASE + len(s.data) <= END
        assert rom[o:o + len(s.data)] == b"\xff" * len(s.data); rom[o:o + len(s.data)] = s.data


def warp(location, x, y, facing):
    return f"Proc034(2, 1)\nProc016({location}, {x}, {y})\nSetEntityPosition(0, {x}, {y}, {facing})\nProc035(2, 1)\n"


def step(facing, body):
    """A step-on script: only when walking the given way (0 down, 1 up, 2 left?, 3 right?)"""
    return f"if GetEntityFacing(0) == {facing}\n{{\n{body}}}\n"


def u32(rom, a): return struct.unpack_from("<I", rom, a)[0]


def record(space, img, pal, night, layers, codes, terrain, w, h, flag):
    """A map's 40 bytes. img, pal, night: packed data already in the ROM; layers: three lists of tile words; codes: tile
    codes (bit 0 solid, 1 water, 2-16 step-on script, 17+ press-A script); terrain: a code's index for each tile; flag: 0 outdoors"""
    hw = lambda l: struct.pack(f"<{len(l)}H", *l)
    return struct.pack("<8I2HI", img, pal, night, *(space.put(pack(hw(l))) for l in layers),
                       space.put(struct.pack(f"<{len(codes)}I", *codes)), space.put(bytes(terrain)), w, h, flag)


class Builder:
    """Collects the DS build's places, map changes and scripts from each addition; install() puts them in once."""
    def __init__(s): s.space, s.maps, s.scripts, s.like, s.changed, s.anims, s.extra, s.raw, s.wraps = Space(), [], {}, [], {}, [], [], {}, {}
    def script(s, body=""):
        """a new script number (its body can be set later with s.scripts[n] = ...)"""
        n = romance.COUNT + len(s.scripts); s.scripts[n] = body; return n
    def wrap(s, k, flag, other):
        """script k runs the other while flag is 1, in front of what is in its place already (another's wrap)"""
        if k in s.wraps:
            f, o = s.wraps[k]
            other = s.script(f"    if Func03E({flag}) == 1\n    {{\n        Proc038({other})\n    }}\n    else if Func03E({f}) == 1\n    {{\n"
                             f"        Proc038({o})\n    }}\n    else\n    {{\n        Proc038(MOVED({k}))\n    }}\n"); flag = romance.TRUE
        s.wraps[k] = (flag, other)
    def place(s, records, like, anims=None):
        """a new location: its map records, two (spring to fall, winter) or four (spring, summer, fall, winter);
        like: the game's location whose music it plays; anims: for each record, its animations (at most 3, the
        scene's slots), each (first tile, tiles of the frames one after the other, tiles a frame, delay in frames)"""
        anims = list(anims or [()] * len(records)); assert len(anims) == len(records) in (2, 4)
        if len(records) == 2: records, anims = [records[0]] * 3 + [records[1]], [anims[0]] * 3 + [anims[1]]
        s.maps += records; s.like.append(like)
        made = {}
        for m in anims:
            m = tuple(m or ()); assert len(m) <= 3
            if not m: s.anims.append(0); continue
            if m not in made:                    # the same animations (another season's map): put in once
                entries = []
                for first, frames, n, delay in m:
                    count = len(frames) // (32 * n); assert count * 32 * n == len(frames)
                    data = s.space.put(struct.pack("<HH", n, count) + frames)
                    entries.append(s.space.put(struct.pack("<III", first, data, delay)))
                made[m] = s.space.put(struct.pack(f"<{len(entries) + 1}I", *entries, 0))
            s.anims.append(made[m])
        return FIRST_PLACE + len(s.like) - 1
    def change(s, n, record): s.changed[n] = record
    def install(s, rom): install(rom, s.space, s.maps, s.scripts, s.like, s.changed, s.anims, s.extra, s.raw, s.wraps)


def no_empty_boxes(text):
    """a script without the boxes opened and closed again with nothing said in them, which flash up (Seth, 2026-12-31, Leia's purple
    event: "I caught a glimps of an empty text box popping up and closing"): a line without a speaker gets a box of its own, and
    the one before it may have been opened just for it (bar.py's and rock.py's say)"""
    n = 1; count = 0
    while n:
        text, n = re.subn(r"(?m)^[ \t]*TalkOpen\(\)\s+(?:(?:Proc02D|Proc030|Proc032)\(\w+\)\s+)*TalkClose\(\)[ \t]*\n", "", text); count += n
    return text, count

def install(rom, space, maps, scripts, like, changed=None, anims=None, extra=(), raw=None, wraps=None):
    """maps: [record] four per place (spring, summer, fall, winter); like: for each place, the game's own location whose music
    it plays; changed: {map number: record} for the game's own maps; scripts: {number: body}, numbers from romance.COUNT;
    extra: more code, each extra(rom, space) after the places' (people.py); raw: {number: compiled script} in place of a body;
    wraps: {a script there: (flag, another)}: while the script flag is 1 the script runs the other instead (king_scenes.py).
    The hooks, tables and data are put in place."""
    assert len(like) == len(maps) // 4
    # the map table: what is there (the game's 66 and the basement's 4) and ours
    old = u32(rom, MAP_TABLE_REF) - 0x08000000
    table = bytearray(rom[old:old + 40 * FIRST_MAP])
    for n, r in (changed or {}).items(): table[40 * n:40 * n + 40] = r
    for r in maps: table += r
    struct.pack_into("<I", rom, MAP_TABLE_REF, space.put(bytes(table)))
    # the script table: the main build's and ours
    old = u32(rom, SCRIPT_TABLE_REFS[0]) - 0x08000000; n = romance.COUNT
    table = bytearray(rom[old:old + 4 * n]); assert len(scripts) == 0 or min(scripts) == n
    moved = {f"MOVED({k})": str(n + len(scripts) + i) for i, k in enumerate(wraps or {})}   # a wrapping script's way on to
    empty = {}
    for k in range(n, n + len(scripts)):                                  # the one it wraps (lumina.py's morning visit)
        text = re.sub(r"MOVED\(\d+\)", lambda m: moved[m[0]], scripts[k]); text, empty[k] = no_empty_boxes(text)
        table += struct.pack("<I", space.put((raw or {})[k] if k in (raw or {}) else romance.compile_text(HEAD.format(k) + text + "}\n")))
    print('empty talk boxes taken out of', {k: v for k, v in empty.items() if v})
    for k, (flag, other) in (wraps or {}).items():                       # the script itself goes on under a new number
        assert k < n and other >= n; moved = len(table) // 4; table += table[4 * k:4 * k + 4]
        assert moved == n + len(scripts) + list(wraps).index(k)
        body = f"    if Func03E({flag}) == 1\n    {{\n        Proc038({other})\n    }}\n    else\n    {{\n        Proc038({moved})\n    }}\n"
        struct.pack_into("<I", table, 4 * k, space.put(romance.compile_text(HEAD.format(k) + body + "}\n")))
    at = space.put(bytes(table))
    for a in SCRIPT_TABLE_REFS:
        assert u32(rom, a) - 0x08000000 == old; struct.pack_into("<I", rom, a, at)
    # the hooks, in front of the ones there
    d = ROOT / "build/obj"; d.mkdir(exist_ok=True)
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    hooks = {0x3A908: (0x4800, "location_hook", "OLD_LOCATION"), 0x1A068: (0x4900, "terrain_hook", "OLD_TERRAIN")}
    old = {}
    for at, (ldr, _, name) in hooks.items():
        assert struct.unpack_from("<H", rom, at)[0] == ldr; old[name] = u32(rom, at + 4)
    (d / "places_like.inc").write_text("".join(f"    .byte {n}\n" for n in like))
    anims = anims or [0] * len(maps); assert len(anims) == len(maps)
    (d / "places_anims.inc").write_text("".join(f"    .word {a:#x}\n" for a in anims))
    code_at = BASE + ((len(space.data) + 15) & ~15)
    defs = [f"--defsym={k}={v:#x}" for k, v in old.items()] + [f"--defsym=FIRST_PLACE={FIRST_PLACE}", f"--defsym=FIRST_MAP={FIRST_MAP}", f"--defsym=PLACES={len(maps) // 4}"]
    run("arm-none-eabi-as", "-mcpu=arm7tdmi", f"-I{d}", *defs, ROOT / "mod/ds/asm/places.s", "-o", d / "places.o")
    run("arm-none-eabi-ld", f"-Ttext={code_at:#x}", "-e", "0", d / "places.o", "-o", d / "places.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", d / "places.elf", d / "places.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "places.elf").splitlines() if len(l.split()) == 3}
    assert space.put((d / "places.bin").read_bytes(), 16) == code_at
    for at, (_, name, _) in hooks.items(): struct.pack_into("<I", rom, at + 4, sym[name] | 1)
    # the music: 0801D9F8 adds r2, r0, #0 / adds r1, r2, #0 / subs r1, #52 / ldr r0, =0x1FF
    assert rom[0x1D9F8:0x1DA00] == bytes.fromhex("021c111c34390648"), rom[0x1D9F8:0x1DA00].hex()
    struct.pack_into("<HHI", rom, 0x1D9F8, 0x4900, 0x4708, sym["music_hook"] | 1)
    # animated tiles: 080A4C20 ldr r0, [r2, #4] / cmp r0, #63 / bls / b, and 080A5200 the same with r6 and 65
    for at, old_bytes, name in ((0xA4C20, "50683f2800d98be1", "anim_timer_hook"), (0xA5200, "7068412800d929e2", "anim_copy_hook")):
        assert rom[at:at + 8] == bytes.fromhex(old_bytes), hex(at)
        struct.pack_into("<HHI", rom, at, 0x4800, 0x4700, sym[name] | 1)     # ldr r0, [pc] / bx r0 / .word
    for more in extra: more(rom, space)
    space.write(rom)
