"""The Duck Festival (Seth, 2026-12-28; HMDS's scripts 1251, 1252, 432, 433, 45 and 623): on the morning of Spring 24
Popuri comes to the farm and asks for a duck for it; on Spring 25, 10:00-18:00, it is held on the valley's beach. The clock
stands still there, as at FoMT's festivals; the farmer tells Popuri when to begin; the ducks walk past one by one, three of
the valley's and the farmer's own last, or four of the valley's; then the results. HMDS's lines, its beach places, its rivals
(ducks' and owners' names from its cons_msgE.bin). The duck's state is ducks.c's; how well it does goes by its love for the
farmer, a win asking what FoMT's own contests do. HMDS's day, Spring 18, is
FoMT's Horse Races' too; Seth moved it (2026-12-28) to one with no festival or birthday, and both days are always dry."""
import re, struct
import romance
from . import ducks, places, valley

ENTERED, RESULT, PLACE, NOW, DUE = (ducks.FLAGS + i for i in (12, 13, 14, 15, 16))   # ducks.c: 1 + the duck's spot; 1-4, 5: judged without
                                                 # one, 0: not yet; the place it would get; today: 1 before 10:00, 2 now, 3 over; the visit is due (set: had)
DAYS = [(0, 24), (0, 25)]                        # (season, day): the visit and the festival (ducks.c's EVE and DAY)
BEACH = valley.LOCATION[12]
DOWN, UP, LEFT, RIGHT = 0, 1, 2, 3
POPURI, RICK = 3, 2                              # FoMT's people (entity, friendship and name alike)
POPURI_STAND, POPURI_WALK, RICK_STAND, RICK_WALK = 559, 563, 531, 535
POPURI_FACE, POPURI_GLAD, RICK_FACE, RICK_GLAD = 7, 8, 0, 1
STAND, WALK, PECK, SIT = 8, 12, 16, 20           # a duck's animations (after people.DUCK_ANIM)
THERE = f"Func03E({NOW}) == 2 && GetEntityLocation(0) == {BEACH}"
POPURI_WIFE = "Func03E(85) == 2"
SONG = 7                                         # FoMT's Chicken Festival's
# five sets of rivals, each: (duck, owner) four times, and the order they finish in (the first three without the fourth, whom
# the farmer's duck takes the place of)
RIVALS = [([("Lisa", "Aden"), ("Lyle", "Emil"), ("Rider", "Phalo"), ("Folpha", "Tootoo")], (1, 2, 0), (1, 3, 2, 0)),
          ([("Saffin", "Lilina"), ("Loriza", "Silvia"), ("Stefan", "Tommy"), ("Simone", "Vaia")], (2, 0, 1), (2, 0, 1, 3)),
          ([("Lilliza", "Shula"), ("Icelia", "Lulu"), ("Philip", "Phala"), ("Kite", "Gort")], (0, 2, 1), (3, 0, 2, 1)),
          ([("Tuyet", "Trynt"), ("Erin", "Rail"), ("Tardy", "Fonet"), ("Chloe", "Cliffer")], (1, 0, 2), (1, 0, 3, 2)),
          ([("Lofty", "Lucia"), ("Milify", "Belbel"), ("Tuffy", "Satori"), ("Cabas", "Folly")], (0, 1, 2), (0, 3, 1, 2))]
