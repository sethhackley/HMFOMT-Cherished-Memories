"""The DS BIOS's LZ77 (type 0x10), used by Harvest Moon DS's maps."""


def lz10(d, o=0):
    """(data, packed length) of the LZ77 block at d[o], or None if it is not one"""
    if d[o] != 0x10: return None
    size = int.from_bytes(d[o + 1:o + 4], "little")
    out, p = bytearray(), o + 4
    try:
        while len(out) < size:
            f = d[p]; p += 1
            for _ in range(8):
                if len(out) >= size: break
                if f & 0x80:
                    a, b = d[p], d[p + 1]; p += 2
                    n, back = (a >> 4) + 3, ((a & 15) << 8 | b) + 1
                    if back > len(out): return None
                    for _ in range(n): out.append(out[-back])
                else:
                    out.append(d[p]); p += 1
                f <<= 1
    except IndexError:
        return None
    return bytes(out), p - o
