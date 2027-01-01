"""Leia married to the boy (Seth, 2026-12-30), as Muffy, Lumina, Flora and Keira (keira_married.py, whose pattern this is).

The proposal: the Blue Feather used on her on the valley's beach at night, her heart red, the Large Bed and her four events seen: HMDS
1225's. A week on the wedding on the valley's beach (Seth, 2026-12-30: beach()), Daryl her guest. She does not live in the house but in the farm's pond by the
field (Seth: "let's have leia live in the pond by the field"; HMDS's too: "I'll live in the pond, so please don't remove it"; FoMT's
farm has it from the start), day and night, leaning on its edge (people.leia_tub; people.c's leia_pose): she is on neither beach any
more (Seth). The family's scenes have her come up to the house on her tail, as HMDS's 561 ("That's quite a distance to get here"), and to
the festivals Daryl carries her. The baby's news is her own, at home, not the Clinic's (Seth, 2026-12-23: "all but Kira and Lia"). The lines
are HMDS's where it has them, the rest ours."""
import re
from . import bar, lumina
from .leia import BEACH, EVENTS_FLAG, NAME, PLACE, REC, UPSTAIRS

CHOSEN_FLAG = 2029                               # people.c: the boy's own is she
WHO = NAME                                       # lumina_wife.sources: whose lines these are
TALK, WEDDING, DAY, BIRTH = 1225, 286, 561, 603
FAMILY = "Daryl"                                 # with her at the birth, and at the wedding (Seth)
ON_BEACH = 8                                     # lumina.SCENE_FLAG while the wedding has her and Daryl on the beach (people.c's ds_guests)
LARGE_FISH = 162                                 # FoMT's food number: her favourite
POND = (226, 351)                                # in the farm's pond (its water 216-247, 312-343), her arms on its lower edge


def own(t):
    """a line of ours (goddess.py's: 28 characters a line, 3 lines a page)"""
    import goddess
    goddess.check("leia", t); return t


def H(*numbers, k=TALK):
    from . import dstext, people
    return people.fomt_text(dstext.strings(k), list(numbers))


# --- the birthdays' evenings at the table (lumina_wife.evening_talk: compiled)
EVENING_LINES = {
    855: {11: "I wonder if \xFF*\r\nwill swim in the sea with me\r\none day...?\x05"},
    858: {14: "How old am I? In human\r\nyears or mermaid years?\r\nGihee hee hee!\x05"},
    861: {15: "Let's celebrate together\r\nevery year, okay?\x05", 18: "And this is your present!\r\nI kept it dry the whole way\r\nhere!\x05"},
}


