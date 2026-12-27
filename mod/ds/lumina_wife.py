"""Lumina as the boy's wife (Seth, 2026-12-23: the wedding in Mineral Town's church, their home the farmhouse). Once she
has said yes (lumina.FLAG) the boy is engaged to the Harvest Goddess's place (flags 370/371, the wife's entity 31), so
FoMT's own wedding, wife's days and family are the Goddess's (goddess.py); each of her scripts is wrapped (places.Builder's
wraps) so that, Lumina chosen, a copy plays instead: the same scene made by goddess.py with Lumina's lines (HMDS's own
where it has them: her married talk, script 1226, and its wedding, 216) and her look, portraits and name."""
import re, sys
import goddess, romance
from . import dstext, places

ROOT = places.ROOT

TALK, WEDDING = 1226, 216                         # HMDS's: her talk (married: 33-80), the wedding's lines


def L(*numbers, k=TALK):
    from . import people
    return people.fomt_text(dstext.strings(k), list(numbers))


def own(text):
    """a line of my own, as goddess.py's (28 characters a line, 3 lines a page)"""
    goddess.check("lumina", text); return text


# goddess.TEXT's keys, Lumina's: HMDS's married lines where they fit (1226: 6 her birthday, 11-31 presents, 41 Starry Night,
# 42-50 expecting, 51-56 the child, 57-74 at home); the Goddess's own where they are anyone's
def text():
    t = dict(goddess.TEXT)
    t.update({
        "BIRTHDAY": L(6), "LOVE": L(13), "LIKE": L(11), "FINE": L(14), "BAD": L(16), "JUNK": L(18), "ANIMAL": L(21),
        "JEWEL": L(25), "DRESS": L(24), "LOTION": L(27), "PERFUME": L(29), "COOKIES": L(30),
        "STARRY": L(41), "P1": L(42, 43), "P1B": L(44, 45), "P2": L(46), "P2B": L(48), "P3": L(47), "P3B": L(46),
        "P4": L(49), "P4B": L(50), "C1": L(51), "C1B": L(52), "C2": L(53), "C2B": L(54), "C3": L(55), "C3B": L(56),
        "C4": own(r"\xFF* follows me\r\neverywhere on his little\r\nlegs!\x05"),
        "C4B": own(r"When I play the piano,\r\n\xFF* dances. He\r\ntakes after me!\x05"),
        "C5": L(52), "C5B": own(r"Do you think he'll be a\r\nfarmer, like you? Or a\r\npianist, like me?\x05"),
        "SAD": L(60), "SADB": L(57, 58), "M1": L(70), "M2": L(65), "M3": L(73), "D1": L(72), "D2": L(74), "D3": L(66),
        "SUN": L(63, 64), "RAIN": L(67, 68), "SNOW": L(71),
        "NIGHTB": own(r"I'll play you a lullaby\r\non the piano tomorrow.\x05"),
        "PUMPKIN": own(r"Today is the Pumpkin\r\nFestival! I made treats out\r\nof a giant pumpkin!\x05\x0CSebastian taught me how.\r\nEat up, \xFF)!\x05"),
        "FIRE_A": own(r"They bloom like flowers,\r\nall over the sky!\x05"),
        "FIRE_B": own(r"We used to watch them from\r\nthe Villa's balcony.\x05\x0CIt's so much nicer here\r\nwith you, \xFF).\x05"),
        "MOON_B": own(r"When I was little, Grandma\r\nsaid the moon plays the\r\npiano at night.\x05"),
        "MOON_C": own(r"I've watched the moon from\r\nthe Villa so many times,\r\nbut this is my favorite.\x05"),
        "MOON_EAT": own(r"Moon Dumplings? For me?\r\nThank you, \xFF)!\x05"),
    })
    return t