OWN = "\xff%"                                    # GetAnimalName(0, ..)'s
# the crowd's lines: (before, lost, won) with a duck of the farmer's, (before, after) without; and a wife's
LINES = {
    "Lumina": (["Your duck is entered? I'm looking forward to that. Good luck.", "That's too bad... Surely you'll win next time.",
                "You did it. Congratulations.", "When I look at them like this, ducks are cute.", "Those ducks were so cute."],
               ["You'll definitely win. \xff), have confidence.", "\xff), please cheer up. I'm sure you'll win next year.",
                "\xff), you won! That's great.", "Shall we enter a duck next year?", "Our farm can't lose! Let's do it."]),
    "Muffy": (["Oh, you entered your duck? Well, I'll cheer you on!", "Oh, you lost... But you really did well.", "It's great that you won!",
               "Ducks are white and cute. I wish I could be that white.", "Ducks look slimmer than chickens. I wonder if they diet?"],
              ["Good luck! You'll definitely win since I'm cheering for you!", "Kyaaa! That's frustrating!! Special training starts tomorrow.",
               "Tee hee! You won. You W-O-N! Oh, I'm in a good mood!", "Next year we'll enter one. Right, \xff)?", "\xff), we'll enter next year!"]),
    "Rock": (["Didn't you say that your duck will be in the Duck Festival? I'll be cheering for you!",
              "Can't lose hope now! Everyone knows that winning is just a matter of luck!", "Wow, that was awesome! Some time, show me how you raise your duck!",
              "You can't really tell what goes on in a duck's head, can you?", "With so many ducks here, soon we'll start dreaming about them!"], None),
    "Rick": (["Isn't your duck going to be in it? I'm looking forward to that.", "Well, don't feel bad. There's always next year.",
              "Wow! You did it! I knew you would win!", "Today you can see how much the ducks improved, so I'm really excited.",
              "This year's Duck Festival was really spectacular. My sister did a fine job as hostess, too."], None),
}
FACES = {"Lumina": (4, 0, 4, 4, 4), "Muffy": (0, 0, 1, 0, 0), "Rock": (0, 0, 1, 0, 0)}   # their expressions (faces_used's)
LATER = "So, the Duck Festival will be held here from 10 AM today. Preparations for it are taking place now.\x05If you have time, you should come back at 10 AM too."
VISIT = dict(hello="Good morning, \xff$. The Duck Festival will take place at the valley's beach tomorrow.", again="It starts at 10 AM.",
             ducklings="Any duck that's not sick can participate in the Duck Festival. Oh, but ducklings can't participate. Your duckling can enter next year.",
             none="I'd like a duck from your farm to enter next year. Please come if you'd like.",
             ask="Would you like to enter a duck from your farm?", choose="So, can you choose a duck to enter? Any duck is okay, but it can't be a duckling.",
             no="I see. I thought one of your ducks would be good.", wait="So, \xff$. I'll be waiting tomorrow.")


class Text:
    """a script's texts, each once: its constants"""
    def __init__(s): s.names = {}
    def __call__(s, text):
        from . import people
        t = people.fomt_text([], [text.encode("latin-1")]); assert len(t) < 1500
        return s.names.setdefault(t, f"T{len(s.names)}")
    def option(s, text): return s.names.setdefault(text, f"T{len(s.names)}")
    def consts(s): return "".join(f'    const {n} = "{t}"\n' for t, n in s.names.items())


def script(t, body, names):
    return t.consts() + (f"    var {', '.join(names)}\n" if names else "") + body


def say(text, face=POPURI_FACE, title=POPURI, heart=False):
    """a box of its own; heart: hers by her name, for a boy who is not married (as FoMT's 1148)"""
    wed = " || ".join(f"Func03E({f}) == 2" for f in (76, 95, 103, 111, 371, 126, 127))
    return f"TalkOpen()\nProc030({face})\nProc02D({title})\n" + (f"if !({wed})\n{{\nProc032({POPURI})\n}}\n" if heart else "") + f"TalkMessage({text})\nTalkClose()\n"


def ask(var, *options): return f"TalkOpen()\n{var} = TalkChoice2({', '.join(options)})\nTalkClose()\n"


def cases(var, bodies, rest=""):
    """by var's value"""
    return f"switch {var}\n{{\n" + "".join(f"case {k}\n{{\n{b}}}\n" for k, b in bodies.items()) + (f"default\n{{\n{rest}}}\n" if rest else "") + "}\n"


HANDS = "if Func040() == 1\n{\nSetEntityAnim(0, 402)\n}\nelse\n{\nSetEntityAnim(0, 338)\n}\n"   # standing, with something held or not


def duck(entity, x, y, facing, doing=STAND):
    from . import people
    return f"SetEntityPosition({entity}, {x}, {y}, {facing})\nProc010({entity}, 0)\nSetEntityAnim({entity}, {people.DUCK_ANIM + doing})\n"


def anim(entity, doing):
    from . import people
    return f"SetEntityAnim({entity}, {people.DUCK_ANIM + doing})\n"