def text():
    import goddess
    t = dict(goddess.TEXT)
    t.update({
        "BIRTHDAY": H(7), "LOVE": H(11), "LOVED": H(12), "LIKE": H(14), "FINE": H(13), "BAD": H(18), "JUNK": H(20), "ANIMAL": H(24), "JEWEL": H(28),
        "DRESS": H(31), "LOTION": H(32), "PERFUME": H(33, 34), "COOKIES": H(36),
        "FEATHER": own(r"A blue feather? But we're\r\nalready married!\x05"),
        "ASK": own(r"I still call you by your\r\nname, but we're married!\x05\x0CWhat should I call you?\x05"),
        "N_SELF": own(r"\xFF!, then!\r\nI like your name.\x05"), "N_HONEY": own(r"Honey? Isn't that food?\r\nIt sounds delicious!\x05"),
        "N_DARLING": own(r"Darling...\r\nThat's embarrassing!\x05"), "N_WHAT": own(r"Something else?\r\nLike what?\x05"),
        "N_OTHER": own(r"\xFF).\r\nThat's a good one!\x05"),
        "WALKS": own(r"\xFF* walked!\r\nI never learned how, so I'm\r\nreally impressed!\x05"),
        "STARRY": own(r"Tomorrow is the Starry\r\nNight Festival, right?\x05\x0CI'll come up to the house.\r\nHow? I'll ask Daryl, so\r\ndon't worry.\x05"),
        "P1": H(44), "P1B": H(45), "P2": H(46), "P2B": H(47), "P3": H(48), "P3B": H(49), "P4": H(50), "P4B": H(51),
        "C1": H(52), "C1B": own(r"When \xFF* cries, I\r\nsing to him from here. He\r\nfalls right asleep.\x05"),
        "C2": H(54), "C2B": own(r"He crawls so fast! I can't\r\ntake my eyes off him near\r\nthe pond.\x05"),
        "C3": own(r"He pulls himself up on the\r\nchairs. I pull myself up\r\non them, too.\x05"), "C3B": H(56),
        "C4": H(55), "C4B": H(53), "C5": H(57), "C5B": own(r"I told \xFF* about my\r\nhouse in the sea. He wants\r\nto go there one day!\x05"),
        "SAD": H(58), "SADB": H(63), "SUN": H(78, 79), "RAIN": own(r"Good morning, \xFF)!\r\nIt's raining! I love it!\r\nThe pond feels bigger.\x05"),
        "SNOW": own(r"Good morning, \xFF)!\r\nAren't you cold? The sea is\r\nmuch colder than this!\x05"),
        "M1": H(67), "M2": H(68), "M3": H(69), "HOME": H(76), "HOME2": H(77), "D1": H(74), "D2": H(75), "D3": H(80, 81),
        "NIGHT": H(82), "NIGHTB": H(83), "NIGHT_SAD": H(64),
        "PUMPKIN": own(r"Today is the Pumpkin\r\nFestival! I made treats out\r\nof a giant pumpkin!\x05\x0CDaryl wanted to experiment\r\non it, but I got it first!\r\nEat up, \xFF)!\x05"),
        "FIREDAY": own(r"There are fireworks at the\r\nbeach tonight! Daryl will\r\ncarry me there.\x05\x0CCome and watch them with\r\nme, okay?\x05"),
        "MOONDAY": own(r"The moon is full tonight!\r\nDaryl will carry me up\r\nMother's Hill.\x05\x0CCome there after six,\r\nokay?\x05"),
        "FIRE_HI": own(r"\xFF), over here!\r\nHurry, they're starting!\x05"),
        "FIRE_A": own(r"They bloom like flowers,\r\nall over the sky!\x05"),
        "FIRE_B": own(r"From under the sea, they're\r\nonly blurry little lights.\x05\x0CSo this is what they really\r\nlook like!\x05"),
        "MOON_ASK": own(r"\xFF), you came!\r\nSit with me and look at\r\nthe moon!\x05"),
        "MOON_YES": own(r"Yaaay! Carry me over there,\r\nokay?\x05"), "MOON_NO": own(r"That's no fun...\x05"),
        "MOON_A": own(r"It's so big and round...\r\nIt looks like a pearl!\x05"),
        "MOON_B": own(r"The moon moves the sea, you\r\nknow. Every mermaid learns\r\nthat.\x05"),
        "MOON_C": own(r"I've never been this high\r\nup before. I'm glad I'm\r\nhere with you.\x05"),
        "MOON_EAT": own(r"Moon Dumplings? They're so\r\nround and white!\r\nThank you!\x05"),
    })
    return t


