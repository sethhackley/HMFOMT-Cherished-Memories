"""Keira, HMDS's princess asleep at the bottom of its third mine (Seth, 2026-12-29): in her bed behind the wall of its floor 30,
not of the last, so that she is easily reached (Seth; mine.py's CHAMBERS), in FoMT's Saibara's place, who is never in the valley (people.BORROWED). She never speaks: she writes (HMDS's
script 544). Her heart events are HMDS's 270, 272, 274 and 276: she wakes, and asks for something on the message board by her
bed; brought it (271, 273, 275, 278) she is content. Each plays the first time the boy comes in with the heart for it, at any hour, whether
or not he brought what she asked for before (Seth, 2026-12-29: she then asks for the next thing), one a visit. Only the boy has them; the girl may
be her friend. Her proposal and her life as the boy's wife: keira_married.py."""
from . import bar, dstext, gifts, lumina, places, rock

NAME, PLACE, BLOCK, TALK = "Keira", 6, 46, 544
FACES, PERSON = range(6), 50
EVENTS_FLAG, GEM_FLAG = 2016, 2017               # people.c: 2 for each event seen and answered (odd: she waits), which gem she asked for
AT = (128, 122)                                  # her feet in HMDS's room; the farmer before the board, and HMDS's floor below
READ, FLOOR, WAY_IN = (104, 124), 168, (128, 208)
SCENES = (270, 272, 274, 276)
ANSWERED = 5000                                  # love for what she asked for
GEMS = (26, 27, 29, 30, 31, 32, 33, 34, 35, 36)  # FoMT's articles in HMDS's order (274's lines 3-12)
RICE_BALL = (0, 63)                              # she hates it most of all (fogu; HMDS's own table has it as food she dislikes)
# her answers to a present: category: (her line, her portrait, what the farmer sees), friendship for the day's first and another,
# love for the first (544's). Her hearts are her music here (FoMT has neither; as plain "!" they would be her anger, 18)
GIFTS = {0: (5, 1, 6, 9, 3, 800), 1: (7, 1, 8, 9, 3, 500), 2: (9, 1, 10, 3, 1, 300), 3: (0, 0, 11, 1, 0, 100), 4: (12, 5, 13, -3, -3, -500),
         5: (14, 3, 15, -9, -9, -800), 6: (18, 2, 19, -20, -20, -5000), 8: (9, 1, 21, 1, 1, 100), 9: (16, 2, 17, -3, -3, -500),
         10: (9, 1, 21, 1, 0, 100), 11: (9, 1, 22, 1, 0, 100), 12: (0, 0, 23, 1, 0, 100)}
BIRTHDAY = (2, 1, 3)
# what she wants, by the event: {(kind, FoMT's numbers): the answer's lines, right or not}. FoMT's own things for HMDS's
FRUIT, VEGETABLES = (62, 75, 84, 86, 87, 89, 90, 100), (85, 88, 92)
WANTS = {271: [((0, (77,)), [4], 1), ((0, (126, 132)), [2], 0)],
         273: [((0, (145,)), [9], 1), ((0, (*range(28, 34), 111)), [1, 10], 0), ((0, (61,)), [3, 2, 10], 0),
               ((0, FRUIT), [5, 6, 10], 0), ((0, VEGETABLES), [5, 7, 10], 0)],
         275: [((1, GEMS), None, None)],         # by GEM_FLAG
         278: [((1, (90,)), [1], 1), ((1, (89,)), [2], 0)]}
GLAD = {271: 1, 273: 4, 275: 1, 278: 4}
CROSS = 5


def text(script, *numbers):
    """HMDS's lines as one of FoMT's texts; its lines of dots no wider than FoMT's box"""
    from . import people
    s = dstext.strings(script)
    s = [t.replace(b"\x81c" * 14, b"\x81c" * 10).replace(b"\x81c" * 11, b"\x81c" * 10).replace(b"\xff \n\xff!\n", b"") for t in s]
    join = b" ".join(s[n].replace(b"\x05\x0c", b"\x05") for n in numbers) if len(numbers) > 1 else s[numbers[0]].removesuffix(b"\x0c")
    return people.fomt_text(s, [join])


