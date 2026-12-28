"""Muffy and Griffin married (Seth, 2026-12-26, phase 3): Muffy to the boy, Griffin to the girl, or to each other.

The proposals (feather_yes, in bar.py's feather): the Blue Feather used on them with their heart red, the Large Bed and their
four events seen: HMDS 202 (Muffy; then Griffin is told in his room), Cute 204 (Griffin; then Muffy in hers). A week on the
wedding in Mineral Town's church, the other of the two in the pews, and the farm: Muffy's are the Goddess's scenes with her
in them, as Lumina's (lumina_wife.py), Griffin's More Friends' Kappa's, as Rock's (king_scenes.py). Married to the girl
Married to the farmer, both are home for good, neither at the Blue Bar (Seth: Muffy 2026-12-26, Griffin 2026-12-28). Their own wedding (Cute 992, as Rock's and Lumina's Cute 977): a
Saturday morning after their fourth scene, the farmer engaged to no one and married to neither: Griffin at the farmhouse's
door, then the valley's beach. The lines are the DS games' where they have them (HMDS 202, 203, 1232; Cute 204, 205, 573,
1216), the rest in their voices."""
import re
from . import bar, king, lumina, places, rock
from .bar import CUTE, HMDS, RIVAL_FLAG, Scene

CHOSEN_FLAG = 2013                               # people.c: the farmer's own is one of them (Muffy the boy's, Griffin the girl's)
WEDDING_FLAG = 2014                              # people.c: their own wedding is this morning
WIFE_FLAG = 2015                                 # people.c: the boy's is Lumina or Muffy (lumina.FLAG: Lumina only)
WEDDING, PROPOSAL = 992, {"Muffy": (HMDS, 202), "Griffin": (CUTE, 204)}
AT_FARM = 4                                      # lumina.SCENE_FLAG: Griffin in Lumina's place, at the farmhouse (people.c's out_who)


# --- the proposals: the first part where they are asked (the DS games' own place for it not taken: from after its fade in to
# before its fade out), then the other's room, and back to the bar (back_in_bar)
ASKED = {"Muffy": ((0, 691, {"cut": ((0, 307),)}), (745, 1461)), "Griffin": ((0, 657, {"cut": ((0, 307),)}), (711, 1405 + 1))}


def back_in_bar(name, place, i):
    """the end, as the DS games': faded back to the bar's front room, the farmer before the one asked, both at the counter till
    the farmer leaves (Seth, 2026-12-26: left in the other's room, the farmer walked out and met them both at the counter)"""
    from . import people
    spot = {"Muffy": people.MUFFY_BAR, "Griffin": people.GRIFFIN_BAR}; k = [n for n, *_ in people.PEOPLE]
    put = lambda e, x, y, f, a: f"{i}SetEntityPosition({e}, {x}, {y}, {f})\n{i}SetEntityFacing({e}, {f})\n{i}SetEntityAnim({e}, {a})\n"
    both = "".join(put(place(n), *s[1:3], 0, people.ANIM + 8 * k.index(n)) for n, s in spot.items())
    farmer = put(0, spot[name][1], 8 * 16, 1, bar.cast(place, name)[0][1])
    return (f"{i}Proc037(30)\n{i}Proc034(2, 1)\n{i}Proc016({people.BAR}, {spot[name][1]}, {8 * 16})\n{farmer}{i}Proc037(12)\n{lumina.AGAIN(i)}"
            f"{both}{i}Proc037(1)\n{i}Proc035(2, 1)\n{i}Proc037(20)\n")


def feather_yes(name, face, title, place, i):
    """(consts, the script): the yes, the talk box open as it starts; var_5: the one asked"""
    from . import people
    import romance
    g, k = PROPOSAL[name]; sc = Scene(g, k, face, title); other = "Griffin" if name == "Muffy" else "Muffy"
    (lo, hi, opts), (lo2, hi2) = ASKED[name]
    first, _ = bar.stage(sc, lo, hi, bar.cast(place, name, **{name: "var_5"}), i, opened=True, **opts)
    then, _ = bar.stage(sc, lo2, hi2, bar.cast(place, name, other), i)
    flags = f"{i}Proc052()\n" + (f"{i}Proc03F({people.CHOSEN_FLAG}, 1)\n" if name == "Griffin" else "") + f"{i}Proc03F({CHOSEN_FLAG}, 1)\n"
    flags += f"{i}Proc03F({romance.FLAG[378]}, 2)\n" if name == "Griffin" else f"{i}Proc03F(370, 2)\n"
    return sc, first + flags + f"{i}Proc037(30)\n" + then + back_in_bar(name, place, i) + lumina.AGAIN(i)


