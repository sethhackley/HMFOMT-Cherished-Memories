"""Harvest Moon DS's scripts' text (script/ScriptUS.bin: RIFF scripts as the GBA games', chunks CODE, JUMP, STR)."""
import struct
from . import nds


def chunks(s):
    o, out = 12, {}
    while o < len(s) - 8:
        tag = s[o:o + 4]; n = struct.unpack_from("<I", s, o + 4)[0]; out[tag] = s[o + 8:o + 8 + n]; o += 8 + n + (n & 1)
    return out


def strings(k):
    st = chunks(nds.scripts()[k]).get(b"STR ")
    if not st: return []
    n = struct.unpack_from("<I", st, 0)[0]; offs = struct.unpack_from(f"<{n}I", st, 4)
    return [st[4 + 4 * n + o:st.index(b"\0", 4 + 4 * n + o)] for o in offs]
