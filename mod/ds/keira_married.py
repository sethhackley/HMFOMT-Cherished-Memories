"""Keira married to the boy (Seth, 2026-12-30), as Muffy, Lumina and Flora (dig_married.py, whose pattern this is).

The proposal: the Blue Feather used on her in her bed (keira.py) with her heart red, the Large Bed and her four events seen: HMDS 279.
A week on the wedding in Mineral Town's church, and the farm, where she is up and about all day like the other wives. The baby's news is
her own, at home, not the Clinic's (Seth, 2026-12-23: "all but Kira and Lia"). She never speaks, married or not: she writes, or there are
only her dots, and what the farmer sees or reads (HMDS 280, 560, 602, 1139). The lines are HMDS's where it has them, the rest in her way.

A line here is in parts, between "|": hers (her name and portrait on the box), or, after "#", what the farmer sees (boxes())."""
import re
from . import bar, keira, lumina, places
from .keira import EVENTS_FLAG, NAME, PLACE

CHOSEN_FLAG = 2024                               # people.c: the boy's own is she
WHO = NAME                                       # lumina_wife.sources: whose lines these are
TALK, WEDDING, DAY, BIRTH, PROPOSAL = 1139, 280, 560, 602, 279
FAMILY = "Flora"                                 # with her at the birth: her neighbour in the mine, as Carter, who gives her away
D = r"\x81c" * 8                                 # her dots
MAD, GLAD, YES, QUIET = D + r"!!\x05", D + r"!!!\x05", D + r"!\x05", D + r"\x05"
WRITES, WROTE = r"#She's writing something.\x05", r"#\x81cshe wrote.\x05"


def check(t):
    import goddess
    for part in t.split("|"): goddess.check("keira", part.lstrip("#").replace(r"\x81c", ".").replace("\\\"", "'"))
    return t


def H(*numbers, k=TALK): return keira.text(k, *numbers).replace(r'\" \xFF', r'\"\xFF')      # (a space too many before the child's name)
def seen(*numbers, k=TALK): return "#" + H(*numbers, k=k)
def L(n): return check("|".join((WRITES, H(n), WROTE)))                    # what she writes, HMDS's
def Q(t): return check(r'\"' + t + r'\"\x05')                               # ours, alone, and as HMDS's
def W(t): return check("|".join((WRITES, Q(t), WROTE)))


# --- the birthdays' evenings at the table (lumina_wife.evening_talk: compiled, a box each): what she writes, no more
_e = lambda t: '"' + t + '"\x05'
_ASKS, _NO = {0: _e("Is your work done?"), 3: _e("Do you know what day it is\r\ntoday?")}, "\x81c\x81c\x81c\x81c\x81c\x81c\x81c\x81c!!\x05"
_HURRY, _CHILD = _e("Hurry and finish."), _e("I would like a child.")
EVENING_LINES = {
    855: {**_ASKS, 7: _NO, 9: _NO, 10: _e("I knew that you knew.\r\nI cooked this for you."), 11: _e("He is so big already. Time\r\nis fast when I am awake."), 13: _HURRY},
    858: {**_ASKS, 7: _NO, 9: _NO, 15: _NO, 10: _e("Yes. It is mine.\x05\x0CYou said nothing. I thought\r\nyou forgot."), 11: _CHILD,
          14: _e("How old am I? I do not want\r\nto count."), 16: _HURRY},
    861: {**_ASKS, 7: _NO, 12: _NO, 16: _NO, 9: _e("Yes. Happy birthday."), 10: _CHILD, 15: _e("Another year with you.\r\nI am glad."), 17: _HURRY, 18: _e("And this is for you.")},
}