def scene_lines():
    ring = own(r"Ten years already!\x05\x0CI found this at the bottom\r\nof the sea long ago. I want\r\nyou to have it.\x05")
    empty = own(r"I have something for you.\r\nPut away what you're\r\nholding first!\x05")
    return {
        "wedding": {"MESSAGE_0": "", "PROMISE": "", "MESSAGE_1": H(5, k=WEDDING),
                    "MESSAGE_2": own(r"So this is a human wedding.\r\nHow fascinating!\x05\x0C\xFF!, take good\r\ncare of Leia. She is NOT\r\nan experiment!\x05"),       # Daryl's
                    "MESSAGE_3": H(9, k=WEDDING).split(r"\x05")[0] + r"\x05", "MESSAGE_4": own(r"You can just call me Leia.\r\nAnd you, \xFF!?\x05"),
                    "MESSAGE_15": H(11, k=WEDDING), "MESSAGE_16": own(r"I'll come up to the house\r\nfor special days, okay?\x05"), "MESSAGE_17": H(12, k=WEDDING)},
        "day": {"MESSAGE_0": own(r"Good morning. That's quite\r\na distance to get here. I'm\r\ntired.\x05\x0CThat's right. Do you know\r\nwhat day it is?\x05"),
                "MESSAGE_4": own(r"Huh!? My birthday?\r\nIt's not my birthday!\r\nThat's horrible!\x05"), "MESSAGE_8": H(4, k=DAY),
                "MESSAGE_5": own(r"That's right. That's just\r\nlike you, \xFF).\x05\x0CAnd I have a present for\r\nyou.\x05"),
                "MESSAGE_6": H(7, k=DAY), "MESSAGE_7": empty, "RING_LINE": ring},
        "present": {"MESSAGE_0": H(7, k=DAY), "MESSAGE_1": empty, "RING_LINE": ring},
        "cottage": {"MESSAGE_0": own(r"Good morning! It's our 50th\r\nwedding anniversary!\x05\x0CI got you a cottage on the\r\nmountain. I paid for it\r\nwith sunken treasure!\x05"),
                    "MESSAGE_1": own(r"Go and look at it later,\r\nokay?\x05")},
        "news": {"MESSAGE_0": own(r"\xFF), I came to\r\ntell you something!\x05\x0CI felt strange, so I asked\r\nDaryl. He looked at me with\r\none of his machines...\x05\x0C")
                 + own(r"I'm pregnant! I'm so happy!\r\nI've always wanted a baby!\x05")},
        "fireworks": {"MESSAGE_0": own(r"That was so much fun!\r\nMy tail got all sandy,\r\nthough.\x05")},
        "present_bed": {"MESSAGE_13": own(r"What? He's asleep?\r\nI came all the way here!\x05"), "MESSAGE_14": own(r"His Rucksack is full...\r\nThat's horrible!\x05"),
                        "MESSAGE_15": own(r"\xFF), wake up!\r\nI made something for you!\x05\x0CHe won't wake up... I'll\r\nput it in his Rucksack.\x05")},
        "starry": {"MESSAGE_5": own(r"How did I get here? I lured\r\nDaryl with food and he\r\ncarried me!\x05\x0CMy food is delicious, so\r\nlook forward to it!\x05"),
                   "MESSAGE_15": own(r"Carry me to the mountaintop!\r\nI want to see the stars!\x05"),
                   "MESSAGE_26": own(r"We don't have a Starry\r\nNight Festival where I'm\r\nfrom.\x05\x0CThis is really fun!\x05"),
                   "MESSAGE_27": own(r"In the deep sea, there are\r\nfish that shine like this.\r\nBut stars are prettier.\x05"),
                   "RING_LINE_31": own(r"Here! It was in a sunken\r\nship. It shines just like\r\nthe stars!\x05")},
        "bath": {"MESSAGE_0": LEAVING, "MESSAGE_1": LEAVING},
    }
LEAVING = r"\xFF),\r\nwhere are you going?\x05"

# lumina_wife.BIRTH_LINES, FALL_LINES, STEPS_LINES for her (0, 3 and 7 of the birth: Daryl's; 8 the Doctor's)
BIRTH_LINES = {0: r'If you used my \"Easy Birth\r\nMachine\", this would be\r\nover...\x05', 1: r"It hurts, but I'll work\r\nhard!\x05",
               3: r'With my \"Easy Birth\r\nMachine\", she wouldn\'t\r\nfeel any pain...\x05\x0CBy my calculations, she\'ll\r\ngive birth soon!\x05'.replace("\\'", "'"),
               4: r"Ouch!\x05", 5: r"\xFF)!\x05", 7: r"Ho ho ho.\r\nThis is interesting!\x05", 8: r"It's a healthy baby boy.\r\nYou should go be with\r\nLeia now.\x05",
               9: r"I've never been this happy\r\nbefore. He's cute.\x05\x0COh, \xFF)!\r\nCan you name the baby?\x05",
               10: r"\xFF*...\r\nIt's a good name.\x05\x0COh, don't give the baby to\r\nDaryl! I don't know what\r\nwill happen!\x05"}