# --- the morning before
def visitor(t, who, stand, walk, face, glad):
    """who comes and asks: Popuri; to her own husband, her brother"""
    tell = lambda k, f=face: say(t(VISIT[k]), f, who)
    is_duck = lambda i: f"Func03E({ducks.FLAGS} + {i}) == 1"
    leave = f"SetEntityFacing({who}, {RIGHT})\nSetEntityAnim({who}, {walk})\n"
    return f"""SetEntityPosition({who}, 228, 145, {UP})
SetEntityAnim({who}, {stand})
Proc035(2, 1)
var_1 = -1
var_2 = 0
var_3 = 0
for var_4 = 0; var_4 < 8; var_4++
{{
if Func102(3, var_4) && {is_duck("var_4")}
{{
if Func110(3, var_4) != 1
{{
var_2++
}}
else if GetAnimalAge(3, var_4) == 0
{{
var_3++
}}
}}
}}
{tell("hello")}if var_3 > 0
{{
{tell("ask")}{ask("var_0", t.option("I will enter."), t.option("I will not enter."))}if var_0 == 1
{{
{tell("choose")}Proc034(3, 1)
var_1 = Func0AA(0)
SetEntityPosition({who}, 228, 145, {UP})
SetEntityAnim({who}, {stand})
{HANDS}Proc035(3, 1)
}}
if var_1 == -1
{{
{tell("no")}}}
}}
else if var_2 > 0
{{
{tell("ducklings")}}}
else
{{
{tell("none")}}}
if var_1 == -1
{{
{tell("wait")}{leave}Proc008({who}, 319, 1)
Proc00C({who})
SetEntityFacing({who}, {UP})
Proc00A({who}, 0, 1)
Proc00C({who})
}}
else
{{
Proc034(3, 1)
if !Func040() && Func041() == 3 && Func045() == var_1
{{
Proc046()
}}
Proc00F(46 + var_1)
Proc03F({ENTERED}, var_1 + 1)
Proc11B(3, var_1)
{HANDS}{duck(70, 212, 145, UP)}Proc012(70)
Proc035(3, 1)
{tell("again", glad)}{leave}Proc008({who}, 325, 1)
Proc00C({who})
SetEntityAnim({who}, {stand})
SetEntityFacing({who}, {LEFT})
{anim(70, WALK)}SetEntityFacing(70, {RIGHT})
Proc008(70, 305, 1)
Proc00C(70)
{anim(70, STAND)}Proc037(30)
SetEntityFacing(70, {UP})
SetEntityFacing({who}, {UP})
SetEntityAnim({who}, {walk})
Proc00A({who}, 0, 1)
{anim(70, WALK)}Proc00A(70, 0, 1)
Proc00C({who})
Proc00C(70)
Proc00F(70)
}}
Proc00F({who})
"""


def visit():
    """the way out of the farmhouse starts it, as Thomas's (called())"""
    t = Text()
    body = f"""Proc03F({DUE}, 1)
{HANDS}if {POPURI_WIFE}
{{
{visitor(t, RICK, RICK_STAND, RICK_WALK, RICK_FACE, RICK_GLAD)}}}
else
{{
{visitor(t, POPURI, POPURI_STAND, POPURI_WALK, POPURI_FACE, POPURI_GLAD)}}}
"""
    return script(t, body, [f"var_{i}" for i in range(5)])


# --- the beach
# (after Proc016, which leaves out FoMT's own people even on the map one is on already, and the clock's box while it is stopped)
def talks(host, rick): return f"Proc08C({POPURI}, {host})\nProc08C({RICK}, {rick})\n"


def layout():
    """everyone at HMDS's places: the ducks about the beach, those who came next to them, Popuri by the way in"""
    return people_at((240, 184)) + duck(70, 136, 296, RIGHT, PECK) + duck(71, 280, 232, DOWN) + duck(72, 208, 336, LEFT, SIT) + duck(73, 344, 336, DOWN)


def people_at(popuri):
    from . import people
    at = {p[0]: p[1] for p in people.PEOPLE}; k = {p[0]: people.ANIM + 8 * i for i, p in enumerate(people.PEOPLE)}
    put = lambda e, a, x, y, f: f"SetEntityPosition({e}, {x}, {y}, {f})\nSetEntityAnim({e}, {a})\n"
    return (put(POPURI, POPURI_STAND, *popuri, DOWN) + put(RICK, RICK_STAND, 136, 272, DOWN)
            + "".join(put(at[n], k[n], *to) for n, to in (("Lumina", (304, 232, LEFT)), ("Muffy", (184, 336, RIGHT)), ("Rock", (344, 312, DOWN)))))


def held():
    from . import lumina
    return lumina.AGAIN("")


def arrive(host, rick):
    """the way in, still dark"""
    return f"""{HANDS}Proc037(12)
{layout()}{held()}PlayBGM(1, {SONG})
Proc0F2()
Proc035(2, 1)
{talks(host, rick)}"""


