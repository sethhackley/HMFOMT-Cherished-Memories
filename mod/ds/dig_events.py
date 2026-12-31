"""Carter the archaeologist and Flora (Seth, 2026-12-29): a heart for each, their heart events, and their four scenes together.
Flora is the boy's to court, Carter the girl's. Their scenes are the DS games' own, staged by bar.py (Muffy's and Griffin's):
Flora's from Harvest Moon DS (the boy's game), Carter's and their scenes together from HMDS Cute (the girl's). When each happens
is the DS games' own too, read from their scripts of the ways in (HMDS 321, 330, 362; Cute 338, 339, 347), but for what our
people's days make different (noted).

Flora's (HMDS 217-220), for the boy who has met her, each once and in order (EVENTS_FLAG counts them):
- black: into the dig site 22:00-24:00 (she takes him for a stranger; "Watch for a bit.", then "Walk her home." +3000 or "Say
  goodbye." -2000; or "Get closer.": she knocks him down)
- purple: into the Inner Inn 13:00-20:00 but Tuesday, her heart purple (her Ancient Herb drink; "Does another shop have it?" +3000:
  the Blue Bar has it, he drinks of it, and she carries him home: the farmhouse, by his bed; "It can't be helped" -2000). Not on
  Wednesday, when Muffy and Griffin are away
- blue: onto the waterfall's meadow 21:00-24:00 on a dry night but Sunday, her heart blue (the lithograph: they dig up a hot spring).
  HMDS then has them on its farm; ours stay where they dug
- yellow: into the dig site while she works there (7:30-20:00) on a dry day but Tuesday, her heart yellow
Carter's (Cute 219, 220, 222, 223), for the girl who has met him, the same way:
- black: into the dig site 8:10-17:00 but Tuesday, the first mine open (his necklace)
- purple: onto the waterfall's meadow 10:00-15:00 on a dry day, his heart purple (he recharges in the sun)
- blue: into the dig site 11:00-15:00 but Tuesday, his heart blue (no curry rice: lunch at the inn)
- yellow: into the tent 18:00-23:00 on a dry evening but Monday and Tuesday, his heart yellow (the Blue Bar, the sea at night).
  Not on Wednesday (Griffin is away) nor on a festival on the valley's beach
Their scenes together (Cute 978-981: RIVAL_FLAG counts them), for either farmer, in the dig site but Tuesday: 9:00-11:00; from year 2
11:00-13:00; from year 3 13:00-15:00; from year 4 15:00-17:00; each only while the farmer's love for the one of the two they may
court is under RIVAL_LOVE (the DS games' rule: who courts one of them does not lose them by coming in at the wrong hour).
Each ends as FoMT's heart events do: everyone stays where the scene left them until the farmer walks out (lumina.AGAIN).
Flora's black and Carter's yellow end with them gone home to the tent: there they are (and Carter too after Flora's) for the rest of that day, whatever the hour
has them do (people.c's ds_dig_tent; Seth, 2026-12-30: Flora was not in it)"""
from . import bar, bath, interiors, king, lumina, mine, places, rock, rocks, valley, wedding_guests
from .bar import CUTE, HMDS, HEART, RAIN, SUNNY, TUESDAY, WEDNESDAY, hours, not_on
from .rock import DOWN, UP, LEFT, RIGHT

EVENTS_FLAG, RIVAL_FLAG = 2018, 2019             # people.c: the courted one's events seen, their scenes together seen (5: married, later)
BED_FLAG = 2020                                  # people.c: the x of the farmer's bed, by the farmhouse's size
SUNDAY, MONDAY = 0, 1
FLORA_EVENTS, CARTER_EVENTS, RIVALS = (217, 218, 219, 220), (219, 220, 222, 223), (978, 979, 980, 981)
RIVAL_LOVE = (10000, 30000, 40000, 60000)
FARMHOUSE, BY_BED, BY_DOOR = 29, 104, 96         # its place; standing below the bed; the door's x left of the bed's
MARK = 40                                        # var_8's values from here (Rock's 1-3, bar.py's from 20)

