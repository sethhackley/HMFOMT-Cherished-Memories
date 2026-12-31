"""Rock (Seth, 2026-12-23): Lumina's rival, and for the girl a man with a heart and four heart events. His sprite is HMDS's
(chara/character.bin block 14), his portraits, talk and scenes HMDS Cute's (the girl's game: cute.py; its face.bin section 19,
six expressions), his day Seth's (HMDS's: the Inner Inn, the Goddess Pond on Tuesdays, the beach other days, the Blue Bar),
the presents he likes Seth's list (gifts.SETH). Staged anew in FoMT's engine, as Lumina's (lumina.py).

His heart events for the girl (Cute's 212, 214, 215, 216), each once and in order (EVENTS_FLAG counts them):
- black: the beach, 12:00-15:00 on a sunny Monday, Wednesday or Friday (Cute 212: the sea, "Yes, I'm mesmerized" / "You disgust me")
- purple: the Inner Inn's hall, 11:00-16:00 on a rainy day but Tuesday and Friday, his heart purple (Cute 214: Nami, Ruby)
- blue: the Goddess Pond (the big tree's place), 13:00-17:00 on a sunny Tuesday, his heart blue (Cute 215: the kiss trick)
- yellow: his room (the inn's room 26, upstairs), 6:00-11:00, his heart yellow (Cute 216: he talks of Lumina, then owns up)
His and Lumina's (Cute's 973-976: RIVAL_FLAG counts them), for either farmer while the boy has not won Lumina:
- black: the Goddess Pond, 11:00-13:00 on a sunny Tuesday; blue: the beach, 11:10-13:00 on a sunny Saturday from year 2;
  green: the Goddess Pond again from year 3; orange: the beach again from year 4
Their wedding (Seth, 2026-12-24: Cute 977): the Saturday morning a week after their last scene he comes to the farmhouse,
then on the beach Pastor Carter marries them (Lumina's grandmother, not Lumina as Cute has it, says "Take good care of her"); after
it they live at the mansion (his married days: people.rock_days), she is no one's to court and he no one's.
The girl marrying him (Seth, 2026-12-24): the Blue Feather used on him (Cute 217: he says yes, then they tell Ruby, his
mother, at the inn), his heart red, all four of his events seen, the Large Bed; then his wedding and their life at the farm
are More Friends' Kappa's, as the King's (king_scenes.py, with his lines: SCENE_LINES)."""
from . import cute, interiors, king, lumina, places, valley

EVENTS_FLAG = 2006                               # people.c: how many of his heart events she has seen (STORE DS_ROCK_STORE + 2)
RIVAL_FLAG = 2007                                # people.c: how many of his and Lumina's scenes (the same byte's bits 3-5)
STORE = 1072                                     # people.c's DS_ROCK_STORE: his love for the girl (2 bytes), the scenes seen (1072-1074: the last of STORE, after special.py's 1034-1071)
TALK = 1330                                      # Cute's script of his talk to the girl
CHOSEN_FLAG = 2008                               # people.c: the girl has said yes to him (the King's store, his bit)
WEDDING_FLAG = 2009                              # people.c: his and Lumina's wedding is this morning
WEDDING, PROPOSAL = 977, 217                     # Cute's: their wedding; the girl's proposal to him
WHO = {18: "Rock", 7: "Lumina", 4: "Nami", 17: "Ruby", 5: "Romana", 6: "Sebastian", 46: "Carter", 45: "Harvest Goddess"}   # Cute's person numbers (46: its Thomas; PRIEST)
FOMT = {"Carter": (22, {0: 149, 1: 150}), "Harvest Goddess": (31, {0: 57, 1: 57})}   # FoMT's own: name, portraits
SPEAKER = {(WEDDING, 8): (5, 0)}                 # Cute's "Take good care of her" is Lumina's; her grandmother's (HMDS: Romana 5)
BLACK, PURPLE, BLUE, YELLOW = 212, 214, 215, 216
RIVALS = (973, 974, 975, 976)
SCENES = (BLACK, PURPLE, BLUE, YELLOW) + RIVALS + (WEDDING, PROPOSAL)
# lines Cute shows with no portrait that are his (alone after she has gone): (script, line) -> his expression
HIS = {(BLUE, 26): 0, (BLUE, 27): 3, (BLUE, 28): 3}
HEART = {PURPLE: 10000, BLUE: 20000, YELLOW: 40000}   # FoMT's hearts: purple, blue, yellow (as Lumina's and the brides')
DOWN, UP, LEFT, RIGHT = range(4)
TUESDAY, SATURDAY = 2, 6                         # FoMT's weekdays from Sunday

ROOM = 31                                        # his room: HMDS Cute's map 31 (interiors.LINKS: 28's door at row 32)


def expressions(name):
    """the portraits (Cute's expressions) of name that these scenes show, for people.faces_used"""
    out = []
    for k in SCENES:
        for n, who, e in cute.dialogue(k):
            if (k, n) in HIS: who, e = 18, HIS[k, n]
            who, e = SPEAKER.get((k, n), (who, e))
            if WHO.get(who) == name and e not in out: out.append(e)
    return out


