"""Harvest Moon DS's event scripts read for who says what (Seth, 2026-12-23: Lumina's scenes are HMDS's own, staged anew in
FoMT's engine). HMDS's bytecode is the GBA games' (tools/mary's opcodes); a scene shows two portraits, call 0x43 (left
person, right person: HMDS's person numbers, -1 as before), call 0x42 their expressions (the same way), call 0x41 who
speaks (1, 0 the left, 0, 1 the right) and call 0x2D a line (its number in the script's STR)."""
from . import nds, dstext

SIZE = {0x13: 4, 0x14: 4, 0x17: 4, 0x22: 2, 0x23: 1, 0x18: 4, 0x19: 4, 0x1A: 4, 0x1B: 4, 0x1C: 4, 0x1D: 4, 0x1E: 4, 0x21: 4, 0x24: 4}
PUSH = {0x17, 0x22, 0x23}


def instructions(k):
    code = dstext.chunks(nds.scripts()[k])[b"CODE"]; o, out = 0, []
    while o < len(code):
        op = code[o]; o += 1; n = SIZE.get(op, 0)
        out.append((op, int.from_bytes(code[o:o + n], "little", signed=n < 4) if n else None)); o += n
    return out


def calls(k):
    """[(call, its constant arguments)]: the arguments pushed just before it (a negative one as push, neg)"""
    out, args = [], []
    for op, v in instructions(k):
        if op in PUSH: args.append(v)
        elif op == 0x10 and args: args[-1] = -args[-1]
        elif op == 0x21: out.append((v, args)); args = []
        else: args = []
    return out


def dialogue(k):
    """[(line, speaker, expression)] in order: HMDS's person numbers (7 Lumina, 5 Romana, 6 Sebastian, ...)"""
    who, face, side, out = [None, None], [0, 0], 0, []
    for c, a in calls(k):
        if c == 0x43 and len(a) == 2: who = [b if b != -1 else w for b, w in zip(a, who)]
        elif c == 0x42 and len(a) == 2: face = [b if b != -1 else f for b, f in zip(a, face)]
        elif c == 0x41 and len(a) == 2: side = 0 if a[0] else 1
        elif c == 0x2D and len(a) == 1: out.append((a[0], who[side], face[side]))
    return out
