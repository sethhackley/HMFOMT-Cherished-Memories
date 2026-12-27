"""Turns a compiled More Friends event script into one this game understands, changing only numbers.

Both games share the engine: characters, places, portraits and foods have the same numbers; commands, flags,
animations, articles and scripts are numbered differently (tables in mod/data/mfomt_maps.json).
"""
import collections, pathlib, re, struct
import girl_text

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZE = {0x13: 4, 0x14: 4, 0x17: 4, 0x22: 2, 0x23: 1, 0x18: 4, 0x19: 4, 0x1A: 4, 0x1B: 4, 0x1C: 4, 0x1D: 4, 0x1E: 4, 0x21: 4, 0x24: 4}
MF_TABLE = 0x1014BC

def lib(game):
    out = {}
    for m in re.finditer(r"^(func|proc) (0x[0-9A-F]+) (\w+)\(([^)]*)\)", (ROOT / f"tools/mary/goodies/lib_{game}.txt").read_text(), re.M):
        out[int(m[2], 16)] = (m[3], len([a for a in m[4].split(",") if a.strip()]), m[1] == "func")
    return out
MF, FO = lib("mfomt"), {v[0]: k for k, v in lib("fomt").items()}

# which numbers each command takes: (command, argument) -> kind
KINDS = {("Func03E", 0): "flag", ("Proc03F", 0): "flag", ("SetEntityAnim", 1): "anim", ("Proc146", 0): "anim",
         ("Proc038", 0): "script", ("Proc08C", 1): "script", ("Proc049", 0): "article", ("Func054", 0): "article"}
# characters: More Friends' Gourmet and Kappa have other numbers here (special.py)
KINDS |= {(n, 0): "entity" for n in ("SetEntityPosition", "SetEntityAnim", "SetEntityFacing", "GetEntityLocation", "GetEntityX", "GetEntityY",
          "GetEntityFacing", "Proc008", "Proc00A", "Proc00C", "Proc00F", "Proc011", "Proc015", "Proc032", "Func07E", "Proc08C", "Proc08D", "Proc11C")}
# ... and the commands about their friendship and love records (handlers 0x08041BCC-0x08041F2C)
KINDS |= {(n, 0): "person" for n in ("Func07F", "Proc080", "Proc081", "Func082", "Proc083", "Func084", "Func085", "Func086", "Proc087", "Func088",
          "Func089", "Proc08A")}
RESULTS = {"Func044": "article"}

