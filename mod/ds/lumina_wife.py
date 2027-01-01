"""Lumina as the boy's wife (Seth, 2026-12-23: the wedding in Mineral Town's church, their home the farmhouse). Once she
has said yes (lumina.FLAG) the boy is engaged to the Harvest Goddess's place (flags 370/371, the wife's entity 31), so
FoMT's own wedding, wife's days and family are the Goddess's (goddess.py); each of her scripts is wrapped (places.Builder's
wraps) so that, Lumina chosen, a copy plays instead: the same scene made by goddess.py with Lumina's lines (HMDS's own
where it has them: her married talk, script 1226, and its wedding, 216) and her look, portraits and name."""
import re, sys
import goddess, romance
from . import dstext, heart, keira_married, leia_married, naming, places

ROOT = places.ROOT

TALK, WEDDING = 1226, 216                         # HMDS's: her talk (married: 33-80), the wedding's lines


def L(*numbers, k=TALK):
    from . import people
    return people.fomt_text(dstext.strings(k), list(numbers))


def parts_ok(key, t):
    """goddess.check of each part of a line (keira_married.boxes: Keira's)"""
    for part in t.split("|"): goddess.check(key, part.lstrip("#").replace(r"\x81c", ".").replace("\\\"", "'"))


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
        "MOON_A": own(r"How lovely... It's like a\r\nbig, white pearl.\x05"),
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
    # Clinic's place, up through the wall and on for ever), he by the table, as whenever the house is loaded (Seth, 2026-12-28)
    end = "    Proc12A()\n    Proc0F7(17, 0)\n    Proc035(2, 1)\n"; assert src.count(end) == 1
    from . import lumina
    src = src.replace(end, "    Proc12A()\n    Proc0F7(17, 0)\n    Proc016(29, 327, 112)\n    SetEntityPosition(0, 327, 112, 2)\n"
                      f"    SetEntityAnim(0, 402)\n    SetEntityPosition(31, 112, 76, 2)\n    SetEntityAnim(31, {goddess.STAND})\n"
                      f"{lumina.BY_CLOCK('    ')}    Proc035(2, 1)\n")
    assert src.count("(31") >= 10 and f"({f['entity']}," not in src
    return re.sub(r'(?m)^    const (\w+) = "(.*)"$', lambda m: f'    const {m[1]} = "{lines.get(m[1], m[2])}"', src)


# The birth (Seth, 2026-12-26: "like the harvest goddess's rather than the mineral town girls"): as Popuri's (FoMT's 659), not the
# Goddess's, who is up by the bed when he wakes: he paces outside with one of hers (Lillia there; Griffin, Romana), she calls
# from the bed, then the Doctor, Elli and her kin by the bed. {her: {its line: hers}}
BIRTH, BIRTH_KIN = 659, {"Lumina": "Romana", "Muffy": "Griffin", "Flora": "Carter", "Keira": "Flora", "Leia": "Daryl"}
BIRTH_LINES = {
    "Lumina": {0: r"It won't be long now.\x05", 1: r"I can't... It hurts...!\x05", 3: r"Calm yourself, dear.\r\nShe is stronger than she\r\nlooks.\x05",
               4: r"It hurts...!!\x05", 5: r"\xFF)...!\x05", 7: r"A great-grandchild...\r\nI've lived to see the day.\x05",
               8: r"It's a healthy boy.\r\nYou should go be with\r\nLumina now.\x05", 9: r"\xFF), look...\r\nHe has your eyes.\x05\x0CWill you give him a name?\x05",
               10: r"\xFF*...\r\nIt sounds like music.\x05\x0CWelcome to the world,\r\n\xFF*.\x05"},
    "Muffy": {0: r"Any minute now, I'd say.\x05", 1: r"I can't take it any more!\x05", 3: r"Easy, now. Muffy's a tough\r\none. She'll be fine.\x05",
              4: r"It hurts!!...\x05", 5: r"\xFF), help!\x05", 7: r"Our Muffy, a mother...\r\nHahaha... I've got something\r\nin my eye.\x05",
              8: r"It's a healthy boy.\r\nYou should go be with\r\nMuffy now.\x05", 9: r"Look, \xFF)!\r\nHe's got your nose!\x05\x0CWhat should we name him?\x05",
              10: r"\xFF*! I love it!\x05\x0CHi there, \xFF*.\r\nI'm your mommy!\x05"},
    "Flora": {0: r"The baby is almost here.\x05", 1: r"It hurts...!\r\nHelp me...\x05", 3: r"Hang in there, Flora! She\r\ncan do it. She's carried\r\nheavier rocks than I have!\x05",
              4: r"It hurts...!!\x05", 5: r"\xFF)...!\x05", 7: r"It's great, \xFF!!\r\nAnd you did well, Flora!\x05\x0CA new life... No ruin can\r\nmatch that.\x05",
              8: r"It's a healthy boy.\r\nYou should go be with\r\nFlora now.\x05", 9: r"He's so cute...\r\nI'm your mother...\x05\x0C\xFF), why don't\r\nyou decide the baby's name?\x05",
              10: r"\xFF*...\r\nThis is your daddy.\x05\x0CFrom now on, we'll all work\r\nhard together!\x05"},
}