DARK, LIGHT = "Proc034(2, 1)\n", "Proc035(2, 1)\nProc037(20)\n"
wait = lambda n: f"Proc037({n})\n"
sound = lambda n, after=0: f"PlaySong(0, {n})\n" + (wait(after) if after else "")
turn = lambda who, f: f"SetEntityFacing(ENTITY({who}), {f})\n"
def go(who, face, x=None, y=None):
    """walk there, and stand"""
    return (turn(who, face) + f"SetEntityAnim(ENTITY({who}), WALK({who}))\n" + (f"Proc008(ENTITY({who}), {x}, 1)\n" if y is None else f"Proc00A(ENTITY({who}), {y}, 1)\n")
            + f"Proc00C(ENTITY({who}))\nSetEntityAnim(ENTITY({who}), STAND({who}))\n")
NOD, SHAKE = "SetEntityAnim(0, 510)\nProc037(60)\nSetEntityAnim(0, 402)\n", "SetEntityAnim(0, 294)\nProc037(60)\nSetEntityAnim(0, 402)\n"
FAINT, FAINTS = "SetEntityAnim(0, 282)\n", 194    # FoMT's own: the farmer worn out falls and lies there; its frames
HOE = "SetEntityAnim(0, 222)\n" + sound(118, 20) + "SetEntityAnim(0, 402)\n" + wait(15)
BLOWS = lambda *ns: "".join(sound(n, 18) for n in ns)      # FoMT's sounds of the hammer (101-131 are both games')

# Flora's black, "Get closer.": in the dark she beats him (HMDS has other sounds for it); he lies there, and gets up when she has gone
BEATEN = {"extra": {2046: wait(10) + DARK + wait(40), 2165: BLOWS(125, 131, 125, 131, 125), 2197: BLOWS(131, 125, 131, 125, 131, 125, 131, 131),
                    2229: sound(128) + FAINT + wait(FAINTS), 2341: LIGHT, 2400: wait(30) + "SetEntityAnim(0, 402)\n"}}
# her purple: he falls in the dark; she goes out with him, and then his farmhouse (CARRIED), where she is in Lumina's place (nobody of
# the valley's is there: as Muffy's date in bar.py)
FALLS = {"extra": {3041: DARK, 3092: sound(128) + wait(30), 3135: FAINT + wait(FAINTS), 3157: LIGHT}}
CARRIES = ("SetEntityAnim(ENTITY(14), WALK(14))\n" + turn(14, DOWN) + "Proc00A(ENTITY(14), 208, 1)\nProc00A(0, 208, 1)\n" + wait(50) + DARK + "Proc00C(ENTITY(14))\nProc00C(0)\n" + wait(60))
HOME = lambda her: re_her(f"""var_6 = Func03E({BED_FLAG})
Proc016({FARMHOUSE}, var_6, {BY_BED})
{rock.EVENT("")}SetEntityPosition(0, var_6, {BY_BED}, {LEFT})
SetEntityFacing(0, {LEFT})
Proc037({rock.SWAPPED})
{lumina.AGAIN("")}SetEntityPosition(HER, var_6 - 28, {BY_BED}, {RIGHT})
SetEntityFacing(HER, {RIGHT})
SetEntityAnim(HER, STAND(14))
SAY 40 41
{wait(30)}Proc035(2, 1)
Proc037(30)
Proc011(HER, 2, 0)
Proc037(60)
SAY 42
Proc037(30)
Proc011(0, 3, 0)
Proc037(60)
SAY 43 44
{wait(20)}{NOD}{wait(20)}Proc011(HER, 4, 0)
Proc037(60)
SAY 45 46
{wait(20)}{SHAKE}{wait(20)}Proc011(HER, 5, 0)
Proc037(60)
SAY 47 48
{wait(20)}{NOD}{wait(20)}SAY 49
{go("H", DOWN, y=160)}SetEntityFacing(0, {DOWN})
{go("H", LEFT, x=f"var_6 - {BY_DOOR}")}{go("H", DOWN, y=208)}Proc00F(HER)
SetEntityAnim(HER, HERS)
""", her)


def re_her(text, her):
    """Flora in Lumina's place: her entity for HER, Lumina's own standing for HERS"""
    entity, stand = her
    return text.replace("ENTITY(H)", "HER").replace("STAND(H)", "STAND(14)").replace("WALK(H)", "WALK(14)").replace("HERS", str(stand)).replace("HER", str(entity))


