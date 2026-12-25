"""Harvest Moon DS Cute's scenes (roms/HMDS Cute.nds, the girl's game): Rock's heart events and his talk to her are Cute's own
(Seth, 2026-12-23), as Lumina's are HMDS's (dsscript.py). Cute's scripts are HMDS's bytecode with other calls: 0x50 the two
portraits (left, right person: HMDS's numbers, -1 as before), 0x4F their expressions, 0x4E who speaks (1, 0 the left), 0x2E a
line (script, its number), 0x36 a choice (script, first option, second, ...). Its text is not in the scripts but in
message/MessageData.bin: a u32 count of scripts and their offsets; a script's block a u32 count n, n u16 ends of its
strings (from the text's start), n u16 numbers, then the text."""
import struct
from . import nds, dsscript

_pack = None


def pack():
    global _pack
    if _pack is None: _pack = nds.scripts("script/Script.bin", cute=True)
    return _pack


def strings(k):
    m = nds.cute_files()["message/MessageData.bin"]
    n = struct.unpack_from("<I", m, 0)[0]; offs = struct.unpack_from(f"<{n}I", m, 4)
    b = m[offs[k]:offs[k + 1] if k + 1 < n else len(m)]
    c = struct.unpack_from("<I", b, 0)[0]; ends = struct.unpack_from(f"<{c}H", b, 4); base = 4 + 4 * c
    return [b[base + (ends[i - 1] if i else 0):base + ends[i]].rstrip(b"\0") for i in range(c)]


def calls(k):
    """dsscript.calls of Cute's script k"""
    out, args = [], []
    for op, v in instructions(k):
        if op in dsscript.PUSH: args.append(v)
        elif op == 0x10 and args: args[-1] = -args[-1]
        elif op == 0x21: out.append((v, args)); args = []
        else: args = []
    return out


def instructions(k):
    from . import dstext
    code = dstext.chunks(pack()[k])[b"CODE"]; o, out = 0, []
    while o < len(code):
        op = code[o]; o += 1; n = dsscript.SIZE.get(op, 0)
        out.append((op, int.from_bytes(code[o:o + n], "little", signed=n < 4) if n else None)); o += n
    return out


def dialogue(k):
    """[(line, speaker, expression)] in order (speaker None: no portrait, the farmer's thought or a narration)"""
    who, face, side, out = [None, None], [0, 0], None, []
    for c, a in calls(k):
        if c == 0x50 and len(a) == 2: who = [b if b != -1 else w for b, w in zip(a, who)]; who = [None if b == -1 else b for b in who]
        elif c == 0x4F and len(a) == 2: face = [b if b != -1 else f for b, f in zip(a, face)]
        elif c == 0x4E and len(a) == 2: side = 0 if a[0] else 1 if a[1] else None
        elif c == 0x2E and len(a) == 2 and a[0] == k: out.append((a[1], who[side] if side is not None else None, face[side] if side is not None else 0))
    return out


def calls_at(k):
    """[(offset, call, args)]: calls() with where each call is in the code (the listings' offsets, as Cute's jumps give)"""
    out, args, o = [], [], 0
    from . import dstext
    code = dstext.chunks(pack()[k])[b"CODE"]
    while o < len(code):
        at = o; op = code[o]; o += 1; n = dsscript.SIZE.get(op, 0)
        v = int.from_bytes(code[o:o + n], "little", signed=n < 4) if n else None; o += n
        if op in dsscript.PUSH: args.append(v)
        elif op == 0x10 and args: args[-1] = -args[-1]
        elif op == 0x21: out.append((at, v, args)); args = []
        else: args = []
    return out