FALL_LINES = {0: r"\xFF), wake up!\r\nWake up!\x05", 1: r"I heard crying all the way\r\nfrom the pond!\x05\x0C\xFF* fell out\r\nof bed! He's hurt!\x05",
              5: r"What!? But he's crying!\r\nThat's horrible!\x05", 6: r"I'll take him to the Doctor\r\nmyself!\x05\x0CIt's okay, \xFF*.\r\nMama's here.\x05",
              8: r"Really? I'm so glad...\x05", 10: r"I will. I'll listen for him\r\nfrom the pond every night.\x05"}
STEPS_LINES = {0: r"\xFF)!\r\nCome here! Hurry!\x05", 1: r"\xFF*, over here!\r\nCome to Mama!\x05", 3: r"He walked! He walked on his\r\nown two legs!\x05",
               4: r"He stood up this morning,\r\nall by himself. I almost\r\nfell over!\x05", 5: r"Legs are amazing...\r\nI'm a little jealous!\x05"}


def talk(src):
    """the daily talk: her own tastes (HMDS's table: fish above all) for the Goddess's; in the water her picture stays as it is; and good night from 20:00, as HMDS's
    (the others say it at the bed)"""
    from . import keira_married
    src = keira_married.tastes(src, NAME, {})
    src, n = re.subn(r"\n *SetEntityAnim\(31, 1641\)(?=\n *SetEntityFacing\(31, GetOppositeFacing)", "", src); assert n == 1, n
    assert src.count("TalkMessage(LOVE)") == 1 and "switch Func041()" in src, "how it asks what is in hand"
    src = src.replace("TalkMessage(LOVE)", f"if Func041() == 0 && Func043() == {LARGE_FISH}\n{{\nTalkMessage(LOVE)\n}}\nelse\n{{\nTalkMessage(LOVED)\n}}")   # ("a big fish": only for one)
    says = lambda k, f: f"Proc030({f})\nProc032(31)\nTalkMessage({k})\n"
    night = (f"else if Func03E(3) >= 20 || Func03E(3) < 6\n{{\nif Func085(31) == 0\n{{\n{says('NIGHT', 57)}}}\nelse\n{{\n{says('NIGHTB', 57)}}}\n}}\n")
    old = "else if Func03E(377) == 2 && Func03E(378) == 0 && Func03E(3) < 12"; assert src.count(old) == 1
    src = src.replace(old, night + old); t = text()
    i = src.index("    var "); return src[:i] + "".join(f'    const {k} = "{t[k]}"\n' for k in ("NIGHT", "NIGHTB", "LOVED") if f"const {k} " not in src) + src[i:]


# --- the wedding (Seth, 2026-12-30: "take place on the beach"): where the valley's own couples marry (rock.wedding), Pastor Carter with
# his back to the sea and his words from there; then the church's end (bar_married.church): the kiss, the blessing, and the way out up the beach
HIM, HER, PRIEST_AT = (204, 424), (236, 424), (220, 448)
GUESTS = {16: ("Kate", 180, 392, 204), 5: ("Hugh", 260, 392, 236)}   # behind the pair on the way out: name, x, y, x then (bar_married.BEHIND)
FAMILY_AT = (292, 392)
INLAND = 270                                     # how far up they walk while it fades


