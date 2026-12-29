"""The Harvest King as the girl's husband (Seth, 2026-12-22): his wedding, his days at the farm and the family's scenes.

They are More Friends' scenes of the Kappa (the special husband who lives at the farm, as the King does), with the King in
them: his place (people.py's, which holds him outside the valley once she has chosen him) for the Kappa, his name and
portrait, his standing animation, and his own lines; everyone else's lines are kept. Her scripts start the Kappa's scenes
by the Kappa's flags, which are the King's once she has chosen him (people.c); each scene they start is wrapped so that,
chosen, the King's plays instead (places.Builder's wraps)."""
import re
import girl_text, rings, romance, special, translate, typos
from . import festivals, heart, naming, places

ROOT = places.ROOT
KAPPA_ENTITY, KAPPA_NAME, KAPPA_FACE, KAPPA_STAND = 32, 32, 98, 2094      # More Friends' numbers
# his: those the others start (her 983 and 168, More Friends' 1051 and 177), and the talks those give him and the child
SCENES = (860, 865, 867, 872, 877, 879, 886, 888, 895, 897, 902, 905, 910, 1158, 1392)
STARTED = (860, 865, 872, 877, 886, 895, 902, 905, 910)
# and those not the Kappa's alone, which showed him in their place (found 2026-12-26 with Griffin): More Friends' Starry Night
# (1392: this game's 1306) and the cookies he leaves at her bed (1158: this game's 1299), one script for all her husbands;
# {this game's number: More Friends'} (people.py: chained in front of Lumina's and Muffy's, which the boy's game starts)
SHARED = {1306: 1392, 1299: 1158}
KING_DAY = "Your birthday"                      # (Seth, 2026-12-26: she says it to him; the Kappa's: "Kappa's birthday")
# More Friends' line numbers of the Kappa's scenes -> his (28 characters a line, 3 lines a page: king.check)
WRONG, RIGHT = r"Wrong! Hmph. Go and think\r\nabout what you forgot.\x05", r"Correct. A king's wife\r\nshould remember.\x05"
FINISH = r"Then finish it quickly.\r\nI'll wait.\x05"
ASK = r"Then tell me. What day\r\nis it today?\x05"
DONE = r"Done with your work for\r\nthe day?\x05"
LINES = {
    860: {0: r"Who'd have thought you'd\r\nmarry the Harvest King?\r\nIt's just cool.\x05",
          1: r"I, the Harvest King, take\r\nyou as my bride.\x05\x0CBe proud of it,\r\n\xFF!.\x05",
          4: r"My spring will keep\r\nwithout me.\x05\x0CYour farm is my kingdom\r\nnow. I'll stay by you.\x05",
          5: r"......\r\nI married the\r\nHarvest King!\x05"},
    865: {0: r"Hmph. Do you know what\r\nday it is today?\x05", 1: KING_DAY, 4: WRONG, 5: RIGHT, 6: r"Here. Take this.\x05", 9: r"Hmph.\x05"},
    867: {0: r"Here. Take this.\x05", 1: r"Hmph.\x05"},
    872: {0: r"Our 50th anniversary...\r\nThere's a cottage on the\r\nhill. Go and look.\x05"},
    879: {0: DONE, 3: ASK, 5: KING_DAY, 7: WRONG, 8: RIGHT, 9: FINISH},
    888: {0: DONE, 3: ASK, 5: KING_DAY, 8: WRONG, 9: RIGHT, 10: FINISH},
    897: {0: DONE, 3: ASK, 5: KING_DAY, 8: RIGHT, 9: r"Happy birthday. Here,\r\na gift from your King.\x05", 12: WRONG, 13: FINISH},
    902: {0: r"You're... with child?\x05\x0CHa ha ha! A prince or\r\nprincess of the harvest!\x05"},
    905: {0: r"Our child is born!\x05\x0CThe whole valley will\r\ncelebrate!\x05", 1: r"Give our child a name\r\nfit for royalty.\x05",
          2: r"Hmph. A fine name.\x05"},
    910: {0: r"Watch this. Our child\r\nhas learned a word.\x05", 2: r"Ha! Not Papa first?\r\nHmph.\x05"},
    1158: {14: r"Asleep already? Hmph.\x05", 15: r"Her rucksack is full?\r\nHow rude to her King!\x05",
           16: r"I'll put these cookies in\r\nher rucksack. How generous\r\nof me.\x05"},
    1392: {4: r"It's the Starry Night\r\nFestival. Here's a feast\r\nfit for a queen. Eat!\x05",
           17: r"Come. We'll watch the\r\nstars from the top of\r\nthe hill.\x05", 19: r"This is for you.\r\nWear it proudly.\x05",
           33: r"Hmph. Not even my crown\r\nshines like that.\x05", 34: r"Next year too, you'll\r\nstand here beside me.\x05"},
}
LEAVING = r"Where are you going?\r\nYour King is speaking.\x05"    # she makes for the door before she has answered him