class Say:
    """the texts of a script and its boxes: hers with her name and portrait, or what the farmer sees or thinks"""
    def __init__(s, face, title): s.face, s.title, s.consts = face, title, {}
    def const(s, script, *numbers):
        c = f"K{script}_" + "_".join(map(str, numbers)); s.consts[c] = text(script, *numbers); return c
    def own(s, name, words):
        from . import people
        s.consts[name] = people.fomt_text([], [words]); return name
    def her(s, c, e, heart="1"):
        f = s.face(NAME, e)
        return (f"TalkOpen()\nProc02D({s.title})\nProc030({f})\n" + (f"if {heart}\n{{\nProc032({f})\n}}\n" if heart != "1" else f"Proc032({f})\n")
                + f"TalkMessage({c})\nTalkClose()\n")
    def seen(s, *cs): return "TalkOpen()\n" + "".join(f"TalkMessage({c})\n" for c in cs) + "TalkClose()\n"
    def heads(s): return "".join(f'const {k} = "{v}"\n' for k, v in s.consts.items())


BOY = lumina.FREE                                # the boy, unmarried and promised to no one


def gone():
    """the script's test that she has left her bed for good: the boy's wife"""
    from . import keira_married
    return f"Func03E({keira_married.CHOSEN_FLAG}) == 1 && Func03E(371) == 2"


def lie(which):
    from . import people
    return f"SetEntityAnim({PLACE}, {people.KEIRA_ANIM + 4 * ('asleep', 'wakes', 'sleeps').index(which)})\n"


def asks(say, n):
    """the board's words in event n (from 0)"""
    if n != 2: return say.seen(say.const(SCENES[n], {0: 4, 1: 3, 3: 3}[n]))
    from . import people
    s = dstext.strings(274); out = f"switch Func03E({GEM_FLAG})\n{{\n"
    for i in range(len(GEMS)):
        gem = s[3 + i]; c = f"GEM_{i}"
        say.consts[c] = people.fomt_text(s, [s[13].replace(b"a(n) \xff ", (b"an " if gem[:1] in b"AE" else b"a ") + gem)])
        out += f"{'default' if i == len(GEMS) - 1 else f'case {i}'}\n{{\n{say.seen(c)}}}\n"
    return out + "}\n"


def board():
    """the message board: what she waits for"""
    say = Say(None, None); body = f"var_0 = Func03E({EVENTS_FLAG})\n"
    for n in range(4): body += f"{'else ' if n else ''}if !({gone()}) && var_0 == {2 * n + 1}\n{{\n{asks(say, n)}}}\n"
    body += f"else\n{{\n{say.seen(say.own('NOTHING', b'It is a message board.' + bytes([10]) + b'Nothing is written on it.' + bytes([5])))}}}\n"
    return say.heads() + "var var_0\n" + body


