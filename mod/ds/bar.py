"""Muffy and Griffin (Seth, 2026-12-25, phase 2): a heart for each, their heart events, and their four scenes together.
Muffy is the boy's to court, Griffin the girl's; both are the Blue Bar's (people.py). Their scenes are the DS games' own,
staged anew in FoMT's engine as Rock's are (rock.py): Muffy's from Harvest Moon DS (the boy's game: dsscript.py), Griffin's
and their scenes together from HMDS Cute (the girl's: cute.py). Seth's notes for when each happens.

Muffy's (HMDS 277, 287, 288, 201), for the boy, each once and in order (EVENTS_FLAG counts them):
- black: walking into the Blue Bar 15:00-17:00 (her type: "Cheerful and pretty" +3000, "Quiet and cute" -2000; a free drink)
- purple: the beach 9:00-11:00 on a rainy day but Wednesday, her heart purple (the blind date: "Meet him and turn him down"
  +3000, "Don't even contact him" -2000)
- blue: walking into the Blue Bar 18:00-20:00 but Wednesday, her heart blue (a new drink: milk +3000, a mushroom -2000)
- yellow: out of the farmhouse 9:20-12:00 on a sunny summer day, her heart yellow (a date: the Goddess Pond, the beach,
  where Kai treats them, then back to the farm; or "I have work to do", -2000). HMDS has her on its farm by the house as the
  farmer goes in: ours waits by the door as he comes out (FoMT's farmhouse door is its way out, script 358: wrapped)
Griffin's (Cute 280, 304, 305, 203), for the girl, the same way:
- black: walking into the Blue Bar 12:00-15:00 (a new juice: "I'd love to" +3000, "Is juice all there is?" -2000)
- purple: walking into Dr. Hardy's 6:00-12:00 but Wednesday and Saturday, his heart purple (his cut foot)
- blue: walking into the Inner Inn 11:00-14:00 on a sunny day but Tuesday and Wednesday, his heart blue (Ruby forgot his
  meal: the kitchen; "Why wouldn't I like you?" +3000)
- yellow: over the bridge onto the road's east end (from Vesta's: the way from Mineral Town) 12:00-15:00 on a sunny day but
  Wednesday, his heart yellow (Vesta's farm, the waterfall: "Well I'm interested" +3000; back to the bar)
Their scenes together (Cute 988-991: RIVAL_FLAG counts them), for either farmer:
- the Blue Bar 9:00-11:00 on a rainy day but Wednesday (his guitar); the road's east end 10:00-11:00 but Wednesday from
  year 2 (Muffy sad on the bridge: a wedding letter); the Blue Bar 9:00-11:00 on a rainy day from year 3 (Griffin tells her
  to find a man here), from year 4 (she sees it is him).
Each ends as FoMT's heart events do: everyone stays where the scene left them until the farmer walks out (lumina.AGAIN).
Kai, Vesta and Dr. Hardy are in them only (people.EXTRAS: HMDS's sprites in the places of FoMT's Kai, Doug and the Doctor)."""
import re
from . import cute, dsscript, dstext, interiors, king, lumina, mine, nds, places, rock, valley
from .rock import DOWN, UP, LEFT, RIGHT, FACING, FARMER, MAX_WAIT, SWAPPED, hours, put_px

EVENTS_FLAG = 2010                               # people.c: the courted one's heart events seen (RESIDENTS +10, bits 0-2)
RIVAL_FLAG = 2011                                # people.c: their scenes together seen (bits 3-5): 5 once they marry (phase 3)
DATE_FLAG = 2012                                 # people.c: Muffy's date may be due (a boy, three of hers seen): 358 wrapped
MUFFY_EVENTS = (277, 287, 288, 201)              # HMDS's
GRIFFIN_EVENTS = (280, 304, 305, 203)            # HMDS Cute's
RIVALS = (988, 989, 990, 991)                    # HMDS Cute's
HEART = (0, 10000, 20000, 40000)                 # FoMT's hearts for each: none, purple, blue, yellow
SUNNY, RAIN = rock.SUNNY, rock.RAIN
TUESDAY, WEDNESDAY, SATURDAY = 2, 3, 6
SUMMER = 1
BALLOON = rock.BALLOON                           # the DS games' balloons: HMDS's are numbered as Cute's
TASTING, TASTING_WAIT = (9, 10), 240             # FoMT's "Good" and "Bad" are spelled a letter at a time: its own scripts wait 240
POSES = rock.POSES
FOMT = {"Kai": (26, {0: 153, 1: 154}), "Pastor Carter": (22, {0: 149, 1: 150}), "Harvest Goddess": (31, {0: 57, 1: 57})}           # Mineral Town's own Kai: his name and portraits (Seth, 2026-12-26), smiling and laughing
CHOICE_MAX = 26                                  # letters in a choice: FoMT's own longest; 27 shows as nothing (seen 2026-12-25)
SHORTER = {"Meet him and turn him down.": "Meet and turn him down."}     # the DS's that are longer
VAR = 189                                        # Cute's variable for the choice made (its calls 0xBA set, 0xB9 read)
FARM, FARM_AT = 2, (228, 120)                    # FoMT's farm, where its farmhouse's way out (358) puts the farmer
TOP = 16                                         # the farmer put no nearer a place's top (its ways out: Cute 203's 0)
HMDS_FARM_AT = (404, 536)                        # where HMDS 201 puts him on its farm (map 1): ours is FoMT's, there