def birth(who, faces, title):
    """the Goddess's 863 as 659 with who; faces, title: her kin's portraits (plain, glad) and name. The kin in Lillia's entity"""
    from . import people
    anim = people.ANIM + 8 * [n for n, *_ in people.PEOPLE].index(BIRTH_KIN[who])
    # (mod/gen's copy, Popuri's as installed: Elli not under the chest, the Doctor's "This is the miracle of life.", Seth's)
    src = (places.ROOT / f"mod/gen/{BIRTH:04}_birth_popuri.mary").read_text(encoding="latin-1"); src = src[:src.index("script ")] + "script 863 EventScript_863" + src[src.index("\n", src.index("script ")):]
    assert "SetEntityPosition(21, 406, 148, 1)" in src and "miracle" in src
    for old, new, n in (("SetEntityAnim(1, 607)", f"SetEntityAnim(1, {anim})", 2), ("SetEntityAnim(3, 575)", f"SetEntityAnim(3, {goddess.AWAKE})", 1), ("Proc03F(200, ", "Proc03F(378, ", 2),
                        ("Proc032(3)\n", "", 2), ("Proc030(8)", "Proc030(57)", 2), ("Proc02D(1)", f"Proc02D({title})", 3),
                        ("    Proc083(1)\n", "    Proc00F(1)\n    Proc083(1)\n", 1), ("    Proc080(1, 20)\n", "", 1)):
        assert src.count(old) == n, (old, src.count(old)); src = src.replace(old, new)
    assert src.count("Proc030(15)") == 3
    for f in (faces[0], faces[0], faces[1]): src = src.replace("Proc030(15)", f"Proc030({f})", 1)
    src = re.sub(r"(?m)^( *SetEntityPosition\(1, .*, (\d)\)\n *SetEntityAnim\(1, \d+\)\n)", r"\1    SetEntityFacing(1, \2)\n", src)
    src = re.sub(r"\b(SetEntityPosition|SetEntityAnim|Proc02D|Proc083|Proc08A)\(3\b", r"\1(31", src); assert not re.search(r"(?<!034)(?<!035)\(3\b", src)
    for n, t in (BIRTH_LINES | {"Keira": keira_married.BIRTH_LINES, "Leia": leia_married.BIRTH_LINES})[who].items():
        assert all(len(l) <= 28 for l in re.sub(r"\\x05|\\x0C|\\x81|#", "", t.replace(r"\x0C", r"\r\n").replace("|", r"\r\n")).split(r"\r\n")), t
        src, k = re.subn(rf'(?m)^    const MESSAGE_{n} = ".*"$', lambda m: f'    const MESSAGE_{n} = "{t}"', src); assert k == 1, n
    return src


