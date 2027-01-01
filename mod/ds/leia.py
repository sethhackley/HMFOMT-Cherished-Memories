"""Leia, the mermaid in the bath under Daryl's lab, as the boy's to court (Seth, 2026-12-30): her heart, her heart events (HMDS's
own scripts 281-284, staged by bar.py as Muffy's), and where she is after them. When each happens is read from HMDS's scripts of the
ways into the lab and its basement (352, 519); only the boy has them (a girl is her friend, met by people.INTRO), each once and in
order (EVENTS_FLAG counts them):
- black (281): down the hatch the first time ("He's kind." +3000, "He'll experiment on you!" -2000). A farmer who met her before
  this was built has it counted as seen (MET)
- purple (282): into the lab, her heart purple: Daryl is not there, somebody shouts below ("Barge into the basement." +3000)
- blue (283): down the hatch, her heart blue: she wants to cook something new (+3000 for tasting it)
- yellow (284): into the lab with the Message in a Bottle in hand or in the rucksack, her heart yellow: Daryl's three corkscrews, her
  mother's letter, and on the valley's beach she goes home to the sea ("Whenever you want." +3000)
- between blue and yellow (Seth, 2026-12-30: "let's add that scene"): HMDS's 757, which none of its scripts starts: into the lab, she is
  up there out of the water and asks Daryl to make her human; he cannot (HUMAN_FLAG; no choice, no love)
Purple and yellow want Daryl up (6:00-22:00: he is in bed after). HMDS plays none of them to one holding something: ours does.
The bottle is FoMT's own (article 52), caught as in HMDS: in the sea, in Spring, with the fifth rod or better. FoMT gives it once in a
game, HMDS while she waits for it: people.c's ds_bottle lets it be caught again then. The scene uses it up.
After the yellow she is in her bath no more, but on the valley's beach at night (SEA), where she says HMDS's lines for it. HMDS has
her there only in the night from Tuesday to Wednesday, from midnight (fogu); ours every night from SEA_FROM to SEA_TILL. (Seth, 2026-12-30: fine
until she marries; then she is in the farm's pond: leia_married.py.)"""
import re
from . import bar, dstext, interiors, lumina, places, valley
from .bar import HMDS, HEART
from .rock import DOWN, SWAPPED, UP

NAME, PLACE, REC, TALK = "Leia", 95, 101, 1225
EVENTS_FLAG = 2027                               # people.c: her events the boy has seen
SCENE = 6                                        # lumina.SCENE_FLAG while her yellow has her on the beach (people.c's ds_guests)
BOTTLE = 52                                      # fomt/data/item/article.def
SCENES_OF = (281, 282, 283, 284, 757)
HUMAN, HUMAN_FLAG = 4, 2028                      # that scene's number here; people.c: seen (bit 3 of her events' byte)
UPSTAIRS = 7                                     # lumina.SCENE_FLAG while she is in the lab for it
BEACH = valley.LOCATION[12]
SEA_AT = (440, 448)                              # where HMDS's yellow has her, by the water
SEA_FROM, SEA_TILL = 20, 2                       # hours
SEA_FAR = 568                                    # where she comes from and goes to, in the water off the place's bottom edge
SURF = 493                                       # from here down she swims (HMDS's yellow has her change there)

DARK, LIGHT = "Proc034(2, 1)\nProc037(20)\n", "Proc035(2, 1)\nProc037(20)\n"
wait = lambda n: f"Proc037({n})\n"
sound = lambda n, after=0: f"PlaySong(0, {n})\n" + (wait(after) if after else "")
HAS = f"(Func054({BOTTLE}) != -1 || Func040() == 0 && Func041() == 1 && Func044() == {BOTTLE})"
TAKEN = f"""if Func040() == 0 && Func041() == 1 && Func044() == {BOTTLE}
{{
    Proc046()
}}
else
{{
    var_7 = Func054({BOTTLE})
    if var_7 != -1
    {{
        Proc055(var_7)
    }}
}}
"""
EATS = sound(101) + "SetEntityAnim(0, 78)\n" + wait(24) + "SetEntityAnim(0, 402)\n" + wait(20)
COOKS = {"extra": {1244: DARK, 1548: LIGHT, 1742: EATS}}
CORKS = {"cut": ((534, 780),), "extra": {534: TAKEN, 799: DARK, 1306: LIGHT}}
TO_SEA = {"extra": {2346: f"Proc03F({lumina.SCENE_FLAG}, {SCENE})\n"}}

GOES = {"extra": {1059: f"Proc00C({PLACE})\n" + f"Proc00F({PLACE})\n" + wait(30)}}