# --- their own wedding, in the morning dispatcher's wrap (people.py) after Rock's and Lumina's. Cute's guests that are ours:
# Ruby, Rock, Lumina and Vesta; Thomas in his borrowed place (people.c's wed_thomas). Cute's walk over its farm not taken,
# nor the Harvest Goddess's bell at the end (rock.WED_END)
GUESTS = {17: "Ruby", 18: "Rock", 7: "Lumina", 15: "Vesta"}


def wedding(face, title, place):
    """(consts, the body: run when WEDDING_FLAG is 1, then exit)"""
    from . import people
    sc = Scene(CUTE, WEDDING, face, title); home = place("Lumina")
    k = {n: j for j, (n, *_) in enumerate(people.PEOPLE)}
    who = bar.cast(place, "Griffin", "Muffy")
    for n, name in GUESTS.items(): a = people.ANIM + 8 * k[name]; who[n] = (place(name), a, a + 4)
    who[46] = (people.THOMAS_SLOT, None, None)
    body, _ = bar.stage(sc, 0, 2460, who, "        ", cut=((0, 184), (247, 490)))
    body = body.replace("PlayBGM(1, 17)", "PlayBGM(1, 6)")                # on the beach: FoMT's wedding music, as Rock's
    griffin = people.ANIM + 8 * k["Griffin"]
    text = f"""    if Func03E({WEDDING_FLAG}) == 1
    {{
        Proc03F({lumina.SCENE_FLAG}, {AT_FARM})
        Proc037(12)
        SetEntityPosition({home}, GetEntityX(0), GetEntityY(0) + 24, 1)
        SetEntityFacing({home}, 1)
        SetEntityAnim({home}, {griffin})
        SetEntityFacing(0, 0)
{rock.EVENT('        ')}        Proc037(60)
{body}        Proc037(90)
        Proc03F({RIVAL_FLAG}, 5)
        Proc00F({people.THOMAS_SLOT})
        Proc03F({lumina.SCENE_FLAG}, 0)
{lumina.AGAIN('        ')}        exit
    }}
"""
    return bar.consts(sc), text


# --- Griffin in More Friends' Kappa's scenes (king_scenes.LINES for him; 28 characters a line, 3 lines a page)
DAY = "Your birthday"
DONE, ASK = r"Welcome home. Done with\r\nyour work for today?\x05", r"Say, do you know what\r\nday it is today?\x05"
WRONG, RIGHT = r"Huh?\r\nYou're impossible...\x05", r"That's right.\r\nI knew you'd remember.\x05"
FINISH = r"Then go finish up.\r\nI'll be waiting.\x05"
GIFT = r"It ain't much, but please\r\naccept it.\x05"
SCENE_LINES = {
    860: {0: r"You may kiss your bride.\x05", 1: r"I do.\x05\x0CLet's live happily\r\ntogether.\x05", 2: r"Wow! Congratulations,\r\nyou two!\x05",
          4: r"Well, we're husband and\r\nwife now.\x05\x0CTomorrow begins our\r\nnew life together!\x05", 5: r"......\r\nI married Griffin!\x05"},
    872: {0: r"Our 50th anniversary...\x05\x0CThere's a cottage on the\r\nhill. It's for you.\r\nGo take a look.\x05"},
    879: {0: DONE, 3: ASK, 5: DAY, 7: WRONG, 8: RIGHT, 9: FINISH},
    888: {0: DONE, 3: ASK, 5: DAY, 8: WRONG, 9: RIGHT, 10: FINISH},
    897: {0: DONE, 3: ASK, 5: DAY, 8: RIGHT, 9: r"Happy birthday.\r\nThis is for being so good\r\nto me.\x05", 12: WRONG, 13: FINISH},
    1158: {14: r"Sleeping soundly, huh.\x05", 15: r"Hm. No room left in her\r\nrucksack...\x05",
           16: r"I'll leave these cookies in\r\nher rucksack. Hahaha...\x05"},
    1392: {4: r"It's the Starry Night\r\nFestival. I cooked a little\r\nsomething. Dig in.\x05",
           17: r"Let's go up the hill. The\r\nstars are best from there.\x05", 19: GIFT,
           33: r"Hahaha... Would you look\r\nat that sky.\x05", 34: r"I could play my guitar up\r\nhere till morning.\x05"},
}
LEAVING = r"Hm? Where're you off to?\x05"
PEWS = {36: "Muffy", 40: "Ruby", 41: "Vesta"}    # rock.church's, for him


