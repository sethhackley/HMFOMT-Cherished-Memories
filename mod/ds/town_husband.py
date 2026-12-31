"""Rock and Griffin at home as Mineral Town's husbands (Seth, 2026-12-26), not as the Kappa, who comes and goes by magic:
their anniversary, the news of the baby, the birth and the child's first steps are More Friends' Kai's (598 and 600, 663,
668, 673) in place of the Kappa's (865 and 867, 902, 905, 910), and Kai's child fallen out of bed (693), which the Kappa has
not. text() gives Kai's script with the Kappa's numbers for him, so that king_scenes.source and add do the rest as for the
Kappa's. The Harvest King keeps the Kappa's. Also the good night in bed (bed), for all three: the game's own (343) knows
only the husbands it has."""
import re
import rings, romance, special
from . import heart, places

KAI, FALL, AFTER = 26, 693, 675                                         # AFTER: what he says after the first steps
TOWN = {865: 598, 867: 600, 902: 663, 905: 668, 910: 673, FALL: FALL, AFTER: AFTER}
FLAGS = {178: 380, 203: 385, 208: 386, 213: 387}                         # Kai's of these scenes -> the Kappa's
STAND, WALK, GIVE = 2366, 2370, 2374                                     # Kai's pictures
KAPPA_WALK, GLAD, WORRIED = 2098, 9998, 9999                             # for king_scenes.add: his walking; two more portraits
FACES = {153: 98, 154: GLAD, 155: WORRIED, 156: WORRIED, 157: WORRIED, 158: 98}
FALL_SEEN = 223                                                          # Kai's own flag, no one else's

