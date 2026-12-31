"""The Moon Viewing Festival and the fireworks with the girl's husband of the valley (Seth, 2026-12-26): Griffin, Rock or the
Harvest King. More Friends' Kappa, whose married life is theirs, keeps neither, so another bachelor who loved her enough
asked her, married, to see the moon. The scenes are the town husbands' (1322-1324 and 1271, 1272), with him as the partner,
written for king_scenes.source and add as the Kappa's: More Friends' numbers, him 32, his face 98. Married to him only:
engaged, the evenings are as they were."""
import re
import romance
from . import bar_married, king, places

DAY, SIT, ASK, BEACH, WATCH, HELLO = 9322, 9323, 9324, 9271, 9272, 9273   # their numbers in these sources (the file's + 8000)
SCENES = (DAY, SIT, ASK, BEACH, WATCH, HELLO)
FACE, GLAD, WORRIED = 98, 9998, 9999                                     # as town_husband.py's
LINES = {
    "Griffin": {
        "ASK": r"Hey, \xFF).\r\nNice moon tonight, huh?\r\nWant to sit a while?\x05", "YES": r"All right. I know a good\r\nspot.\x05",
        "NO": r"That so... Well, there's\r\nalways next year.\x05", "MOON_A": r"...Real pretty.\x05",
        "MOON_B": r"A moon like this calls for\r\na slow song. I should've\r\nbrought my guitar.\x05",
        "MOON_C": r"I'm no good with words...\r\nbut I'm glad you're here,\r\n\xFF).\x05",
        "EAT": r"Moon Dumplings?\r\nYou made these for me?\x05\x0CMunch, munch...\r\nThey're good. Thank you.\x05",
        "HELLO": r"There you are. I found us a\r\ngood spot. Come on, they're\r\nabout to start.\x05",
        "FIRE_A": r"They're loud, all right...\r\nbut I don't mind.\x05", "FIRE_B": r"All quiet again, huh?\r\nLet's come back next year.\r\nYou and me.\x05"},
    "Rock": {
        "ASK": r"Hey, \xFF)!\r\nCheck out that moon!\r\nLet's watch it together!\x05", "YES": r"Yeah! I saved us the best\r\nseats!\x05",
        "NO": r"Aww, for real?\r\nWhat a bummer...\x05", "MOON_A": r"Whoa! It's huge!\x05",
        "MOON_B": r"Sitting around and doing\r\nnothing... This is my kind\r\nof festival!\x05",
        "MOON_C": r"The moon's cool, but\r\nyou're way cooler,\r\n\xFF)!\x05",
        "EAT": r"Moon Dumplings? For me?\r\nAwesome!\x05\x0CMunch, munch...\r\nSo good! You're the best!\x05",
        "HELLO": r"There you are! Come on,\r\nhurry! They're gonna\r\nstart!\x05",
        "FIRE_A": r"Whoa! Did you see that one?\r\nThat was awesome!\x05", "FIRE_B": r"Aw, it's over already?\r\nWe're so coming back next\r\nyear!\x05"},
    "Carter": {
        "ASK": r"Ah, \xFF)! Look at\r\nthat moon. Won't you sit\r\nwith an old digger?\x05", "YES": r"Splendid! I've found the\r\nideal spot.\x05",
        "NO": r"I see... Well, the moon\r\nwill keep. It always has.\x05", "MOON_A": r"Magnificent...\x05",
        "MOON_B": r"The ancients held feasts\r\nunder this very moon. I've\r\nfound the cups to prove it!\x05",
        "MOON_C": r"I look down all day long. I\r\nshould look up more often.\r\nEspecially with you here.\x05",
        "EAT": r"Moon Dumplings?\r\nYou made these for me?\x05\x0CMunch, munch...\r\nThese are a real treasure!\x05",
        "HELLO": r"There you are! I've staked\r\nout a spot for us. Hurry,\r\nthey're about to start!\x05",
        "FIRE_A": r"Hahahaha! What a blast!\r\nLook at the colors!\x05", "FIRE_B": r"Whew... My neck hurts.\r\nI'm not used to looking\r\nup.\x05\x0CLet's come again next year,\r\n\xFF).\x05"},
    "King": {
        "ASK": r"So you came. My harvest\r\nmoon is out. Will you sit\r\nwith your King?\x05", "YES": r"Good. This seat is fit for\r\na queen.\x05",
        "NO": r"Hmph. You refuse a King?\r\n...Rest well, then.\x05", "MOON_A": r"Hmph. It shines almost as\r\nbrightly as my crown.\x05",
        "MOON_B": r"I have watched this moon\r\nover a thousand harvests.\x05",
        "MOON_C": r"But it never looked this\r\nfine till I had a queen\r\nbeside me.\x05",
        "EAT": r"Moon Dumplings? A gift for\r\nyour King?\x05\x0C...Munch, munch...\r\nHmph. Not bad at all.\x05",
        "HELLO": r"You're late, my queen.\r\nCome. They will not begin\r\nwithout us.\x05",
        "FIRE_A": r"Such a racket...\r\nHmph. But it is a fine\r\nsight.\x05", "FIRE_B": r"Over already? Then we shall\r\ncome again next year.\r\nThat is an order.\x05"},
}
STANDS = "    if Func040() == 1\n    {\n        SetEntityAnim(0, 402)\n    }\n    else\n    {\n        SetEntityAnim(0, 338)\n    }\n"   # her, with something in her hands or not