class Scene:
    """one scene's lines: say() gives the script for some of them, each by its speaker (no speaker: a thought, in a box of
    its own); consts the text"""
    def __init__(self, k, face, title):
        from . import people
        import re
        tidy = lambda t: re.sub(rb"\( *\n? *", b"(", re.sub(rb" +([,)])", rb"\1", re.sub(rb" *\n *([,)])", rb"\1", t)))   # HMDS's "Rock ,", "( Arbiter"
        self.k, self.face, self.title, self.s, self.consts = k, face, title, [tidy(t) for t in cute.strings(k)], {}
        self.lines = {n: (who, e) for n, who, e in cute.dialogue(k)}
        self.fomt_text = people.fomt_text

    def say(self, numbers, i):
        out, alone = "", False
        for n in numbers:
            who, e = self.lines[n]
            if (self.k, n) in HIS: who, e = 18, HIS[self.k, n]
            who, e = SPEAKER.get((self.k, n), (who, e))
            self.consts[f"R{self.k}_{n}"] = self.fomt_text(self.s, [n])
            if who is None:
                out += f"{i}TalkClose()\n{i}TalkOpen()\n{i}TalkMessage(R{self.k}_{n})\n"; alone = True; continue
            if alone: out += f"{i}TalkClose()\n{i}TalkOpen()\n"; alone = False
            name = WHO[who]
            t, f = (FOMT[name][0], FOMT[name][1].get(e, FOMT[name][1][0])) if name in FOMT else (self.title(name), self.face(name, e))
            heart = f"{i}Proc032({f})\n" if name == "Rock" and self.k in (BLACK, PURPLE, BLUE, YELLOW, PROPOSAL) else ""   # his heart, in
            out += f"{i}Proc02D({t})\n{i}Proc030({f})\n{heart}{i}TalkMessage(R{self.k}_{n})\n"   # his events (Seth, 2026-12-26)
        return out

    def choice(self, a, b):
        for n in (a, b): self.consts[f"C{self.k}_{n}"] = self.s[n].decode("latin-1").replace("\x05", "").strip()
        return f"TalkChoice2(C{self.k}_{a}, C{self.k}_{b})"


def put(at, who, ent, i):
    x, y, f = at[who]
    return f"{i}SetEntityPosition({ent}, {8 * x}, {8 * y}, {f})\n{i}SetEntityFacing({ent}, {f})\n"


def consts(*scenes):
    return "".join(f'    const {k} = "{v}"\n' for s in scenes for k, v in s.consts.items())


def hours(h0, m0, h1):
    """from h0:m0 till h1:00"""
    later = f"Func03E(3) > {h0} && Func03E(3) < {h1}"
    return f"(Func03E(3) == {h0} && Func03E(4) >= {m0} || {later})" if m0 else f"(Func03E(3) >= {h0} && Func03E(3) < {h1})"


def girl(n, love_face):
    """the girl, married and engaged to no one, his n heart events seen (and his heart for the next)"""
    from . import people
    need = HEART.get((BLACK, PURPLE, BLUE, YELLOW)[n], 0)
    return (f"Func03E(568) == 1 && {king.unwed()} && Func03E({people.CHOSEN_FLAG}) == 0 && Func03E({RIVAL_FLAG}) != 5 && Func03E({EVENTS_FLAG}) == {n}"
            + (f" && Func089({love_face}) >= {need}" if need else ""))


def rival(n):
    """their n scenes seen, and the boy has not won Lumina (Seth: either farmer)"""
    return f"Func03E({lumina.FLAG}) == 0 && Func03E({CHOSEN_FLAG}) == 0 && Func03E({RIVAL_FLAG}) == {n}"


SUNNY = "Func03E(6) == 0"
RAIN = "Func03E(6) == 1"
LOVE = lambda face, n, i: lumina.loves(face("Rock", 0), n, i)


# --- Cute's staging, in FoMT's engine (Seth, 2026-12-24: "re-stage his scenes from Cute's scripts"). Cute's calls (its
# scripts are HMDS's bytecode): 0x5B the map (number, x, y: Cute's maps are HMDS's, so its pixels are our places'; 48 "where
# the farmer is"), 0x16 one put (person, x, y, facing: Cute's up, right, down, left), 0x1C one turned, 0x26 / 0x27 one
# walked to an x / a y, 0x28 waited for, 0x2A a balloon (person, kind, frames), 0x29 one gone (out of a door), 0x02 a
# wait, 0x2E a line, 0x98 love (person, amount). Not taken: the camera's (the farmer's own follows), sounds, fades (ours,
# black: FADE), the sparkle sequences (0xCD-0xD5), the farmer's poses
C_WARP, C_POS, C_FACE, C_MOVE_X, C_MOVE_Y, C_WAIT_MOVE = 0x5B, 0x16, 0x1C, 0x26, 0x27, 0x28
C_BALLOON, C_GONE, C_WAIT, C_LINE, C_LOVE = 0x2A, 0x29, 0x02, 0x2E, 0x98
C_CAMERA, C_CAMERA_WAIT = 0x5D, 0x5E                # FoMT's Proc017 (to x, y, speed), Proc018: its camera does not follow
                                                 # the farmer walked by a script
FACING = {0: UP, 1: RIGHT, 2: DOWN, 3: LEFT}
# The DS games' balloons (HMDS's and Cute's alike, by the lines after them: 0 anger, 1 heart, 2 "!", 3 "?", 4 sweat,
# 5 a note, 6 "...", 7 and 9 tasty, 8 Griffin's pride in his bar, 10 awful, 11 a sigh) as FoMT's Proc011 kinds, the same
# order (seen in mGBA, 2026-12-25: 0 anger, 1 heart, 2 "!", 3 "?", 4 sweat, 5 a note, 6 "...", 7 gloom, 8 sleep,
# 9 "Good", 10 "Bad"; 11 and 12 none). Till then this table had FoMT's in another order (Seth saw them not match)
BALLOON = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 9, 8: 5, 9: 9, 10: 10, 11: 6}
FARMER = ("0", 402, 454)                         # FoMT's farmer: standing, walking
MAX_WAIT = 60
# The farmer's poses (the DS games' animation: FoMT's, its frames, its sound, as FoMT's own scripts have them): a drink
# (46: 102, 70 for 72), a head shaken (763: 294 for 60), a nod (510 for 60). Left out till Seth missed the drink (2026-12-25)
POSES = {7: (70, 72, 102), 26: (294, 60, None), 54: (510, 60, None)}
C_POSE = 0x23
SWAPPED = 12                                     # frames after a warp till people.c has swapped its places' people
                                                 # (SWAP_OUT 8: Lumina's held Rock at the farmhouse, the King at the spring)


def maps():
    return {4: valley.LOCATION[12], 9: valley.LOCATION[17], 25: interiors.LOCATION[25], 28: interiors.LOCATION[28],
            31: interiors.LOCATION[ROOM]}