def leaving(chosen, whose, line, face, title, on, night, flags=None):
    """the ways out of the house (More Friends' 367, the door, and 350, the bath: this game's 358 and 341) while he waits
    for her answer: the Kappa spoke there. on: the script itself; night: the birthdays' evenings too;
    flags: those that say so (hers unless given: lumina_wife.py)"""
    f = romance.FLAG; waits = " || ".join(f"Func03E({m}) == 1" for m in flags or [f[m] for m in ((380, 382, 383, 384) if night else (380,))])
    facing = "" if night else " && GetEntityFacing(0) == 0"
    says = lambda k: f"TalkMessage(LEAVE_{k})"
    body = "".join(f"    const LEAVE_{k} = \"{t}\"\n" for k, t in enumerate(line))
    body += f"    if Func03E({chosen}) == 1 && ({waits}){facing}\n    {{\n        TalkOpen()\n"
    for k, w in enumerate(whose):                                        # the last: with no flag of his own, the King
        if w is not None: body += f"        {'else ' if k else ''}if Func03E({w}) == 1\n        {{\n"
        else: body += "        else\n        {\n"
        body += f"            Proc030({face[k]})\n            Proc02D({title[k]})\n            {says(k)}\n        }}\n"
    return heart.show(body, set(face)) + f"        TalkClose()\n        exit\n    }}\n    Proc038({on})\n"

# the Kappa's cucumbers: the others' feast on the table, and their cookies (by how much they love her)
SHARED_EDITS = {
    1392: [("Proc13D(0, 288, 112, 1, Func13F(2))", "Proc13D(0, 288, 112, 1, Func13F(143))"),
           ("Proc13D(1, 304, 112, 1, Func13F(2))", "Proc13D(1, 304, 112, 1, Func13F(61))")],
    1158: [("if Func089(32) >= 40000\n            {\n                Func059(2, 1)", "if Func089(32) >= 40000\n            {\n                Func059(140, 1)"),
           ("if Func089(32) < 40000\n            {\n                Func059(2, 1)", "if Func089(32) < 40000\n            {\n                Func059(139, 1)")],
} | {sid: [("Proc13D(0, 288, 123, 2, Func13F(2))", "Proc13D(0, 288, 123, 2, Func13F(143))"),         # the birthdays' evenings
           ("Proc13D(1, 304, 124, 2, Func13F(2))", "Proc13D(1, 304, 124, 2, Func13F(84))")] for sid in (877, 886, 895)
} | {sid: [("Proc048(2)", "Proc049(Func126())")] for sid in (865, 867)}                             # the anniversary's present: as the others' (598)