def vows():
    """{name: line}: Carter's at Rock's and Lumina's wedding (Cute 977), for the farmer and her"""
    from . import rock
    said = dict(re.findall(r'const (\w+) = "(.*)"', rock.wedding(lambda *a: 0, lambda n: n, lambda n: n)[0]))
    out = {k: said[f"R{rock.WEDDING}_{i}"] for k, i in (("VOW_OPEN", 2), ("VOW_HER", 3), ("VOW_GOOD", 5), ("VOW_HIM", 6), ("VOW_END", 10))}
    out = {k: re.sub("Rock", lambda m: r"\xFF!", v).replace("Lumina", NAME) for k, v in out.items()}
    assert NAME in out["VOW_HER"] and r"\xFF!" in out["VOW_HER"] and NAME in out["VOW_HIM"] and "Carter" in out["VOW_OPEN"]
    return {**out, "VOW_I_DO": own(r"I do! I do!\x05"), "KISS": own(r"You may now kiss the bride.\x05")}


def beach(src, face, title_of):
    """src: her copy of 848, in place of its church. In the valley she is in her own place (PLACE), not Lumina's (31 here) as outside it"""
    from . import bride, lumina, people, rock
    anim = lambda n: people.church_anim(n) if n in ("Kate", "Hugh") else people.ANIM + 8 * [m for m, *_ in people.PEOPLE].index(n)
    stand, walk, kiss = (people.bride_anim(NAME) + k for k in (bride.STAND, bride.WALK, bride.KISS))
    daryl = [p[1] for p in people.PEOPLE if p[0] == FAMILY][0]; priest, p_stand, _ = rock.PRIEST; her = face(NAME, 1)
    put = lambda e, x, y, f, a: f"SetEntityPosition({e}, {x}, {y}, {f})\nSetEntityFacing({e}, {f})\nSetEntityAnim({e}, {a})\n"
    says = lambda f, n, *lines: "TalkOpen()\n" + "".join(f"Proc02D({n})\nProc030({f})\n" + (f"Proc032({f})\n" if f == her else "") + f"TalkMessage({l})\n" for l in lines) + "TalkClose()\n"
    carter = lambda *lines, glad=0: says(149 + glad, priest, *lines)
    turn = lambda f: f"SetEntityFacing(0, {f})\nSetEntityFacing({PLACE}, {f})\n"
    places = (put(PLACE, *HER, 0, stand) + put(priest, *PRIEST_AT, 1, p_stand) + put(daryl, *FAMILY_AT, 0, anim(FAMILY))
              + "".join(put(e, x, y, 0, anim(n)) for e, (n, x, y, _) in GUESTS.items()))
    each = lambda fmt: "".join(fmt.format(e=e, a=anim(n), w=anim(n) + 4, x=x, f=3 if x > x0 else 2) + "\n" for e, (n, x0, _, x) in GUESTS.items())
    scene = f"""Proc03F({lumina.SCENE_FLAG}, {ON_BEACH})
Proc016({BEACH}, {HIM[0]}, {HIM[1]})
PlayBGM(1, 6)
SetEntityPosition(0, {HIM[0]}, {HIM[1]}, 0)
Proc06B()
SetEntityAnim(0, 130)
Proc037({rock.SWAPPED})
{lumina.AGAIN('')}{places}Proc037(1)
Proc035(2, 1)
Proc037(60 * 2)
{carter("VOW_OPEN", "VOW_HER")}SetEntityFacing({PLACE}, 2)
{says(her, title_of(NAME), "VOW_I_DO")}{carter("VOW_GOOD", glad=1)}{carter("VOW_HIM")}SetEntityFacing(0, 3)
Proc011(0, 1, 0)
Proc037(90)
{carter("VOW_END", "KISS", glad=1)}Proc011({PLACE}, 1, 0)
Proc037(60)
{says(her, title_of(NAME), "MESSAGE_1")}SetEntityAnim(0, 134)
Proc008(0, {HIM[0] + 16}, 1)
Proc00C(0)
SetEntityAnim(0, 130)
SetEntityAnim(0, 126)
SetEntityAnim({PLACE}, {kiss})
Proc037(90)
SetEntityAnim(0, 130)
SetEntityAnim({PLACE}, {stand})
SetEntityAnim(0, 134)
Proc008(0, {HIM[0]}, 1)
Proc00C(0)
SetEntityAnim(0, 130)
Proc037(60)
{turn(1)}{says(face(FAMILY, 1), title_of(FAMILY), "MESSAGE_2")}SetEntityFacing({daryl}, 2)
SetEntityAnim(0, 134)
SetEntityAnim({PLACE}, {walk})
Proc00A(0, {GUESTS[16][2] - 24}, 1)
Proc00A({PLACE}, {GUESTS[16][2] - 24}, 1)
Proc00C(0)
Proc00C({PLACE})
Proc00A(0, {INLAND}, 1)
Proc00A({PLACE}, {INLAND}, 1)
{each("SetEntityFacing({e}, {f})")}{each("SetEntityAnim({e}, {w})")}{each("Proc008({e}, {x}, 1)")}{each("Proc00C({e})")}{each("SetEntityFacing({e}, 1)")}{each("SetEntityAnim({e}, {w})")}{each(f"Proc00A({{e}}, {INLAND + 30}, 1)")}Proc037(60)
Proc080(22, 20)
Proc083(31)
Proc083(22)
Proc034(1, 1)
{each("Proc00F({e})")}{each("Proc083({e})")}Proc03F({lumina.SCENE_FLAG}, 0)
"""
    a, b = src.index("    Proc016(12, "), src.index("    Proc0AB()\n"); src = src[:a] + scene + src[b:]
    c = src.index("    const "); return src[:c] + "".join(f'    const {n} = "{x}"\n' for n, x in vows().items()) + src[c:]