# --- Muffy in the Goddess's scenes (lumina_wife.py's text(), scene_lines() and clinic_lines() for her)
EVENING_LINES = {                                # lumina_wife.EVENING_LINES for her
    855: {11: "I wonder if \xFF*\r\nwill be as sweet as his\r\ndaddy one day...?\x05"},
    858: {14: "Don't you dare ask how old\r\nI am! Hee hee!\x05"},
    861: {15: "Another year more handsome,\r\n\xFF)!\x05", 18: "And this is your present!\r\nI picked it out just for\r\nyou!\x05"},
}


def L(*numbers, k=1232):
    from . import people
    return people.fomt_text(HMDS.strings(k), list(numbers))


def text():
    import goddess
    own = lambda t: (goddess.check("muffy", t), t)[1]
    t = dict(goddess.TEXT)
    t.update({
        "BIRTHDAY": L(5), "LOVE": L(11), "LIKE": L(13), "FINE": L(16), "BAD": L(17), "JUNK": L(19), "ANIMAL": L(23), "JEWEL": L(31),
        "DRESS": L(27), "LOTION": L(32), "PERFUME": L(33), "COOKIES": L(37),
        "P1": L(46), "P1B": L(47), "P2": L(48), "P2B": L(49), "P3": L(50), "P3B": L(51), "P4": L(52), "P4B": L(53),
        "C1B": own(r"\xFF* grabbed my\r\nfinger and wouldn't let\r\ngo!\x05"),
        "C3B": own(r"Come to Mommy,\r\n\xFF*!\r\n...Almost!\x05"),
        "C4": L(54), "C4B": L(55), "C5": L(56, 57), "C5B": L(59),
        "SAD": L(65), "SADB": L(66), "SUN": L(71, 72), "RAIN": L(63, 64), "SNOW": L(75), "M1": L(74), "M2": L(73), "M3": L(63, 64),
        "ASK": own(r"You know, we never picked\r\nnicknames, and we're\r\nmarried!\x05\x0CSo, what should I call you?\x05"),
        "HOME2": L(82), "D1": L(77, 78), "D2": L(80), "D3": L(60),
        "NIGHTB": own(r"I'll see you in my dreams.\r\nYou'd better show up!\x05"),
        "PUMPKIN": own(r"Today is the Pumpkin\r\nFestival! I made treats out\r\nof a giant pumpkin!\x05\x0CGriffin tasted them first.\r\nEat up, \xFF)!\x05"),
        "FIRE_A": own(r"They bloom like flowers,\r\nall over the sky!\x05"),
        "FIRE_B": own(r"In the city I always\r\nwatched them alone.\x05\x0CIt's so much nicer here\r\nwith you, \xFF).\x05"),
        "MOON_A": own(r"It's so dreamy...\r\nI could look at it forever!\x05"),
        "MOON_B": own(r"What a romantic night...\r\nCome a little closer!\x05"),
        "MOON_C": own(r"I'll never forget this\r\nmoon, \xFF).\x05"),
        "MOON_EAT": own(r"Moon Dumplings? For me?\r\nThank you, \xFF)!\x05"),
    })
    return t