def cast(place, *names, **ents):
    """{Cute's person: (entity, standing, walking animation)}: the farmer and names (by their places, as people.c's
    animations: people.ANIM + 8 k, walking 4 on); ents: name -> another entity (an expression), FoMT's own (no
    animations of ours)"""
    from . import people
    k = {n: i for i, (n, *_) in enumerate(people.PEOPLE)}; num = {v: c for c, v in WHO.items()}
    out = {0: FARMER}
    for n in names: a = people.ANIM + 8 * k[n]; out[num[n]] = (ents.get(n, place(n)), a, a + 4)
    for n, e in ents.items():
        if n not in names: out[num[n]] = (e, None, None)
    return out


def stage(sc, lo, hi, who, i, opened=False, keep=False, fix=None, skip=(), where=None, song=None):
    """Cute's script sc.k from offset lo to hi (its listing's) in FoMT's: who (cast()), i the indent; opened: the talk box
    is open already, keep: leave it open (a choice follows); fix: {offset: a walk's end instead of Cute's}; skip: offsets
    not taken; where: Cute's map the scene is on when it starts (its last before lo if not given; a put elsewhere, as on
    its farm, is not taken); song: FoMT's music for the place it moves to (EVENT)"""
    if where is None: where = ([a[0] for at, c, a in cute.calls_at(sc.k) if c == C_WARP and at < lo] or [None])[-1]
    out, st, moving, placed = [], {"open": opened, "fade": False, "map": where, "posed": False}, [], {}
    def arrive(e):                               # one walked waited for: standing again
        _, stand, _ = [w for w in who.values() if w[0] == e][0]; moving.remove(e)
        out.append(f"{i}Proc00C({e})\n" + (f"{i}SetEntityAnim({e}, {stand})\n" if stand else ""))
    def settle():                                # Cute's that are not waited for: before the talk goes on
        for e in list(moving): arrive(e)
    def close():
        if st["open"]: out.append(f"{i}TalkClose()\n"); st["open"] = False
    def shown():                                 # after a warp: everyone held (lumina.AGAIN: the game puts its people by the
        if st["fade"]:                           # clock once the place is there, walking Lumina off) and put again, then seen
            out.append(f"{i}Proc037({SWAPPED})\n" + lumina.AGAIN(i) + "".join(placed.values()) + f"{i}Proc037(1)\n{i}Proc035(2, 1)\n{i}Proc037(20)\n")
            st["fade"] = False
    here = lambda: st["map"] in maps()
    for at, c, a in cute.calls_at(sc.k):
        if at < lo or at >= hi or at in skip: continue
        pose = c == C_POSE and len(a) == 2 and a[0] == 0 and a[1] in POSES and 0 in who and here()
        if c == C_WAIT and st["posed"]: st["posed"] = False; continue      # Cute's wait for a pose: ours has its own
        if c != C_WAIT: st["posed"] = False
        if c == C_WARP and len(a) == 3:
            st["map"] = a[0]
            if a[0] in maps():
                close(); out.append(f"{i}Proc034(2, 1)\n{i}Proc016({maps()[a[0]]}, {a[1]}, {a[2]})\n" + (EVENT(i, song) if song else ""))
                st["fade"] = True
            continue
        if c == C_POS and len(a) == 4 and a[0] in who and here():
            close(); e = who[a[0]][0]; f = FACING[a[3]]
            out.append(f"{i}SetEntityPosition({e}, {a[1]}, {a[2]}, {f})\n{i}SetEntityFacing({e}, {f})\n")
            if st["fade"] and a[0] != 0: placed[e] = out[-1]
            if a[0] == 0 and st["fade"]: out.append(f"{i}Proc037(2)\n")
            continue
        if pose or c in (C_LINE, C_MOVE_X, C_MOVE_Y, C_BALLOON, C_WAIT, C_GONE, C_CAMERA): shown()   # (the rest: put while dark)
        if c == C_LINE and len(a) == 2 and a[0] == sc.k:
            settle()
            if not st["open"]: out.append(f"{i}TalkOpen()\n"); st["open"] = True
            out.append(sc.say([a[1]], i))
        elif c == C_FACE and len(a) == 2 and a[0] in who and here():
            if who[a[0]][0] in moving: arrive(who[a[0]][0])
            out.append(f"{i}SetEntityFacing({who[a[0]][0]}, {FACING[a[1]]})\n")
        elif c in (C_MOVE_X, C_MOVE_Y) and len(a) == 3 and a[0] in who and here():
            close(); e, _, walk = who[a[0]]; to = (fix or {}).get(at, a[1])
            if e in moving: arrive(e)
            if walk: out.append(f"{i}SetEntityAnim({e}, {walk})\n")
            out.append(f"{i}{'Proc008' if c == C_MOVE_X else 'Proc00A'}({e}, {to}, {a[2]})\n"); moving.append(e)
        elif c == C_WAIT_MOVE and len(a) == 1 and a[0] in who and here():
            if who[a[0]][0] in moving: arrive(who[a[0]][0])
        elif c == C_BALLOON and len(a) == 3 and a[0] in who and a[1] in BALLOON:
            close(); out.append(f"{i}Proc011({who[a[0]][0]}, {BALLOON[a[1]]}, 0)\n")
        elif pose:                               # the farmer nods, or shakes her head (Seth, 2026-12-26)
            close(); settle(); anim, frames, sound = POSES[a[1]]
            if sound: out.append(f"{i}PlaySong(0, {sound})\n")
            out.append(f"{i}SetEntityAnim(0, {anim})\n{i}Proc037({frames})\n{i}SetEntityAnim(0, {who[0][1]})\n"); st["posed"] = True
        elif c == C_GONE and len(a) == 1 and a[0] in who and a[0] != 0 and here():
            close(); out.append(f"{i}Proc00F({who[a[0]][0]})\n")
        elif c == C_WAIT and len(a) == 1 and not st["open"]:
            out.append(f"{i}Proc037({min(a[0], MAX_WAIT)})\n")
        elif c == C_CAMERA and len(a) == 3 and here():
            out.append(f"{i}Proc017({a[0]}, {a[1]}, {a[2]})\n")
        elif c == C_CAMERA_WAIT and here():
            out.append(f"{i}Proc018()\n")
        elif c == C_LOVE and len(a) == 2 and a[0] == 18:
            out.append(LOVE(sc.face, a[1], i))
    shown(); settle()
    if not keep: close()
    elif not st["open"]: out.append(f"{i}TalkOpen()\n")         # a choice follows: in a box
    return "".join(out)