# The child fallen out of bed (Seth, 2026-12-28: Muffy "kisses the injury rather than take the baby to the doctor like griffin does"):
# as Mineral Town's wives (FoMT's 684, Popuri's; all five are one scene), not the Goddess's: she wakes him, "He'll be fine!" (she goes
# to the Clinic without him, and minds) or "Let's go to the Clinic." (the Doctor sees the child). {her: {its line: hers}}
FALL = 684
FALL_LINES = {
    "Lumina": {0: r"\xFF), wake up!\r\nPlease, wake up!\x05", 1: r"\xFF* fell out\r\nof bed! He's hurt!\x05\x0CWhat should we do?\x05",
               5: r"How can you say that?\r\n\xFF* is crying!\x05", 6: r"I'm taking him to the\r\nDoctor myself.\x05\x0CDon't cry, \xFF*.\r\nMommy's here.\x05",
               8: r"Oh, thank goodness...\x05", 10: r"I understand. I'll watch\r\nhim more closely.\x05"},
    "Muffy": {0: r"\xFF), wake up!\r\nHurry, get up!\x05", 1: r"\xFF* fell out\r\nof bed! He's hurt!\x05\x0COh, what do we do?\x05",
              5: r"Fine?! Listen to him!\r\nHow can you be so calm?\x05", 6: r"I'm taking him to the\r\nDoctor right now!\x05\x0COh, sweetie...\r\nMommy's got you.\x05",
              8: r"Really? Oh, thank\r\ngoodness!\x05", 10: r"I will. I'm so sorry,\r\n\xFF*.\x05"},
    "Flora": {0: r"\xFF), wake up!\r\nIt's terrible!\x05", 1: r"\xFF* fell out\r\nof bed! He's hurt!\x05\x0CWhat do we do?\x05",
              5: r"But he's crying so hard!\r\nThis isn't some scrape at\r\nthe dig site!\x05", 6: r"I'm taking him to the\r\nDoctor myself!\x05\x0CDon't cry, \xFF*.\r\nMommy's here.\x05",
              8: r"Really? I'm so relieved...\x05", 10: r"I will. I'll be more\r\ncareful.\x05"},
}


def fall(who):
    """the Goddess's 866 as FALL with who (31, skin()'s after): her flag (380), standing picture and faces (56 plain, 57 glad, 58 sad)"""
    src = goddess.read(FALL).replace(f"script {FALL} EventScript_{FALL}", "script 866 EventScript_866")
    src = re.sub(r"\b(SetEntityPosition|SetEntityAnim|SetEntityFacing|Proc02D|Proc032|Proc083|Proc08A)\(3\b", r"\1(31", src); assert not re.search(r"\(3\b", src)
    for old, new, n in (("SetEntityAnim(31, 559)", f"SetEntityAnim(31, {goddess.STAND})", 2), ("Proc03F(215, ", "Proc03F(380, ", 2),
                        ("Proc030(10)", "Proc030(58)", 2), ("Proc030(9)", "Proc030(58)", 2), ("Proc030(8)", "Proc030(57)", 2)):
        assert src.count(old) == n, (old, src.count(old)); src = src.replace(old, new)
    for n, t in (FALL_LINES | {"Keira": keira_married.FALL_LINES, "Leia": leia_married.FALL_LINES})[who].items():
        parts_ok("fall", t); src, k = re.subn(rf'(?m)^    const MESSAGE_{n} = ".*"$', lambda m: f'    const MESSAGE_{n} = "{t}"', src); assert k == 1, n
    return src


# The child's first steps (Seth, 2026-12-28: "like the harvest goddess's rather than the standing cutscene of normal girls"): Mineral Town's
# wives' (FoMT's 664, Popuri's; all five are one scene), not the Goddess's, who puts the child on its feet: the child walks to them, staged as
# the husbands' (the main build's steps.py). What she says after it, till he goes out: goddess.TEXT's WALKS. {her: {its line: hers}}
STEPS = 664
STEPS_LINES = {
    "Lumina": {0: r"\xFF), come and see!\r\nI have a surprise for you.\x05", 1: r"Over here, \xFF*.\r\nCome to us!\x05",
               3: r"Did you see that?\r\nHe walked!\x05", 4: r"He took his first steps\r\nthis morning. I was so\r\nhappy, I almost cried.\x05",
               5: r"I want to remember this\r\nday forever.\x05"},
    "Muffy": {0: r"\xFF), look!\r\nYou won't believe this!\x05", 1: r"Come on, \xFF*!\r\nShow Daddy what you can do!\x05",
              3: r"He did it!\r\nIsn't he amazing?\x05", 4: r"He just stood up and\r\nwalked this morning! I\r\nnearly dropped a plate!\x05",
              5: r"They grow up so fast...\r\nI could just cry!\x05"},
    "Flora": {0: r"\xFF)!\r\nCome here, quick!\x05", 1: r"Over here, \xFF*!\r\nCome to Mommy and Daddy!\x05",
              3: r"Wow! He walked!\x05", 4: r"He stood up all by himself\r\nthis morning. I couldn't\r\nwait to show you!\x05",
              5: r"Next we'll have to teach\r\nhim not to fall in any\r\nholes!\x05"},
}