def say(key, face=FACE): return f"    TalkOpen()\n    Proc030({face})\n    Proc02D(32)\n    TalkMessage({key})\n    TalkClose()\n"


def read(sid): return (places.ROOT / f"analysis/scripts/mfomt/{sid - 8000:04}.mary").read_text(encoding="latin-1")


def one(text, old, new):
    assert text.count(old) == 1, (old, text.count(old)); return text.replace(old, new)


def cut(text, start, end):
    """text from start up to end"""
    i = text.index(start); return text[i:text.index(end, i)]


def text(sid, name):
    keys = {ASK: ("ASK", "YES", "NO"), SIT: ("MOON_A", "MOON_B", "MOON_C", "EAT"), HELLO: ("HELLO",), WATCH: ("FIRE_A", "FIRE_B")}.get(sid, ())
    for k in keys: king.check(LINES[name][k])
    consts = "".join(f'    const {k} = "{LINES[name][k]}"\n' for k in keys)
    if sid in (DAY, SIT, ASK, WATCH): their = read(sid)
    kept = lambda *ns: "".join(re.search(rf"(?m)^    const MESSAGE_{n} = .*\n", their)[0] for n in ns)
    if sid == DAY:
        body = "    Proc03F(468, 1)\n" + their[their.index("    Proc016("):their.rindex("}")].replace("SetEntityAnim(var_0, var_1)", "SetEntityAnim(32, 2094)")
        body = one(body, "Proc08C(var_0, 1324)", f"Proc08C(32, {ASK})").replace("(var_0,", "(32,")
    if sid == ASK:
        body = kept(5, 6, 14) + "    var var_0\n    SetEntityFacing(32, GetOppositeFacing(GetEntityFacing(0)))\n" + say("ASK") + f"""    TalkOpen()
    var_0 = TalkChoice2(MESSAGE_5, MESSAGE_6)
    TalkClose()
    if var_0 == 1
    {{
{say("YES", GLAD)}        Proc083(32)
        Proc034(2, 1)
        Proc038({SIT})
    }}
    else
    {{
{say("NO", WORRIED)}        Proc034(2, 1)
        TalkOpen()
        TalkMessage(MESSAGE_14)
        TalkClose()
        Proc0F3()
        Proc08D(32)
        Proc03F(468, 2)
        Proc083(32)
        Proc038(1056)
    }}
"""
    if sid == SIT:                                                       # each "what he says" of theirs, by who he is, his
        body = their[their.index("    Proc016("):their.rindex("}")].replace("SetEntityAnim(var_2, var_3)", "SetEntityAnim(32, 2094)")
        lines = iter((("MOON_A", FACE), ("MOON_B", FACE), ("EAT", GLAD), ("MOON_C", GLAD)))
        def his(m):
            k, face = next(lines); return f"{m[1]}TalkOpen()\n{m[1]}Proc030({face})\n{m[1]}Proc02D(32)\n{m[1]}TalkMessage({k})\n{m[1]}TalkClose()\n"
        body = re.sub(r"(?m)^( *)TalkOpen\(\)\n(?:\1Proc030\(var_\d+\)\n)?\1Proc02D\(var_2\)\n\1Proc032\(var_2\)\n\1switch var_2\n\1\{\n(?:.*\n)*?\1\}\n\1TalkClose\(\)\n", his, body)
        assert next(lines, None) is None
        body = kept(20) + "    var var_1, var_11\n" + re.sub(r"\(var_2\b", "(32", body); assert not re.search(r"\bvar_(?!1\b|11\b)", body[body.index("    Proc016"):])
    if sid == BEACH:                                                     # everyone of theirs, and him where Muffy waits for the boy
        their = read(sid); body = their[their.index("    Proc016("):their.rindex("}")]
        body = one(body, "    Proc035(2, 1)\n", "    SetEntityPosition(32, 112, 256, 3)\n    SetEntityAnim(32, 2094)\n    Proc035(2, 1)\n")
        body = one(body, "    Proc03F(458, 1)\n", f"    Proc08C(32, {HELLO})\n    Proc03F(458, 1)\n")
    if sid == HELLO:
        body = "    SetEntityFacing(32, GetOppositeFacing(GetEntityFacing(0)))\n" + say("HELLO", GLAD) + f"    Proc083(32)\n    Proc034(2, 1)\n    Proc038({WATCH})\n"
    if sid == WATCH:
        rockets = cut(their, "    PlaySong(0, 177)\n", "    if Func03E(459) == 1\n"); end = their[their.rindex("    Proc034(2, 1)\n"):their.rindex("}")]
        body = kept(11) + f"""    Proc016(1, 385, 124)
    PlayBGM(1, 12)
    SetEntityPosition(0, 385, 124, 3)
    SetEntityPosition(32, 385, 142, 3)
    SetEntityAnim(32, 2094)
    Proc035(2, 1)
{rockets}{say("FIRE_A")}{rockets}    SetEntityFacing(32, 1)
    SetEntityFacing(0, 0)
{say("FIRE_B", GLAD)}""" + one(end, "    Proc08D(3)\n", "    Proc08D(3)\n    Proc08D(32)\n")
    return f'#include "tools/mary/goodies/lib_mfomt.txt"\n\nscript {sid} Festival\n{{\n{consts}{body}}}\n'