def end_of(k):
    """where a scene of Cute's ends: its last put of the farmer (after it, as she comes on the place)"""
    return max(at for at, c, a in cute.calls_at(k) if c == C_POS and a[0] == 0)


def at_of(k, who):
    """Cute's first put of who in script k: (x, y, FoMT's facing) in pixels"""
    return [(a[1], a[2], FACING[a[3]]) for _, c, a in cute.calls_at(k) if c == C_POS and a[0] == who][0]


def put_px(xyf, ent, i):
    x, y, f = xyf
    return f"{i}SetEntityPosition({ent}, {x}, {y}, {f})\n{i}SetEntityFacing({ent}, {f})\n"


def black(face, title, place):
    """the beach's ways in (before: while dark; after: once seen). Cute 212: she comes down from the beach's top; he walks
    over from the sea; at the end she walks off up the beach (not off it: FIX)"""
    sc = Scene(BLACK, face, title); me = place("Rock"); f0 = face("Rock", 0); who = cast(place, "Rock")
    days = " || ".join(f"Func03E(5) == {d}" for d in (1, 3, 5))
    x, _, f = at_of(BLACK, 0)
    before = f"""if {girl(0, f0)} && {SUNNY} && ({days}) && {hours(12, 0, 15)}
{{
    var_8 = 1
    Proc016({valley.LOCATION[12]}, {x}, {BLACK_TOP})
{EVENT('    ')}{put_px((x, BLACK_TOP, f), 0, '    ')}    Proc037(2)
{put_px(at_of(BLACK, 18), me, '    ')}}}
"""
    after = f"""if var_8 == 1
{{
{stage(sc, 250, 785, who, '    ', keep=True)}    var_7 = {sc.choice(6, 7)}
    switch var_7
    {{
        case 1
        {{
{stage(sc, 805, 1497, who, '            ', opened=True, fix=BLACK_FIX)}        }}
        default
        {{
{stage(sc, 1507, 1754, who, '            ', opened=True, fix=BLACK_FIX)}        }}
    }}
    Proc03F({EVENTS_FLAG}, 1)
{lumina.AGAIN('    ')}}}
"""
    return sc, before, lumina.hearts(after)


BLACK_TOP = 40                                   # Cute's 0 is the beach's way in from the north: ours starts below it
BLACK_FIX = {1456: BLACK_TOP, 1732: BLACK_TOP}   # her walks away up the beach end there


def purple(face, title, place):
    """the inn's door: Cute 214: she walks up to the counter, Nami minds the inn; Rock comes in; whose side she takes, and
    he walks out; Ruby comes back"""
    sc = Scene(PURPLE, face, title); nami = place("Nami"); f0 = face("Rock", 0)
    who = cast(place, "Rock", "Nami", "Ruby"); hall = interiors.LOCATION[25]; x, y, f = at_of(PURPLE, 0)
    before = f"""var_8 = 0
if {girl(1, f0)} && {RAIN} && Func03E(5) != {TUESDAY} && Func03E(5) != 5 && {hours(11, 0, 16)}
{{
    var_8 = 1
    Proc016({hall}, {x}, {y})
{EVENT('    ')}{put_px((x, y, f), 0, '    ')}    Proc037(2)
{put_px(at_of(PURPLE, 4), nami, '    ')}}}
"""
    after = f"""if var_8 == 1
{{
{stage(sc, 230, 1356, who, '    ', keep=True)}    var_7 = {sc.choice(15, 16)}
    switch var_7
    {{
        case 1
        {{
{stage(sc, 1366, 1701, who, '            ', opened=True)}        }}
        default
        {{
{stage(sc, 1711, 2107, who, '            ', opened=True)}        }}
    }}
{stage(sc, 2117, 2427, who, '    ')}    Proc03F({EVENTS_FLAG}, 2)
{lumina.AGAIN('    ')}}}
"""
    return sc, before, lumina.hearts(after)


def blue(face, title, place):
    """the big tree's ways in (Lumina away: at 13:00 she may not have left the pond yet). Cute 215: she comes up from the
    pond's south-east; would she kiss him? Then she walks off down, and he is left talking to himself"""
    sc = Scene(BLUE, face, title); me = place("Rock"); f0 = face("Rock", 0); who = cast(place, "Rock")
    x, y, f = at_of(BLUE, 0)
    before = f"""if {girl(2, f0)} && {SUNNY} && Func03E(5) == {TUESDAY} && {hours(13, 0, 17)}
{{
    var_8 = 3
    Proc016({valley.LOCATION[17]}, {x}, {y})
{EVENT('    ')}{put_px((x, y, f), 0, '    ')}    Proc037(2)
{put_px(at_of(BLUE, 18), me, '    ')}    Proc00F({place('Lumina')})
    Proc00F({place('Muffy')})
}}
"""
    def tail(n, i):
        alone = {1: (2044, 2093), 2: (2094, 2117), 3: (2118, 2150)}[n]
        return (stage(sc, 1880, 1929, who, i) + (stage(sc, 1955, 1965, who, i) if n == 1 else "")
                + stage(sc, 1965, 2038, who, i) + stage(sc, *alone, who, i))
    # (Muffy too, at the pond on her day: held away from the start, else she is put by the clock. Seth, 2026-12-26)
    after = f"""if var_8 == 3
{{
{lumina.AGAIN('    ')}    Proc00F({place('Muffy')})
{stage(sc, 250, 709, who, '    ', keep=True)}    var_7 = {sc.choice(4, 5)}
    if var_7 == 1
    {{
{stage(sc, 720, 1086, who, '        ', opened=True, keep=True)}        var_7 = {sc.choice(13, 14)}
        switch var_7
        {{
            case 1
            {{
{stage(sc, 1097, 1611, who, '                ', opened=True)}{tail(1, '                ')}            }}
            default
            {{
{stage(sc, 1621, 1757, who, '                ', opened=True)}{tail(2, '                ')}            }}
        }}
    }}
    else
    {{
{stage(sc, 1782, 1870, who, '        ', opened=True)}{tail(3, '        ')}    }}
    Proc03F({EVENTS_FLAG}, 3)
{lumina.AGAIN('    ')}}}
"""
    return sc, before, lumina.hearts(after)