def scene_lines():
    import goddess
    own = lambda t: (goddess.check("muffy", t), t)[1]
    ring = own(r"Ten years already...\x05\x0CI want you to have something\r\nthat lasts, \xFF)!\x05")
    return {
        "wedding": {   # (Carter's: CHURCH_LINES)
                    "MESSAGE_0": "", "PROMISE": "", "MESSAGE_1": L(5, k=203), "MESSAGE_2": own(r"Congratulations, you two.\x05\x0C\xFF!,\r\ntake good care of Muffy.\x05"),
                    "MESSAGE_3": own(r"Our names for each other\r\ndon't sound like we're\r\nmarried.\x05\x0CHow about nicknames?\x05"),
                    "MESSAGE_15": own(r"Griffin says he can run the\r\nBlue Bar without me.\x05\x0CFrom now on, I'm going to\r\nlive right here with you!\x05"),
                    "MESSAGE_16": own(r"So this is our house...\r\nI'm so happy!\x05"), "MESSAGE_17": L(11, k=203)},
        "day": {"RING_LINE": ring}, "present": {"RING_LINE": ring},
        "fireworks": {"MESSAGE_0": own(r"I just love fireworks.\r\nThey're so beautiful, but\r\nthey disappear so quickly.\x05")},
        "starry": {"MESSAGE_27": own(r"I'd love to stay up here\r\nwith you forever,\r\n\xFF).\x05")},
        "fall": {"MESSAGE_4": own(r"Oh, sweetie...\r\nMommy's here.\x05"), "MESSAGE_5": own(r"There, there...\r\nIt's all right.\x05"),
                 "MESSAGE_6": own(r"See? It doesn't hurt\r\nanymore.\x05"),
                 "MESSAGE_8": own(r"Now that \xFF* has\r\ncalmed down, let's all\r\ngo back to bed.\x05"),
                 "MESSAGE_9": own(r"She's such a wonderful\r\nmother...\x05")},
        "steps": {"MESSAGE_2": own(r"Here, take my hands...\r\nUpsy-daisy!\x05")},
    }


def clinic_lines():
    import goddess
    own = lambda t: (goddess.check("muffy", t), t)[1]
    return {"MESSAGE_0": own(r"I don't feel very well...\r\nMy stomach feels so odd.\x05\x0C\xFF), will you take\r\nme to the Clinic?\x05"),
            "MESSAGE_1": own(r"Thank you. You're so\r\nsweet.\x05"),
            "MESSAGE_4": own(r"Congratulations, Muffy.\x05"),
            "MESSAGE_5": own(r"A baby...?\r\nI'm going to be a mother?\x05"),
            "MESSAGE_6": own(r"I'm so happy...\r\nWe're going to have a baby!\x05"),
            "MESSAGE_7": own(r"Wait till Griffin hears!\r\nHe'll be so surprised!\x05\x0CLet's go home,\r\n\xFF)!\x05")}


# --- her church wedding, as FoMT's own five brides' (0034, 0044, 0055, 0064, 0078, which are one scene but for her, her line and
# her family), instead of the Goddess's 848 (Carter's "You are marrying the Harvest Goddess!!", the Harvest Sprites in the
# pews; Seth, 2026-12-26: "very strange", "compare with the friends of mineral town weddings for consistency"): Carter's "You may
# now kiss the bride.", her line (HMDS 203's), the kiss, the blessing (Mayor Thomas's in theirs; Griffin's here, only friends and family: Seth), two
# down the aisle behind them (Stu and May in theirs, Kate and Hugh here: Seth); her wedding dress: bride.py. The family sit where theirs do, Vesta in Thomas's place
# Lumina's the same (Seth, 2026-12-26): Romana and Sebastian her family, Romana's blessing. (Leia's, when she can be married: with Daryl; Seth)
FAMILY = {"Muffy": {11: ("Griffin", 256, 155, 2), 10: ("Ruby", 296, 155, 2), 13: ("Vesta", 104, 155, 3)},
          "Lumina": {11: ("Romana", 256, 155, 2), 10: ("Sebastian", 296, 155, 2), 13: ("Vesta", 104, 155, 3)}}   # (FoMT's own entities for these pews: 13 Thomas, 10 and 11 the parents of 0064's bride)
NO_SPRITES = (36, 37, 38, 39, 42)               # (not lent to guests: they twinkle now and then, whatever their picture; 2026-12-26)
BEHIND = {16: ("Kate", 104, 3, 168), 5: ("Hugh", 264, 2, 200)}     # in the places of FoMT's Stu and May, who walk behind theirs: name, x, facing, x in the aisle
CHURCH_LINES = {"KISS": r"You may now kiss the bride.\x05"}