LEAVE = f"Proc0F3()\nProc08D({POPURI})\nProc08D({RICK})\n" + "".join(f"Proc00F({e})\n" for e in range(70, 74))
AFTER = lambda who: f"if Func084({who}) == 0\n{{\nProc080({who}, 5)\n}}\nProc083({who})\nSetEntityFacing({who}, {DOWN})\n"
BEFORE = lambda who: f"if Func086({who}) == 0\n{{\nProc083({who})\n}}\nSetEntityFacing({who}, GetOppositeFacing(GetEntityFacing(0)))\n"


def host(contest):
    t = Text(); tell = lambda text, f=POPURI_FACE: say(t(text), f, heart=True)
    body = f"""{BEFORE(POPURI)}{cases(f"Func03E({RESULT})", {
        0: f'''if Func03E({ENTERED}) > 0
{{
{tell("You are entering? Good luck!", POPURI_GLAD)}}}
{tell("I'd like to start judging now. Are you ready?")}{ask("var_0", t.option("Yes, I'm ready."), t.option("Wait a second."))}if var_0 == 1
{{
{tell("Okay.")}{AFTER(POPURI)}Proc034(2, 1)
Proc038({contest})
}}
else
{{
{tell("Okay. Let me know when you are ready.")}}}
''', 1: tell("Cool! Congratulations!", POPURI_GLAD), 5: tell("You should enter next year. I'll come to remind you again, okay?")},
        tell("Keep your chin up. You have next year!"))}{AFTER(POPURI)}"""
    return script(t, body, ["var_0"])


def lines(name):
    """[(the state's condition, line, a wife's or None)], the last for any other"""
    one, wife = LINES[name]; wife = wife or [None] * 5
    states = (f"Func03E({RESULT}) == 0 && Func03E({ENTERED}) > 0", f"Func03E({RESULT}) >= 2 && Func03E({RESULT}) <= 4", f"Func03E({RESULT}) == 1", f"Func03E({RESULT}) == 0", None)
    return list(zip(states, one, wife))


def choose(parts):
    """[(condition or None, body)] as if, else if, else"""
    return "".join(("" if i == 0 else "else ") + (f"if {c}\n" if c else "\n") + f"{{\n{b}}}\n" for i, (c, b) in enumerate(parts)).replace("else \n", "else\n")


def rick():
    t = Text()
    body = choose([(c, say(t(l), RICK_GLAD if i == 2 else RICK_FACE, RICK)) for i, (c, l, _) in enumerate(lines("Rick"))])
    return script(t, BEFORE(RICK) + body + AFTER(RICK), [])


def talk(name, where, const, say_):
    """people.talk's: what they say (where) with the festival's lines in front. const(name, [text]): a constant; say_(it, expression)"""
    if name not in ("Lumina", "Muffy", "Rock"): return where
    from . import bar_married
    parts = []; wed = f"Func03E(568) != 1 && Func03E(371) == 2 && Func03E({bar_married.CHOSEN_FLAG}) == 1"
    for i, (c, line, wife) in enumerate(lines(name)):
        const(f"DUCKS_{i}", [line.encode("latin-1")]); body = say_(f"DUCKS_{i}", FACES[name][i])
        if name == "Muffy":                      # his wife: in the valley she is still herself (Lumina: the Goddess's, below)
            const(f"DUCKS_{i}W", [wife.encode("latin-1")]); body = choose([(wed, say_(f"DUCKS_{i}W", FACES[name][i])), (None, body)])
        parts.append((c, body))
    return choose([(THERE, choose(parts)), (None, where)])


def wife(b, entity, title, face):
    """Lumina as the farmer's wife (lumina_wife.py's: her talk is the Goddess's, not people.talk): with nothing in the farmer's
    hands, her lines of the festival. face(expression)"""
    from . import bar_married
    flag, other = b.wraps[romance.GODDESS]; t = Text()
    body = choose([(c, f"Proc030({face(FACES['Lumina'][i])})\nTalkMessage({t(line)})\n") for i, (c, _, line) in enumerate(lines("Lumina"))])
    hers = b.script(script(t, f"var_0 = GetEntityFacing({entity})\nSetEntityFacing({entity}, GetOppositeFacing(GetEntityFacing(0)))\nTalkOpen()\nProc02D({title})\nProc032(31)\n"
                              f"{body}TalkClose()\nProc083(31)\nSetEntityFacing({entity}, var_0)\n", ["var_0"]))
    b.wraps[romance.GODDESS] = (flag, b.script(choose([(f"{THERE} && Func040() == 1 && Func03E({bar_married.CHOSEN_FLAG}) != 1", f"Proc038({hers})\n"), (None, f"Proc038({other})\n")])))