# (the script, the offset after its opening puts, its course: bar.plan's)
SCENES = [(281, 184, [(184, 971), ("choice", (9, 10), [[(981, 1146)], [(1156, 1296)]])]),
          (282, 184, [(184, 592), ("choice", (2, 3), [[(602, 658)], [(861, 2140)]])]),
          (283, 184, [(184, 914), ("choice", (12, 13), [[(924, 1085)], [(1086, 2043, COOKS)]])]),
          (284, 200, [(200, 2346, CORKS), (2346, 2668, TO_SEA), ("choice", (30, 31), [[(2678, 2831)], [(2836, 2990)]]), (3005, 3160)]),
          (757, 200, [(200, 1064, GOES)])]
MARKS = [60, 61, 62, 63, 64]                         # var_8's values (Rock's 1-3, bar.py's from 20, dig_events.py's from 40)
LAB_IN = (120, 200)                              # the lab's way in (HMDS starts below it)
START = {1: ([36, *LAB_IN], [[0, *LAB_IN, 0]]), 3: ([36, *LAB_IN], [[0, *LAB_IN, 0], [22, 72, 104, 2]]),
         HUMAN: ([36, 110, 96], [[0, *LAB_IN, 0], [22, 176, 96, 3], [49, 156, 96, 1]])}


def expressions(name):
    """the portraits (expressions) of name these scenes, and her talk by love, show (people.faces_used)"""
    out = []
    for k in SCENES_OF:
        for _, who, e in HMDS.dialogue(k):
            if HMDS.WHO.get(who) == name and e not in out: out.append(e)
    return out


def when(n, face):
    from . import people
    met = f"Func086({REC}) != 0"
    if n == 0: return f"{lumina.FREE} && Func03E({EVENTS_FLAG}) == 0 && !({met})"
    if n == HUMAN: return f"{lumina.FREE} && Func03E({EVENTS_FLAG}) == 3 && Func03E({HUMAN_FLAG}) == 0 && {bar.hours(6, 0, 22)}"
    seen = f"(Func03E({EVENTS_FLAG}) == {n}" + (f" || Func03E({EVENTS_FLAG}) == 0 && {met})" if n == 1 else ")")
    return (f"{lumina.FREE} && {seen} && Func089({face(NAME, 0)}) >= {HEART[n]}"
            + (f" && {bar.hours(6, 0, 22)}" if n in (1, 3) else "") + (f" && {HAS}" if n == 3 else ""))


def scene(n, face, title, place):
    """bar.scene's: the scene's lines, its before and after for a way in"""
    k, lo, steps = SCENES[n]
    sc = bar.Scene(HMDS, k, face, title, NAME)
    who = bar.cast(place, NAME, "Daryl")
    before = bar.opening(HMDS, k, lo, who, MARKS[n], when(n, face), [place("Daryl")] if n == 1 else [], start=START.get(n))
    if n in (1, 3):                                                       # the place is still Sebastian's as one comes in: Daryl's first
        d = place("Daryl"); at = before.index(f"SetEntityPosition({d}," if n == 3 else f"Proc00F({d})")
        before = before[:at] + f"Proc037({SWAPPED})\n{lumina.AGAIN('        ')}        " + before[at:]
    body, _ = bar.plan(sc, steps, who, "        ", where=START[n][0] if n in START else None)
    before, body = tub(n, before, body)
    if n == HUMAN:                                                        # she and Daryl: once both are in the lab
        at = before.index("Proc016("); before = before[:at] + f"Proc03F({lumina.SCENE_FLAG}, {UPSTAIRS})\n        " + before[at:]
        at = before.index("SetEntityPosition(", before.index("SetEntityPosition(0,") + 1); before = before[:at] + f"Proc037({SWAPPED})\n{lumina.AGAIN('        ')}        " + before[at:]
    done = {0: f"Proc083({REC})\n", 3: f"Proc03F({lumina.SCENE_FLAG}, 0)\n", HUMAN: f"Proc03F({lumina.SCENE_FLAG}, 0)\n"}.get(n, "") + told(n)
    return sc, before, bar.closing(MARKS[n], lumina.hearts(body), *((HUMAN_FLAG, 1) if n == HUMAN else (EVENTS_FLAG, n + 1)), quiet=done)


def told(n):
    """at the end of all: which scene, and the answer given (var_7: 1 the first), for what those left there say till the farmer leaves
    (wedding_guests.LINES; Seth, 2026-12-31). The yellow leaves nobody; the purple, answered with going home, neither"""
    from . import wedding_guests as w
    end = lambda k: "{\n" + w.END(k, "") + "}\n"
    if n == HUMAN: return w.END(w.HUMAN, "")
    if n == 1: return f"if GetEntityLocation(0) == {interiors.LOCATION[37]}\n" + end(w.BARGED)
    if n in (0, 2): return "if var_7 == 1\n" + end((w.KIND, 0, w.REFUSED)[n]) + "else\n" + end((w.ACCUSED, 0, w.TASTED)[n])
    return ""