class Game:
    """the calls of one DS game's scripts (both are HMDS's bytecode, with other numbers for some calls)"""
    def __init__(s, is_cute):
        s.cute = is_cute
        s.WHO = {25: "Griffin", 3: "Muffy", 17: "Ruby", 19: "Hardy", 15: "Vesta", 46: "Pastor Carter", 45: "Harvest Goddess"} if is_cute else {3: "Muffy", 25: "Griffin", 40: "Kai", 17: "Ruby"}
        if not is_cute: s.WHO.update({22: "Daryl", 49: "Leia"})            # (leia.py)
        s.WHO.update({13: "Carter", 14: "Flora"})                          # the archaeologist and his assistant (dig_events.py)
        s.WARP, s.LOVE, s.CAMERA, s.CAMERA_WAIT = (0x5B, 0x98, 0x5D, 0x5E) if is_cute else (0x4E, 0x8B, 0x50, 0x51)
        s.POSE = 0x23 if is_cute else 0x22
        s.prefix = "Q" if is_cute else "H"

    def code(s, k): return dstext.chunks((cute.pack() if s.cute else nds.scripts())[k])[b"CODE"]

    def instructions_at(s, k):
        code, o, out = s.code(k), 0, []
        while o < len(code):
            at = o; op = code[o]; o += 1; n = dsscript.SIZE.get(op, 0)
            out.append((at, op, int.from_bytes(code[o:o + n], "little", signed=n < 4) if n else None)); o += n
        return out

    def calls_at(s, k):
        out, args = [], []
        for at, op, v in s.instructions_at(k):
            if op in dsscript.PUSH: args.append(v)
            elif op == 0x10 and args: args[-1] = -args[-1]
            elif op == 0x21: out.append((at, v, args)); args = []
            else: args = []
        return out

    def strings(s, k):
        if not s.cute: return [t.replace(b"Griffen", b"Griffin").replace(b"that' true", b"that's true") for t in dstext.strings(k)]   # (HMDS's misprints)
        tidy = lambda t: re.sub(rb"\( *\n? *", b"(", re.sub(rb" +([,)])", rb"\1", re.sub(rb" *\n *([,)])", rb"\1", t)))
        return [tidy(t) for t in cute.strings(k)]

    def dialogue(s, k): return cute.dialogue(k) if s.cute else dsscript.dialogue(k)

    def line(s, k, a):
        """the line a call 0x2E (Cute: script, number) or 0x2D (HMDS: number) says, else None"""
        if s.cute: return a[1] if len(a) == 2 and a[0] == k else None
        return a[0] if len(a) == 1 else None

    def is_line(s, c): return c == (0x2E if s.cute else 0x2D)

    def var_cuts(s, k, value):
        """[(from, to)] of the code not run when Cute's VAR is value: its tests "if VAR == n" (push VAR, call 0xB9, push n,
        cmp, beq a, push 0, jmp b, a: push 1, b: beq else): the block after them runs if equal (ending in a jmp past else)"""
        if not s.cute: return []
        ins = s.instructions_at(k); out = []
        for j in range(len(ins) - 9):
            (a0, o0, v0), (_, o1, v1), (_, o2, v2), (_, o3, _), (_, o4, _), (_, o5, _), (_, o6, _), (_, o7, _), (a8, o8, v8) = ins[j:j + 9]
            if not (o0 == 0x22 and v0 == VAR and o1 == 0x21 and v1 == 0xB9 and o2 in dsscript.PUSH and o3 == 0x12 and o4 == 0x1B and o8 == 0x1B):
                continue
            then, other = ins[j + 9][0], v8
            if value == v2:
                last = [x for x in ins if x[0] < other][-1]              # the then block's end: a jmp past the else
                if last[1] == 0x18 and last[2] > other: out.append((other, last[2]))
            else: out.append((a0, other))
        return out


HMDS, CUTE = Game(False), Game(True)


def on_grid(y):
    """a DS y as ours: the DS games put those behind the Blue Bar's counter at 89, a pixel into the counter's row (12):
    harmless in a scene, where FoMT holds everyone still, but after it FoMT pushed Muffy out sideways along the counter,
    off the map (Seth, 2026-12-25): one a pixel past a row's top is put on it"""
    return y - 1 if y % 8 == 1 else y


SITE_LOW = (200, 208)                            # the dig site's lowest: the farmer's, the others' (its way out; the DS's go on below it)


def fit(loc, y, farmer):
    """y in our place loc: in the dig site no lower than its way out"""
    return min(y, SITE_LOW[0 if farmer else 1]) if loc == mine.HUB_LOCATION else y


def locate(m, x, y):
    """(our location, its x and y offset from the DS map's pixels) of DS map m at (x, y), or None: the valley's pieces
    (valley.PIECES, JOINED ones the place they are part of), the rooms (interiors), HMDS's farm as FoMT's"""
    if m == 1: return FARM, HMDS_FARM_AT[0] - FARM_AT[0], HMDS_FARM_AT[1] - FARM_AT[1]
    if m in interiors.LOCATION and m >= 16: return interiors.LOCATION[m], 0, 0
    if m == mine.SITE: return mine.HUB_LOCATION, 0, 0
    for i in range(len(valley.PIECES)):
        maps, x0, x1, y0, y1 = valley.piece(i)
        if maps[0] == m and x0 <= x // 8 < x1 and y0 <= y // 8 < y1:
            return valley.LOCATION[valley.JOINED.get(i, i)], 8 * x0, 8 * y0
    return None


class Scene:
    """one scene's lines (as rock.Scene, for either game): say() gives the script for some, each by its speaker; courted:
    whose heart event it is: the heart shows with that one's portraits, as in FoMT's own (Seth, 2026-12-26)"""
    def __init__(s, g, k, face, title, courted=None):
        from . import people
        s.courted = courted
        s.g, s.k, s.face, s.title, s.s, s.consts = g, k, face, title, g.strings(k), {}
        s.lines = {n: (who, e) for n, who, e in g.dialogue(k)}
        s.fomt_text = people.fomt_text

    def say(s, numbers, i):
        out, alone = "", False
        for n in numbers:
            who, e = s.lines.get(n, (None, 0)); name = s.g.WHO.get(who)
            c = f"{s.g.prefix}{s.k}_{n}"; s.consts[c] = s.fomt_text(s.s, [n])
            if name is None:                                              # a thought (or the farmer's): a box of its own
                out += f"{i}TalkClose()\n{i}TalkOpen()\n{i}TalkMessage({c})\n"; alone = True; continue
            if alone: out += f"{i}TalkClose()\n{i}TalkOpen()\n"; alone = False
            t, f = (FOMT[name][0], FOMT[name][1][e]) if name in FOMT else (s.title(name), s.face(name, e))
            heart = f"{i}Proc032({f})\n" if name == s.courted else ""
            out += f"{i}Proc02D({t})\n{i}Proc030({f})\n{heart}{i}TalkMessage({c})\n"
        return out

    def choice(s, *numbers):
        for n in numbers:
            text = s.s[n].replace(b"\x81c", b"...").decode("latin-1").replace("\x05", "").strip(); text = SHORTER.get(text, text)
            assert len(text) <= CHOICE_MAX, (s.k, n, text)
            s.consts[f"C{s.g.prefix}{s.k}_{n}"] = text
        return f"TalkChoice{len(numbers)}(" + ", ".join(f"C{s.g.prefix}{s.k}_{n}" for n in numbers) + ")"