def steps(who):
    """the Goddess's 864 as STEPS with who (31, skin()'s after): her flag (379), standing picture and faces"""
    import steps as staging
    from . import town_husband
    src = goddess.read(STEPS).replace(f"script {STEPS} EventScript_{STEPS}", "script 864 EventScript_864")
    src = src.replace("    Proc08C(3, 665)\n", "")                         # her line after: her own talk's (WALKS)
    src = re.sub(r"\b(SetEntityPosition|SetEntityAnim|SetEntityFacing|Proc02D|Proc032|Proc083|Proc08A)\(3\b", r"\1(31", src); assert not re.search(r"\(3\b", src)
    for old, new, n in (("SetEntityAnim(31, 559)", f"SetEntityAnim(31, {goddess.STAND})", 1), ("Proc03F(205, ", "Proc03F(379, ", 1),
                        ("Proc030(7)", "Proc030(57)", 2), ("Proc030(8)", "Proc030(57)", 3)):
        assert src.count(old) == n, (old, src.count(old)); src = src.replace(old, new)
    for n, t in (STEPS_LINES | {"Keira": keira_married.STEPS_LINES, "Leia": leia_married.STEPS_LINES})[who].items():
        parts_ok("steps", t); src, k = re.subn(rf'(?m)^    const MESSAGE_{n} = ".*"$', lambda m: f'    const MESSAGE_{n} = "{t}"', src); assert k == 1, n
    for old, new in staging.edits(31): assert src.count(old) == 1, old; src = src.replace(old, new)
    return town_husband.held(src)


GODDESS_WORDS = re.compile(r"(?i)goddess|my spring|magic|sprite|offering|three hundred|float|hhhrrr|waaa!!\.")


def plain(sid, k, line):
    """line k of the game's script sid with its misprints corrected (typos.py: the build corrects its own scripts, not these copies)"""
    import typos
    old = line.encode("latin-1").decode("unicode_escape"); new = typos.text("fomt", sid, k, old)
    if new == old: return line
    return "".join({"\r": r"\r", "\n": r"\n", "\x05": r"\x05", "\x0c": r"\x0C", '"': r'\"'}.get(c, c if " " <= c <= "~" else f"\\x{ord(c):02X}") for c in new)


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
    news = next(k for k in out if k[1] == "news")
    if hasattr(of, "clinic_lines"): out[news] = clinic(news[0], of.clinic_lines())     # (Keira's and Leia's: at home, as the Goddess's)
    who = "Lumina" if of is sys.modules[__name__] else getattr(of, "WHO", "Muffy"); out[866, "fall"] = fall(who); out[864, "steps"] = steps(who)
    for (sid, name), src in out.items():
        lines = {**{k: v for k, v in hers.items() if goddess.TEXT.get(k) != v}, **of.scene_lines().get(name, {})}
        src = re.sub(r'(?m)^    const (\w+) = "(.*)"$', lambda m: f'    const {m[1]} = "{lines.get(m[1], m[2])}"', src)
        src = re.sub(r'(?m)^    const MESSAGE_(\d+) = "(.*)"$', lambda m: f'    const MESSAGE_{m[1]} = "{plain(sid, int(m[1]), m[2])}"', src)
        for k, v in re.findall(r'(?m)^    const (\w+) = "(.*)"$', src):
            assert not GODDESS_WORDS.search(v), (name, k, v)              # nothing left that only she would say
        out[sid, name] = change(name, src) if change else src
    return out


# --- the birthdays' evenings (the child's 853, hers 856, his 859), which showed the Goddess on top of her (found 2026-12-26 with
# Muffy's), and what she says at the table (855, 858, 861: they cannot be decompiled, so their compiled code is changed as
# translate.py does, from the built game's: goddess.raw's and rings.raw's). {script: {line: hers}} for the Goddess's own
EVENINGS = {853: 855, 856: 858, 859: 861}
EVENING_LINES = {
    855: {11: "I wonder if \xFF*\r\nwill play the piano with me\r\none day...?\x05"},
    858: {14: "Another year older... I'm\r\nglad I spent it with you,\r\n\xFF).\x05"},
    861: {15: "Let's celebrate together\r\nevery year, all right?\x05", 18: "And this is your present.\r\nI chose it myself.\x05"},
}