def arrival(face):
    """(consts, before, after) of the way into her room (lumina.arrival): her next event, if it is time"""
    from . import people
    title = people.NAME + [p[0] for p in people.PEOPLE].index(NAME); rec = people.RECORD[NAME]
    say = Say(face, title); stand, walk = rock.FARMER[1:]; x, y = READ
    seen_from = [WAY_IN[0], WAY_IN[1]]
    def go(axis, to):                            # the camera with the farmer, as HMDS has it
        seen_from["xy".index(axis)] = to
        return (f"SetEntityAnim(0, {walk})\n{'Proc008' if axis == 'x' else 'Proc00A'}(0, {to}, 1)\nProc017({seen_from[0]}, {seen_from[1]}, 1)\n"
                f"Proc00C(0)\nSetEntityAnim(0, {stand})\nProc018()\n")
    balloon = lambda k, frames=60: f"Proc011(0, {bar.BALLOON[k]}, 0)\nProc037({frames})\n"
    turn = lambda f: f"SetEntityFacing(0, {f})\n"
    UP, LEFT, RIGHT = 1, 2, 3
    before = "var_8 = 0\nvar_9 = 0\n" + "".join(
        f"if {BOY} && Func03E({EVENTS_FLAG}) {f'>= {2 * n - 1} && Func03E({EVENTS_FLAG}) <= {2 * n}' if n else '== 0'}" + (f" && Func089({face(NAME, 0)}) >= {bar.HEART[n]}" if bar.HEART[n] else "") + f"\n{{\nvar_8 = {n + 1}\n}}\n" for n in range(4))
    before += f"if var_8 != 0\n{{\n{rock.EVENT('')}SetEntityPosition(0, {WAY_IN[0]}, {WAY_IN[1]}, {UP})\nSetEntityFacing(0, {UP})\n}}\n"
    before += f"Proc037({rock.SWAPPED})\nif var_8 != 0\n{{\n{lumina.AGAIN('')}SetEntityPosition({PLACE}, {AT[0]}, {AT[1]}, 0)\n{lie('asleep')}Proc037(1)\n}}\n"
    after = ""
    for n, sid in enumerate(SCENES):
        first = n == 0; seen_from[:] = WAY_IN
        dots = say.const(sid, 1 if first else 0); think = say.const(sid, 2 if first else 1); uhhh = say.const(sid, 3 if first else 2)
        last = say.const(sid, {270: 5, 272: 0, 274: 0, 276: 4}[sid])
        body = ("Proc037(60)\n" + go("y", FLOOR) + balloon(2) + turn(LEFT) + go("x", x) + turn(UP) + go("y", y) + turn(RIGHT)
                + (balloon(3) + say.seen(say.const(sid, 0)) if first else "") + lie("wakes") + "Proc037(60)\n" + balloon(2) + "Proc037(120)\n"
                + say.her(dots, 0) + balloon(6) + say.seen(think) + turn(UP) + go("y", y - 4) + say.seen(uhhh)
                + (f"var_9 = Func03D(0, {len(GEMS) - 1})\nProc03F({GEM_FLAG}, var_9)\n" if n == 2 else "") + asks(say, n) + turn(RIGHT) + say.her(last, 1)
                + lie("sleeps") + "Proc037(60)\n" + balloon(6) + (f"Proc083({rec})\n" if first else ""))
        after += f"if var_8 == {n + 1}\n{{\n{body}Proc03F({EVENTS_FLAG}, {2 * n + 1})\n{lumina.AGAIN('')}}}\n"
    return say.heads() + "var var_8, var_9\n", before, after