DIGGERS = (13, 14)                               # Carter, Flora: their balloons that stay are taken away where the DS does


def ours(sc, text, who, i):
    """a script of ours in a scene: ENTITY(n), STAND(n), WALK(n) are DS person n's; a line "SAY n n .." says the scene's lines n"""
    say = lambda m: "TalkOpen()\n" + lumina.hearts(sc.say([int(n) for n in m[1].split()], "")) + "TalkClose()\n"
    text = re.sub(r"(?m)^SAY ([\d ]+)\n", say, text)
    return re.sub(r"(ENTITY|STAND|WALK)\((\d+)\)", lambda m: str(who[int(m[2])][("ENTITY", "STAND", "WALK").index(m[1])]), re.sub(r"(?m)^(?=.)", i, text))


def stage(sc, lo, hi, who, i, opened=False, keep=False, fix=None, cut=(), var=None, fades=(), where=None, extra=None, gone=()):
    """sc's script from offset lo to hi (the listing's) in FoMT's (rock.stage's, for either game, its places by locate):
    who: {DS person: (entity, standing, walking animation)}; opened: the talk box is open, keep: leave it open (a choice
    follows); fix: {offset: a walk's end instead (DS pixels)}; cut: [(from, to)] not taken; var: Cute's VAR (the choice
    made) for its tests; fades: offsets of the farmer's puts made in the dark (HMDS's own fade around them); where: the
    DS map (map, x, y) it is on as it starts (else its last warp before lo: not across a choice's branches, plan's).
    gone: entities sent away wherever it warps to (their day may have them there), or a text: a script of ours then (someone put there);
    extra: {offset: a script of ours before the call there} (ENTITY(n), STAND(n), WALK(n): DS person n's, and their animations). Returns the script and the map it ends on"""
    g = sc.g; calls = g.calls_at(sc.k)
    cut = list(cut) + (g.var_cuts(sc.k, var) if var is not None else [])
    if where is None: where = ([a for at, c, a in calls if c == g.WARP and len(a) == 3 and at < lo] or [None])[-1]
    out, moving, placed = [], [], {}
    st = {"open": opened, "posed": False, "tasting": False, "fade": False, "at": locate(*where) if where else None}
    def arrive(e):
        stand = [w for w in who.values() if w[0] == e][0][1]; moving.remove(e)
        out.append(f"{i}Proc00C({e})\n" + (f"{i}SetEntityAnim({e}, {stand})\n" if stand else ""))
    def settle():
        for e in list(moving): arrive(e)
    def close():
        if st["open"]: out.append(f"{i}TalkClose()\n"); st["open"] = False
    def shown():
        if st["fade"]:
            out.append(f"{i}Proc037({SWAPPED})\n" + lumina.AGAIN(i) + "".join(f"{i}Proc00F({e})\n" if isinstance(e, int) else re.sub(r"(?m)^(?=.)", i, e) for e in gone) + "".join(placed.values()) + f"{i}Proc037(1)\n{i}Proc035(2, 1)\n{i}Proc037(20)\n")
            st["fade"] = False; placed.clear()
    X = lambda x: x - st["at"][1]
    Y = lambda y, who=1: fit(st["at"][0], on_grid(y - st["at"][2]), who == 0)
    for at, c, a in calls:
        if at < lo or at >= hi: continue
        if at in (extra or {}): shown(); settle(); close(); out.append(ours(sc, extra[at], who, i))
        if any(f <= at < t for f, t in cut): continue
        here = st["at"] is not None
        if c == 0x02 and st["posed"]: st["posed"] = False; continue        # the DS's wait for a pose: ours has its own
        if c != 0x02: st["posed"] = False
        if c == g.WARP and len(a) == 3:
            st["at"] = locate(*a); where = a
            if st["at"]:
                close(); settle(); out.append(f"{i}Proc034(2, 1)\n{i}Proc016({st['at'][0]}, {X(a[1])}, {Y(a[2])})\n" + rock.EVENT(i))
                st["fade"] = True
            continue
        if c == 0x16 and len(a) == 4 and a[0] in who and here:
            close(); e, stand, _ = who[a[0]]; f = FACING[a[3]]
            if e in moving: arrive(e)
            put = f"{i}SetEntityPosition({e}, {X(a[1])}, {Y(a[2], a[0])}, {f})\n{i}SetEntityFacing({e}, {f})\n" + (f"{i}SetEntityAnim({e}, {stand})\n" if stand else "")
            if a[0] == 0 and at in fades and not st["fade"]: put = f"{i}Proc034(2, 1)\n{put}{i}Proc037(20)\n{i}Proc035(2, 1)\n"
            out.append(put)
            if st["fade"] and a[0] != 0: placed[e] = put
            if a[0] == 0 and st["fade"]: out.append(f"{i}Proc037(2)\n")
            continue
        if g.is_line(c) or c == g.POSE and len(a) == 2 and a[1] in POSES or c in (0x26, 0x27, 0x2A, 0x02, 0x29, g.CAMERA): shown()
        n = g.line(sc.k, a) if g.is_line(c) else None
        if n is not None:
            settle()
            if not st["open"]: out.append(f"{i}TalkOpen()\n"); st["open"] = True
            out.append(sc.say([n], i))
        elif c == 0x1C and len(a) == 2 and a[0] in who and here:
            if who[a[0]][0] in moving: arrive(who[a[0]][0])
            out.append(f"{i}SetEntityFacing({who[a[0]][0]}, {FACING[a[1]]})\n")
        elif c in (0x26, 0x27) and len(a) == 3 and a[0] in who and here:
            close(); e, _, walk = who[a[0]]; to = (fix or {}).get(at, a[1])
            if e in moving: arrive(e)
            if walk: out.append(f"{i}SetEntityAnim({e}, {walk})\n")
            out.append(f"{i}{'Proc008' if c == 0x26 else 'Proc00A'}({e}, {X(to) if c == 0x26 else Y(to, a[0])}, {a[2]})\n"); moving.append(e)
        elif c == 0x28 and len(a) == 1 and a[0] in who and here:
            if who[a[0]][0] in moving: arrive(who[a[0]][0])
        elif c == 0x2A and len(a) == 3 and a[0] in who and a[1] in BALLOON:
            close(); out.append(f"{i}Proc011({who[a[0]][0]}, {BALLOON[a[1]]}, 0)\n"); st["tasting"] = BALLOON[a[1]] in TASTING
            if a[2] == -1 and a[0] in DIGGERS: st["kept"] = a[0]           # till it is taken away
        elif c == 0x2B and a and st.get("kept") == a[0]:
            close(); out.append(f"{i}Proc012({who[a[0]][0]})\n"); st["kept"] = None
        elif c == g.POSE and len(a) == 2 and a[0] == 0 and a[1] in POSES and here:
            close(); settle(); pose, frames, sound = POSES[a[1]]
            if sound: out.append(f"{i}PlaySong(0, {sound})\n")
            out.append(f"{i}SetEntityAnim(0, {pose})\n{i}Proc037({frames})\n{i}SetEntityAnim(0, {who[0][1]})\n"); st["posed"] = True
        elif c == 0x29 and len(a) == 1 and a[0] in who and a[0] != 0 and here:
            close(); settle(); out.append(f"{i}Proc00F({who[a[0]][0]})\n")
        elif c == 0x02 and len(a) == 1 and not st["open"]:
            out.append(f"{i}Proc037({TASTING_WAIT if st['tasting'] else min(a[0], MAX_WAIT)})\n"); st["tasting"] = False
        elif c == g.CAMERA and len(a) == 3 and here:
            out.append(f"{i}Proc017({X(a[0])}, {Y(a[1])}, {a[2]})\n")
        elif c == g.CAMERA_WAIT and here:
            out.append(f"{i}Proc018()\n")
        elif c == g.LOVE and len(a) == 2 and g.WHO.get(a[0]) in ("Muffy", "Griffin", "Carter", "Flora", "Leia"):
            out.append(lumina.loves(sc.face(g.WHO[a[0]], 0), a[1], i))
    shown(); settle()
    if not keep: close()
    elif not st["open"]: out.append(f"{i}TalkOpen()\n")
    return "".join(out), where