def yellow(face, title, place):
    """his room's door: Cute 216: he paces, talking to himself of Lumina; she comes in (from the door, where she is); he goes
    on about Lumina, then owns up (or she says why she is there and goes: to the door, not out of it)"""
    sc = Scene(YELLOW, face, title); me = place("Rock"); f0 = face("Rock", 0); who = cast(place, "Rock")
    before = f"""var_8 = 0
if {girl(3, f0)} && Func03E(3) >= 6 && Func03E(3) < 11
{{
    var_8 = 1
    SetEntityPosition(0, {at_of(YELLOW, 0)[0]}, {YELLOW_DOOR}, {UP})
{EVENT('    ')}    SetEntityFacing(0, {UP})
{put_px(at_of(YELLOW, 18), me, '    ')}}}
"""
    after = f"""if var_8 == 1
{{
{stage(sc, 235, 1690, who, '    ', keep=True, skip=(522,))}    var_7 = {sc.choice(16, 17)}
    switch var_7
    {{
        case 1
        {{
{stage(sc, 1710, 2224, who, '            ', opened=True)}        }}
        default
        {{
{stage(sc, 2234, 2555, who, '            ', opened=True, fix={2492: YELLOW_DOOR})}        }}
    }}
    Proc03F({EVENTS_FLAG}, 4)
{lumina.AGAIN('    ')}}}
"""
    return sc, before, lumina.hearts(after)


YELLOW_DOOR = 184                                # the room's door row (23): where Cute's farmer stands once in


def rivals(face, title, place, beach, scenes, mark):
    """his and Lumina's scenes at one place (Cute's: face to face; beach: the beach's, else the Goddess Pond's); scenes:
    [(n seen before, Cute's script, condition)]; mark: var_8's value for them. As Cute's, the farmer is not in them (Seth,
    2026-12-24): she stays where she came in, the camera on the two; at the end they walk off together (EXIT) and it pans
    back to her (Cute's fade and move of the camera to her, at its end, not taken)"""
    me, her = place("Rock"), place("Lumina"); who = cast(place, "Rock", "Lumina")
    k0 = scenes[0][1]; (x, y, _), (x2, _, _) = at_of(k0, 18), at_of(k0, 7)
    look = f"    Proc017({(x + x2) // 2}, {y}, 128)\n    Proc018()\n"
    puts = put_px(at_of(k0, 7), her, '    ') + put_px(at_of(k0, 18), me, '    ')
    away = "" if beach else f"    Proc00F({place('Muffy')})\n"          # at the pond from 12:18 on her day (Seth, 2026-12-26)
    tests = " || ".join(f"({rival(n)} && {cond})" for n, _, cond in scenes)
    before = f"""if {tests}
{{
    var_8 = {mark}
{f"    Proc03F({lumina.SCENE_FLAG}, 1){chr(10)}" if not beach else ""}{EVENT('    ')}{puts}{away}{look}}}
"""
    out, all_ = "", []
    for j, (n, k, _) in enumerate(scenes):
        sc = Scene(k, face, title); all_.append(sc)
        first = min(at for at, c, a in cute.calls_at(k) if c == C_POS)
        out += f"""    {'if' if j == 0 else 'else if'} Func03E({RIVAL_FLAG}) == {n}
    {{
{stage(sc, first + 1, end_of(k), who, '        ', skip=[at for at, c, a in cute.calls_at(k) if c in (C_POS, C_CAMERA, C_CAMERA_WAIT)])}        Proc03F({RIVAL_FLAG}, {n + 1})
    }}
"""
    off = ""
    for legs in zip(*[EXIT[beach][n] for n in ("Lumina", "Rock")]):       # leg by leg, both at once
        for n, (f, axis, to) in zip(("Lumina", "Rock"), legs):
            e, _, walk = who[{"Lumina": 7, "Rock": 18}[n]]
            off += f"    SetEntityFacing({e}, {f})\n    SetEntityAnim({e}, {walk})\n    {'Proc008' if axis == 'x' else 'Proc00A'}({e}, {to}, 1)\n"
        off += f"    Proc00C({her})\n    Proc00C({me})\n"
    # held at once (lumina.AGAIN: the game puts its people by the clock as the place is seen, after the way in had put
    # them: Lumina was walked off to where her day has her, 2026-12-24), and put again
    after = f"""if var_8 == {mark}
{{
{lumina.AGAIN('    ')}{puts}{away}{look}    Proc037(1)
{out}{off}    Proc00F({her})
    Proc00F({me})
    Proc017(GetEntityX(0), GetEntityY(0), 2)
    Proc018()
{f"    Proc03F({lumina.SCENE_FLAG}, 0){chr(10)}" if not beach else ""}{lumina.AGAIN('    ')}}}
"""
    return all_, before, after


# their walk off after a scene, out of sight (walkable: checked on the maps): at the beach up it, away from the sea; at the
# pond along it to the right and down the path the farmer comes up by in his blue event
EXIT = {True: {"Lumina": [(UP, "y", 334)], "Rock": [(UP, "y", 334)]},
        False: {"Lumina": [(RIGHT, "x", 280), (DOWN, "y", 300)], "Rock": [(RIGHT, "x", 264), (DOWN, "y", 300)]}}
EVENT = lambda i, song=17: lumina.EVENT(i, song)   # (its rival weddings 6)


def pond_rivals(face, title, place):
    tuesday = f"{SUNNY} && Func03E(5) == {TUESDAY} && {hours(11, 0, 13)}"
    return rivals(face, title, place, False, [(0, RIVALS[0], tuesday), (2, RIVALS[2], f"{tuesday} && Func03E(0) >= 3")], 2)


def beach_rivals(face, title, place):
    saturday = f"{SUNNY} && Func03E(5) == {SATURDAY} && {hours(11, 10, 13)}"
    return rivals(face, title, place, True, [(1, RIVALS[1], f"{saturday} && Func03E(0) >= 2"),
                                              (3, RIVALS[3], f"{saturday} && Func03E(0) >= 4")], 2)