# her blue: Carter writes in his tent (the dark, as HMDS's); four strokes of the hoe, the ground shakes, and what comes up. Then HMDS's
# farm by its house: ours stay there (the farmer is never sent home), and she goes back the way they came
QUAKE = "".join(sound(n) + "".join(f"Proc017(GetEntityX(0), GetEntityY(0) + {d}, 8)\nProc037(1)\nProc017(GetEntityX(0), GetEntityY(0) - {d}, 8)\nProc037(1)\n" for d in (4, 3) * 5)
                for n in (121, 122, 123, 124, 121, 122)) + "Proc017(GetEntityX(0), GetEntityY(0), 8)\nProc018()\n"
WRITES = {"extra": {1646: DARK, 1894: LIGHT}}
# they come and she goes behind the tree west of there, as in HMDS (Seth, 2026-12-30: through it, its lowest leaves being under people)
BEHIND, BEFORE = (f"Proc03F({mine.FLAG + bath.FLAG}, {n})\n" for n in (3, 4))
DIGS = {"cut": ((3557, 3710), (3861, 3990)), "extra": {2309: BEHIND, 2861: HOE, 2938: HOE, 3015: HOE, 3092: HOE, 3144: QUAKE, 3436: wait(10) + DARK,
        3557: wait(40) + turn(0, DOWN) + turn(14, UP) + LIGHT,
        3861: BEHIND + go(14, LEFT, x=572) + go(14, UP, y=188) + go(14, LEFT, x=456) + "Proc00F(ENTITY(14))\n" + BEFORE}}
TIPSY = {"extra": {2030: DARK + wait(60), 2078: LIGHT}}     # Carter's yellow: some drinks later
OUT_OF_MINE = {"extra": {1202: "Proc017(120, 104, 2)\nProc018()\n"}}      # the camera between them and Flora coming out of the first mine
# walked home: HMDS puts him outside the tent in the dark; ours stays in it with the two of them, who have words of their own for him
# till he walks out (wedding_guests.LINES; Seth, 2026-12-30)
IN_TENT = f"if GetEntityLocation(0) == {interiors.LOCATION[44]}\n{{\n{wedding_guests.END(wedding_guests.WALKED, '    ')}}}\n"
GOES = ("script", "Proc00F(ENTITY(13))\n")
# the scene over, its music fades and the place's own is back (asm/rocks.c's rocks_do 8), as after the rock piles: FoMT's own events
# leave theirs on till the farmer goes, but its people have mostly walked off by then; ours stay (Seth, 2026-12-30: it played on)
MUSIC = f"FadeOutBGM()\nProc037(60)\nStopBGM()\nProc03F({mine.FLAG + rocks.FLAG}, 8)\n"

FROM = 128, mine.SITE_IN[1]                      # the farmer in the dig site's way in (the DS's are below it)
START = {"flora0": ([57, 128, 96], [[0, *FROM, 0]]), "flora3": ([57, 128, 96], [[0, *FROM, 0], [14, 104, 88, 1]]),
         "flora1": ([25, 184, 120], [[0, 184, 248, 0], [14, 184, 128, 0], [17, 184, 84, 2]]),
         "flora2": ([7, 422, 208], [[0, 400, 344, 0], [14, 412, 208, 1], [13, 432, 208, 3]]),     # he comes up to them later
         # (Cute's camera at the place's left edge, where its wider screen shows Carter at the right one)
         **{n: ([57, 128, 128], [[0, *FROM, 0], [13, 236, 128, 1], [14, 24, 128, 3]]) for n in ("rival2", "rival3")}}