def text():
    import goddess
    t = dict(goddess.TEXT)
    t.update({
        "BIRTHDAY": H(0) + "|" + seen(1), "LOVE": H(4) + "|" + seen(5), "LIKE": H(6) + "|" + seen(8), "FINE": H(7) + "|" + seen(8),
        "BAD": H(11) + "|" + seen(12), "JUNK": H(13) + "|" + seen(14), "ANIMAL": H(19) + "|" + seen(20), "JEWEL": H(6) + "|" + seen(21),
        "DRESS": QUIET + "|" + seen(22), "LOTION": QUIET + "|" + seen(22), "PERFUME": QUIET + "|" + seen(22),
        "COOKIES": H(2) + "|" + check(r"#She won't let go of the\r\ncookies.\x05"),
        "FEATHER": W(r"I have one. I will not\r\ngive it back."),
        "WALKS": W(r"\xFF* walked.\r\nI was awake. I saw it."), "STARRY": W(r"Tomorrow is the Starry\r\nNight Festival. Stay with\r\nme."),
        "P1": L(25), "P1B": L(27), "P2": W(r"What will he look like?\r\nLike you, I hope."), "P2B": W(r"He kicks. He is not a\r\nsleeper like me."),
        "P3": L(28), "P3B": W(r"It is hard to walk. It is\r\nhard to sleep, even for me."), "P4": L(29), "P4B": W(r"I am not afraid.\r\nYou are here."),
        "C1": L(30), "C1B": W(r"He sleeps well.\r\nHe takes after me."), "C2": L(31), "C2B": W(r"He crawls everywhere. He\r\nwants to see your world."),
        "C3": W(r"He stands, holding on to\r\nthe chair."), "C3B": W(r"Do not help him yet.\r\nHe can do it."),
        "C4": L(31), "C4B": W(r"He follows me on his little\r\nlegs. I walk slowly."), "C5": L(32), "C5B": W(r"I am teaching him to write.\r\nHe also talks. A lot."),
        "SAD": L(33), "SADB": L(35), "SUN": L(36), "RAIN": L(38), "SNOW": W(r"Good morning. It is all\r\nwhite. Is that snow?"),
        "M1": L(39), "M2": L(37), "M3": L(34), "HOME": W(r"Welcome home."), "HOME2": W(r"You are back.\r\nI stayed awake for you."),
        "D1": L(41), "D2": L(40), "D3": L(37),
        "ASK": W(r"I still write your name.\r\nBut we are married. What\r\nshould I write?"),
        "N_SELF": Q(r"\xFF!.\r\nYes. It is a good name."), "N_HONEY": Q(r"Honey. I like it.\r\nIt is sweet."), "N_DARLING": Q(r"Darling\x81c") + "|" + check(r"#Her face is red\x81c\x05"),
        "N_WHAT": Q(r"Another one? Tell me."), "N_OTHER": Q(r"\xFF).\r\nIt suits you."), "N_DONE": Q(r"I will write\r\n\xFF)\r\nfrom now on."),
        "NIGHT": QUIET + "|" + check(r"#She looks sleepy\x81c\x05"), "NIGHTB": Q(r"Good night."), "NIGHT_SAD": QUIET + "|" + check(r"#She turned her back on me\x81c\x05"),
        "PUMPKIN": W(r"Today is the Pumpkin\r\nFestival. I made treats out\r\nof a giant pumpkin."),
        "FIREDAY": W(r"There are fireworks\r\ntonight. Take me to the\r\nbeach."), "MOONDAY": W(r"The moon is full tonight.\r\nCome to the top of Mother's\r\nHill after six."),
        "FIRE_HI": YES + "|" + check(r"#She looks happy to see me.\x05"),
        "FIRE_A": GLAD + "|" + check(r"#She can't take her eyes off\r\nthem.\x05"), "FIRE_B": W(r"Flowers made of fire. I\r\nhave never seen anything\r\nlike it."),
        "MOON_ASK": QUIET + "|" + W(r"The moon is beautiful.\r\nSit with me."), "MOON_YES": YES + "|" + seen(8, k=DAY), "MOON_NO": QUIET + "|" + check(r"#She looks lonely\x81c\x05"),
        "MOON_A": QUIET + "|" + check(r"#She's looking up at the\r\nmoon\x81c\x05"), "MOON_B": QUIET + "|" + W(r"I could not see it from my\r\nbed. It is bigger than I\r\nthought."),
        "MOON_C": QUIET + "|" + W(r"I am glad you woke me."), "MOON_EAT": GLAD + "|" + check(r"#She ate all of the Moon\r\nDumplings.\x05"),
    })
    return t