def extra_talk(name, place, title, face):
    """Nami's or Ruby's, if talked to after his scene: a line of theirs from it (a wedding: wedding_guests.py)"""
    from . import people, wedding_guests
    line, e = {"Nami": ((PURPLE, 0), 0), "Ruby": ((305, 0), 1)}[name]      # Ruby's: her welcome in Griffin's blue
    text = people.fomt_text(cute.strings(line[0]), [line[1]])
    consts_, said = wedding_guests.extra(name, face, f'    const LINE = "{text}"\n', f"    Proc030({face(name, e)})\n    TalkMessage(LINE)\n")
    return f"""{consts_}    var var_0
    var_0 = GetEntityFacing({place})
    SetEntityFacing({place}, GetOppositeFacing(GetEntityFacing(0)))
    TalkOpen()
    Proc02D({title})
{said}    TalkClose()
    SetEntityFacing({place}, var_0)
"""


def add(b, face, title, place, choker_scripts, extra=None):
    """put the scenes into the ways in (b: places.Builder); choker_scripts: {script: (head, body)} of the big tree's ways in
    as lumina.py's choker made them (his are added to them); extra: {"beach": .., "inn": ..}: (consts, before, after) of
    other scenes at the same ways in, after his (bar.py's Muffy's and Griffin's: theirs test var_8 for 0)"""
    from . import people
    no = ("", "", "")
    xb, xi = (extra or {}).get("beach", no), (extra or {}).get("inn", no)
    # the big tree's place: his blue event and their scenes there, after Lumina's choker
    for n, (head, body) in choker_scripts.items():
        s1, b1, a1 = blue(face, title, place); s2, b2, a2 = pond_rivals(face, title, place)
        body = lumina.arrival(body, "var_8 = 0\n" + b1 + b2, a1 + a2)
        b.scripts[n] = head.replace("    var var_0, var_9\n", "") + consts(s1, *s2) + "    var var_0, var_9, var_7, var_8\n" + body + "}\n"
    # the beach's ways in: his black event, their scenes there
    for (i, kind, to), n in valley.SCRIPTS.items():
        if kind in ("water", "rocks", "step", "trail") or to[0] != 12: continue
        text = valley.body(i, kind, to); assert text.endswith("}\n")
        s1, b1, a1 = black(face, title, place); s2, b2, a2 = beach_rivals(face, title, place)
        b.scripts[n] = consts(s1, *s2) + xb[0] + "    var var_7, var_8\n" + lumina.arrival(text[:-2], "var_8 = 0\n" + b1 + b2 + xb[1], a1 + a2 + xb[2]) + "}\n"
    # the inn's door (valley 2's mat): his purple event
    (_, door, rooms), = [x for x in interiors.BUILDINGS if x[0] == "the Inner Inn"]
    i, _, mat = interiors.outside(door)
    sc, b1, a1 = purple(face, title, place)
    inn = places.step(UP, lumina.arrival(interiors.go(rooms[0], interiors.bottom(rooms[0])), b1 + xi[1], a1 + xi[2]))
    for xy in mat: b.scripts[valley.SCRIPTS[i, "step", xy]] = consts(sc) + xi[0] + "    var var_6, var_7, var_8\n" + inn
    # his room's door (upstairs, 28's): his yellow event
    (cell, room_cell), = [(ca, cb) for (a, ca), (bb, cb) in interiors.LINKS if a == 28 and bb == ROOM]
    facing = interiors.kind(28, cell)[0]
    old = places.step(facing, interiors.go(ROOM, room_cell)); n = interiors.MADE[old]
    sc, b1, a1 = yellow(face, title, place)
    b.scripts[n] = consts(sc) + "    var var_7, var_8\n" + places.step(facing, lumina.arrival(interiors.go(ROOM, room_cell), b1, a1))


def entity(place, i="    "):
    """var_5: his entity: his place in the valley, Lumina's outside it (people.c's rock_out: the girl's husband, at the farm)"""
    from . import people
    return f"{i}var_5 = {place}\n{i}if GetEntityLocation(0) < {places.FIRST_PLACE}\n{i}{{\n{i}    var_5 = {people.PEOPLE[0][1]}\n{i}}}\n"


# --- their wedding (Cute 977), the morning dispatcher's wrap (people.py, with Lumina's visit): Rock at the farmhouse door
# (Lumina's place holds him outside the valley that morning: lumina.SCENE_FLAG 3, people.c), below the farmer as on Cute's
# farm; then the beach at Cute's places: Pastor Carter with Cute's Thomas's lines (Seth, 2026-12-26; his own place of the game's, which
# none of ours borrows; "I, Thomas,": people.MISPRINTS) below
# the couple, facing them; her family, Nami and Ruby behind with the farmer (Cute's other guests are not ours; Daryl shares
# Sebastian's place). It ends with his "man and wife": the Harvest Goddess's voice giving a bell, which is for nothing
# here, is left out (Seth, 2026-12-26). Cute's walk across its farm is not taken (the farmhouse)
PRIEST = (22, 2284, 2288)                       # Pastor Carter: his entity, standing, walking
WED_END = 2455                                   # Cute 977 after Carter's last line: the Goddess's bell, the end


def wedding(face, title, place):
    """(consts, the body: run when WEDDING_FLAG is 1, then exit)"""
    from . import people, wedding_guests
    sc = Scene(WEDDING, face, title); her = place("Lumina")
    beach = [at for at, c, a in cute.calls_at(WEDDING) if c == C_WARP and a[0] == 4][0]
    home = cast(place, Rock=her)
    there = cast(place, "Rock", "Lumina", "Romana", "Sebastian", "Nami", "Ruby") | {46: PRIEST}
    body = f"""    if Func03E({WEDDING_FLAG}) == 1
    {{
        Proc03F({lumina.SCENE_FLAG}, 3)
        Proc037(12)
        SetEntityPosition({her}, GetEntityX(0), GetEntityY(0) + 24, {UP})
        SetEntityFacing({her}, {UP})
        SetEntityFacing(0, {DOWN})
{EVENT('        ')}{stage(sc, 0, beach, home, '        ')}{stage(sc, beach, WED_END, there, '        ', song=6)}        Proc037(90)
        Proc03F({RIVAL_FLAG}, 5)
        Proc03F({lumina.SCENE_FLAG}, 0)
{wedding_guests.END(wedding_guests.ROCKS, '        ')}        exit
    }}
"""
    return consts(sc), body