LINES = {                                                                # {who: {the Kappa's number: {Kai's line: his}}}
    "Griffin": {
        865: {0: r"Mornin'. Hm? I look extra\r\nhappy today?\x05\x0CWhy do you think that is?\x05", 1: "Your birthday",
              4: r"My birthday...?\r\nYou're impossible...\x05", 5: r"That's right.\r\nI knew you'd remember.\x05",
              6: r"It ain't much, but please\r\naccept it.\x05", 9: r"I've got something for you,\r\nso empty your hands.\x05",
              10: r"Your birthday? Huh?\r\nYou're impossible...\x05"},
        867: {0: r"It ain't much, but please\r\naccept it.\x05", 1: r"I've got something for you,\r\nso empty your hands.\x05"},
        902: {0: r"Hey, \xFF)...\r\nYou don't look so good.\x05\x0CLet's have the Doctor take\r\na look at you. I'll go\r\nwith you.\x05",
              1: r"All right, let's go.\x05", 5: r"We're having a baby?\x05", 6: r"I'm old, too... but I'm\r\nreally excited!\x05"},
        905: {0: r"What's taking so long? The\r\nDoctor's been in there for\r\nhours...\x05",
              3: r"She's hurting! Isn't there\r\nsomething we can do?\x05", 8: r"Thank you. Really.\x05",
              9: r"\xFF)... You did\r\ngreat. So I'm a father now.\r\nMe, of all people.\x05\x0CWill you give our little\r\ngirl a name?\x05",
              10: r"\xFF*...\r\nThat's a good name.\x05\x0CI'll take good care of you\r\nboth. I promise.\x05"},
        910: {0: r"Hey, \xFF).\r\nLook at this.\x05", 1: r"Come on, \xFF*.\r\nGo to your mama.\x05", 3: r"Hahaha! Did you see that?\x05",
              4: r"Her first steps... And\r\nstraight to her mama.\x05", 5: r"They grow up fast, don't\r\nthey...\x05"},
        AFTER: {0: r"One of these days I'll\r\nteach her to play guitar.\x05"},
        FALL: {0: r"\xFF)!\r\nWake up!\x05", 1: r"\xFF* fell\r\nout of bed! She was on the\r\nfloor when I woke up!\x05\x0CIs she all right? What do\r\nwe do?\x05",
               5: r"You sure? Look at her,\r\nshe's crying!\x05", 6: r"I'll take her to the\r\nDoctor myself. There,\r\nthere, \xFF*...\x05",
               8: r"You're sure?\x05", 10: r"Phew... You gave your old\r\nman a scare,\r\n\xFF*.\x05"}},
    "Rock": {
        865: {0: r"Good morning. Today's an\r\nextra special day.\r\nDo you know why?\x05", 1: "Your birthday",
              4: r"My birthday?\r\nYou really forgot?\x05\x0CAre you feeling okay?\x05", 5: r"That's riiiiight!\x05",
              6: r"Here. This is for you!\x05", 9: r"I've got a present for you!\r\nEmpty your hands, okay?\x05",
              10: r"Your birthday?\r\nYou really forgot?\x05\x0CAre you feeling okay?\x05"},
        867: {0: r"Here. This is for you!\x05", 1: r"I've got a present for you!\r\nEmpty your hands, okay?\x05"},
        902: {0: r"Hey, \xFF)?\r\nYou look kinda pale.\x05\x0CLet's go see the Doctor!\r\nI'll come with you!\x05",
              1: r"Okay, let's go!\x05", 5: r"My child...?\x05", 6: r"I'm shocked, but happy!\r\nI'm gonna be a dad!\x05"},
        905: {0: r"Aw, man, what's taking so\r\nlong?! I can't stand this!\x05", 3: r"It doesn't sound fine!\r\nDo something, please!\x05",
              8: r"Really? Phew! Thanks!\x05",
              9: r"\xFF), you're\r\nawesome! It makes me smile\r\njust thinking she's mine.\x05\x0CGive our kid a great name,\r\nokay?\x05",
              10: r"\xFF*?\r\nHeh heh. Great name!\x05\x0CI'll have to work hard\r\nnow... Well, sometimes!\x05"},
        910: {0: r"Hey, \xFF)!\r\nWatch this!\x05", 1: r"Come on, \xFF*!\r\nThis way, this way!\x05", 3: r"Whoa! She did it!\x05",
              4: r"Her first steps! She takes\r\nafter me, for sure!\x05", 5: r"Heh heh. Soon she'll be\r\nrunning all over the place!\x05"},
        AFTER: {0: r"Let's all go to the beach\r\ntogether soon!\x05"},
        FALL: {0: r"\xFF)!\r\nWake up, wake up!\x05", 1: r"\xFF* fell\r\nout of bed! She was on the\r\nfloor when I woke up!\x05\x0CIs she okay?\r\nWhat do we do?!\x05",
               5: r"What?! But she's crying!\r\nLook at her!\x05", 6: r"I'm taking her to the\r\nDoctor! Hang in there,\r\n\xFF*!\x05",
               8: r"For real?\x05", 10: r"Phew! Don't scare me like\r\nthat, \xFF*!\x05"}},
    "Carter": {
        865: {0: r"Good morning.\r\nAh, you've awoken.\x05\x0CDo you know what today is,\r\n\xFF)?\x05", 1: "Your birthday",
              4: r"My...my birthday, you say?\x05\x0CI am simply appalled.\x05", 5: r"Correct!\r\nI'm glad to know you\r\nremembered.\x05",
              6: r"A gift to express my\r\nfeelings for you.\r\nHere, take it.\x05", 9: r"Ah, I have a gift for you.\r\nCan you empty your hands?\x05",
              10: r"What!? Inconceivable!\r\nPlease tell me you're\r\njoking!\x05"},
        867: {0: r"A gift to express my\r\nfeelings for you.\r\nHere, take it.\x05", 1: r"Ah, I have a gift for you.\r\nCan you empty your hands?\x05"},
        902: {0: r"You seem a bit frail today,\r\n\xFF).\x05\x0CPerhaps a trip to the\r\nDoctor is in order. I'll go\r\nalong with you.\x05",
              1: r"Let's be off, then.\x05", 5: r"I... I see...\r\nThat means a...a baby.\x05", 6: r"Don't get me wrong.\r\nI'm happy, just shocked!\r\nWe must inform Flora!\x05"},
        905: {0: r"What's taking so long? I've\r\nopened tombs that took less\r\ntime than this...\x05",
              3: r"She's in pain! Isn't there\r\nanything I can do?\x05", 8: r"Oh, thank you, Doctor.\x05",
              9: r"You were incredible,\r\n\xFF).\x05\x0CWhat should we name our\r\nchild?\x05",
              10: r"\xFF*...\r\nI love that name.\x05\x0CNow it's official. The\r\nthree of us are a family.\x05"},
        910: {0: r"\xFF)!\r\nCome and look at this!\x05", 1: r"Go on, \xFF*.\r\nWalk to your mother.\x05", 3: r"She walked! What a historic\r\nmoment!\x05",
              4: r"Those are the tracks of a\r\nborn explorer!\x05", 5: r"I must write this down in\r\nmy diary. My ancestor would\r\nhave done the same.\x05"},
        AFTER: {0: r"One day I'll teach her the\r\nfiner points of\r\narchaeology!\x05"},
        FALL: {0: r"\xFF)!\r\nWake up!\x05", 1: r"\xFF* fell\r\nout of bed! I found her on\r\nthe floor just now!\x05\x0CIs she hurt? What should we\r\ndo?\x05",
               5: r"Are you certain? But she's\r\ncrying!\x05", 6: r"I'll take her to the\r\nDoctor myself. There,\r\nthere, \xFF*...\x05",
               8: r"Really?\x05", 10: r"Whew... Your father isn't\r\nas young as he used to be,\r\n\xFF*.\x05"}},
}
GOOD_NIGHT = {                                                           # the evening's first, again, and to one he loves little
    "Griffin": (r"Good night, \xFF).\r\nYou worked hard today.\x05", r"Still up? Get some rest.\r\nI'm not going anywhere.\x05", r"I'm tired. Let me sleep.\x05"),
    "Rock": (r"Night, \xFF)!\r\nSee you in my dreams!\x05", r"Zzz... Huh? Oh, it's you.\r\nHehehe. Come to bed.\x05", r"I'm sleepy. Leave me\r\nalone, okay?\x05"),
    "Carter": (r"Good night, \xFF).\r\nDream of ancient cities.\x05", r"Hm? Is it morning?\r\nCome to bed, my dear.\x05", r"*sigh*... I'm worn out.\r\nLet me sleep.\x05"),
    "King": (r"Good night, my queen.\r\nSleep well.\x05", r"Even a king must rest.\r\nCome to bed.\x05", r"Hmph. Do not wake me.\x05"),
}


