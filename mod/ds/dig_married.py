"""Flora and Carter married (Seth, 2026-12-30): Flora to the boy, Carter to the girl, or to each other. As Muffy and Griffin (bar_married.py),
whose pattern this is.

The proposals: the Blue Feather used on them with their heart red, the Large Bed and their four events seen: HMDS 221 (Flora; then
Carter is told in the tent), Cute 224 (Carter; then Flora is). They stay in the tent with words of their own till the farmer walks out
(wedding_guests.py). A week on the wedding in Mineral Town's church, and the farm. Their days, married to the farmer (the DS games',
but Carter home by 17:00: Seth): Carter digs on from 10:00 to 15:00 but on Tuesdays; Flora keeps the house, and on Tuesdays looks in on him at the site
(people.py's work_day, people.c's ds_off). Their own wedding (Cute 982): a Saturday morning after their fourth scene, the farmer engaged
to no one and married to neither. The lines are the DS games' where they have them (HMDS 221, 223, 1124; Cute 14, 224, 226, 580, 1207),
the rest in their voices."""
import re
from . import bar, bar_married, lumina, places, rock
from .bar import CUTE, HMDS, Scene
from .dig_events import EVENTS_FLAG, RIVAL_FLAG

CHOSEN_FLAG, WEDDING_FLAG = 2021, 2022           # people.c: the farmer's own is one of them; their own wedding is this morning
VISIT_FLAG = 2023                                # people.c: his wife Flora looks in on Carter today (Tuesdays; not on a day of theirs or a festival)
AT_FARM = 5                                      # lumina.SCENE_FLAG: Carter in Lumina's place, at the farmhouse (people.c's out_who)
WEDDING, PROPOSAL = 982, {"Flora": (HMDS, 221), "Carter": (CUTE, 224)}
WHO = "Flora"                                    # lumina_wife.sources: whose lines these are

# the first part where they are asked (the DS games' own place not taken), then the tent (HMDS's map 44), before its fade out
ASKED = {"Flora": ((0, 680, {"cut": ((0, 307),)}), (736, 1399)), "Carter": ((0, 715, {"cut": ((0, 307),)}), (770, 1461))}


def feather_yes(name, face, title, place, i):
    """(consts, the script): the yes, the talk box open as it starts; var_5: the one asked"""
    from . import people, wedding_guests
    import romance
    g, k = PROPOSAL[name]; sc = Scene(g, k, face, title, name)            # (the heart shown, as in the events: Seth, 2026-12-30)
    (lo, hi, opts), (lo2, hi2) = ASKED[name]
    first, _ = bar.stage(sc, lo, hi, bar.cast(place, name, **{name: "var_5"}), i, opened=True, **opts)
    then, _ = bar.stage(sc, lo2, hi2, bar.cast(place, "Carter", "Flora"), i)
    flags = f"{i}Proc052()\n" + (f"{i}Proc03F({people.CHOSEN_FLAG}, 1)\n" if name == "Carter" else "") + f"{i}Proc03F({CHOSEN_FLAG}, 1)\n"
    flags += f"{i}Proc03F({romance.FLAG[378]}, 2)\n" if name == "Carter" else f"{i}Proc03F(370, 2)\n"
    told = wedding_guests.TOLD_FLORA if name == "Flora" else wedding_guests.TOLD_CARTER
    return sc, lumina.hearts(first) + flags + f"{i}Proc037(30)\n" + lumina.hearts(then) + wedding_guests.END(told, i)


# the Blue Feather's other answers (bar.FEATHER_TALK's kinds): the DS games' lines, and ours
FEATHER_TALK = {
    "Flora": (HMDS, 1124, {"NO": [(1, 4), (b"But I still have so much\nto dig up\x81c\nI'm sorry.\x05", 3)], "OTHER": [(2, 1)],
                           "KEPT": [(b"I already have yours,\nremember?\nIt's my treasure.\x05", 4)],
                           "SOON": [(1, 4), (b"I'm really happy.\nBut give me just a little\nmore time, okay?\x05", 4)]}),
    "Carter": (CUTE, 1207, {"NO": [(4, 5)], "OTHER": [(3, 1)],
                            "KEPT": [(b"I already have yours, my\ndear. I keep it with my\nfinest artifacts!\x05", 1)],
                            "SOON": [(1, 4), (b"Give an old digger a little\nmore time. This is the find\nof my life!\x05", 1)]})}


