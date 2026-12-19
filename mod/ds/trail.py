"""The way to Forget-Me-Not Valley, step 1: both Huge Stones by the Kappa's lake are gone (west shore, and south by the path),
so nobody needs a cursed, blessed or mythic hammer to reach the valley (Seth, 2026-12-18).

The mountain's stones and stumps are a list in the ROM (0x081043BC, 12 bytes each: type, location, x, y).
Entries 96-115 keep a hit count in the save. Entries 109 and 110 are the Huge Stones (type 20; Mother's Hill = 0;
264, 328 and 640, 664). Giving them a location no map has takes it out of the drawing, the walls and the hammer's reach, in old saves too.
"""
import struct

ROCKS = 0x1043BC
HUGE_STONES = {109: (264, 328), 110: (640, 664)}
NOWHERE = 0xFF


def remove_lake_stone(rom, place):
    for n, (x, y) in HUGE_STONES.items():
        at = ROCKS + 12 * n
        assert struct.unpack_from("<IIHH", rom, at) == (20, 0, x, y), n
        struct.pack_into("<I", rom, at + 4, NOWHERE)