def translate(data, maps, problem, names=MF, hearts=()):
    """data: the script's chunks. maps: kind -> function(number) -> number or None. problem(kind, number) records a gap.
    names: the command list the script was written for. hearts: portraits (as mapped) followed by the heart (Proc032: ds/heart.py)."""
    chunks = {name: bytearray(d) for name, d in data}
    code = chunks[b"CODE"][4:]; jump = chunks.get(b"JUMP"); pc = 0; stack = []; origin = collections.defaultdict(set); ins = []
    def fix(item, kind):
        if item[0] != "imm":
            if item[0] in ("call", "var"): problem(kind, f"computed {item}")
            return
        at = item[1]; new = maps[kind](ins[at][3]) if at not in fixed else ins[at][2]
        fixed.add(at)
        if new is None: problem(kind, ins[at][3])
        else: ins[at][2] = new
    fixed = set(); shown = []
    def pop(): return stack.pop() if stack else ("?",)
    def results(item): return {RESULTS.get(n) for n in ({item[1]} if item[0] == "call" else origin[item[1]] if item[0] == "var" else ())} - {None}
    done = set()
    while pc < len(code):
        op = code[pc]; size = SIZE.get(op, 0); assert op < 0x80
        arg = int.from_bytes(code[pc + 1:pc + 1 + size], "little"); ins.append([pc, op, arg, arg])
        if op in (0x17, 0x22, 0x23): stack.append(("imm", len(ins) - 1))
        elif op == 0x13: stack.append(("var", arg))
        elif op == 0x14: origin[arg] |= {x[1] for x in [pop()] if x[0] == "call"}
        elif op == 0x01:
            v, a = pop(), pop(); n = ins[a[1]][3] if a[0] == "imm" else None
            if v[0] == "call": origin[n].add(v[1])
            stack.append(v)
        elif 0x02 <= op <= 0x0D: pop(); pop(); stack.append(("expr",))
        elif op in (0x0E, 0x0F, 0x10, 0x11): pop(); stack.append(("expr",))
        elif op == 0x12:
            b, a = pop(), pop()
            for x, y in ((a, b), (b, a)):
                for kind in results(x):
                    if y[0] == "imm": fix(y, kind)
        elif op == 0x15: x = pop(); stack += [x, x]
        elif op == 0x16: pop()
        elif op == 0x21:
            name, n, func = names[arg]; args = [pop() for _ in range(n)][::-1]
            for i, a in enumerate(args):
                if (name, i) in KINDS: fix(a, KINDS[name, i])
            if name == "Proc030" and args[0][0] == "imm" and ins[args[0][1]][2] in hearts: shown.append((len(ins), ins[args[0][1]][2]))
            if name not in FO: problem("command", name)
            else: ins[-1][2] = FO[name]
            if func: stack.append(("call", name))
        elif op == 0x24:
            x = pop()
            for kind in results(x):
                if arg in done: continue
                done.add(arg); at = struct.unpack_from("<I", jump, 4 + 4 * arg)[0] + 4
                n = struct.unpack_from("<I", jump, at)[0]; rows = [struct.unpack_from("<iI", jump, at + 8 + 8 * i) for i in range(n)]
                new = []
                for v, t in rows:
                    w = maps[kind](v)
                    new.append((1000 + v if w is None else w, t))   # goods this game lacks: a number nothing has
                assert len({v for v, _ in new}) == n, new
                for i, (v, t) in enumerate(sorted(new)): struct.pack_into("<iI", jump, at + 8 + 8 * i, v, t)
        pc += 1 + size
    for n, (at, face) in enumerate(reversed(shown)): ins[at:at] = [[-2 * n - 1, 0x17, face, face], [-2 * n - 2, 0x21, FO["Proc032"], 0]]
    return assemble(data, ins, jump)

def assemble(data, ins, jump):
    """Writes the instructions back; numbers may have grown, so jumps move along."""
    place, pc = {}, 0
    for i in ins:
        if i[1] in (0x17, 0x22, 0x23) and i[2] != i[3]: i[1] = min(i[1], 0x23 if i[2] < 128 else 0x22 if i[2] < 32768 else 0x17, key=(0x17, 0x22, 0x23).index)
        place[i[0]] = pc; pc += 1 + SIZE.get(i[1], 0)
    out = b""
    for _, op, arg, _ in ins:
        if 0x18 <= op <= 0x1E: arg = place[arg]
        out += bytes([op]) + (arg & (1 << 8 * SIZE.get(op, 0)) - 1).to_bytes(SIZE.get(op, 0), "little")
    if jump:
        for k in range(struct.unpack_from("<I", jump)[0]):
            at = struct.unpack_from("<I", jump, 4 + 4 * k)[0] + 4; n, other = struct.unpack_from("<Ii", jump, at)
            if other > 0: struct.pack_into("<i", jump, at + 4, place[other])
            for r in range(n):
                v, t = struct.unpack_from("<iI", jump, at + 8 + 8 * r); struct.pack_into("<iI", jump, at + 8 + 8 * r, v, place[t])
    new = {b"CODE": struct.pack("<I", len(out)) + out, b"JUMP": bytes(jump or b"")}
    return [[name, new.get(name, bytes(d))] for name, d in data]

def pack(parts):
    parts = [(name, d + b"\0" * (-len(d) % 4)) for name, d in parts]   # the game reads the JUMP and STR tables as words
    body = b"SCR " + b"".join(name + struct.pack("<I", len(d)) + d for name, d in parts)
    return b"RIFF" + struct.pack("<I", len(body) + 8) + body