def held(t):
    """a first steps' scene (staged by the main build's steps.py) with, at its end, the other parent held there till the farmer goes out, then
    put by the clock (lumina.AGAIN: else ours walked on from there through the wall, and was not in the house again that day, 2026-12-28)"""
    from . import lumina
    end = "    Proc0F2()\n"; assert t.count(end) == 1
    return t.replace(end, lumina.AGAIN("    ") + end)


def text(sid):
    """Kai's scene for the Kappa's sid, him as the Kappa"""
    kai = TOWN[sid]; t = (places.ROOT / f"analysis/scripts/mfomt/{kai:04}.mary").read_text(encoding="latin-1")
    for old, new in romance.EDITS.get(kai, []):
        assert t.count(old) == 1, (kai, old); t = t.replace(old, new)
    if kai in rings.HERS: t = rings.HERS[kai](t)
    t = re.sub(rf"(?m)^ *Proc032\({KAI}\)\n", "", t).replace(f"Proc032({KAI})", "")   # (his at the end: king_scenes.source)
    t = re.sub(r"Proc030\((15[3-8])\)", lambda m: f"Proc030({FACES[int(m[1])]})", t)
    t = re.sub(rf"\b(?!Proc030)(\w+)\({KAI}\b", r"\1(32", t)
    for old, new in ((STAND, 2094), (WALK, KAPPA_WALK), (GIVE, 2094)): t = t.replace(f"SetEntityAnim(32, {old})", f"SetEntityAnim(32, {new})")
    t = re.sub(r"\b(Func03E|Proc03F)\((\d+)", lambda m: f"{m[1]}({FLAGS.get(int(m[2]), int(m[2]))}", t)
    if sid == 865: t = t.replace("Proc08C(32, 600)", "Proc08C(32, 867)").replace("Proc08C(35, 599)", "Proc08C(35, 866)")
    if sid == 910:                                                       # after it the child's talk, as the Kappa's; his own AFTER
        assert t.count("Proc08C(35, 674)") == 1 and t.count(f"Proc08C(32, {AFTER})") == 1; t = held(t.replace("Proc08C(35, 674)", "Proc08C(35, 911)"))
    assert not re.search(r"\((599|600|674|236\d|237\d)\b|\(26\b", t), sid
    return t


