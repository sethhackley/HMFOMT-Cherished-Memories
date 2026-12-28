"""The save's unused tail (Seth's wish, 2026-12-24): 2 KB more saved with the game, for the valley's people and more.

A save slot is FoMT's game object (0x34F4 bytes) with its size and byte sum, 0x34FC bytes of the slot's 0x3FEC: the
last 2800 bytes of each slot were never written (0xFF in every save). The game object is made EXTRA bytes larger (its
three allocations: the two loads and the new game), and asm/savetail.c saves those bytes (the game pointer + 0x34F4,
people.c's g) after the slot's own data and reads them back with the slot, behind a header that says they belong to it.
The heap's least free space seen in the emulator (2026-12-24, a walk of FoMT's heap every frame through the test saves,
the weddings, the beach festivals): 8,596 bytes, in the King's church wedding; less EXTRA, about 6.5 KB is left.

Hooks: each function's first 16 bytes become a jump to savetail.c (as patches.py's DRAW_FUNC), whose trampolines run
the 8 instructions displaced and go on in FoMT's code: 080115B0 (a slot written: the diary's save), 08011650 (a slot
read: a save loaded, or looked at on the title screen), 08010358 (a new game's object), 080D4178
(a loaded game copied over the one being played: the diary in the house)."""
import struct

EXTRA = 0x800                                    # bytes kept past the game object (Seth chose 2 KB)
MAGIC = 0x31584D43                               # "CMX1": Cherished Memories' extra, layout 1
SIZE, SLOT, AT = 0x34F4, 0x3FEC, 0x34FC          # FoMT's game object, a slot, where ours begins in it
STORE_AT = 4096                                  # people.c's STORE numbers from here: the block's bytes (STORE's own end at 1075)
OLD_RESIDENTS = (937, 983)                       # where Muffy's and Griffin's were (people.RESIDENTS_STORE, a day: "VR" first):
                                                 # savetail.c moves a save's from there to the block's start on loading
SIZES = (0x08004118, 0x080044B8, 0x080D6D78)     # the literal 0x34F4 each allocation of the object reads (once each)
HOOKS = {0x080115B0: ("savetail_save", "orig_save", "f0b5474680b482b0071c0d1c141ca046"),
         0x08011650: ("savetail_load", "orig_load", "f0b557464e464546e0b486b0071c0591"),
         0x08010358: ("savetail_make", "orig_make", "f0b557464e464546e0b4aab012909246"),
         0x080D4178: ("savetail_copy", "orig_copy", "f0b557464e464546e0b482b0051c0e1c")}
assert AT + 12 + EXTRA <= SLOT                   # the header and the block fit the slot's unused bytes


def add_savetail(rom, b):
    """b: places.Builder: the code when the places are put in"""
    b.extra.append(install)


def install(rom, space):
    import subprocess
    from . import places
    d = places.ROOT / "build/obj"
    for a in SIZES:
        assert struct.unpack_from("<I", rom, a - 0x08000000)[0] == SIZE, hex(a)
    for a, (_, _, was) in HOOKS.items():
        assert rom[a - 0x08000000:a - 0x08000000 + 16].hex() == was, (hex(a), rom[a - 0x08000000:a - 0x08000000 + 16].hex())
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    code_at = places.BASE + ((len(space.data) + 15) & ~15)
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-nostdlib",
        f"-DEXTRA={EXTRA:#x}", f"-DMAGIC={MAGIC:#x}", f"-DOLD_AT={OLD_RESIDENTS[0]}", f"-DOLD_END={OLD_RESIDENTS[1]}",
        f"-Wl,-Ttext={code_at:#x},-e,0,--build-id=none", places.ROOT / "mod/ds/asm/savetail.c", "-lgcc", "-o", d / "savetail.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "savetail.elf", d / "savetail.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "savetail.elf").splitlines() if len(l.split()) == 3}
    code = (d / "savetail.bin").read_bytes()
    assert space.put(code, 16) == code_at
    for a, (hook, orig, was) in HOOKS.items():
        o = sym[orig] - code_at
        assert code[o:o + 16].hex() == was, (orig, code[o:o + 16].hex())     # the trampoline runs exactly what it displaced
        # push {r4} / ldr r4, [pc, #8] / mov r12, r4 / pop {r4} / bx r12 / nop / .word hook
        struct.pack_into("<6HI", rom, a - 0x08000000, 0xB410, 0x4C02, 0x46A4, 0xBC10, 0x4760, 0x46C0, sym[hook] | 1)
    for a in SIZES:
        struct.pack_into("<I", rom, a - 0x08000000, SIZE + EXTRA)
    print(f"save tail: {EXTRA} bytes kept past the game object, {len(code)} bytes of code")