def evening_talk(rom, sid, lines, faces, title, place):
    """the Goddess's compiled talk sid made hers: her place, portraits, name and lines"""
    import girl_text, struct, translate
    parts = girl_text.chunks(rom, places.u32(rom, places.u32(rom, places.SCRIPT_TABLE_REFS[0]) - 0x08000000 + 4 * sid) - 0x08000000)
    for part in parts:
        if part[0] != b"STR ": continue
        said = girl_text.strings(part[1])
        for n, t in lines.items():
            assert all(len(l) <= 28 for l in t.replace("\x05", "").replace("\x0c", "\r\n").split("\r\n")), t
            said[n] = t.encode("latin-1")
        for l in said: assert not re.search(rb"(?i)fly|bless|forgot!|a baby to me|goddess|spring", l), (sid, l)
        pool = [l + b"\0" for l in said]
        part[1] = struct.pack(f"<{len(pool) + 1}I", len(pool), *(sum(map(len, pool[:i])) for i in range(len(pool)))) + b"".join(pool)
    same = lambda v: v
    maps = dict.fromkeys(("flag", "anim", "script", "article", "person"), same) | {
        "entity": lambda v: place if v == 31 else v, "face": lambda v: faces.get(v, v), "name": lambda v: title if v == 31 else v}
    kinds = dict(translate.KINDS); gaps = []
    translate.KINDS.update({("Proc030", 0): "face", ("Proc02D", 0): "name"})
    try: parts = translate.translate(parts, maps, lambda k, v: gaps.append((k, v)), translate.lib("fomt"), set(faces.values()))
    finally: translate.KINDS.clear(); translate.KINDS.update(kinds)
    assert not [g for g in gaps if not str(g[1]).startswith("computed")], (sid, gaps)
    return translate.pack(parts)


def evenings(b, rom, wives, pick):
    """wives: (lines, skin's arguments, wait: a moment after the place is made) for Lumina, Muffy, Flora and Keira"""
    from .bar_married import WIFE_FLAG
    for sid, talk in EVENINGS.items():
        made = []
        for lines, how, wait in wives:
            n = b.script(); b.raw[n] = evening_talk(rom, talk, lines[talk], how["faces"], how["title"], how["place"])
            src = (ROOT / f"analysis/scripts/fomt/{sid:04}.mary").read_text(encoding="latin-1")
            src = skin(src[src.index("{\n", src.index("script ")) + 2:src.rindex("}")], **how)
            old = f"Proc08C(31, {talk})"; assert src.count(old) == 1; src = src.replace(old, f"Proc08C({how['place']}, {n})")
            if wait: src = MOVES.sub(lambda m: f"{m[1]}{m[2]}{m[1]}Proc037(12)\n", src)
            assert not re.search(r"\(31\b", src), src
            made.append(b.script(src))
        b.wrap(sid, WIFE_FLAG, pick(*made))


ENTITY = r"SetEntityPosition|SetEntityAnim|SetEntityFacing|GetEntityFacing|GetEntityLocation|GetEntityX|GetEntityY|Proc00A|Proc00C|Proc00F|Proc011|Proc008"