def fall(chosen, scene, on):
    """the morning's scenes (983, More Friends' 1051) with his child's fall out of bed in front: from its 60th day till it walks,
    not on a festival nor their anniversary. chosen: who (flag, his fall) of; on: the script itself"""
    f = romance.FLAG; src = (places.ROOT / "analysis/scripts/mfomt/1051.mary").read_text(encoding="latin-1")
    days = re.search(r"(?m)^ *if (!\(var_0 == .*\))$", src)[1]
    pick = "".join(f"        {'else ' if i else ''}if Func03E({w}) == 1\n        {{\n            Proc038({n})\n        }}\n" for i, (w, n) in enumerate(scene))
    who = " || ".join(f"Func03E({w}) == 1" for w, _ in scene)
    return f"""    var var_0, var_1
    var_0 = Func03E(1)
    var_1 = Func03E(2)
    if Func03E({chosen}) == 1 && ({who}) && Func03E({f[379]}) == 2 && Func03E({f[386]}) == 2 && Func03E({f[387]}) == 0 && Func03E({f[FALL_SEEN]}) == 0 && Func03E(46) >= 60 && Func03E(46) < 120 && GetEntityLocation(0) == 29 && !(Func03E(51) == var_0 && Func03E(52) == var_1) && {days}
    {{
        Proc03F({f[FALL_SEEN]}, 1)
{pick}    }}
    else
    {{
        Proc038({on})
    }}
"""


def bed(chosen, who, place, on):
    """the good night at the bed (343) from her husband of the valley. who: (flag, name, portrait, title), the King last with no flag"""
    man = special.ENTITY[32]; consts = body = ""
    for i, (flag, name, face, title) in enumerate(who):
        for k, t in enumerate(GOOD_NIGHT[name]): consts += f'    const NIGHT_{i}_{k} = "{t}"\n'
        head = f"if Func03E({flag}) == 1" if flag is not None else ""
        body += f"        {'else ' if i else ''}{head}\n        {{\n            Proc030({face})\n            Proc02D({title})\n"
        body += "".join(f"            {c}\n            {{\n                TalkMessage(NIGHT_{i}_{k})\n            }}\n" for c, k in (
            (f"if Func089({man}) < 30000", 2), (f"else if Func085({man}) == 0", 0), ("else", 1))) + "        }\n"
    body = heart.show(body, {face for _, _, face, _ in who})
    return f"""{consts}    if Func03E({chosen}) == 1 && Func03E({romance.FLAG[379]}) == 2 && Func03E(3) >= 6 && GetEntityLocation({place}) == 29 && GetEntityX({place}) == 440 && GetEntityY({place}) == -48
    {{
        TalkOpen()
{body}        TalkClose()
        Proc083({man})
    }}
    else
    {{
        Proc038({on})
    }}
"""