def plan(sc, steps, who, i, opened=False, var=None, where=None):
    """a scene's course: steps, each (lo, hi[, options]) staged, or ("choice", (its options' lines), [steps of each]),
    whose branches set Cute's VAR to their number (a step's own "var" wins) for their tests, ("until", steps, options,
    steps of the first) asked again and again till the second is chosen (var_6), or ("script", a script of ours); where: the DS map it starts
    on (each step goes on from where the last ended). Returns the script and the map the first branch ends on"""
    out = ""
    if where is None:
        g = sc.g; lo = next(s[0] for s in steps if isinstance(s[0], int))
        where = [a for at, c, a in g.calls_at(sc.k) if c == g.WARP and len(a) == 3 and at < lo][-1]
    for j, step in enumerate(steps):
        if step[0] == "choice":
            _, options, branches = step
            out += f"{i}var_7 = {sc.choice(*options)}\n{i}switch var_7\n{i}{{\n"
            ends = []
            for b, branch in enumerate(branches):
                out += f"{i}    {'default' if b == len(branches) - 1 else f'case {b + 1}'}\n{i}    {{\n"
                text, end = plan(sc, branch, who, i + "        ", opened=True, var=b + 1, where=where)
                out += text + f"{i}    }}\n"; ends.append(end)
            out += f"{i}}}\n"; opened = False
            assert len({tuple(locate(*e)) for e in ends}) == 1 or j == len(steps) - 1, (sc.k, ends)   # (a step after: one place)
            where = ends[0]
            continue
        if step[0] == "script":
            out += ("" if not opened else f"{i}TalkClose()\n") + ours(sc, step[1], who, i); opened = False; continue
        if step[0] == "until":
            _, asked, options, no = step; j2 = i + "    "
            text, end = plan(sc, [*asked, ("choice", options, [no, []])], who, j2, opened=opened, var=var, where=where)
            last = f"{j2}    default\n{j2}    {{\n"; assert text.count(last) == 1
            out += f"{i}var_6 = 0\n{i}do\n{i}{{\n" + text.replace(last, last + f"{j2}        TalkClose()\n{j2}        var_6 = 1\n") + f"{i}}} while var_6 == 0\n"
            opened = False; continue
        lo, hi, *more = step; opts = dict(more[0]) if more else {}
        keep = j + 1 < len(steps) and steps[j + 1][0] == "choice"
        if "who" in opts: who_ = opts.pop("who")
        else: who_ = who
        text, where = stage(sc, lo, hi, who_, i, opened=opened, keep=keep, var=opts.pop("var", var), where=where, **opts)
        out += text; opened = keep
    return out, where


NUM = {"Griffin": 25, "Muffy": 3, "Ruby": 17, "Hardy": 19, "Vesta": 15, "Kai": 40, "Carter": 13, "Flora": 14, "Daryl": 22, "Leia": 49}     # both DS games' numbers (Daryl's and Leia's: HMDS's)


def cast(place, *names, **ents):
    """{DS person: (entity, standing, walking)}: names by their places (Cute's and HMDS's numbers both: the farmer 0,
    Muffy 3 in both games); ents: name -> another entity, with the name's animations"""
    from . import people
    k = {n: j for j, (n, *_) in enumerate(people.PEOPLE)}
    out = {0: FARMER}
    for n in names: a = people.ANIM + 8 * k[n]; out[NUM[n]] = (ents.get(n, place(n)), a, a + 4)
    return out


def first_puts(g, k, lo):
    """the warp and the puts before lo (after its last warp): the scene's start, put while the screen is dark"""
    calls = g.calls_at(k)
    warp = [(at, a) for at, c, a in calls if c == g.WARP and len(a) == 3 and at < lo][-1]
    return warp[1], [a for at, c, a in calls if c == 0x16 and len(a) == 4 and warp[0] < at < lo]