def add(b, chosen, picks, place):
    """the ways into them, in her game: chosen: the flag of her having chosen one of them; picks: {sid: the script for whichever
    he is}; place: his"""
    his = f"Func03E(568) == 1 && Func03E({chosen}) == 1 && Func03E({romance.FLAG[379]}) == 2"; f = romance.FLAG
    # up to the summit on foot (93): the evening itself, in front of all else there
    b.wrap(93, chosen, b.script(f"""    if {his} && GetEntityFacing(0) == 1 && Func03E({f[468]}) == 0 && Func03E(1) == 2 && Func03E(2) == 13 && Func03E(3) >= 18
    {{
        Proc034(2, 1)
        Proc038({picks[DAY]})
    }}
    else
    {{
        Proc038(MOVED(93))
    }}
"""))
    # and there at once (991: this game's own for either farmer): asked whoever loves her, or is still to be had
    gate = (places.ROOT / "mod/gen/0991_goddess_moon_gate.mary").read_text(encoding="latin-1")
    gate = gate[gate.index("{\n", gate.index("\nscript ")) + 2:gate.rindex("}")]
    i = gate.rindex(" if ", 0, gate.rindex("\n", 0, gate.index("Proc03F(424, 1)"))); j = gate.rindex(" if !(", 0, i)
    gate = gate[:j] + f" if {his} || !(" + gate[j + len(" if !("):i] + f" if {his} || " + gate[i + len(" if "):]
    assert gate.count(his) == 2 and b.wraps.get(991, (bar_married.WIFE_FLAG,))[0] == bar_married.WIFE_FLAG   # (only the boy's wives', whose flag she never has)
    b.wrap(991, chosen, b.script(gate))
    for here, sid in ((1242, DAY), (1191, BEACH), (1192, WATCH)):        # and the scenes they start
        b.wrap(here, chosen, b.script(f"    if {his}\n    {{\n        Proc038({picks[sid]})\n    }}\n    else\n    {{\n        Proc038(MOVED({here}))\n    }}\n"))
    # she may go down from the summit without a word to him: he is himself again the day after, as the game sees to for its own
    b.wrap(982, chosen, b.script(f"""    if {his} && Func03E(1) == 2 && (Func03E(2) == 14 || Func03E(2) == 15)
    {{
        Proc08D({place})
    }}
    Proc038(MOVED(982))
"""))