def scene_lines():
    """lines of the Goddess's scenes that are hers alone (her consts in mod/gen's copies): Lumina's"""
    return {
        "wedding": {"MESSAGE_0": "", "PROMISE": "", "MESSAGE_1": L(5, k=WEDDING),       # (Carter's: bar_married.CHURCH_LINES)
                    "MESSAGE_2": own(r"Congratulations, Lumina.\r\nPlease look after my\r\ngranddaughter, \xFF!.\x05"),   # Romana's (mine: HMDS has none)
                    "MESSAGE_3": L(9, k=WEDDING),
                    "MESSAGE_15": own(r"Grandma and Sebastian\r\nwill be fine without me.\x05\x0CFrom now on, I'm going to\r\nlive right here with you!\x05"),
                    "MESSAGE_16": own(r"It's smaller than the\r\nVilla, but it feels so\r\nwarm here.\x05"),
                    "MESSAGE_17": L(11, k=WEDDING)},
        "day": {"RING_LINE": own(r"Ten years go by so fast...\x05\x0CI want you to have something\r\nthat lasts, \xFF)!\x05")},
        "present": {"RING_LINE": own(r"Ten years go by so fast...\x05\x0CI want you to have something\r\nthat lasts, \xFF)!\x05")},
        "fireworks": {"MESSAGE_0": own(r"I just love fireworks.\r\nThey're so beautiful, but\r\nthey disappear so quickly.\x05")},
        "starry": {"MESSAGE_27": own(r"I'd love to stay up here\r\nwith you forever,\r\n\xFF).\x05")},
        # the child fallen out of bed: no magic of the Goddess's (Seth, 2026-12-23: no sparkle, no "she really can do
        # anything"); she holds and calms the child (FALL_MAGIC's place)
        "fall": {"MESSAGE_4": own(r"Don't cry...\r\nMommy's here.\x05"),
                 "MESSAGE_5": own(r"La la la...\r\nHush now, little one...\x05"),     # the Goddess's spell
                 "MESSAGE_6": own(r"Shh... There, there.\r\nYou're all right now.\x05"),
                 "MESSAGE_8": own(r"Now that \xFF* has\r\ncalmed down, let's all\r\ngo back to bed.\x05"),
                 "MESSAGE_9": own(r"She's such a wonderful\r\nmother...\x05")},
    }


# The news (Seth, 2026-12-23): not the Goddess's (she knows it herself), but as Mineral Town's wives: she feels unwell
# in the morning and asks to be taken to the Clinic, where the Doctor tells them both (FoMT's script 654, Popuri's: Elli
# there as the nurse), and the clock goes on to 17:00 as after theirs. The other valley girls to come have it so too, all
# but Kira and Lia the mermaid (as the Goddess, theirs of their own). {its consts: lines}; faces as goddess.py's: 56
# her own, 57 happy, 58 sad (skin's)
CLINIC = 654
CLINIC_FROM = {"entity": 3, "stand": 559, "flag": 195, "faces": {11: 58, 7: 57, 12: 56, 8: 57}}


def clinic_lines():
    return {"MESSAGE_0": own(r"I don't feel very well...\r\nMy stomach feels so odd.\x05\x0C\xFF), will you take\r\nme to the Clinic?\x05"),
            "MESSAGE_1": own(r"Thank you. You're always\r\nso kind to me.\x05"),
            "MESSAGE_4": own(r"Congratulations, Lumina.\x05"),                   # Elli's
            "MESSAGE_5": own(r"A baby...?\r\nI'm going to be a mother?\x05"),
            "MESSAGE_6": own(r"I can't believe it...\r\nWe're going to have a baby!\x05"),
            "MESSAGE_7": own(r"I can't wait to tell\r\nGrandma and Sebastian!\r\nLet's go home, \xFF)!\x05")}


def clinic(sid, lines):
    """script sid (the Goddess's news, 862) as FoMT's CLINIC with the wife the Goddess's entity (31), her flag (377), her
    standing picture and faces, and lines"""
    f = CLINIC_FROM; src = goddess.read(CLINIC).replace(f"script {CLINIC} EventScript_{CLINIC}", f"script {sid} EventScript_{sid}")
    src = re.sub(rf"\b(SetEntityPosition|SetEntityAnim|SetEntityFacing|Proc02D|Proc032|Proc011|Proc083|Proc08A)\({f['entity']}\b", r"\1(31", src)
    src = src.replace(f"SetEntityAnim(31, {f['stand']})", f"SetEntityAnim(31, {goddess.STAND})")
    src = src.replace(f"Proc03F({f['flag']}, ", "Proc03F(377, ")
    src = re.sub(r"Proc030\((\d+)\)", lambda m: f"Proc030({f['faces'].get(int(m[1]), m[1])})", src)   # hers (not the Doctor's or Elli's)
    # home at 17:00 (FoMT's clock jump puts its own people by their days; she is not one of them, and stood unseen where
    # the Clinic had her): the house loaded again, as the Goddess's news ends, she put where her day has her then (Mary's
    # at home: by the hearth, 112, 76; put, she is drawn) and then by the clock (people.c: else she walked on from the
    # Clinic's place, up through the wall and on for ever), he beside her, facing her
    end = "    Proc12A()\n    Proc0F7(17, 0)\n    Proc035(2, 1)\n"; assert src.count(end) == 1
    from . import lumina
    src = src.replace(end, "    Proc12A()\n    Proc0F7(17, 0)\n    Proc016(29, 148, 80)\n    SetEntityPosition(0, 148, 80, 2)\n"
                      f"    SetEntityAnim(0, 402)\n    SetEntityPosition(31, 112, 76, 2)\n    SetEntityAnim(31, {goddess.STAND})\n"
                      f"{lumina.BY_CLOCK('    ')}    Proc035(2, 1)\n")
    assert src.count("(31") >= 10 and f"({f['entity']}," not in src
    return re.sub(r'(?m)^    const (\w+) = "(.*)"$', lambda m: f'    const {m[1]} = "{lines.get(m[1], m[2])}"', src)