def change(name, src, face, title_of):
    """lumina_wife.sources' change, for her"""
    from . import bar_married, lumina_wife
    if name == "wedding": return beach(src, face, title_of)
    if name == "birth": return lumina_wife.birth(NAME, (face(FAMILY, 0), face(FAMILY, 1)), title_of(FAMILY))
    if name == "talk": return talk(src)
    if name == "bed": return bar_married.bedtime(src)
    if name == "present_bed":                                             # (the others lie beside him; she comes up from the pond, unseen in the dark)
        src, n = re.subn(r"\n *SetEntityPosition\(31, 440, -48, 0\)\n *SetEntityAnim\(31, \d+\)", "", src); assert n == 1, n
    return src


# --- then Daryl told, in his lab (Seth, 2026-12-31: "there's no cutsceen where you and her tell daryl you two are getting married").
# HMDS has none for her (her yes is a line of 1225), but one for Lumina (215) and Flora (221): made as Flora's, the lines ours but his first
AT = {0: (134, 96, 3), PLACE: (156, 96, 3), "Daryl": (180, 96, 2)}   # in the lab, by his desk (leia.py's HUMAN scene has them there)


def tell(say, title_of):
    from . import interiors, lumina, people, rock, wedding_guests
    daryl = [p[1] for p in people.PEOPLE if p[0] == FAMILY][0]; stand = lambda n: people.ANIM + 8 * [m for m, *_ in people.PEOPLE].index(n)
    put = lambda e, at, a: f"SetEntityPosition({e}, {at[0]}, {at[1]}, {at[2]})\nSetEntityFacing({e}, {at[2]})\nSetEntityAnim({e}, {a})\n"
    his = lambda t, e: say(t, e, who=FAMILY)
    wait = lambda n: f"Proc037({n})\n"
    bubble = lambda e, k: f"Proc011({e}, {k}, 0)\n" + wait(60)
    return (f"Proc034(2, 1)\nProc03F({lumina.SCENE_FLAG}, {UPSTAIRS})\nProc016({interiors.LOCATION[interiors.LAB]}, 128, 96)\nPlayBGM(1, 17)\n"
            + put(0, AT[0], 402) + wait(rock.SWAPPED) + lumina.AGAIN("") + put(PLACE, AT[PLACE], stand(NAME)) + put(daryl, AT[FAMILY], stand(FAMILY))
            + wait(1) + "Proc035(2, 1)\n" + wait(60) + bubble(daryl, 0)
            + his(H(0, k=1121), 2)
            + say(own(r"Daryl! Listen, listen!\r\n\xFF! and I are\r\ngetting married!\x05"), 1)
            + bubble(daryl, 3) + his(own(r"Wheeeew!? Married!?\r\nTo a HUMAN!?\x05"), 2) + bubble(daryl, 6)
            + his(own(r"A mermaid and a farmer...\r\nThere is no research on that\r\nat all!\x05\x0CAnd who will make my dinner?\r\nFish was your specialty!\x05"), 0)
            + say(own(r"I'll still cook for you!\r\nCome and eat with us at\r\nthe farm!\x05"), 1)
            + his(own(r"Yo ho! Then there is no\r\nproblem at all!\x05\x0CThis genius gives you his\r\nblessing!\x05"), 1) + wait(30)
            + his(own(r"But \xFF!...\r\nMake her happy, you hear?\x05\x0COr I'll use you in my next\r\nexperiment!\x05"), 0)
            + "SetEntityAnim(0, 510)\n" + wait(60) + "SetEntityAnim(0, 402)\n" + wait(30) + f"SetEntityFacing({PLACE}, 2)\n"
            + say(own(r"Hee hee! Thank you, Daryl!\r\n\xFF!, let's be\r\nhappy together!\x05"), 4) + wait(30)
            + wedding_guests.END(wedding_guests.TOLD_DARYL, "") + f"var_0 = {AT[PLACE][2] ^ 1}\n")       # (she stays turned to him)