def scene_lines():
    wrong = H(5, k=DAY) + "|" + seen(6, k=DAY); empty = W(r"I have something for you.\r\nEmpty your hands.")
    gives = {"MESSAGE_6": YES, "RING_LINE": W(r"Ten years. I once slept for\r\nmuch longer than that.\x05\x0CThese were better.\r\nThis is for you.")}
    return {
        "wedding": {"MESSAGE_0": "", "PROMISE": "", "MESSAGE_1": H(6, k=WEDDING) + "|" + check(r"#She nodded.\x05"),
                    "MESSAGE_2": check(r"A real princess, married\r\nbefore my very eyes!\x05\x0C\xFF!, take good\r\ncare of Keira.\x05"),            # Carter's
                    "MESSAGE_3": W(r"From today we are married.\r\nI should write something\r\nelse than your name."), "MESSAGE_4": Q(r"What do you want it to be?"),
                    "MESSAGE_15": W(r"My bed is far below.\r\nI will not go back to it.\x05\x0CI will live here with you."),
                    "MESSAGE_16": Q(r"The sun comes in here.\r\nIt is warm."), "MESSAGE_17": H(11, k=WEDDING)},
        "day": {"MESSAGE_0": seen(1, k=DAY) + "|" + Q(r"Do you know what day it is\r\ntoday?"), "MESSAGE_4": wrong, "MESSAGE_8": wrong,
                "MESSAGE_5": YES + "|" + seen(8, k=DAY) + "|" + seen(10, k=DAY), "MESSAGE_7": empty, **gives},
        "present": {"MESSAGE_0": YES + "|" + seen(10, k=DAY), "MESSAGE_1": empty, "RING_LINE": gives["RING_LINE"]},
        "cottage": {"MESSAGE_0": W(r"Today is our 50th wedding\r\nanniversary.\x05\x0CThere is a cottage on the\r\nmountain. It is yours.\x05\x0CDo not ask how I paid."), "MESSAGE_1": Q(r"Go and look at it later.")},
        "news": {"MESSAGE_0": QUIET + "|" + L(25) + "|" + check(r"#A child\x81c?\r\nI'm going to be a father!\x05") + "|" + GLAD},
        "fireworks": {"MESSAGE_0": check(r"I just love fireworks.\r\nThey're so beautiful, but\r\nthey disappear so quickly.\x05")},
        "present_bed": {"MESSAGE_13": QUIET, "MESSAGE_14": MAD, "MESSAGE_15": check(r"#Keira put something in the\r\nRucksack, with a note.\x05") + "|" + Q(r"For you.")},
        "starry": {"MESSAGE_5": W(r"I cooked for the Starry\r\nNight Festival. It was\r\nhard. Eat."), "MESSAGE_15": W(r"Take me to the mountaintop.\r\nI want to see the stars."),
                   "MESSAGE_26": QUIET + "|" + check(r"#She's looking up at the\r\nstars\x81c\x05"),
                   "MESSAGE_27": W(r"It was dark for so long.\r\nNow there are stars.\r\nAnd you."), "RING_LINE_31": W(r"For you.\r\nIt shines like they do.")},
        "bath": {"MESSAGE_0": LEAVING, "MESSAGE_1": LEAVING},
    }
LEAVING = r'\"Where are you going?\"\x05'

# lumina_wife.BIRTH_LINES, FALL_LINES, STEPS_LINES for her (0, 3 and 7 of the birth: Flora's; 8 the Doctor's)
BIRTH_LINES = {0: r"The baby is almost here.\x05", 1: D + r"!!!\x05", 3: r"She doesn't make a sound,\r\nbut she's squeezing my hand\r\nso hard!\x05",
               4: D + r"!!!\x05", 5: D + r"!\x05", 7: r"A little prince! Wait till\r\nthe professor hears!\x05", 8: r"It's a healthy boy.\r\nYou should go be with\r\nKeira now.\x05",
               9: r"\x81c\x81c\x81c\x81c\x81c!\r\n\x81c\x81c\x81c\x81c\x81c\x05|#It looks like she wants me\r\nto name the baby\x81c\x05", 10: r"!!!!!!!!\x05|#She seems to like the name\x81c\x05"}
FALL_LINES = {0: D + r"!!\x05|#Someone's shaking me\x81c\x05", 1: Q(r"\xFF* fell from\r\nthe bed. He is hurt.\x05\x0CWhat do we do?"),
              5: MAD + r"|#She looks mad\x81c\x05", 6: Q(r"I take him to the Doctor\r\nmyself."), 8: QUIET + r"|#She looks relieved\x81c\x05", 10: W(r"I will stay awake and watch\r\nhim.")}
STEPS_LINES = {0: D + r"!!\x05|#She's pulling at my sleeve.\x05", 1: Q(r"Come here, \xFF*."), 3: GLAD + r"|#She looks really happy\x81c\x05",
               4: W(r"He stood up this morning.\r\nI was awake. I saw it."), 5: Q(r"I have slept enough. I do\r\nnot want to miss anything.")}