# the Goddess's healing in the fall scene (her sparkle on the child, a white flash): a quiet moment instead, the farmer
# turned to them as there
FALL_MAGIC = re.compile(r"(?s)\n    PlaySong\(0, 190\)\n    SetEntityPosition\(70, .*?\n    Proc035\(1, 1\)\n")
FALL_CALM = "\n    SetEntityFacing(0, 3)\n    Proc037(90)\n"


GODDESS_WORDS = re.compile(r"(?i)goddess|my spring|magic|sprite|offering|three hundred|float")


def sources(of=None, change=None):
    """{(table number, name): Lumina's copy}: the Goddess's scenes as installed (mod/gen's, made by gen_scripts.py from
    goddess.py and rings.py) with Lumina's lines for goddess.TEXT's keys and SCENE_LINES, and her daily talk (goddess.talk); of: another's text(), scene_lines(), clinic_lines()
    (bar_married.py: Muffy's); change(name, src): another's own changes"""
    of = of or sys.modules[__name__]; hers, out = of.text(), {}
    for f in sorted((ROOT / "mod/gen").glob("*_goddess_*.mary")):
        out[int(f.name[:4]), f.stem[13:]] = f.read_text(encoding="latin-1")
    keep = dict(goddess.TEXT); goddess.TEXT.clear(); goddess.TEXT.update(hers)
    try: out[romance.GODDESS, "talk"] = goddess.talk(romance.GODDESS, romance.GODDESS_NAMED)
    finally: goddess.TEXT.clear(); goddess.TEXT.update(keep)
    news = next(k for k in out if k[1] == "news"); out[news] = clinic(news[0], of.clinic_lines())
    for (sid, name), src in out.items():
        if name == "fall": src, n = FALL_MAGIC.subn(FALL_CALM, src); assert n == 1
        lines = {**{k: v for k, v in hers.items() if goddess.TEXT.get(k) != v}, **of.scene_lines().get(name, {})}
        src = re.sub(r'(?m)^    const (\w+) = "(.*)"$', lambda m: f'    const {m[1]} = "{lines.get(m[1], m[2])}"', src)
        for k, v in re.findall(r'(?m)^    const (\w+) = "(.*)"$', src):
            assert not GODDESS_WORDS.search(v), (name, k, v)              # nothing left that only she would say
        out[sid, name] = change(name, src) if change else src
    return out


ENTITY = r"SetEntityPosition|SetEntityAnim|SetEntityFacing|GetEntityFacing|GetEntityLocation|GetEntityX|GetEntityY|Proc00A|Proc00C|Proc00F|Proc011|Proc008"