def tub(n, before, body):
    """her standing in her bath is HMDS's leaning on its edge (its animation 3; people.leia_tub), as is her swimming away at the end"""
    if n == HUMAN: return before, body                                    # (up in the lab: on her tail)
    from . import people
    stand = f"SetEntityAnim({PLACE}, {people.ANIM + 8 * [p[0] for p in people.PEOPLE].index(NAME)})"; water = f"SetEntityAnim({PLACE}, {people.LEIA_TUB_ANIM})"
    out = {2: f"SetEntityPosition({PLACE}, 144, 80", 3: f"Proc03F({lumina.SCENE_FLAG}, {SCENE})"}.get(n)      # where she leaves it
    at = body.index(out) if out else len(body)
    before, body = before.replace(stand, water), body[:at].replace(stand, water) + body[at:]
    if n == 3:
        at = body.rindex("Proc037(25)\n") + 12; end = body.index(stand, at); body = body[:at] + water + "\n" + body[at:end] + water + body[end + len(stand):]
    return before, body


def add(b, face, title, place):
    """the lab's door"""
    bar.door(b, "Daryl's lab", [scene(n, face, title, place) for n in (1, HUMAN, 3)])


def down(warp, face, title, place):
    """the way down the hatch: (consts, script), its vars var_6, var_7 and var_8"""
    ss = [scene(n, face, title, place) for n in (0, 2)]
    return bar.consts(*[s for s, _, _ in ss]), lumina.arrival(warp, "var_8 = 0\n" + "".join(bf for _, bf, _ in ss), "".join(af for _, _, af in ss))


# --- her talk (HMDS's 1225, its own conditions): by her love for the boy in her bath, and on the beach after; the boy married to
# another: by friendship. ((the lines, one said at random), under what), the last for all above
LOVE_LINES = {"bath": [(10000, (90, 91)), (20000, (92, 93)), (30000, (94, 95)), (40000, (96, 97)), (50000, (98, 99)), (60000, (100, 101)), (0, (102, 103))],
              "sea": [(10000, (90, 109)), (20000, (110, 111)), (30000, (112, 113)), (40000, (114, 115)), (50000, (116, 99)), (60000, (100, 101)), (0, (117, 118))]}
FRIEND_LINES = {"bathwed": [(100, (84, 85)), (200, (86, 87)), (0, (88, 89))], "seawed": [(100, (94, 104)), (200, (105, 87)), (0, (106, 89))]}
FACE_OF = {84: 0, 85: 5, 86: 0, 87: 0, 88: 1, 89: 1, 90: 0, 91: 0, 92: 0, 93: 5, 94: 0, 95: 3, 96: 1, 97: 1, 98: 1, 99: 5, 100: 1, 101: 4, 102: 4, 103: 4,
           104: 5, 105: 0, 106: 1, 109: 3, 110: 0, 111: 5, 112: 0, 113: 2, 114: 1, 115: 1, 116: 1, 117: 4, 118: 4}


def talk(where, const, say, love_face):
    """people.talk's where: the girl's, else by love or, married, by friendship"""
    made = set()
    def tiers(rows, value):
        out = ""
        for j, (top, lines) in enumerate(rows):
            for n in lines:
                if n not in made: const(f"L{n}", [n]); made.add(n)
            a, b = (say(f"L{n}", FACE_OF[n]) for n in lines)
            test = "" if not top else f"if {value} < {top}\n"
            out += ("else " if j and test else "else\n" if j else "") + test + f"{{\nif Func03D(0, 1) == 0\n{{\n{a}}}\nelse\n{{\n{b}}}\n}}\n"
        return out
    from .leia_married import CHOSEN_FLAG, own
    ENGAGED = [(own(r"I told my mother about us!\r\nShe fainted. But then she\r\nsaid congratulations!\x05"), 1), (own(r"A human wedding... Can I\r\neat the cake? Is there fish\r\nin it?\x05"), 4)]
    love, friend = f"Func089({love_face})", f"Func07F({REC})"
    from . import people
    both = lambda a, b: f"if GetEntityLocation({PLACE}) == {BEACH}\n{{\n{a}}}\nelse\n{{\n{b}}}\n"
    for i, (line, _) in enumerate(ENGAGED): const(f"ENGAGED_{i}", [line.encode("latin-1").decode("unicode_escape").replace("\r\n", " ").encode("latin-1")])
    engaged = "if Func03D(0, 1) == 0\n{\n" + say("ENGAGED_0", 1) + "}\nelse\n{\n" + say("ENGAGED_1", 4) + "}\n"
    return (f"if Func03E(568) == 1\n{{\n{where}}}\nelse if Func03E({CHOSEN_FLAG}) == 1\n{{\n{engaged}}}\nelse if {people.BOY_UNWED}\n{{\n" + both(tiers(LOVE_LINES["sea"], love), tiers(LOVE_LINES["bath"], love))
            + "}\nelse\n{\n" + both(tiers(FRIEND_LINES["seawed"], friend), tiers(FRIEND_LINES["bathwed"], friend)) + "}\n")