def tastes(src, name=NAME, more={keira.RICE_BALL: 5}):
    """the daily talk (goddess.talk) with her own tastes (keira.talk's: hardly any food, but gems) for the Goddess's; name, more: another's (leia_married.py)"""
    import goddess
    from . import gifts
    known = {**gifts.categories(name), **more}; as_hers = {0: 1, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 5, 7: 3, 9: 4, 10: 9, 11: 12, 12: 12}
    def cases(kind, but=()):
        by = {}
        for (k, n), c in sorted(known.items()):
            if k == kind and n not in but and as_hers[c] != 3: by.setdefault(as_hers[c], []).append(n)
        return "".join(f"case {', '.join(map(str, ns))}\n{{\nvar_1 = {c}\n}}\n" for c, ns in sorted(by.items()))
    rest = "default\n{\nvar_1 = 3\n}\n}\n}\n"
    a, b = src.index("switch Func043()"), src.index("            case 2, 3\n")
    cookies = "case 139, 140\n{\nif Func03E(1) == 0 && Func03E(2) == 14 && Func03E(388) == 0\n{\nvar_1 = 14\n}\nelse\n{\nvar_1 = 5\n}\n}\n"
    return (src[:a] + "switch Func043()\n{\n" + cases(0, (139, 140)) + cookies + rest + "case 1\n{\nswitch Func044()\n{\n" + cases(1, goddess.G_NO)
            + f"case {', '.join(map(str, goddess.G_NO))}\n{{\nvar_1 = 0\n}}\n" + rest + src[b:])


def talk(src):
    """the daily talk with a box of its own for each answer (its one box was open around them all: boxes())"""
    src = tastes(src)
    src, n = re.subn(r"TalkOpen\(\)\n\s*Proc02D\(31\)\n(?=\s*if )", "", src); assert n == 2, n
    src, n = re.subn(r"(?<=\})\n\s*TalkClose\(\)\n(?=\s*(?:var_0 = 0|Proc083\(31\))\n)", "\n", src); assert n == 2, n
    return re.sub(r"(?m)^[ ]*(Proc030\(\d+\)\nProc032\(31\)\nTalkMessage\(\w+\)\n)", r"TalkOpen()\nProc02D(31)\n\1TalkClose()\n", src)


def fresh(before):
    """whether the box at the end of this piece of a script was opened with nothing said or named in it since: back from there,
    past the other ways of an if or a switch, and other wives' ifs (Func03E(n) == 2: the box is opened before them)"""
    toks = [(m[0], m.start()) for m in re.finditer(r"TalkOpen\(\)|TalkClose\(\)|TalkMessage|TalkChoice\w*|Func025|Proc024|Proc02D|\belse\b|\bcase\b|\bdefault\b|[{}]", before)]
    way = False                                                          # just before an else or a case: the block before is another way
    while toks:
        t, at = toks.pop()
        if t == "TalkOpen()": return True
        if t in ("else", "case", "default"): way = True; continue
        if t == "}":
            deep, talks = 1, False
            while deep: t, at = toks.pop(); deep += (t == "}") - (t == "{"); talks |= t not in "{}" and t not in ("else", "case", "default")
            if talks and not way and not re.search(r"if Func03E\(\d+\) == 2\s*$", before[:at]): return False
        elif t != "{": return False
        way = False
    return False


