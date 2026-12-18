"""The title screen: the girl beside the boy, and "Cherished Memories" in gold under the sign (mod/asm/title.c)."""
import pathlib, struct, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE, END = 0x08BF2000, 0x08BF6000
# outline, then from pale to deep gold; digits 1-8 in data/cherished.txt, drawn by analysis/title_text.py
GOLD = [(48, 20, 0), (255, 252, 208), (255, 242, 144), (255, 228, 80), (252, 208, 40), (240, 180, 16), (216, 148, 8), (184, 112, 0)]
BOY_STOPS, DOG_STOPS = 103, 137                   # 112 and 128 before: the girl stands between them, at 120

def words():
    rows = (ROOT / "mod/data/cherished.txt").read_text().split()
    assert len(rows) == 16 and all(len(r) == 160 for r in rows)
    colour = lambda c: 0 if c == "." else int(c) * 16
    tiles = [colour(rows[ty * 8 + y][part * 32 + tx * 8 + x]) for part in range(5) for ty in range(2) for tx in range(4) for y in range(8) for x in range(8)]
    parts = [(0x4000 | 0x2000 | -8 & 0xFF, 0x8000 | (part * 32 - 80) & 0x1FF, part * 16, 0) for part in range(5)]
    gold = [r >> 3 | g >> 3 << 5 | b >> 3 << 10 for r, g, b in GOLD]
    return (f"static const u16 gold[] = {{ {', '.join(map(str, gold))} }};\n"
            f"static const u8 words[] __attribute__((aligned(4))) = {{ {', '.join(map(str, tiles))} }};\n"
            f"static const u16 words_parts[] __attribute__((aligned(4))) = {{ {', '.join(str(v) for p in parts for v in p)} }};\n")

def add(rom, girl_sprite, place):
    d = ROOT / "build/obj"; (d / "title_data.h").write_text(words())
    run = lambda *a: subprocess.run(["distrobox", "enter", "fomt-dev", "--", *map(str, a)], check=True, capture_output=True, text=True).stdout
    run("arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-Wall", "-ffreestanding", "-nostdlib", f"-I{d}", f"-DGIRL_SPRITE={girl_sprite:#x}",
        f"-Wl,-Ttext={BASE:#x},-e,0,--build-id=none", ROOT / "mod/asm/title.c", "-lgcc", "-o", d / "title.elf")
    run("arm-none-eabi-objcopy", "-O", "binary", d / "title.elf", d / "title.bin")
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run("arm-none-eabi-nm", d / "title.elf").splitlines()}
    code = (d / "title.bin").read_bytes(); assert BASE + len(code) <= END
    place(rom, BASE, code)
    def patch(at, old, new):
        assert rom[at:at + len(old)] == old, (hex(at), rom[at:at + len(old)].hex()); rom[at:at + len(old)] = new
    for at, name in ((0x19D8, "title_setup"), (0x24E0, "title_draw")):
        patch(at, bytes.fromhex("f0b557464e464546"), struct.pack("<HHI", 0x4B00, 0x4718, sym[name] | 1))
    patch(0x3718, struct.pack("<I", 0x6D34), struct.pack("<I", 0x6D34 + 0x40))       # room for the girl
    patch(0x1210, struct.pack("<I", (112 << 16) - 1), struct.pack("<I", (BOY_STOPS << 16) - 1))
    for lo, hi, old, new in ((0x11D8, 0x11E4, "e020c003", (BOY_STOPS * 2, 0x20, 0xC0, 0x03)), (0x13AC, 0x1400, "e020c003", (BOY_STOPS * 2, 0x20, 0xC0, 0x03)),
                             (0x12C8, 0x12E0, "80252d04", (DOG_STOPS, 0x25, 0x2D, 0x04)), (0x13AC, 0x1400, "80200004", (DOG_STOPS, 0x20, 0x00, 0x04))):
        old = bytes.fromhex(old); assert rom[lo:hi].count(old) == 1, (hex(lo), rom[lo:hi].hex())
        patch(lo + rom[lo:hi].index(old), old, bytes(new))
    print(f"title screen: {len(code)} bytes")