def home_from_clinic(text):
    """the news ends at home at 17:00: the game's clock jump (Proc0F7) puts its own people by their days, but not him, who stayed
    where the scene had left him, not in the house (Rock: Seth, 2026-12-28). As the wives' (lumina_wife.clinic): the house loaded
    again, the farmer by the table as ever (Seth, 2026-12-28), he put where his day has him then (the kitchen), so that he is drawn, and
    then by the clock"""
    from . import lumina
    end = "    Proc12A()\n    Proc0F7(17, 0)\n    Proc035(2, 1)\n"; assert text.count(end) == 1
    return text.replace(end, "    Proc12A()\n    Proc0F7(17, 0)\n    Proc016(29, 327, 112)\n    SetEntityPosition(0, 327, 112, 2)\n"
                        f"    SetEntityAnim(0, 402)\n    SetEntityPosition({KAPPA_ENTITY}, 112, 76, 2)\n    SetEntityAnim({KAPPA_ENTITY}, {KAPPA_STAND})\n"
                        f"{lumina.BY_CLOCK('    ')}    Proc035(2, 1)\n")


def home_again(text):
    """the anniversaries end with the house loaded again, he left as the scene had him: he walked on from there, through the wall and
    away (Griffin's morning, 2026-12-28). Put as home_from_clinic does, where his morning
    has him (by the table), and by the clock"""
    from . import lumina
    text, k = re.subn(r"(?m)^( *)SetEntityPosition\(0, 327, 112, 2\)\n(?= *Proc035\(2, 1\)\n)",
                      lambda m: f"{m[0]}{m[1]}SetEntityPosition({KAPPA_ENTITY}, 256, 152, 2)\n{m[1]}SetEntityAnim({KAPPA_ENTITY}, {KAPPA_STAND})\n{lumina.BY_CLOCK(m[1])}", text)
    assert k == 1, k
    return text


def source(sid, face, title, lines=None, fix=None, name="King", glad=None, worried=None):
    """worried: his portrait so, for one with a town husband's scenes (town_husband.py)"""
    from . import king, nickname, town_husband
    town = name in town_husband.LINES and sid in town_husband.TOWN
    ours = sid in festivals.SCENES                                       # the moon festival's and the fireworks' (festivals.py)
    text = festivals.text(sid, name) if ours else town_husband.text(sid) if town else (ROOT / f"analysis/scripts/mfomt/{sid:04}.mary").read_text(encoding="latin-1")
    text = re.sub(r"\n *case \n *\{\n *\}", "", text)                   # the decompiler's empty case (no number, no body)
    for old, new in romance.EDITS.get(sid, []) if not town else []:                          # the Kappa's: he stays at the farm (special.EDITS)
        assert text.count(old) == 1, (sid, old); text = text.replace(old, new)
    if sid in rings.HERS and not town: text = rings.HERS[sid](text)                   # as romance.compile_source: her ring from him
    for old, new in SHARED_EDITS.get(sid, []) if not town else []:
        assert text.count(old) == 1, (sid, old); text = text.replace(old, new)
    if sid == 1392: text = text.replace(f"Proc032({KAPPA_ENTITY})", "")   # the Kappa's: his at the end, by his portraits
    for n, t in (town_husband.LINES[name][sid] if town else (LINES if lines is None else lines).get(sid, {})).items():
        if not t.endswith("birthday"): king.check(t)
        text, k = re.subn(rf'(?m)^    const MESSAGE_{n} = ".*"$', lambda m: f'    const MESSAGE_{n} = "{t}"', text); assert k == 1, (sid, n)
    assert "Kappa" not in "".join(re.findall(r'(?m)^    const .*$', text)), sid
    if sid == 860: text = nickname.in_wedding(text, name, title, (face, glad or face))
    text = naming.back(text, KAPPA_ENTITY)
    if "Proc0A6(" in text: text = romance.keep_music(text)
    if sid == 902: text = home_from_clinic(text)
    if sid in (865, 867, 872): text = home_again(text)
    if sid == 910 and not town: text = town_husband.held(text)          # (the others': town_husband.text)
    if fix: text = fix(sid, text)                                        # another's own changes (Rock's church: rock.church)
    # a moment after each move to another place (Proc016, and Proc06B with it) before the scene puts him: people.c swaps him into
    # Lumina's place a frame after the place is made (ds_guests), and the scene would put her there instead (the wedding: no King)
    text = re.sub(r"(?m)^( *)(Proc016\(.*\)\n(?: *Proc06B\(\)\n)?)", lambda m: f"{m[1]}{m[2]}{m[1]}Proc037(12)\n", text)   # (SWAP_OUT 8 frames: from the valley)
    # the facing SetEntityPosition gives does not hold for him (the wedding: his back to the camera at the start, Seth
    # 2026-12-23); SetEntityFacing, which turns him, after he is put and given his picture
    text = re.sub(rf"(?m)^( *)(SetEntityPosition\({KAPPA_ENTITY}, .*, (\d+)\)\n *SetEntityAnim\({KAPPA_ENTITY}, \d+\)\n)",
                  lambda m: f"{m[1]}{m[2]}{m[1]}SetEntityFacing({KAPPA_ENTITY}, {m[3]})\n", text)
    if town or ours: text = text.replace(f"Proc030({town_husband.GLAD})", f"Proc030({glad or face})").replace(f"Proc030({town_husband.WORRIED})", f"Proc030({worried or face})")
    text = text.replace(f"Proc030({KAPPA_FACE})", f"Proc030({face})").replace(f"Proc02D({KAPPA_NAME})", f"Proc02D({title})")
    return heart.show(text, {face, glad, worried} - {None})