def boxes(title):
    """a script's (skin()'s) lines in parts (see above) each in a box: hers with her name and portrait, the farmer's with neither"""
    HEAD = r"Proc02D\(\w+\)|Proc030\(\w+\)|Proc032\(\w+\)"
    def change(src):
        lines = dict(re.findall(r'(?m)^ *const (\w+) = "(.*)"$', src)); parted = {k: v.split("|") for k, v in lines.items() if "|" in v or v.startswith("#")}
        # her name put on a box before an if: into the if's first way, so that the other can begin with what the farmer sees
        src = re.sub(rf"(TalkOpen\(\)\s+)Proc02D\({title}\)\s+(if Func040\(\)\s*\{{)", rf"\1\2\nProc02D({title})\n", src)
        for k, parts in parted.items():
            src = src.replace(f'const {k} = "{lines[k]}"', "\n    ".join(f'const {k}_P{i} = "{p.lstrip("#")}"' for i, p in enumerate(parts)))
            def said(m):
                opened = fresh(m.string[:m.start()])
                f = re.findall(r"Proc030\((\w+)\)", m[1] or m.string[:m.start()])      # (its box open already: the last portrait; none: heard from the dark)
                hers = f"Proc02D({title})\n" + (f"Proc030({f[-1]})\nProc032({f[-1]})\n" if f else ""); out, new = "", False
                for i, p in enumerate(parts):
                    out += ("TalkClose()\nTalkOpen()\n" if new or p[0] == "#" and not opened else "") + ("" if p[0] == "#" else hers) + f"TalkMessage({k}_P{i})\n"; new = True
                return out + "TalkClose()\nTalkOpen()\n"
            src, n = re.subn(rf"((?:(?:{HEAD})\s+)*)TalkMessage\({k}\)[ ]*\n?", said, src); assert f"TalkMessage({k})" not in src, k
        # a box opened and closed with nothing said in it
        while True:
            src, n = re.subn(rf"TalkOpen\(\)\s+(?:(?:{HEAD})\s+)*TalkClose\(\)[ ]*\n?", "", src)
            if not n: break
        src = re.sub(r"TalkClose\(\)\nTalkOpen\(\)\n(?=\s*\})", "", src)       # a box around a switch (the moon festival's): the last one is closed after it
        assert not re.search(r"TalkOpen\(\)\s+(?:\}|$)", src), src
        assert "|" not in "".join(re.findall(r'(?m)^ *const \w+ = "(.*)"$', src))
        return src
    return change


def change(name, src, face, title_of):
    """lumina_wife.sources' change, for her"""
    from . import bar_married, lumina_wife
    if name == "wedding":
        src = bar_married.church(src, NAME, face("Carter", 1), title_of("Carter"), face(NAME, 4))
        old = bar_married.CHURCH_LINES["KISS"]; assert src.count(old) == 1                                     # (HMDS 280's, the Pastor's)
        return src.replace(old, check(r"It is my honor to preside\r\nover this wedding.\x05\x0CI'm envious that you get to\r\nmarry this princess.\x05\x0C") + old)
    if name == "birth": return lumina_wife.birth(NAME, (face(FAMILY, 0), face(FAMILY, 1)), title_of(FAMILY))
    if name == "talk": return talk(src)
    if name == "bed": return bar_married.bedtime(src)
    return src


# --- the Blue Feather used on her (people.c's ds_feather_person: from beside her bed, she in it)
def feather(face, title):
    say = keira.Say(face, title); her = lambda c, e, heart="1": say.her(c, e, heart); lie = keira.lie
    const = lambda n, t: (say.consts.__setitem__(n, t), n)[1]
    writes, wrote = const("WRITES", WRITES[1:]), const("WROTE", WROTE[1:])
    note = lambda n, t, e, heart="1": say.seen(writes) + her(const(n, Q(t)), e, heart) + say.seen(wrote)
    red = f"{keira.BOY} && Func089({face(NAME, 0)}) >= {bar.HEART[3]}"; dots = const("DOTS", H(9))
    wakes = lie("wakes") + "Proc037(60)\n"
    yes = (f"Proc011({PLACE}, {bar.BALLOON[2]}, 0)\nProc037(60)\n" + her(say.const(PROPOSAL, 0), 4) + f"Proc011({PLACE}, 1, 0)\nProc037(90)\n" + say.seen(say.const(PROPOSAL, 1))
           + her(say.const(PROPOSAL, 2), 1) + say.seen(say.const(PROPOSAL, 3)) + f"Proc052()\nProc03F({CHOSEN_FLAG}, 1)\nProc03F(370, 2)\n")
    body = f"""{wakes}if Func03E(568) == 1
{{
{her(dots, 0, "0")}{say.seen(say.const(TALK, 10))}}}
else if Func03E({CHOSEN_FLAG}) == 1
{{
{note("KEPT", r"I have one. I will not\r\ngive it back.", 1)}}}
else if {red} && Func03E(25) == 1 && Func03E({EVENTS_FLAG}) >= 7
{{
{yes}}}
else if {red} && Func03E({EVENTS_FLAG}) >= 7
{{
{her(const("SOON", H(6, k=WEDDING)), 4)}{note("BED", r"But where would I sleep?\r\nYour bed is too small.", 0)}}}
else if {red}
{{
{her("SOON", 4)}{note("LATER", r"Give me a little\r\nmore time.", 4)}}}
else
{{
{her(dots, 5, keira.BOY)}{say.seen(say.const(TALK, 10))}}}
{lie("sleeps")}"""
    return say.heads() + body