def church(src, bride_, face, title, her):
    """src: bride_'s copy of 848, still with the Goddess's numbers (31: lumina_wife.skin makes her entity hers); face, title: whose blessing (MESSAGE_2), her: her portrait"""
    from . import bride, people
    anim = lambda n: people.church_anim(n) if n in ("Kate", "Hugh") else people.ANIM + 8 * [m for m, *_ in people.PEOPLE].index(n)
    stand, walk, kiss = (people.bride_anim(bride_) + k for k in (bride.STAND, bride.WALK, bride.KISS))
    say = lambda f, n, line, heart="": f"    TalkOpen()\n    Proc030({f})\n    Proc02D({n})\n{heart}    TalkMessage({line})\n    TalkClose()\n"
    put = lambda e, x, y, f, a: f"    SetEntityPosition({e}, {x}, {y}, {f})\n    SetEntityAnim({e}, {a})\n"
    town = "".join(put(e, x, 195, f, anim(n)) + f"    SetEntityFacing({e}, {f})\n" for e, (n, x, f, _) in BEHIND.items())
    family = "".join(put(e, x, y, f, anim(n)) + f"    SetEntityFacing({e}, {f})\n" for e, (n, x, y, f) in FAMILY[bride_].items())
    away = "".join(f"    SetEntityPosition({e}, 72, 195, 3)\n    Proc00F({e})\n" for e in NO_SPRITES)
    others = "".join(f"    if GetEntityLocation({e}) == 12\n    {{\n        Proc00F({e})\n    }}\n" for e in (23, 17, 20, 8, 9, 3))
    pair = lambda fmt: "".join(f"    {fmt.format(e=e, a=anim(n), w=anim(n) + 4, x=x)}\n" for e, (n, _, _, x) in BEHIND.items())
    scene = f"""    Proc016(12, 184, 160)
    SetEntityPosition(0, 168, 152, 0)
    Proc06B()
    SetEntityAnim(0, 130)
{put(31, 200, 152, 0, stand)}{put(22, 184, 120, 0, 2284)}{town}{family}{away}{others}    StopAllSongs()
    Proc035(2, 1)
    PlaySong(0, 179)
    Proc037(60 * 3)
    PlaySong(0, 179)
    Proc037(60 * 3)
    PlayBGM(1, 6)
{say(149, 22, "KISS")}    SetEntityFacing(0, 3)
    SetEntityFacing(31, 2)
    Proc011(31, 1, 0)
    Proc037(60)
{say(her, 31, "MESSAGE_1", f"    Proc032({her})" + chr(10))}    SetEntityAnim(0, 134)
    Proc008(0, 184, 1)
    Proc00C(0)
    SetEntityAnim(0, 130)
    SetEntityAnim(0, 126)
    SetEntityAnim(31, {kiss})
    Proc037(90)
    SetEntityAnim(0, 130)
    SetEntityAnim(31, {stand})
    SetEntityAnim(0, 134)
    Proc008(0, 168, 1)
    Proc00C(0)
    SetEntityAnim(0, 130)
    Proc037(60)
    SetEntityFacing(0, 0)
    SetEntityFacing(31, 0)
{say(face, title, "MESSAGE_2")}    SetEntityAnim(0, 134)
    SetEntityAnim(31, {walk})
    Proc00A(0, 179, 1)
    Proc00A(31, 179, 1)
    Proc00C(0)
    Proc00C(31)
{"".join(f"    SetEntityFacing({e}, 0){chr(10)}" for e in FAMILY[bride_])}    Proc00A(0, 280, 1)
    Proc00A(31, 280, 1)
{pair("SetEntityAnim({e}, {w})")}{pair("Proc008({e}, {x}, 1)")}{pair("Proc00C({e})")}{pair("SetEntityAnim({e}, {a})")}{pair("SetEntityFacing({e}, 0)")}{pair("SetEntityAnim({e}, {w})")}{pair("Proc00A({e}, 280, 1)")}{pair("Proc00C({e})")}    Proc037(60 * 2)
    Proc080(22, 20)
    Proc083(31)
    Proc083(22)
    Proc034(1, 1)
{"".join(f"    Proc00F({e}){chr(10)}    Proc083({e}){chr(10)}" for e in (*FAMILY[bride_], *BEHIND))}"""
    a, b = src.index("    Proc016(12, "), src.index("    Proc0AB()\n")
    src = src[:a] + scene + src[b:]
    c = src.index("    const "); return src[:c] + "".join(f'    const {n} = "{x}"\n' for n, x in CHURCH_LINES.items()) + src[c:]


def bedtime(src):
    """the good night at the bed (343) from 20:00: only from one who is home"""
    old = "if Func03E(371) == 2 && var_4 >= 20 && "; assert src.count(old) == 1
    return src.replace(old, old + "GetEntityLocation(31) == 29 && ")