# (game, script, the offset after its opening puts, course: bar.plan's)
SCENES = {
    "flora0": (HMDS, 217, 150, [(150, 580), ("choice", (3, 4), [[(587, 946), ("choice", (12, 13), [[(953, 1428)], [(1478, 1645)]])], [(1656, 2410, BEATEN)]])]),
    "flora1": (HMDS, 218, 199, [(199, 857), ("choice", (11, 12), [[(864, 1458)], [(1577, 3538, FALLS), ("script", CARRIES), "home"]])]),
    "flora2": (HMDS, 219, 184, [(184, 1220), ("until", [(1220, 1282)], (16, 17), [(1289, 1418)]), (1468, 2288, WRITES), (2288, 3978, DIGS)]),
    "flora3": (HMDS, 220, 174, [(174, 1176), ("choice", (8, 9), [[(1183, 1331)], [(1333, 1498)]])]),
    "carter0": (CUTE, 219, 269, [(269, 919), ("choice", (10, 11), [[(926, 1021), (1106, 1388, OUT_OF_MINE)], [(1023, 1093), (1106, 1388, OUT_OF_MINE)]])]),
    "carter1": (CUTE, 220, 269, [(269, 705), ("choice", (9, 10), [[(712, 888), (1018, 1120)], [(890, 1005), (1018, 1120)]])]),
    "carter2": (CUTE, 222, 299, [(299, 832), ("choice", (10, 11), [[(839, 2066), GOES], [(2068, 2311)]])]),
    "carter3": (CUTE, 223, 269, [(269, 625), ("choice", (4, 5), [[(632, 3276, TIPSY)], [(3278, 3384)]])]),
    "rival0": (CUTE, 978, 193, [(193, 604)]),
    "rival1": (CUTE, 979, 193, [(193, 576)]),
    "rival2": (CUTE, 980, 194, [(194, 883)]),
    "rival3": (CUTE, 981, 194, [(194, 1122)]),
}
MARKS = {name: MARK + j for j, name in enumerate(SCENES)}
# who else may be where a scene goes by their day: sent away while it plays (hide: at its start; gone: where it moves to)
HIDE = {"flora0": ("Carter",), "flora1": ("Rock",), "flora3": ("Carter",), "carter0": ("Flora",), "carter3": ("Flora",)}
GONE = {"flora0": ("Flora",), "flora1": ("Rock", "Lumina", "Carter"), "carter2": ("Rock",), "carter3": ("Rock", "Lumina", "Muffy", "Flora")}


def expressions(name):
    """the portraits (expressions) of name these scenes show (people.faces_used)"""
    out = []
    for g, k in [(HMDS, k) for k in FLORA_EVENTS] + [(CUTE, k) for k in CARTER_EVENTS + RIVALS]:
        for n, who, e in g.dialogue(k):
            if g.WHO.get(who) == name and e not in out: out.append(e)
    return out


def met(name):
    from . import people
    return f"Func086({people.RECORD[name]}) != 0"


def boy(n, face):
    """the boy, promised to no one, who has met Flora, n of her events seen (and her heart for the next)"""
    return (f"{lumina.FREE} && Func03E({RIVAL_FLAG}) != 5 && Func03E({EVENTS_FLAG}) == {n} && {met('Flora')}"
            + (f" && Func089({face('Flora', 0)}) >= {HEART[n]}" if HEART[n] else ""))


def girl(n, face):
    """the girl, promised to no one, who has met Carter, n of his events seen (and his heart for the next)"""
    from . import people
    return (f"Func03E(568) == 1 && {king.unwed()} && Func03E({people.CHOSEN_FLAG}) == 0 && Func03E({RIVAL_FLAG}) != 5 && Func03E({EVENTS_FLAG}) == {n} && {met('Carter')}"
            + (f" && Func089({face('Carter', 0)}) >= {HEART[n]}" if HEART[n] else ""))


def together(n, face):
    from . import dig_married
    love = lambda who: f"Func089({face(who, 0)}) < {RIVAL_LOVE[n]}"
    return (f"Func03E({dig_married.CHOSEN_FLAG}) == 0 && Func03E({RIVAL_FLAG}) == {n} && {met('Carter')} && {met('Flora')} && {not_on(TUESDAY)}" + (f" && Func03E(0) >= {n + 1}" if n else "")
            + f" && (Func03E(568) != 1 && {love('Flora')} || Func03E(568) == 1 && {love('Carter')})")


def no_festival():
    """no festival on the valley's beach (people.FESTIVALS)"""
    from . import people
    return " && ".join(f"!(Func03E(1) == {s} && Func03E(2) == {d})" for s, d in sorted({(f[2], f[3]) for f in people.FESTIVALS}))