# --- the Blue Feather used on her (people.c's ds_feather_person)
def feather(face, title_of):
    consts = []
    def say(line, e, heart=True, who=NAME):
        consts.append(line); f = face(who, e); heart = heart and who == NAME
        return f"TalkOpen()\nProc02D({title_of(who)})\nProc030({f})\n" + (f"Proc032({f})\n" if heart else "") + f"TalkMessage(L{len(consts) - 1})\nTalkClose()\n"
    red = f"{lumina.FREE} && Func089({face(NAME, 0)}) >= {bar.HEART[3]}"
    yes = (say(H(0), 1) + f"Proc037(30)\nProc011({PLACE}, {bar.BALLOON[2]}, 0)\nProc037(60)\n" + say(H(1), 4) + "Proc037(30)\n" + say(H(2), 2)
           + "SetEntityAnim(0, 510)\nProc037(60)\nif Func040()\n{\nSetEntityAnim(0, 402)\n}\nelse\n{\nSetEntityAnim(0, 338)\n}\n"        # he nods (goddess.py's)
           + f"Proc011({PLACE}, 1, 0)\nProc037(90)\n" + say(H(3), 1) + say(H(4), 1) + f"Proc052()\nProc03F({CHOSEN_FLAG}, 1)\nProc03F(370, 2)\nProc037(30)\n"
           + say(own(r"I have to tell Daryl! He'll\r\nbe so surprised!\x05\x0CCarry me to his lab, okay?\r\nHurry, hurry!\x05"), 4) + tell(say, title_of))
    body = f"""if Func03E(568) == 1
{{
{say(own(r"How pretty! But isn't that\r\nfor the one you want to\r\nmarry?\x05"), 0, False)}}}
else if Func03E({CHOSEN_FLAG}) == 1
{{
{say(own(r"I already have yours! I hid\r\nit where the fish can't\r\nget it.\x05"), 1)}}}
else if {red} && Func03E(25) == 1 && Func03E({EVENTS_FLAG}) >= 4
{{
{yes}}}
else if {red} && Func03E({EVENTS_FLAG}) >= 4
{{
{say(own(r"I'm so happy! But Daryl says\r\nmarried humans need a big\r\nbed. Do you have one?\x05"), 4)}}}
else
{{
{say(H(5), 0)}}}
"""
    return ("".join(f'    const L{i} = "{t}"\n' for i, t in enumerate(consts)) + f"    var var_0\n    var_0 = GetEntityFacing({PLACE})\n"
            f"    SetEntityFacing({PLACE}, GetOppositeFacing(GetEntityFacing(0)))\n" + body + f"    SetEntityFacing({PLACE}, var_0)\n")