def opening(g, k, lo, who, mark, cond, hide=(), i="    ", warp=True, start=None):
    """the before of a way in (lumina.arrival): if cond, var_8 = mark, the farmer and the others put where the scene
    starts (the way in's own warp went to the place: the farmer moved within it), hide: entities sent away; start: (warp, puts) of
    ours instead of the DS's"""
    (m, x, y), puts = start or first_puts(g, k, lo); loc, dx, dy = locate(m, x, y)
    body = f"{i}    var_8 = {mark}\n" + (f"{i}    Proc016({loc}, {x - dx}, {y - dy})\n" if warp else "") + rock.EVENT(i + "    ")
    for p, px, py, f in sorted(puts, key=lambda a: a[0] != 0):                # the farmer first
        e, stand, _ = who[p]; f = FACING[f]
        if p == 0 and loc in valley.LOCATION.values(): py = max(py, dy + TOP)    # not on a way out at the place's top
        body += f"{i}    SetEntityPosition({e}, {px - dx}, {fit(loc, on_grid(py - dy), p == 0)}, {f})\n{i}    SetEntityFacing({e}, {f})\n"
        if stand: body += f"{i}    SetEntityAnim({e}, {stand})\n"
        if p == 0: body += f"{i}    Proc037(2)\n"
    body += "".join(f"{i}    Proc00F({e})\n" for e in hide)
    return f"{i}if var_8 == 0 && {cond}\n{i}{{\n{body}{i}}}\n"


def closing(mark, body, flag, value, i="    ", quiet=""):
    """the after of a way in: everyone held from the start (lumina.AGAIN: else people.c's update by the clock walks
    those it has not seen updated a while off on their day, mid-scene), the scene, the camera back, the flag;
    quiet: a script of ours at the end of all (the place's own music back: dig_events.MUSIC)"""
    return f"{i}if var_8 == {mark}\n{i}{{\n{lumina.AGAIN(i + '    ')}{body}{i}    Proc017(GetEntityX(0), GetEntityY(0), 2)\n{i}    Proc018()\n" \
           f"{i}    Proc03F({flag}, {value})\n{lumina.AGAIN(i + '    ')}{re.sub(r'(?m)^(?=.)', i + '    ', quiet)}{i}}}\n"


# --- who may see them
def boy(n, face):
    """the boy, unmarried and unengaged, Muffy's n heart events seen (and her heart for the next)"""
    return (f"{lumina.FREE} && Func03E({RIVAL_FLAG}) != 5 && Func03E({EVENTS_FLAG}) == {n}"
            + (f" && Func089({face('Muffy', 0)}) >= {HEART[n]}" if HEART[n] else ""))


def girl(n, face):
    """the girl, married and engaged to no one, Griffin's n heart events seen (and his heart for the next)"""
    from . import people
    return (f"Func03E(568) == 1 && {king.unwed()} && Func03E({people.CHOSEN_FLAG}) == 0 && Func03E({RIVAL_FLAG}) != 5 "
            f"&& Func03E({EVENTS_FLAG}) == {n}" + (f" && Func089({face('Griffin', 0)}) >= {HEART[n]}" if HEART[n] else ""))


def together(n):
    """their n scenes seen, and the farmer has won neither"""
    from . import bar_married
    return f"Func03E({bar_married.CHOSEN_FLAG}) == 0 && Func03E({RIVAL_FLAG}) == {n}"


def not_on(*days): return "(" + " && ".join(f"Func03E(5) != {d}" for d in days) + ")"


# Griffin's blue (Seth, 2026-12-26: Ruby teleported to the table): Cute has it dark (0x66) while she cooks, puts her at the
# table, and lights it again once they have eaten; so she comes to the table in the dark, and it is dark again as they eat
EATEN = "Proc034(2, 1)\nProc037(20)\n" + "".join(f"PlaySong(0, 101)\nProc037({n})\n" for n in (30, 45, 30, 60)) + "Proc035(2, 1)\nProc037(30)\n"
RUBY_SERVES = {"cut": ((1770, 1887), (1938, 1984)), "extra": {1938: EATEN, 1770: f"""Proc034(2, 1)
Proc037(90)
SetEntityPosition(ENTITY(17), 128, 88, {DOWN})
SetEntityFacing(ENTITY(17), {DOWN})
SetEntityFacing(0, {UP})
SetEntityFacing(ENTITY(25), {UP})
Proc037(2)
Proc035(2, 1)
Proc037(30)
"""}}


# Griffin's yellow (Seth, 2026-12-26): Cute has them meet on the lane from the farmer's house in the valley, which can't be come
# to here; so on the bridge at the road's east end, the way in from Vesta's and Mineral Town: she walks on, he comes along the
# road from the bar; then they go over it to Vesta's together, or he goes back. Pixels of our place (DS map 2's less BRIDGE_X)
BRIDGE_X, BRIDGE_Y = 8 * 136, 8 * 36
SHE_IN, SHE_STANDS, HE_IN, HE_SEES, HE_STANDS = 424, 400, 196, 280, 368
walk = lambda who, x: f"SetEntityAnim(ENTITY({who}), WALK({who}))\nProc008(ENTITY({who}), {x}, 1)\n"
there = lambda who: f"Proc00C(ENTITY({who}))\nSetEntityAnim(ENTITY({who}), STAND({who}))\n"
turn = lambda who, f: f"SetEntityFacing(ENTITY({who}), {f})\n"
START = {"griffin3": ([2, BRIDGE_X + SHE_IN, BRIDGE_Y], [[0, BRIDGE_X + SHE_IN, BRIDGE_Y, 3], [25, BRIDGE_X + HE_IN, BRIDGE_Y, 1]])}
MEET = {"cut": ((140, 464),), "extra": {235: walk(0, SHE_STANDS) + there(0) + walk(25, HE_SEES) + there(25)
        + "Proc011(ENTITY(25), 2, 0)\nProc037(60)\n" + walk(25, HE_STANDS) + there(25)}}
OVER = {"cut": ((756, 870),), "extra": {756: turn(25, RIGHT) + turn(0, RIGHT) + "Proc037(20)\n" + walk(0, 432) + walk(25, 400) + there(0) + there(25)}}
BACK = {"cut": ((2980, 3038),), "extra": {2988: turn(25, LEFT) + walk(25, HE_IN) + there(25) + "Proc00F(ENTITY(25))\n"}}