def skin(src, faces, title, place, stand, walk, bed=None, person=None):
    """the Goddess in src made Lumina: her entity (31) Lumina's own (place: our pictures are only for our people's), her
    portraits faces {56, 57, 58: Lumina's}, her name title, her standing and walking pictures, bed her picture in bed (people.lumina_bed);
    the person 31 (love, talked today) stays: people.c's love of 31 is Lumina's once she has said yes"""
    seven = "Proc02D(31) Proc030(57) TalkMessage(RING_SEVEN)"; src = src.replace(seven, "SEVEN")   # the Goddess's own word, whoever the wife (rings.py)
    src = re.sub(rf"\b({ENTITY})\(31\b", rf"\1({place}", src)
    src = re.sub(r"(?m)^( *var_\d+ = )31$", rf"\g<1>{place}", src)                # goddess.partner's: the partner, always her here
    src = re.sub(r"(?m)^( *)case 31$", rf"\g<1>case {place}", src)                 # and its cases for her (Seth, 2026-12-23: else at
                                                                                    # the moon festival no line, and picture 0, the baby's)
    partner = set(re.findall(rf"(?m)^ *(var_\d+) = {place}$", src))
    for v in partner: src = src.replace(f"Proc02D({v})", f"Proc02D({title})")
    src = re.sub(r"(?m)^ *Proc032\((?:31|var_\d+)\)\n", "", src).replace("Proc032(31)\n", "")   # the Goddess's: hers at the end, by her portraits
    src = src.replace("Func07E(31)", f"Func07E({person or place})")             # her birthday (people.c's, by her place or record)
    src = re.sub(r"Proc030\((5[678])\)", lambda m: f"Proc030({faces[int(m[1])]})", src)
    src = re.sub(r"(?m)^( *var_[3-9] = )(5[678])$", lambda m: f"{m[1]}{faces[int(m[2])]}", src)   # goddess.partner's
    src = src.replace("Proc02D(31)", f"Proc02D({title})")
    src = facing(naming.back(src, place), place, stand)
    pics = {goddess.STAND: stand, goddess.STAND + 4: walk, goddess.GIVE: stand}
    for d in range(4): pics[goddess.ASLEEP + d] = pics[goddess.AWAKE + d] = bed + d if bed else stand   # in bed: her one picture
    src = re.sub(rf"SetEntityAnim\({place}, (\d+)\)", lambda m: f"SetEntityAnim({place}, {pics.get(int(m[1]), int(m[1]))})", src)
    src = re.sub(r"(?m)^( *var_\d+ = )(\d+)$", lambda m: f"{m[1]}{pics.get(int(m[2]), int(m[2]))}", src)   # pictures kept in variables
    return heart.show(src, set(faces.values())).replace(" SEVEN ", f" {seven} ")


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


def add(b, rom, hers, muffy, flora, keira, leia):
    """b: places.Builder; the Goddess's scripts wrapped (bar_married.WIFE_FLAG: the boy's is Lumina, Muffy, Flora, Keira or Leia): hers, muffy,
    flora, keira and leia: each skin()'s arguments (faces .. bed), all but Lumina's with "of", "change" and "person" besides"""
    from . import bar_married, dig_married
    others = []
    for how in (muffy, flora, keira, leia):
        of, change, person = (how.pop(k) for k in ("of", "change", "person")); others.append((of, sources(of, change), dict(how, person=person)))
    change_ = hers.pop("change")
    body = lambda src: src[src.index("{\n", src.index("script ")) + 2:src.rindex("}")]
    lumina_ = sources(change=change_); assert all(lumina_.keys() == s.keys() for _, s, _ in others)
    pick = lambda l, m, f, k, a: b.script(f"    if Func03E({bar_married.CHOSEN_FLAG}) == 1\n    {{\n        Proc038({m})\n    }}\n    else if Func03E({dig_married.CHOSEN_FLAG}) == 1\n"
                                    f"    {{\n        Proc038({f})\n    }}\n    else if Func03E({keira_married.CHOSEN_FLAG}) == 1\n    {{\n        Proc038({k})\n    }}\n    else if Func03E({leia_married.CHOSEN_FLAG}) == 1\n    {{\n        Proc038({a})\n    }}\n    else\n    {{\n        Proc038({l})\n    }}\n")
    for key in lumina_:
        # Muffy (or Flora) is in Lumina's place outside the valley only from a frame or so after a place is made (people.c's
        # ds_guests): a moment after each move, as the King's (king_scenes.source)
        parted = lambda of, how, src: keira_married.boxes(how["title"])(src) if of is keira_married else src
        made = [b.script(parted(of, how, MOVES.sub(lambda m: f"{m[1]}{m[2]}{m[1]}Proc037(12)\n", skin(body(s[key]), **how)))) for of, s, how in others]
        b.wraps[key[0]] = (bar_married.WIFE_FLAG, pick(b.script(skin(body(lumina_[key]), **hers)), *made))
    evenings(b, rom, ((EVENING_LINES, hers, False), *((of.EVENING_LINES, how, True) for of, _, how in others)), pick)
    # the Goddess at her spring (romance.SPRING: her married answers when flag 371 says the boy is married, as it does with
    # Lumina): as she answers any farmer married to someone else (Seth, 2026-12-23: she spoke as his wife)
    for sid in (romance.SPRING, *romance.STAND_INS):         # and 571, the number the game calls (build.py: SPRING's copied there)
        b.wraps[sid] = (bar_married.WIFE_FLAG, b.script(f"    Proc038({romance.SPRING + 1})\n"))