# --- their own wedding, in the morning dispatcher's wrap (people.py), as Muffy's and Griffin's. Guests: friends of the valley, at Cute's
# places. FoMT's Pastor is a Carter too: he says so. Cute's walk over its farm not taken, nor the Harvest Goddess's bell at the end
GUESTS = {3: "Muffy", 25: "Griffin", 17: "Ruby", 15: "Vesta"}


def wedding(face, title, place):
    """(consts, the body: run when WEDDING_FLAG is 1, then exit)"""
    from . import people, wedding_guests
    sc = Scene(CUTE, WEDDING, face, title); home = place("Lumina")
    sc.s = list(sc.s); assert sc.s[2].startswith(b"I, Thomas,"); sc.s[2] = sc.s[2].replace(b"I, Thomas,", b"I, Pastor Carter,")
    k = {n: j for j, (n, *_) in enumerate(people.PEOPLE)}
    who = bar.cast(place, "Carter", "Flora")
    for n, name in GUESTS.items(): a = people.ANIM + 8 * k[name]; who[n] = (place(name), a, a + 4)
    who[46] = rock.PRIEST
    body, _ = bar.stage(sc, 0, 2463, who, "        ", cut=((0, 187), (250, 493)))
    body = body.replace("PlayBGM(1, 17)", "PlayBGM(1, 6)")                # on the beach: FoMT's wedding music, as Rock's
    carter = people.ANIM + 8 * k["Carter"]
    text = f"""    if Func03E({WEDDING_FLAG}) == 1
    {{
        Proc03F({lumina.SCENE_FLAG}, {AT_FARM})
        Proc037(12)
        SetEntityPosition({home}, GetEntityX(0), GetEntityY(0) + 24, 1)
        SetEntityFacing({home}, 1)
        SetEntityAnim({home}, {carter})
        SetEntityFacing(0, 0)
{rock.EVENT('        ')}        Proc037(60)
{body}        Proc037(90)
        Proc03F({RIVAL_FLAG}, 5)
        Proc03F({lumina.SCENE_FLAG}, 0)
{wedding_guests.END(wedding_guests.DIGGERS, '        ')}        exit
    }}
"""
    return bar.consts(sc), text


# --- Carter in More Friends' Kappa's scenes (king_scenes.LINES for him; 28 characters a line, 3 lines a page)
DAY = "Your birthday"
DONE, ASK = r"Ah, welcome home! Finished\r\nwork for the day?\x05", r"Do you know what today\r\nis, \xFF)?\x05"
WRONG, RIGHT = r"What!? Inconceivable!\r\nPlease tell me you're\r\njoking!\x05", r"Correct!\r\nGlad to know you\r\nremembered.\x05"
FINISH = r"Then finish it quickly.\r\nI'll be right here.\x05"
GIFT = r"Here, take it. A gift to\r\nexpress my feelings for\r\nyou.\x05"
SCENE_LINES = {
    860: {0: r"You may kiss your bride.\x05", 1: r"My happiness is\r\nindescribable.\x05\x0CLet's hold on to this\r\nfeeling.\x05",
          2: r"Congratulations!\r\nDon't spoil the professor\r\ntoo much, okay?\x05",
          4: r"We're husband and wife now.\x05\x0CTomorrow begins\r\nour new life together!\x05", 5: r"......\r\nI married Carter!\x05"},
    872: {0: r"Our 50th anniversary...\r\nWe're ancient history now!\x05\x0CThere's a cottage on the\r\nhill. It's for you.\r\nGo take a look!\x05"},
    879: {0: DONE, 3: ASK, 5: DAY, 7: WRONG, 8: RIGHT, 9: FINISH},
    888: {0: DONE, 3: ASK, 5: DAY, 8: WRONG, 9: RIGHT, 10: FINISH},
    897: {0: DONE, 3: ASK, 5: DAY, 8: RIGHT, 9: r"Happy birthday! I dug all\r\nover the valley, and you're\r\nstill my greatest find.\x05",
          12: WRONG, 13: FINISH},
    1158: {14: r"Ah, she's fast asleep.\x05", 15: r"Hmm. Her rucksack is\r\npacked full...\x05",
           16: r"I'll bury these cookies in\r\nher rucksack. Let her dig\r\nthem up! Hahaha!\x05"},
    1392: {4: r"It's the Star Festival!\r\nI cooked all this myself.\r\nDig in!\x05",
           17: r"Let's go up the hill. The\r\nancients watched the stars\r\nfrom high places.\x05", 19: GIFT,
           33: r"These same stars shone on\r\nthe people whose ruins I\r\ndig up. Isn't that grand?\x05",
           34: r"And of all the ages there\r\never were, I got the one\r\nwith you in it.\x05"},
}
LEAVING = r"Where are you off to?\r\nI asked you a question.\x05"
PEWS = {36: "Flora", 40: "Ruby", 41: "Vesta"}    # rock.church's, for him