# --- the scenes: (game, script, the offset after its opening puts, course)
SCENES = {
    # Muffy's black (HMDS 277): she sings behind the counter; her type (Cheerful and pretty / Quiet and cute / no type).
    # The quiet one's end (Cute's warp out to the road, the farmer sent home) is not taken: he leaves when he likes
    "muffy0": (HMDS, 277, 150, [(150, 979), ("choice", (10, 11, 12), [[(996, 1766)], [(1795, 2016)], [(2178, 2407)]])]),
    # her purple (HMDS 287): on the beach in the rain; will he listen? The blind date
    "muffy1": (HMDS, 287, 150, [(150, 915), ("choice", (4, 5), [[(926, 1216), ("choice", (10, 11), [[(1227, 1383)], [(1384, 1481)]])],
                                                            [(1497, 1655)]]), (1666, 1862)]),
    # her blue (HMDS 288): a new drink; he stands behind the counter with her (HMDS fades for it: 1117); the end's warp
    # out to the road not taken
    "muffy2": (HMDS, 288, 150, [(150, 1294, {"fades": (1117,)}), ("choice", (15, 16), [[(1305, 2011)], [(2012, 2741)]]), (2746, 2869)]),
    # Griffin's black (Cute 280): the bar not open yet; he comes down from his room. "You should open earlier" ends with
    # the farmer walking to the door (Cute's warp out not taken)
    "griffin0": (CUTE, 280, 190, [(190, 596), ("choice", (1, 2), [[(611, 953)],
                                                               [(1035, 1320), ("choice", (10, 11), [[(1335, 1976)], [(1981, 2086)]])]])]),
    # his purple (Cute 304): Dr. Hardy's; he comes in with a cut foot
    "griffin1": (CUTE, 304, 165, [(165, 1117), ("choice", (6, 7), [[(1132, 1398), (1592, 2682)], [(1403, 1581), (1592, 2682)]])]),
    # his blue (Cute 305): the inn; Ruby forgot his meal, they eat in the kitchen; after, outside on the road, he goes
    "griffin2": (CUTE, 305, 170, [(170, 1402), ("choice", (16, 17), [[(1417, 1530), (1751, 3040, RUBY_SERVES)], [(1535, 1741), (1751, 3040, RUBY_SERVES)]])]),
    # his yellow (Cute 203): the bridge at the road's east end (MEET); past Vesta's farm to the waterfall; back to the bar's door
    "griffin3": (CUTE, 203, 140, [(140, 610, MEET), ("choice", (3, 4), [[(625, 1958, OVER), ("choice", (16, 17), [[(1973, 2221), (2411, 2912)],
                                                                                                    [(2226, 2400), (2411, 2912)]])],
                                                               [(2917, 3038, BACK)]])]),
    # their scenes together (Cute 988-991): the bar's counter, the farmer at the door (he walks in at the end), and the bridge
    "rival0": (CUTE, 988, 190, [(190, 713)]),
    "rival1": (CUTE, 989, 190, [(190, 873)]),
    "rival2": (CUTE, 990, 190, [(190, 733)]),
    "rival3": (CUTE, 991, 190, [(190, 1013)]),
}
MARKS = {name: 20 + j for j, name in enumerate(SCENES)}                  # var_8's value for each (Rock's: 1-3)
def snow_cone():
    """Kai's treat (Seth, 2026-12-26): the farmer holds up a Snow-cone, as Kai sells in Mineral Town, and eats it (FoMT's own
    way: script 29's), if his hands are free; then the DS's own dark and the sounds of the two of them eating (FoMT's)"""
    import rings, romance
    held = romance.RINGS + len(rings.BYTES) - 1
    bites = "".join(f"PlaySong(0, 101)\nProc037({n})\n" for n in (30, 45, 30, 60))
    return f"""if Func040()
{{
    Proc03F({held}, {rings.SNOW_CONE})
    SetEntityFacing(0, {DOWN})
    PlaySong(0, 106)
    Proc049({rings.HELD})
    SetEntityAnim(0, 338)
    Proc037(60)
    PlaySong(0, 101)
    Proc047()
    SetEntityAnim(0, 78)
    Proc037(24)
    SetEntityAnim(0, 402)
    Proc037(30)
}}
Proc034(2, 1)
Proc037(20)
{bites}SetEntityFacing(0, {UP})
Proc035(2, 1)
Proc037(30)
"""


DATE = 201                                                              # Muffy's yellow (HMDS 201)
# Kai's treat: HMDS's fade (0x59) and its waits and sounds in the dark (1817-2046) are snow_cone's
EATING = {"extra": {1817: snow_cone()}, "cut": ((1817, 1862), (1879, 2046))}
DATE_STEPS = [(160, 682), ("choice", (13, 14), [[(693, 924), (924, 2438, {"who": "valley", **EATING}), (2438, 2684)], [(2685, 2850)]]),
              (2855, 3050)]                                             # (the farm's but the pond's and the beach's)
EXTRA_LINES = {"Kai": (HMDS, 201, 29), "Vesta": (CUTE, 203, 11), "Hardy": (CUTE, 304, 4)}   # theirs if talked to after


def expressions(name):
    """the portraits (expressions) of name these scenes show (people.faces_used)"""
    out = []
    for g, k in [(HMDS, k) for k in MUFFY_EVENTS] + [(CUTE, k) for k in GRIFFIN_EVENTS + RIVALS]:
        for n, who, e in g.dialogue(k):
            if g.WHO.get(who) == name and e not in out: out.append(e)
    for n, (g, k, line) in EXTRA_LINES.items():
        if n == name:
            e = dict((m, e) for m, w, e in g.dialogue(k)).get(line, 0)
            if e not in out: out.append(e)
    return out


def scene(name, face, title, place, cond, hide=()):
    """the scene's before and after for a way in, and its consts"""
    g, k, lo, steps = SCENES[name]
    sc = Scene(g, k, face, title, {"muffy": "Muffy", "griffin": "Griffin"}.get(name[:-1]))    # (none in their scenes together)
    names = {CUTE: ("Griffin", "Muffy", "Ruby", "Hardy", "Vesta"), HMDS: ("Muffy", "Kai")}[g]
    who = cast(place, *[n for n in names if num_in(g, k, n)])
    before = opening(g, k, lo, who, MARKS[name], cond, [place(h) for h in hide], start=START.get(name))
    events = name.startswith(("muffy", "griffin"))
    body, _ = plan(sc, steps, who, "        "); body = lumina.hearts(body)
    after = closing(MARKS[name], body, EVENTS_FLAG if events else RIVAL_FLAG, int(name[-1]) + 1)
    return sc, before, after


def num_in(g, k, name):
    """whether name is in script k (put, or speaking)"""
    n = NUM[name]
    return any(c == 0x16 and a and a[0] == n for _, c, a in g.calls_at(k)) or any(w == n for _, w, _ in g.dialogue(k))


def consts(*scenes):
    return "".join(f'    const {k} = "{v}"\n' for s in scenes for k, v in s.consts.items())