# --- the judging
ROAD, START, STOP, END = 296, 100, 240, 400      # HMDS's: they walk along this row, from off the screen to before Popuri and off again


def contest(host, rick):
    from . import people
    t = Text(); tell = lambda text, f=POPURI_FACE: say(t(text), f)
    record = {p[0]: people.RECORD[p[0]] for p in people.PEOPLE}
    def walk(i, last):
        """the i'th duck's turn"""
        e = 70 + i; name = lambda s: RIVALS[s][0][i]
        intro = lambda duck_, owner: tell(f"{'The last one is...' if last else f'Number {i + 1}!'} Umm... The duck from {owner}. Here she is.") + f"Proc00C({e})\n" + anim(e, STAND) + \
            f"SetEntityFacing({e}, {DOWN})\nPlaySong(0, {ducks.QUACK})\nProc037(40)\n" + tell(f"Umm... Her name is {duck_}!!", POPURI_GLAD)
        rivals = cases("var_0", {s: intro(*name(s)) for s in range(4)}, intro(*name(4)))
        body = f"if var_1 >= 0\n{{\n{intro(OWN, chr(255) + '$')}}}\nelse\n{{\n{rivals}}}\n" if last else rivals
        return duck(e, START, ROAD, RIGHT, WALK) + f"Proc008({e}, {STOP}, 1)\n" + body + f"SetEntityFacing({e}, {RIGHT})\n" + anim(e, WALK) + f"Proc008({e}, {END}, 1)\nProc037(60)\n"
    def results(s, rank):
        """rank: the farmer's duck's, 5: none"""
        them, three, four = RIVALS[s]
        order = [them[k][0] for k in (four if rank == 5 else three)]
        if rank < 5: order.insert(rank - 1, OWN)
        return tell(f"The winner is... {order[0]}!\x05Congratulations!!", POPURI_GLAD) + ("PlaySong(0, 176)\nProc037(240)\n" if rank == 1 else "") + \
            tell(f"The runner-up is {order[1]}. The 3rd place is {order[2]}. The 4th place is {order[3]}.\x05Good job, everyone!")
    body = f"""var_1 = Func03E({ENTERED}) - 1
if var_1 >= 0
{{
GetAnimalName(0, 3, var_1)
}}
var_2 = Func03E({PLACE})
var_0 = Func03D(0, 4)
{"".join(f"Proc00F({e})" + chr(10) for e in range(70, 74))}Proc0F3()
Proc016({BEACH}, 240, 272)
{people_at((240, 264))}SetEntityPosition(0, 208, 256, {DOWN})
{HANDS}Proc035(2, 1)
{tell("Everyone! We're going to start judging now.")}{walk(0, False)}{walk(1, False)}{walk(2, False)}{walk(3, True)}{tell("Now we have looked at all the contestants. Wait for the results!")}Proc034(2, 1)
{"".join(duck(70 + i, 192 + 32 * i, 304, DOWN) for i in range(4))}Proc037(60)
Proc035(2, 1)
{tell("Here are the results!")}{tell("This year's ranking is as follows...!")}{cases("var_2", {r: cases("var_0", {s: results(s, r) for s in range(4)}, results(4, r)) for r in range(1, 5)},
    cases("var_0", {s: results(s, 5) for s in range(4)}, results(4, 5)))}Proc03F({RESULT}, var_2)
if var_2 == 1
{{
PlaySong(0, 181)
{"".join(f"Proc080({n}, 20)" + chr(10) for n in (POPURI, RICK, record["Lumina"], record["Muffy"], record["Rock"]))}}}
Proc037(60)
Proc034(2, 1)
Proc016({BEACH}, 240, 208)
SetEntityPosition(0, 240, 208, {UP})
{HANDS}{layout()}{held()}PlayBGM(1, {SONG})
Proc035(2, 1)
Proc0F2()
{talks(host, rick)}"""
    return script(t, body, ["var_0", "var_1", "var_2"])