# --- Flora in the Goddess's scenes (lumina_wife.py's text(), scene_lines() and clinic_lines() for her)
EVENING_LINES = {
    855: {11: "The professor wants\r\n\xFF* for his\r\nassistant. I said no!\x05"},
    858: {14: "I cooked it all by myself!\r\nIt's a little burnt...\r\nDon't look too closely!\x05"},
    861: {15: "I'm so happy we can\r\ncelebrate together,\r\n\xFF)!\x05", 18: "And this is your present!\r\nNo, I didn't dig it up!\x05"},
}


def L(*numbers, k=1124):
    from . import people
    return people.fomt_text(HMDS.strings(k), list(numbers))


def own(t):
    import goddess
    goddess.check("flora", t); return t


def text():
    import goddess
    t = dict(goddess.TEXT)
    t.update({
        "BIRTHDAY": L(5), "LOVE": L(11), "LIKE": L(13), "FINE": L(15), "BAD": L(16), "JUNK": L(18), "ANIMAL": L(22), "JEWEL": L(25),
        "DRESS": own(r"A dress?\r\nWell... I'd only get it all\r\ndusty, but thank you!\x05"), "LOTION": L(27), "PERFUME": L(31),
        "COOKIES": own(r"For the Spring Thanksgiving\r\nFestival? Wow, they look\r\ntasty! Thank you!\x05"),
        "FEATHER": own(r"A Blue Feather? But I'm\r\nalready your wife!\x05"),
        "WALKS": own(r"Did you see that?\r\n\xFF* is walking!\x05"),
        "STARRY": L(42), "P1": L(45), "P1B": L(43), "P2": L(44), "P2B": L(46), "P3": L(47), "P3B": L(48), "P4": L(49), "P4B": L(50),
        "C1": L(51), "C1B": L(52), "C2": own(r"\xFF* dug a hole\r\nin the flour. I think he\r\ntakes after me!\x05"),
        "C2B": own(r"He crawls so fast! He was\r\nunder the table before I\r\nknew it.\x05"),
        "C3": own(r"He's standing up all by\r\nhimself, holding on to the\r\nchairs!\x05"), "C3B": own(r"Just a little more,\r\n\xFF*!\r\nYou can do it!\x05"),
        "C4": L(53), "C4B": own(r"The professor gave\r\n\xFF* a little\r\nbrush for cleaning bones.\x05"), "C5": L(54), "C5B": L(55),
        "SAD": L(57), "SADB": L(59), "SUN": L(71), "RAIN": L(64, 65), "SNOW": own(r"Good morning, \xFF)!\r\nIt was so cold in the tent\r\non days like this.\x05"),
        "M1": L(65), "M2": L(72), "M3": L(67), "HOME": own(r"Welcome home, \xFF)!\x05"), "HOME2": own(r"You're back! I tried a new\r\ndish today. The professor\r\nwould've hated it!\x05"),
        "D1": L(68), "D2": L(69, 70), "D3": L(66),
        "ASK": own(r"The way I call you sounds\r\nlike we're strangers.\r\nBut we're married!\x05\x0CSo, what should I call you?\x05"),
        "N_SELF": own(r"\xFF!...\r\nYou're right. I've always\r\nliked that name.\x05"), "N_HONEY": own(r"Honey! It suits you.\r\nIt's so sweet!\x05"),
        "N_DARLING": own(r"Darling...!\r\nOh, I'm blushing!\x05"),
        "NIGHT": own(r"Good night, \xFF).\r\nSleep well!\x05"), "NIGHTB": own(r"It's so quiet here. The\r\nprofessor used to grind his\r\nteeth all night!\x05"),
        "NIGHT_SAD": own(r"I'm going to sleep.\r\nGood night.\x05"),
        "PUMPKIN": own(r"Today is the Pumpkin\r\nFestival! I made treats out\r\nof a giant pumpkin!\x05\x0CIt was harder to dig out\r\nthan any ruin.\r\nEat up, \xFF)!\x05"),
        "FIREDAY": own(r"The fireworks are tonight!\r\nLet's watch them together\r\nat the beach, okay?\x05"),
        "FIRE_A": own(r"Oh, wow!\r\nThey're so beautiful!\x05"),
        "FIRE_B": own(r"You don't see anything like\r\nthis when you're digging\r\nunderground.\x05\x0CI'm so glad I came up,\r\n\xFF).\x05"),
        "MOON_ASK": own(r"Look at the moon,\r\n\xFF)!\r\nShall we sit together?\x05"),
        "MOON_YES": own(r"Hooray!\r\nI found us a good spot.\x05"), "MOON_NO": own(r"I see...\r\nThat's too bad.\x05"),
        "MOON_A": own(r"It's so bright...\r\nWe could dig without a\r\nlantern!\x05"),
        "MOON_B": own(r"I wonder if people looked\r\nat this same moon a\r\nthousand years ago.\x05"),
        "MOON_C": own(r"I bet none of them were as\r\nhappy as I am,\r\n\xFF).\x05"),
        "MOON_EAT": own(r"Moon Dumplings? For me?\r\nThank you! They look so\r\ntasty!\x05"),
    })
    return t