def talk(face, title, rec):
    from . import people
    say = Say(face, title); E = EVENTS_FLAG; heart = "var_3"
    her = lambda c, e: say.her(c, e, heart)
    known = gifts.categories(NAME); known[RICE_BALL] = 6
    writes, wrote = say.const(TALK, 25), say.const(TALK, 27)
    def items(kind, func, count):
        by = {}
        for n in range(count):
            c = people.NOT_TAKEN if kind == 1 and n in people.FOMT_KEPT else known.get((kind, n), people.NEUTRAL)
            by.setdefault(c if c in GIFTS or c == people.NOT_TAKEN else people.NEUTRAL, []).append(n)
        return f"switch {func}()\n{{\n" + "".join(f"case {', '.join(map(str, ns))}\n{{\nvar_1 = {c}\n}}\n" for c, ns in sorted(by.items())) + "}\n"
    table = lambda col: "switch var_1\n{\n" + "".join(f"case {c}\n{{\nvar_2 = {g[col]}\n}}\n" for c, g in GIFTS.items()) + "}\n"
    # what she waits for (var_4: 1 taken and right, 2 taken and not)
    waits = ""
    dots = {sid: say.const(sid, 0) for sid in WANTS}
    for n, (sid, wants) in enumerate(WANTS.items()):
        kinds = {0: "", 1: ""}
        for (kind, ns), lines, right in wants:
            if lines is None:
                gem = "".join(f"case {g}\n{{\nvar_4 = 2\nif Func03E({GEM_FLAG}) == {i}\n{{\nvar_4 = 1\n}}\n}}\n" for i, g in enumerate(ns)); kinds[kind] += gem
                continue
            answer = her(dots[sid], GLAD[sid] if right else CROSS) + say.seen(say.const(sid, *lines))
            kinds[kind] += f"case {', '.join(map(str, ns))}\n{{\nvar_4 = {1 if right else 2}\n{answer}}}\n"
        if sid == 273:                           # chocolate: anything of it (and it is no drink, but HMDS's has it here)
            kinds[0] += f"case 69\n{{\nvar_4 = 2\n{her(dots[sid], CROSS)}{say.seen(say.const(sid, 8), say.const(sid, 10))}}}\n"
        body = "".join(f"if Func041() == {k}\n{{\nswitch {('Func043', 'Func044')[k]}()\n{{\n{v}}}\n}}\n" for k, v in kinds.items() if v)
        if sid == 275:
            body += (f"if var_4 == 1\n{{\n{her(dots[sid], 1)}{say.seen(say.const(sid, 1))}}}\nelse if var_4 == 2\n{{\n{her(dots[sid], CROSS)}{say.seen(say.const(sid, 2))}}}\n")
        waits += f"{'else ' if n else ''}if Func03E({E}) == {2 * n + 1}\n{{\n{body}}}\n"
    answers = "switch var_1\n{\n" + "".join(f"case {c}\n{{\n{her(say.const(TALK, g[0]), g[1])}{say.seen(say.const(TALK, g[2]))}}}\n" for c, g in GIFTS.items()) + "}\n"
    # what she writes, fonder as they know each other
    quote = lambda *ns: ("switch Func03D(0, %d)\n{\n" % (len(ns) - 1) + "".join(f"{'default' if i == len(ns) - 1 else f'case {i}'}\n{{\n{her(say.const(TALK, n), 0 if n < 36 else 1)}}}\n" for i, n in enumerate(ns)) + "}\n")
    soon = her(say.own("SOON", b'"Wake me when it is time\nfor the wedding."' + bytes([5])), 4)
    chat = (say.seen(writes) + f"if var_3 && Func03E(370) == 2\n{{\n{soon}}}\nelse if var_3 && Func03E({E}) == 8\n{{\n{quote(31, 37, 38)}}}\nelse if Func07F({rec}) >= 100\n{{\n{quote(35, 36, 37)}}}\n"
            + f"else if Func07F({rec}) >= 30\n{{\n{quote(33, 35, 36)}}}\nelse\n{{\n{quote(26, 32, 33, 34)}}}\n" + say.seen(wrote))
    intro = say.seen(writes) + her(say.own("HER_NAME", b'"Keira"\x05'), 0) + say.seen(wrote)
    trouble = her(say.const(TALK, 0), CROSS) + say.seen(say.const(TALK, 1))
    import romance
    from . import keira_married
    body = f"""if {gone()}
{{
if GetEntityLocation(0) < {places.FIRST_PLACE}
{{
Proc038({romance.GODDESS})
}}
else
{{
{say.seen(say.own("EMPTY", b"The bed is empty." + bytes([5])))}}}
exit
}}
var_1 = {people.NOT_TAKEN}
var_3 = 0
var_4 = 0
if {BOY} || Func03E({keira_married.CHOSEN_FLAG}) == 1
{{
var_3 = 1
}}
{lie("wakes")}Proc037(30)
if Func086({rec}) == 0
{{
{intro}Proc083({rec})
}}
else
{{
if var_3 && Func040() == 0
{{
{waits}}}
if var_4 != 0
{{
Proc046()
if var_4 == 1
{{
Proc08A({face(NAME, 0)}, {ANSWERED})
Proc03F({E}, Func03E({E}) + 1)
}}
}}
else
{{
if Func040() == 0
{{
switch Func041()
{{
case 0
{{
{items(0, "Func043", len(gifts.fomt_items("food")))}}}
case 1
{{
{items(1, "Func044", len(gifts.fomt_items("article")))}}}
case 2, 3
{{
var_1 = {people.ANIMAL}
}}
}}
}}
if var_1 != {people.NOT_TAKEN}
{{
if var_1 <= 3 && Func07E({rec})
{{
{her(say.const(TALK, BIRTHDAY[0]), BIRTHDAY[1])}{say.seen(say.const(TALK, BIRTHDAY[2]))}}}
else
{{
{answers}}}
var_2 = 0
if var_3 && Func088({rec}) == 0
{{
{table(5)}if Func07E({rec})
{{
var_2 *= 5
}}
if Func042()
{{
var_2 = var_2 + var_2 / 4
}}
Proc08A({face(NAME, 0)}, var_2)
}}
var_2 = 0
if Func088({rec}) == 0
{{
{table(3)}}}
else
{{
{table(4)}}}
if Func07E({rec})
{{
var_2 *= 5
}}
if Func042()
{{
var_2 = var_2 + var_2 / 4
}}
Proc080({rec}, var_2)
if var_1 != {people.ANIMAL}
{{
Proc046()
}}
Proc087({rec})
}}
else
{{
if var_3 && Func03E({E}) % 2 == 1 && Func03E(370) != 2
{{
{trouble}}}
else
{{
{chat}}}
if var_3 && Func085({rec}) == 0
{{
Proc08A({face(NAME, 0)}, 100)
}}
Proc083({rec})
}}
}}
}}
{lie("sleeps")}var_2 = Func07F({rec})
"""
    return say.heads() + "var var_1, var_2, var_3, var_4\n" + body