def add(b, face, title, place):
    """the ways in (b: places.Builder): the Blue Bar's door, Dr. Hardy's door, the road's east end; the beach's and the
    inn's (chained with Rock's there): returned for rock.add, {"beach": .., "inn": ..}: (scenes, before, after)"""
    m, g = lambda n: boy(n, face), lambda n: girl(n, face)
    bar_hide = {"muffy": ("Griffin", "Rock", "Lumina"), "griffin": ("Muffy", "Rock", "Lumina"), "rival": ("Rock", "Lumina")}
    bar = [scene("muffy0", face, title, place, f"{m(0)} && {hours(15, 0, 17)}", bar_hide["muffy"]),
           scene("muffy2", face, title, place, f"{m(2)} && {not_on(WEDNESDAY)} && {hours(18, 0, 20)}", bar_hide["muffy"]),
           scene("griffin0", face, title, place, f"{g(0)} && {hours(12, 0, 15)}", bar_hide["griffin"]),
           scene("rival0", face, title, place, f"{together(0)} && {RAIN} && {not_on(WEDNESDAY)} && {hours(9, 0, 11)}", bar_hide["rival"]),
           scene("rival2", face, title, place, f"{together(2)} && {RAIN} && Func03E(0) >= 3 && {hours(9, 0, 11)}", bar_hide["rival"]),
           scene("rival3", face, title, place, f"{together(3)} && {RAIN} && Func03E(0) >= 4 && {hours(9, 0, 11)}", bar_hide["rival"])]
    door(b, "the Blue Bar", bar)
    door(b, "the doctor's house, east on the road",
         [scene("griffin1", face, title, place, f"{g(1)} && {not_on(WEDNESDAY, SATURDAY)} && {hours(6, 0, 12)}")])
    road = [scene("griffin3", face, title, place, f"{g(3)} && {SUNNY} && {not_on(WEDNESDAY)} && {hours(12, 0, 15)}", ("Muffy", "Rock", "Lumina")),
            scene("rival1", face, title, place, f"{together(1)} && {not_on(WEDNESDAY)} && Func03E(0) >= 2 && {hours(10, 0, 11)}", ("Rock", "Lumina"))]
    for (i, kind, to), n in valley.SCRIPTS.items():                        # the road's east end (Vesta's west of it)
        if kind in ("water", "rocks", "step", "trail") or to[0] != 3: continue
        text = valley.body(i, kind, to); assert text.endswith("}\n")
        b.scripts[n] = way_in(text[:-2], road if kind == "west" else road[1:]) + "}\n"     # (his yellow: over the bridge only)
    return {"beach": [scene("muffy1", face, title, place, f"{m(1)} && {RAIN} && {not_on(WEDNESDAY)} && {hours(9, 0, 11)}", ("Rock", "Lumina"))],
            "inn": [scene("griffin2", face, title, place, f"{g(2)} && {SUNNY} && {not_on(TUESDAY, WEDNESDAY)} && {hours(11, 0, 14)}", ("Rock",))]}


def way_in(warp, scenes, head=""):
    """a way in's script (its body, places.warp's) with scenes: var_8 0, each one's before, then their afters"""
    return consts(*[s for s, _, _ in scenes]) + "    var var_7, var_8\n" + head + lumina.arrival(
        warp, "var_8 = 0\n" + "".join(bf for _, bf, _ in scenes), "".join(af for _, _, af in scenes))


def chained(scenes):
    """for rock.add: (consts, before, after) to add to his at the same way in (his var_8 is set first: ours test 0)"""
    return consts(*[s for s, _, _ in scenes]), "".join(bf for _, bf, _ in scenes), "".join(af for _, _, af in scenes)


def door(b, building, scenes):
    """a building's door mat on the road (as rock.py's inn): into its first room, with scenes"""
    (_, d, rooms), = [x for x in interiors.BUILDINGS if x[0] == building]
    i, _, mat = interiors.outside(d)
    script = way_in(places.step(UP, interiors.go(rooms[0], interiors.bottom(rooms[0])))[:-2], scenes) + "}\n"
    for xy in mat: b.scripts[valley.SCRIPTS[i, "step", xy]] = script


def date(face, title, place, then):
    """358 wrapped (the farmhouse's way out, while DATE_FLAG says she may come): Muffy's yellow, HMDS 201, else 358
    (then: its moved number). On the farm she is in Lumina's place (no one of the valley's is there: lumina.visit's), with
    her own animations, given back after; at the pond and the beach in her own"""
    from . import people
    sc = Scene(HMDS, DATE, face, title, "Muffy")
    k = [n for n, *_ in people.PEOPLE].index("Lumina"); lumina_stand = people.ANIM + 8 * k
    valley_who = cast(place, "Muffy", "Kai")
    farm_who = cast(place, "Muffy", Muffy=place("Lumina"))
    def steps(ss):
        out = []
        for s in ss:
            if s[0] == "choice": out.append(("choice", s[1], [steps(b) for b in s[2]])); continue
            lo, hi, *more = s; opts = dict(more[0]) if more else {}
            opts["who"] = valley_who if opts.get("who") == "valley" else farm_who
            out.append((lo, hi, opts))
        return out
    her = place("Lumina")
    cond = (f"GetEntityFacing(0) == 0 && {boy(3, face)} && {SUNNY} && Func03E(1) == {SUMMER} && {hours(9, 20, 12)}")
    body, _ = plan(sc, steps(DATE_STEPS), farm_who, "        "); body = lumina.hearts(body)
    # home at the end: HMDS's farm has the way off to the right, and she went into the silo's side of ours; the valley is by the south bridge
    # (Seth, 2026-12-30): left, clear of the shipping bin, and down off the screen, as Flora goes (people.FARM_WAY)
    walk = farm_who[3][2]; i = "        "; end = body.rindex(f"{i}SetEntityFacing({her}, {RIGHT})\n"); bend = people.FARM_WAY[1][0]
    old = body[end:]; assert old.startswith(f"{i}SetEntityFacing({her}, {RIGHT})\n{i}SetEntityAnim({her}, {walk})\n{i}Proc008({her}, ") and old.endswith(f"{i}SetEntityAnim({her}, {farm_who[3][1]})\n"), old
    body = body[:end] + "".join(f"{i}{l}\n" for l in (
        f"SetEntityFacing({her}, {LEFT})", f"SetEntityAnim({her}, {walk})", f"Proc008({her}, {bend}, 1)", "Proc037(20)", f"SetEntityFacing(0, {LEFT})", f"Proc00C({her})",
        f"SetEntityFacing({her}, {DOWN})", f"SetEntityAnim({her}, {walk})", f"Proc00A({her}, 272, 1)", "Proc037(20)", f"SetEntityFacing(0, {DOWN})", "Proc037(10)", "Proc011(0, 6, 0)",
        f"Proc00C({her})", f"SetEntityAnim({her}, {farm_who[3][1]})"))
    fx, fy = FARM_AT
    script = f"""    if {cond}
    {{
        Proc034(2, 1)
        Proc016({FARM}, {fx}, {fy})
{rock.EVENT('        ')}        SetEntityPosition(0, {fx}, {fy}, {DOWN})
        SetEntityFacing(0, {DOWN})
        Proc037(2)
        SetEntityPosition({her}, {fx}, {fy + 20}, {UP})
        SetEntityFacing({her}, {UP})
        SetEntityAnim({her}, {farm_who[3][1]})
        Proc035(2, 1)
        Proc037(20)
{lumina.AGAIN('        ')}{body}        Proc00F({her})
        SetEntityAnim({her}, {lumina_stand})
        Proc017(GetEntityX(0), GetEntityY(0), 2)
        Proc018()
        Proc03F({EVENTS_FLAG}, 4)
{lumina.AGAIN('        ')}        exit
    }}
    Proc038({then})
"""
    return consts(sc) + "    var var_7, var_8\n" + script