def skin(src, faces, title, place, stand, walk, bed=None, person=None):
    """the Goddess in src made Lumina: her entity (31) Lumina's own (place: our pictures are only for our people's), her
    portraits faces {56, 57, 58: Lumina's}, her name title, her standing and walking pictures, bed her picture in bed (people.lumina_bed);
    the person 31 (love, talked today) stays: people.c's love of 31 is Lumina's once she has said yes"""
    src = re.sub(rf"\b({ENTITY})\(31\b", rf"\1({place}", src)
    src = re.sub(r"(?m)^( *var_\d+ = )31$", rf"\g<1>{place}", src)                # goddess.partner's: the partner, always her here
    src = re.sub(r"(?m)^( *)case 31$", rf"\g<1>case {place}", src)                 # and its cases for her (Seth, 2026-12-23: else at
                                                                                    # the moon festival no line, and picture 0, the baby's)
    partner = set(re.findall(rf"(?m)^ *(var_\d+) = {place}$", src))
    for v in partner: src = src.replace(f"Proc02D({v})", f"Proc02D({title})")
    src = re.sub(r"(?m)^ *Proc032\((?:31|var_\d+)\)\n", "", src).replace("Proc032(31)\n", "")   # no heart for a wife
    src = src.replace("Func07E(31)", f"Func07E({person or place})")             # her birthday (people.c's, by her place or record)
    src = re.sub(r"Proc030\((5[678])\)", lambda m: f"Proc030({faces[int(m[1])]})", src)
    src = re.sub(r"(?m)^( *var_[3-9] = )(5[678])$", lambda m: f"{m[1]}{faces[int(m[2])]}", src)   # goddess.partner's
    src = src.replace("Proc02D(31)", f"Proc02D({title})")
    src = facing(src, place, stand)
    pics = {goddess.STAND: stand, goddess.STAND + 4: walk, goddess.GIVE: stand}
    for d in range(4): pics[goddess.ASLEEP + d] = pics[goddess.AWAKE + d] = bed + d if bed else stand   # in bed: her one picture
    src = re.sub(rf"SetEntityAnim\({place}, (\d+)\)", lambda m: f"SetEntityAnim({place}, {pics.get(int(m[1]), int(m[1]))})", src)
    src = re.sub(r"(?m)^( *var_\d+ = )(\d+)$", lambda m: f"{m[1]}{pics.get(int(m[2]), int(m[2]))}", src)   # pictures kept in variables
    return src


def facing(src, place, stand):
    """FoMT draws a person's picture as the animation's number and the way they face (the entity's +0x20: 080321B0); a
    scene's SetEntityPosition does not set that for Lumina, so she kept the way her day last turned her (Seth,
    2026-12-23: her back to the table at Starry Night, her face to the camera when the child had fallen out of bed). Each
    time a scene puts her somewhere facing a way, she is turned that way too (her standing pictures, one each way, as
    FoMT's own people's: the Goddess's are one picture four times)"""
    out = []
    for line in src.split("\n"):
        out.append(line)
        m = re.match(rf"( *)SetEntityPosition\({place}, .*, (\d+)\)$", line)
        if m: out.append(f"{m[1]}SetEntityFacing({place}, {m[2]})")
    return "\n".join(out)


MOVES = re.compile(r"(?m)^( *)(Proc016\(.*\)\n(?: *Proc06B\(\)\n)?)")


def add(b, hers, muffy):
    """b: places.Builder; the Goddess's scripts wrapped (bar_married.WIFE_FLAG: the boy's is Lumina or Muffy): hers and muffy:
    each skin()'s arguments (faces .. bed), Muffy's with "of", "change" and "person" besides"""
    from . import bar_married
    of, change, person = (muffy.pop(k) for k in ("of", "change", "person")); change_ = hers.pop("change")
    body = lambda src: src[src.index("{\n", src.index("script ")) + 2:src.rindex("}")]
    lumina_, muffy_ = sources(change=change_), sources(of, change); assert lumina_.keys() == muffy_.keys()
    pick = lambda l, m: b.script(f"    if Func03E({bar_married.CHOSEN_FLAG}) == 1\n    {{\n        Proc038({m})\n    }}\n    else\n    {{\n        Proc038({l})\n    }}\n")
    for key in lumina_:
        # Muffy is in Lumina's place outside the valley only from a frame or so after a place is made (people.c's ds_guests):
        # a moment after each move, as the King's (king_scenes.source)
        m = MOVES.sub(lambda m: f"{m[1]}{m[2]}{m[1]}Proc037(12)\n", skin(body(muffy_[key]), person=person, **muffy))
        b.wraps[key[0]] = (bar_married.WIFE_FLAG, pick(b.script(skin(body(lumina_[key]), **hers)), b.script(m)))
    # the Goddess at her spring (romance.SPRING: her married answers when flag 371 says the boy is married, as it does with
    # Lumina): as she answers any farmer married to someone else (Seth, 2026-12-23: she spoke as his wife)
    for sid in (romance.SPRING, *romance.STAND_INS):         # and 571, the number the game calls (build.py: SPRING's copied there)
        b.wraps[sid] = (bar_married.WIFE_FLAG, b.script(f"    Proc038({romance.SPRING + 1})\n"))