def when(name, face):
    n = int(name[-1])
    if name.startswith("rival"): return f"{together(n, face)} && {hours(9 + 2 * n, 0, 11 + 2 * n)}"
    return {"flora0": lambda: f"{boy(0, face)} && {hours(22, 0, 24)}",
            "flora1": lambda: f"{boy(1, face)} && {not_on(TUESDAY, WEDNESDAY)} && {hours(13, 0, 20)}",
            "flora2": lambda: f"{boy(2, face)} && {SUNNY} && {not_on(SUNDAY)} && {hours(21, 0, 24)}",
            "flora3": lambda: f"{boy(3, face)} && {SUNNY} && {not_on(TUESDAY)} && {hours(7, 30, 20)}",
            "carter0": lambda: f"{girl(0, face)} && Func03E({mine.FLAG + 2}) >= 1 && {not_on(TUESDAY)} && {hours(8, 10, 17)}",
            "carter1": lambda: f"{girl(1, face)} && {SUNNY} && {hours(10, 0, 15)}",
            "carter2": lambda: f"{girl(2, face)} && {not_on(TUESDAY)} && {hours(11, 0, 15)}",
            "carter3": lambda: f"{girl(3, face)} && {SUNNY} && {not_on(MONDAY, TUESDAY, WEDNESDAY)} && {no_festival()} && {hours(18, 0, 23)}"}[name]()


def scene(name, face, title, place):
    """bar.scene's: the scene's lines, its before and after for a way in"""
    from . import people
    g, k, lo, steps = SCENES[name]
    courted = {"flora": "Flora", "carter": "Carter"}.get(name[:-1])
    sc = bar.Scene(g, k, face, title, courted)
    who = bar.cast(place, *[n for n in ("Carter", "Flora", "Ruby", "Griffin", "Muffy") if bar.num_in(g, k, n)])
    start = START.get(name)
    if not start:                                                          # the DS's, the farmer no lower than the way in
        (m, x, y), puts = bar.first_puts(g, k, lo); start = [m, x, y], puts
    gone = [place(n) for n in GONE.get(name, ())]
    if name == "flora0":                                                   # the tent: Carter is in, on his Sundays at the bar too
        e, stand, _ = bar.cast(place, "Carter")[bar.NUM["Carter"]]; _, x, y, f = people.CARTER_TENT
        gone.append(f"SetEntityPosition({e}, {x}, {y}, {f})\nSetEntityFacing({e}, {f})\nSetEntityAnim({e}, {stand})\n")
    l = [n for n, *_ in people.PEOPLE].index("Lumina")
    def ready(ss):
        out = []
        for s in ss:
            if s == "home": out.append(("script", HOME((place("Lumina"), people.ANIM + 8 * l))))
            elif s[0] == "choice": out.append(("choice", s[1], [ready(b) for b in s[2]]))
            elif isinstance(s[0], int): out.append((s[0], s[1], {**(s[2] if len(s) > 2 else {}), "gone": gone}))
            else: out.append(s)
        return out
    before = bar.opening(g, k, lo, who, MARKS[name], when(name, face), [place(h) for h in HIDE.get(name, ())], start=start)
    body, _ = bar.plan(sc, ready(steps), who, "        ", where=start[0])
    after = bar.closing(MARKS[name], lumina.hearts(body), EVENTS_FLAG if courted else RIVAL_FLAG, int(name[-1]) + 1, quiet=MUSIC + (IN_TENT if name == "flora0" else ""))
    return sc, before, after


SITE = ("flora0", "flora3", "carter0", "carter2", "rival0", "rival1", "rival2", "rival3")


def at_site(face, title, place, warp):
    """(consts, the way into the dig site with its scenes): for mine.opening, whose vars are declared"""
    ss = [scene(n, face, title, place) for n in SITE]
    return bar.consts(*[s for s, _, _ in ss]), lumina.arrival(warp, "var_8 = 0\n" + "".join(bf for _, bf, _ in ss), "".join(af for _, _, af in ss))


def add(b, face, title, place):
    """the ways onto the waterfall's meadow (HMDS's map 7) and into the tent; returns the inn's (for rock.add, as bar.add's)"""
    one = lambda n: scene(n, face, title, place)
    meadow, n_ways = [one("flora2"), one("carter1")], 0
    for (i, kind, to), n in valley.SCRIPTS.items():
        if kind in ("water", "rocks", "step", "trail") or valley.JOINED.get(to[0], to[0]) != MEADOW: continue
        text = valley.body(i, kind, to); assert text.endswith("}\n"); n_ways += 1
        b.scripts[n] = bar.way_in(text[:-2], meadow).replace("    var var_7, var_8\n", "    var var_6, var_7, var_8\n") + "}\n"
    assert n_ways
    bar.door(b, "Carter's tent", [one("carter3")])
    return [one("flora1")]


MEADOW = 15                                      # valley.PIECES: HMDS's map 7