def extra_talk(name, place, title, face):
    """Kai's, Vesta's or Dr. Hardy's, if talked to after their scene: a line of theirs from it (a wedding: wedding_guests.py)"""
    from . import people, wedding_guests
    g, k, n = EXTRA_LINES[name]
    text = people.fomt_text(g.strings(k), [n]); e = dict((m, e) for m, w, e in g.dialogue(k)).get(n, 0)
    title, f = (FOMT[name][0], FOMT[name][1][e]) if name in FOMT else (title, face(name, e))
    consts_, said = wedding_guests.extra(name, face, f'    const LINE = "{text}"\n', f"    Proc030({f})\n    TalkMessage(LINE)\n")
    return f"""{consts_}    var var_0
    var_0 = GetEntityFacing({place})
    SetEntityFacing({place}, GetOppositeFacing(GetEntityFacing(0)))
    TalkOpen()
    Proc02D({title})
{said}    TalkClose()
    SetEntityFacing({place}, var_0)
"""


# --- the Blue Feather shown to them (Seth, 2026-12-26; people.c's ds_feather_person), in front of the farmer or over the bar's
# counter: the DS games' own answers (HMDS 1232, Cute 1216: line, expression) and, SOON, ours for a red heart till their
# events and the Large Bed are there, KEPT once they are the farmer's; the yes: bar_married.py
FEATHER_TALK = {
    "Muffy": (HMDS, 1232, {"NO": [(2, 1), (3, 5)], "OTHER": [(b"Oh, a Blue Feather\x81\xcd\nWho's the lucky guy?\nCome on, tell me!\x05", 1)],
                           "KEPT": [(b"Silly! You already gave me\none. I'm keeping it\nforever\x81\xcd\x05", 4)],
                           "SOON": [(2, 1), (b"I'm really happy\x81\xcd\nBut give me just a little\nmore time, OK?\x05", 4)]}),
    "Griffin": (CUTE, 1216, {"NO": [(5, 5)], "OTHER": [(4, 1)],
                             "KEPT": [(b"I already have yours,\nremember?\nHahaha...\x05", 1)],
                             "SOON": [(b"A Blue Feather...\nYou're serious, aren't you?\x05", 0), (b"Give me a little more time.\nI'm not going anywhere.\x05", 4)]})}
def feather(name, face, title, place):
    """OTHER: the farmer who can't court them; KEPT: theirs already; NO: not yet, or either is married or engaged; SOON: a red
    heart, but not all their events seen or no Large Bed yet; else the proposal (bar_married.feather_yes)"""
    from . import bar_married, dig_events, dig_married, people
    own = dig_married if name in dig_married.PROPOSAL else bar_married; events = dig_events.EVENTS_FLAG if own is dig_married else EVENTS_FLAG
    g, k, lines = (FEATHER_TALK | dig_married.FEATHER_TALK)[name]; f0 = face(name, 0); consts_, says = "", {}
    for key, said in lines.items():
        says[key] = ""
        for j, (n, e) in enumerate(said):
            consts_ += f'    const {key}_{j} = "{people.fomt_text(g.strings(k), [n])}"\n'
            heart = f"        Proc032({face(name, e)})\n" if key not in ("OTHER", "KEPT") else ""
            says[key] += f"        Proc030({face(name, e)})\n{heart}        TalkMessage({key}_{j})\n"
    hers = name in ("Muffy", "Flora")
    free = lumina.FREE if hers else f"Func03E(568) == 1 && {king.unwed()} && Func03E({people.CHOSEN_FLAG}) == 0"
    red = f"{free} && Func03E({own.RIVAL_FLAG}) != 5 && Func089({f0}) >= 60000"
    sc, yes = own.feather_yes(name, face, title, place, "        ")
    return consts(sc) + consts_ + f"""    var var_0, var_5
{rock.entity(place(name))}    var_0 = GetEntityFacing(var_5)
    SetEntityFacing(var_5, GetOppositeFacing(GetEntityFacing(0)))
    TalkOpen()
    Proc02D({title(name)})
    if Func03E(568) {'==' if hers else '!='} 1
    {{
{says["OTHER"]}    }}
    else if Func03E({own.CHOSEN_FLAG}) == 1
    {{
{says["KEPT"]}    }}
    else if {red} && Func03E(25) == 1 && Func03E({events}) >= 4
    {{
{yes}        exit
    }}
    else if {red}
    {{
{says["SOON"]}    }}
    else
    {{
{says["NO"]}    }}
    TalkClose()
    SetEntityFacing(var_5, var_0)
"""


def counter_feather(muffy, griffin, place):
    """over the bar's counter: who is behind it, the nearer first (people.COUNTER_ROWS)"""
    from . import people
    at = lambda n: f"GetEntityLocation({place(n)}) == {people.BAR}"
    return f"""    if {at("Griffin")} && (GetEntityX(0) < 88 || {at("Muffy").replace("==", "!=")})
    {{
        Proc038({griffin})
    }}
    else if {at("Muffy")}
    {{
        Proc038({muffy})
    }}
"""