def add(b, place, face, title, stand, chosen, lines=None, fix=None, name="King", glad=None, worried=None):
    """his scenes into the builder b: place, face, title, stand: his place, portrait, name, standing animation; chosen: the
    flag of her having chosen him (None: not wrapped here: people.py's dispatch between his and Rock's); lines: another's
    (Rock's, rock.SCENE_LINES) instead of his; fix(sid, text): another's changes to a scene's text; name, glad: whose question of a nickname (nickname.py), and his
    pleased portrait for it"""
    from . import lumina, nickname, people, town_husband
    town = town_husband.TOWN if name in town_husband.LINES else {}
    scenes = SCENES + festivals.SCENES + (town_husband.FALL, town_husband.AFTER) * bool(town)
    numbers = {sid: b.script() for sid in scenes}
    maps = {"entity": lambda v: place if v == KAPPA_ENTITY else special.ENTITY.get(v, v),
            "person": lambda v: special.ENTITY.get(v, v),            # 98, the Kappa's records: his once she has chosen him
            "flag": lambda v: nickname.ASKED if v == nickname.SCENE_ASKED else v if v == lumina.AGAIN_FLAG else romance.FLAG.get(v, v if v < 56 else romance.ZERO),
            "anim": lambda v: stand if v == KAPPA_STAND else stand + 4 if town and v == town_husband.KAPPA_WALK else v if v >= people.ANIM else romance.ANIM.get(v),   # (ours: as they are)
            "article": lambda v: romance.ARTICLE.get(v), "script": lambda v: numbers.get(v, romance.SCRIPT.get(v, 0))}
    for sid in scenes:
        parts = typos.fix("mfomt", town.get(sid, sid), girl_text.chunks(romance.compile_text(source(sid, face, title, lines, fix, name, glad, worried)), 0))   # as her_script
        gaps = set(); parts = translate.translate(parts, maps, lambda k, v: gaps.add((k, v)))
        assert not {g for g in gaps if not str(g[1]).startswith("computed")}, (sid, gaps)
        b.raw[numbers[sid]] = translate.pack(rings.held_up(parts, romance.compile_text, romance.RINGS))
    if chosen is not None:
        for sid in STARTED: b.wraps[romance.SCRIPT[sid]] = (chosen, numbers[sid])
    return numbers