def visit(src):
    """her daily talk (goddess.talk) with where she is off to on Tuesdays, till she leaves at 8:00 (Seth, 2026-12-30: after "I think I'll
    quit the excavation" her being gone read as if she still dug): HMDS's own line for it, before those of the morning"""
    at = "else if Func03E(377) == 2 && Func03E(378) == 0 && Func03E(3) < 12\n"; assert src.count(at) == 1
    src = src.replace(at, f"else if Func03E({VISIT_FLAG}) == 1 && Func03E(3) >= 6 && Func03E(3) < 8\n{{\nProc030(56)\nProc032(31)\nTalkMessage(VISIT)\n}}\n" + at)
    i = src.index("    const "); return src[:i] + f'    const VISIT = "{L(75)}"\n' + src[i:]


def scene_lines():
    ring = own(r"Ten years already...\x05\x0CI want you to have something\r\nthat lasts, \xFF)!\x05")
    return {
        "wedding": {   # (Carter's, the Pastor's: bar_married.CHURCH_LINES)
                    "MESSAGE_0": "", "PROMISE": "", "MESSAGE_1": L(5, k=223),
                    "MESSAGE_2": own(r"Congratulations, both of\r\nyou.\x05\x0C\xFF!, take good\r\ncare of Flora. She was the\r\nbest assistant of all.\x05"),
                    "MESSAGE_3": own(r"From today we're married!\x05\x0CThe way I call you sounds\r\nlike we're strangers. Let's\r\nthink of a nickname.\x05"),
                    "MESSAGE_15": own(r"The professor will just\r\nhave to cook for himself.\x05\x0CFrom now on, I'm going to\r\nlive right here with you!\x05"),
                    "MESSAGE_16": own(r"Real walls, and a real\r\nkitchen! It's nothing like\r\nthe tent!\x05"), "MESSAGE_17": L(11, k=223)},
        "day": {"RING_LINE": ring}, "present": {"RING_LINE": ring},
        "fireworks": {"MESSAGE_0": own(r"I just love fireworks.\r\nThey're so beautiful, but\r\nthey disappear so quickly.\x05")},
        "starry": {"MESSAGE_27": own(r"I'd love to stay up here\r\nwith you forever,\r\n\xFF).\x05")},
    }


def clinic_lines():
    return {"MESSAGE_0": own(r"Ugh... I feel sick.\x05\x0CI'm sorry, \xFF),\r\nbut will you take me to the\r\nClinic?\x05"),
            "MESSAGE_1": own(r"Thank you very much.\x05"),
            "MESSAGE_4": own(r"Congratulations, Flora.\x05"),
            "MESSAGE_5": own(r"A baby...?\r\nI'm going to be a mother?\x05"),
            "MESSAGE_6": own(r"Yay! I'm so happy...\r\nI've wanted a baby for so\r\nlong!\x05"),
            "MESSAGE_7": own(r"We must tell the professor!\r\nHe'll drop his shovel!\x05\x0CLet's go home,\r\n\xFF)!\x05")}