def called(rom, visit):
    """the ways out of the farmhouse (358, the boy's and the girl's) start the visit, as Thomas's: the first of their mornings,
    before his about the Spring Horse Races (1079), whose test, written shorter, leaves the room for ours"""
    flag = lambda n: struct.pack("<BHBI", 0x22, n, 0x21, 0x3D); run = lambda n: struct.pack("<BHBI", 0x22, n, 0x21, 0x37)
    var = lambda n: struct.pack("<BI", 0x13, n); had = struct.pack("<BHBBBI", 0x22, 391, 0x23, 1, 0x21, 0x3E)
    ways = 0; at = rom.find(had + run(1079))
    while at >= 0:
        start = rom.rindex(flag(391), 0, at); code = rom.rindex(b"CODE", 0, start) + 12     # its name, size, length
        call = at + len(had) + 8; assert rom[call] == 0x18; tail = rom[call + 1:call + 5]; end = call + 5 - code     # on past the rest
        assert end - (start - code) == 145 and rom[at - 5] == 0x1B and struct.unpack_from("<I", rom, at - 4)[0] == end
        new = bytearray(); here = lambda: start - code + len(new); go = lambda op, to: struct.pack("<BI", op, to)
        new += flag(DUE); new += go(0x1B, here() + 18); new += run(visit) + b"\x18" + tail       # 1B: on if 0
        for test, op in ((flag(391), 0x1B), (var(1), 0x1B), (var(2) + b"\x23\x11\x12", 0x1B), (var(4) + b"\x23\x06\x12", 0x1D), (var(4) + b"\x23\x0C\x12", 0x19)):
            new += test; new += go(op, here() + 10); new += go(0x18, end)
        new += had + run(1079) + b"\x18" + tail; assert len(new) <= 145
        rom[start:start + 145] = new.ljust(145, b"\0"); ways += 1; at = rom.find(had + run(1079), start + 145)
    assert ways == 3, ways                                               # his, hers, and FoMT's own, no longer used


DRY_REF, DRY_COUNT = 0x110EC, 0x10FDC            # FoMT's days without rain (its festivals and their eves): 25 of them


def dry(rom, space):
    at = struct.unpack_from("<I", rom, DRY_REF)[0] - 0x08000000; assert rom[DRY_COUNT:DRY_COUNT + 2] == b"\x18\x2A"
    days = rom[at:at + 25] + bytes(season | day << 2 for season, day in DAYS)
    struct.pack_into("<I", rom, DRY_REF, space.put(bytes(days))); rom[DRY_COUNT] = len(days) - 1


def add(rom, b):
    """rom: for the way out of the farmhouse; b: places.Builder (after the people's, whose scenes are at the beach's ways in, and the ducks')"""
    called(rom, b.script(visit())); b.extra.append(dry)
    hosts, ricks = b.script(), b.script(rick()); b.scripts[hosts] = host(b.script(contest(hosts, ricks))); setup = b.script(arrive(hosts, ricks))
    ways = 0
    for (i, kind, to), n in valley.SCRIPTS.items():
        if kind in ("water", "rocks", "step", "trail"): continue
        text = b.scripts[n]
        if to[0] == 12:                          # the way in: before any scene there (another day has those)
            t = Text(); mark = "var_8 = 0\n"; assert text.count(mark) == 1 and text.count("Proc034(2, 1)\nProc016(") == 1 and kind == "south" and i == 11
            x = 8 * (to[1] - valley.piece(12)[1]); back = 8 * (to[1] - valley.piece(11)[1])
            text = text.replace(mark, f"if Func03E({NOW}) == 2\n{{\nProc038({setup})\nexit\n}}\nelse if Func03E({NOW}) == 1\n{{\n"
                f"{HANDS}SetEntityPosition({POPURI}, {x}, 48, {UP})\nSetEntityAnim({POPURI}, {POPURI_STAND})\nProc035(2, 1)\n{say(t(LATER))}Proc034(2, 1)\nProc00F({POPURI})\n"
                + places.warp(valley.LOCATION[11], back, 8 * (valley.tall(11) - 2 - valley.ARRIVE), UP) + "exit\n}\n" + mark)
            text = t.consts() + text
        elif i == 12:                            # the way out
            assert text.count("Proc034(2, 1)\n") == 1
            text = text.replace("Proc034(2, 1)\n", f"Proc034(2, 1)\nif Func03E({NOW}) == 2\n{{\n{LEAVE}}}\n")
        else: continue
        b.scripts[n] = text; ways += 1
    print(f"duck festival: {ways} ways of the beach")