def people_place(name):
    from . import people
    return [p[1] for p in people.PEOPLE if p[0] == name][0]


# --- the Blue Feather used on him (people.c's ds_feather_person: DS_ROCK_FEATHER, wherever he is)
def feather(face, title, place):
    import romance
    from . import people
    sc = Scene(PROPOSAL, face, title); talk = cute.strings(TALK); f0 = face("Rock", 0)
    lines = {"BOY": (3, 0), "WED": (2, 2), "KEPT": (117, 1), "NO": (3, 0)}
    c = "".join(f'    const F_{k} = "{people.fomt_text(talk, [n])}"\n' for k, (n, _) in lines.items())
    say = lambda k, i="        ": f"{i}Proc030({face('Rock', lines[k][1])})\n{i}TalkMessage(F_{k})\n"
    body = f"""    var var_5
{entity(place('Rock'))}    SetEntityFacing(var_5, GetOppositeFacing(GetEntityFacing(0)))
    TalkOpen()
    Proc02D({title('Rock')})
    if Func03E(568) != 1
    {{
{say("BOY")}    }}
    else if Func03E({RIVAL_FLAG}) == 5
    {{
{say("WED")}    }}
    else if Func03E({CHOSEN_FLAG}) == 1
    {{
{say("KEPT")}    }}
    else if !({king.free()})
    {{
{say("NO")}    }}
    else if Func089({f0}) >= 60000 && Func03E(25) == 1 && Func03E({EVENTS_FLAG}) >= 4
    {{
{lumina.hearts(stage(sc, 0, PROPOSE_INN, cast(place, "Rock", Rock="var_5"), '        ', opened=True, where=48))}        Proc052()
        Proc03F({people.CHOSEN_FLAG}, 1)
        Proc03F({CHOSEN_FLAG}, 1)
        Proc03F({romance.FLAG[378]}, 2)
        Proc037(30)
{lumina.hearts(stage(sc, PROPOSE_INN, PROPOSE_END, cast(place, "Rock", "Ruby"), '        '))}{lumina.AGAIN('        ')}    }}
    else
    {{
{say("NO")}    }}
    TalkClose()
"""
    return consts(sc) + c + body


PROPOSE_INN = 884                                # Cute 217: its warp to the inn's hall (Ruby behind the counter, the two before it)
PROPOSE_END = 1460                               # and before its warp back (ours leaves her there: the player walks out)


# --- his lines in More Friends' Kappa's scenes (king_scenes.py's LINES for him): Cute's where it has them (218 his vows and
# "So we're married now", 49 and 577 the birthdays' talk, 1330 the baby's news), the rest in his voice
DONE, ASK, DAY = r"Did you finish work?\x05", r"So do you know what\r\ntoday is?\x05", "Your birthday"
WRONG_DAY = r"Noooo! Are you too busy to\r\nremember your husband's\r\nbirthday?!\x05"
RIGHT_DAY = r"That's riiiiight!\x05\x0CWell, let's eat! I don't\r\nknow if it tastes any good\r\nthough!\x05"
FINISH = r"Hurry and finish your\r\nwork!\x05"
GIFT = r"Here. This is for you!\x05"
SCENE_LINES = {
    860: {0: r"You may kiss your bride.\x05", 1: r"I do.\x05\x0CI'll never leave you.\r\nHeh heh.\x05", 2: r"Congratulations.\x05",
          4: r"So we're married now.\x05\x0CTomorrow begins\r\nour new life together!\x05", 5: r"......\r\nI married Rock!\x05"},
    872: {0: r"Our 50th anniversary!\r\nThere's a cottage on the\r\nhill. Go take a look!\x05"},
    879: {0: DONE, 3: ASK, 5: DAY, 7: WRONG_DAY, 8: RIGHT_DAY, 9: FINISH},
    888: {0: DONE, 3: ASK, 5: DAY, 8: WRONG_DAY, 9: RIGHT_DAY, 10: FINISH},
    897: {0: DONE, 3: ASK, 5: DAY, 8: RIGHT_DAY, 9: r"Happy birthday! Here,\r\na present from me.\x05", 12: WRONG_DAY, 13: FINISH},
    1158: {14: r"Heh heh. Fast asleep.\x05", 15: r"Aww, man. Her rucksack is\r\nfull...\x05",
           16: r"I'll put these cookies in\r\nher rucksack. Surprise!\x05"},
    1392: {4: r"It's the Starry Night\r\nFestival! Let's party!\x05", 17: r"Let's all go up the hill\r\nand see the stars!\x05",
           19: r"Here. This is for you!\r\nHappy Starry Night!\x05", 33: r"Whoa! Look at 'em all\r\nsparkle!\x05",
           34: r"Heh heh. You sparkle more,\r\nthough.\x05"},
}
LEAVING = r"Hey, where are you going?\x05"


# --- his church wedding (Seth, 2026-12-24): as the girl's game's weddings of its bachelors (More Friends 0039 and the others),
# not the Kappa's: Carter's "You may kiss your bride.", the groom's line, he steps over to her and back, and his family's
# "Congratulations." (Ruby's); in the pews instead of the Harvest Sprites: his mother Ruby on the left, his friend Lumina on the right, the other sprites gone;
# Kate and Hugh (people.CHURCH: pictures only) in the second row, who walk out behind the two as in Muffy's and
# Lumina's (bar_married.BEHIND; Seth, 2026-12-28)
PEWS = {36: "Ruby", 40: "Lumina"}                # (Lumina: Seth, 2026-12-28) the Kappa's 860: 36 front left, 40 front right, 41 right; Ruby's husband Tim is away
                                                 # in Cute ("My husband's on a trip... traveling around the world": no sprite
                                                 # of him; block 12, taken for him, was Marlin, Seth 2026-12-24)
