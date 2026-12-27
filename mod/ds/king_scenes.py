"""The Harvest King as the girl's husband (Seth, 2026-12-22): his wedding, his days at the farm and the family's scenes.

They are More Friends' scenes of the Kappa (the special husband who lives at the farm, as the King does), with the King in
them: his place (people.py's, which holds him outside the valley once she has chosen him) for the Kappa, his name and
portrait, his standing animation, and his own lines; everyone else's lines are kept. Her scripts start the Kappa's scenes
by the Kappa's flags, which are the King's once she has chosen him (people.c); each scene they start is wrapped so that,
chosen, the King's plays instead (places.Builder's wraps)."""
import re
import girl_text, romance, special, translate, typos
from . import places

ROOT = places.ROOT
KAPPA_ENTITY, KAPPA_NAME, KAPPA_FACE, KAPPA_STAND = 32, 32, 98, 2094      # More Friends' numbers
# his: those the others start (her 983 and 168, More Friends' 1051 and 177), and the talks those give him and the child
SCENES = (860, 865, 867, 872, 877, 879, 886, 888, 895, 897, 902, 905, 910)
STARTED = (860, 865, 872, 877, 886, 895, 902, 905, 910)
KING_DAY = "The King's birthday"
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
}


def source(sid, face, title, lines=None, fix=None, name="King", glad=None):
    from . import king, nickname
    text = (ROOT / f"analysis/scripts/mfomt/{sid:04}.mary").read_text(encoding="latin-1")
    text = re.sub(r"\n *case \n *\{\n *\}", "", text)                   # the decompiler's empty case (no number, no body)
    for old, new in romance.EDITS.get(sid, []):                          # the Kappa's: he stays at the farm (special.EDITS)
        assert text.count(old) == 1, (sid, old); text = text.replace(old, new)
    for n, t in (LINES if lines is None else lines).get(sid, {}).items():
        if not t.endswith("birthday"): king.check(t)
        text, k = re.subn(rf'(?m)^    const MESSAGE_{n} = ".*"$', lambda m: f'    const MESSAGE_{n} = "{t}"', text); assert k == 1, (sid, n)
    assert "Kappa" not in "".join(re.findall(r'(?m)^    const .*$', text)), sid
    if sid == 860: text = nickname.in_wedding(text, name, title, (face, glad or face))
    if fix: text = fix(sid, text)                                        # another's own changes (Rock's church: rock.church)
    # a moment after each move to another place (Proc016, and Proc06B with it) before the scene puts him: people.c swaps him into
    # Lumina's place a frame after the place is made (ds_guests), and the scene would put her there instead (the wedding: no King)
    text = re.sub(r"(?m)^( *)(Proc016\(.*\)\n(?: *Proc06B\(\)\n)?)", lambda m: f"{m[1]}{m[2]}{m[1]}Proc037(12)\n", text)   # (SWAP_OUT 8 frames: from the valley)
    # the facing SetEntityPosition gives does not hold for him (the wedding: his back to the camera at the start, Seth
    # 2026-12-23); SetEntityFacing, which turns him, after he is put and given his picture
    text = re.sub(rf"(?m)^( *)(SetEntityPosition\({KAPPA_ENTITY}, .*, (\d+)\)\n *SetEntityAnim\({KAPPA_ENTITY}, \d+\)\n)",
                  lambda m: f"{m[1]}{m[2]}{m[1]}SetEntityFacing({KAPPA_ENTITY}, {m[3]})\n", text)
    return text.replace(f"Proc030({KAPPA_FACE})", f"Proc030({face})").replace(f"Proc02D({KAPPA_NAME})", f"Proc02D({title})")


def add(b, place, face, title, stand, chosen, lines=None, fix=None, name="King", glad=None):
    """his scenes into the builder b: place, face, title, stand: his place, portrait, name, standing animation; chosen: the
    flag of her having chosen him (None: not wrapped here: people.py's dispatch between his and Rock's); lines: another's
    (Rock's, rock.SCENE_LINES) instead of his; fix(sid, text): another's changes to a scene's text; name, glad: whose question of a nickname (nickname.py), and his
    pleased portrait for it"""
    from . import nickname, people
    numbers = {sid: b.script() for sid in SCENES}
    maps = {"entity": lambda v: place if v == KAPPA_ENTITY else special.ENTITY.get(v, v),
            "person": lambda v: special.ENTITY.get(v, v),            # 98, the Kappa's records: his once she has chosen him
            "flag": lambda v: nickname.ASKED if v == nickname.SCENE_ASKED else romance.FLAG.get(v, v if v < 56 else romance.ZERO),
            "anim": lambda v: stand if v == KAPPA_STAND else v if v >= people.ANIM else romance.ANIM.get(v),   # (ours: as they are)
            "article": lambda v: romance.ARTICLE.get(v), "script": lambda v: numbers.get(v, romance.SCRIPT.get(v, 0))}
    for sid in SCENES:
        parts = typos.fix("mfomt", sid, girl_text.chunks(romance.compile_text(source(sid, face, title, lines, fix, name, glad)), 0))   # as her_script
        gaps = set(); parts = translate.translate(parts, maps, lambda k, v: gaps.add((k, v)))
        assert not {g for g in gaps if not str(g[1]).startswith("computed")}, (sid, gaps)
        b.raw[numbers[sid]] = translate.pack(parts)
    if chosen is not None:
        for sid in STARTED: b.wraps[romance.SCRIPT[sid]] = (chosen, numbers[sid])
    return numbers