# --- her pictures in bed: HMDS's own cells (19 asleep, 20 stirring, 21 awake), which draw the bed clothes over her
CELLS, BOX = (19, 20, 21), (-16, -24)
NEAR, FOOT = 14, 2                               # how far apart (squared, of 31 each) the bed's colours are its and hers still the same; its footboard's first row
CHIN = {20: -11, 21: -7}                         # the first row under her chin, sitting up: HMDS has her in purple there and in yellow
GOWN = {0x75: 0x79, 0x76: 0x7A}                  # everywhere else (sprite, portraits): the yellow of her gown for it (Seth, 2026-12-30), not in her headband
STEPS = ([(0, 0)], [(1, 12), (2, 0)], [(1, 12), (0, 0)])    # asleep, she wakes, she goes back to sleep: (cell, frames shown)


def bed():
    """{(x, y) from her feet: colour} of the bed the map draws under her (HMDS's stamp 7, mine.py's BED), as 15-bit words"""
    from . import maps, mine
    s = maps.sections(mine.CHAMBER); w, _, words = mine.stamps(mine.CHAMBER)[7]; normal, ext = maps.file_palettes(s, 0); out = {}
    for i, e in enumerate(words):
        pal = ext[e >> 12] or normal[e >> 12]
        for y, row in enumerate(maps.pixels(s, 1, e)):
            for x, v in enumerate(row):
                if v: out[8 * (mine.BED[0] + i % w) + x - AT[0], 8 * (mine.BED[1] + i // w) + y - AT[1]] = sum((c >> 3) << 5 * k for k, c in enumerate(pal[v]))
    return out


def pictures(b, block, palette_row):
    """(tiles of each of the cells, colours): what is the map's bed (or nearly) left out; of their two rows of colours what is left
    in one for all three (FoMT changes no colours within an animation), the nearest and least seen put together"""
    import collections, struct
    from . import chara
    under = bed(); left = []; count = collections.Counter(); own = set()    # own: the colours of hers, not put together with the bed's
    apart = lambda a, c: sum(((a >> s & 31) - (c >> s & 31)) ** 2 for s in (0, 5, 10))
    for cell in CELLS:
        px = {}; left.append(px)
        for (x, y), v in chara.cell_pixels(b, block, cell).items():
            x, y, hers = x - 32, y - 56, v >> 4 == 7; v = GOWN.get(v, v) if y >= CHIN.get(cell, 99) else v; w = struct.unpack_from("<H", palette_row(b, 2, v >> 4), 2 * (v & 15))[0]
            if hers or cell != CELLS[2] and y < FOOT and ((x, y) not in under or apart(under[x, y], w) > NEAR):
                px[x, y] = w; count[w] += 60 if v == 0x7F else 6 if hers else 1        # (hers, row 7, before the bed's; the white of her mouth above all: few, and her face)
                if hers: own.add(w)
    to = {w: w for w in count}
    while len(count) > 15:
        _, a, c = min((apart(a, c) * min(count[a], count[c]) * (20 if (a in own) != (c in own) and apart(a, c) > NEAR else 1), a, c) for a in count for c in count if a < c)
        less, more = (a, c) if count[a] < count[c] else (c, a)
        count[more] += count.pop(less); to = {k: more if v == less else v for k, v in to.items()}
    row = sorted(count); out = []
    for px in left:
        pic = bytearray(512)
        for (x, y), w in px.items():
            x, y = x - BOX[0], y - BOX[1]; assert 0 <= x < 32 and 0 <= y < 32, (x, y)
            pic[32 * ((y // 8) * 4 + x // 8) + (y % 8) * 4 + (x % 8) // 2] |= (1 + row.index(to[w])) << (4 * (x & 1))
        out.append([bytes(pic[i:i + 32]) for i in range(0, 512, 32)])
    return out, struct.pack("<16H", 0, *row, *[0] * (15 - len(row)))