SPRITES = (36, 37, 38, 39, 40, 41, 42)
GONE = (37, 38, 39, 42)                          # the church gives these entities three colour rows (36, 38, 39 one; 37, 40,
                                                 # 42 one; 41: their sprite objects' byte 0x1c), so three people at most; and
                                                 # FoMT's townspeople's entities (34 is one) are not for this: the game hung


def church(sid, text, face, name, groom="Rock", pews=PEWS, guest="Ruby"):
    """the Kappa's scene text sid (as king_scenes.source has it) changed for him (or another groom, his pews and who says the "Congratulations.")"""
    import re
    from . import people
    if sid != 860: return text
    k = {n: i for i, (n, *_) in enumerate(people.PEOPLE)}
    anim = lambda n: people.church_anim(n) if n in dict(people.CHURCH) else people.ANIM + 8 * k[n]
    suit = people.groom_anim(groom); from .groom import WALK, KISS             # his tuxedo (groom.py; Seth, 2026-12-28), until home
    kappa = "SetEntityAnim(32, 2094)"; at = text.index("\n    Proc016(29,"); assert text[:at].count(kappa) == 1 and text[at:].count(kappa) == 2   # (at home: twice)
    text = text.replace(kappa, f"SetEntityAnim(32, {suit})", 1)
    for e, n in pews.items():
        text, c = re.subn(rf"SetEntityAnim\({e}, \d+\)", f"SetEntityAnim({e}, {anim(n)})", text); assert c >= 2, (e, c)
        text, c = re.subn(rf"(?m)^ *Proc0(80|83|15)\({e}(, \d+)*\)\n", "", text); assert c == 6, (e, c)   # not the sprites'
                                                 # hops and sparkle away (on these pictures: others', sparkling, 2026-12-24)
    edits = [("SetEntityFacing(32, 3)\n    Proc011(0, 1, 0)\n    Proc037(60)\n", "SetEntityFacing(32, 3)\n"),   # (the Kappa's puzzled farmer)
             ("TalkMessage(MESSAGE_1)\n    TalkClose()\n",                            # over to her and back, as theirs
              f"TalkMessage(MESSAGE_1)\n    TalkClose()\n    SetEntityAnim(32, {suit + WALK})\n    Proc008(32, 184, 1)\n"
              f"    Proc00C(32)\n    SetEntityAnim(32, {suit + KISS})\n    Proc011(0, 1, 0)\n    SetEntityAnim(0, 126)\n    Proc037(90)\n"
              f"    SetEntityAnim(0, 130)\n    SetEntityAnim(32, {suit + WALK})\n    Proc008(32, 168, 1)\n    Proc00C(32)\n    SetEntityAnim(32, {suit})\n"
              f"    SetEntityFacing(32, 3)\n    Proc037(60)\n"),
             ("Proc030(48)\n    Proc02D(39)\n", f"Proc030({face(guest, 1 if guest in ('Muffy', 'Flora') else 0)})\n    Proc02D({name + k[guest]})\n")]
    for old, new in edits:
        assert text.count(old) == 1, old; text = text.replace(old, new)
    for e in [e for e in SPRITES if e not in pews]:                               # the Harvest Sprites not there: put away, no more of them (they took the
                                                 # rows; and came back for its hops at the end)
        text, c = re.subn(rf"(?m)^ *(?!SetEntityPosition)\w+\({e}(, [^)]*)?\)\n", "", text); assert c >= 3, (e, c)
        text, c = re.subn(rf"(?m)^( *)(SetEntityPosition\({e}, .*\)\n)", lambda m: m[1] + m[2] + f"{m[1]}Proc00F({e})\n", text); assert c == 1, e
    for e in pews:                               # and the guests not the sprites' entities either, which twinkle now and then whatever their
        text = re.sub(rf"\b(\w+\()({e})(?=[,)])", lambda m: m[1] + str(PEW_ENTITY[e]) if m[1] in ("SetEntityPosition(", "SetEntityAnim(", "SetEntityFacing(") or m[1].startswith("Proc00") else m[0], text)
    from .bar_married import BEHIND              # picture, but FoMT's for these pews
    both = lambda fmt: "".join(f"    {fmt.format(e=e, a=anim(n), w=anim(n) + 4, x=x, x0=x0, f=f)}\n" for e, (n, x0, f, x) in BEHIND.items())
    seats = "    SetEntityPosition(22, 184, 120, 0)\n"; assert text.count(seats) == 1
    text = text.replace(seats, both("SetEntityPosition({e}, {x0}, 195, {f})\n    SetEntityAnim({e}, {a})\n    SetEntityFacing({e}, {f})") + seats)
    # out, as the girl's game's (0030): the two, the family turning to see them, then Kate and Hugh behind (not the sprites' cheers)
    a, b = text.index("    Proc00A(0, 179, 1)\n"), text.index("    Proc080(22, 20)\n"); assert a < b
    text = text[:a] + f"""    Proc00A(0, 179, 1)
    Proc00A(32, 179, 1)
    SetEntityAnim(0, 134)
    SetEntityAnim(32, {suit + WALK})
    Proc00C(0)
    Proc00C(32)
{"".join(f"    SetEntityFacing({PEW_ENTITY[e]}, 0){chr(10)}" for e in pews)}    Proc00A(0, 280, 1)
    Proc00A(32, 280, 1)
{both("SetEntityAnim({e}, {w})")}{both("Proc008({e}, {x}, 1)")}{both("Proc00C({e})")}{both("SetEntityAnim({e}, {a})")}{both("SetEntityFacing({e}, 0)")}{both("SetEntityAnim({e}, {w})")}{both("Proc00A({e}, 280, 1)")}{both("Proc00C({e})")}    Proc037(60 * 2)
""" + text[b:]
    end = "\n    Proc034(1, 1)\n"; assert text.count(end) == 1   # all given back to their own day once the scene is dark
    return text.replace(end, end + "".join(f"    Proc00F({e})\n    Proc083({e})\n" for e in (*(PEW_ENTITY[e] for e in pews), *BEHIND)))
PEW_ENTITY = {36: 13, 40: 11, 41: 10}            # Thomas, and the parents of FoMT's bride of 0064
