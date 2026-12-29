#!/usr/bin/env python3
"""Generate mod/gen/*.mary from the decompiled vanilla scripts in analysis/scripts.

0316 valley bookshelf: every resident book is readable without the GameCube link.
0467 Won's counter: he buys items at 100+ friendship, at MFoMT prices.
0814/1012 Lou is Ruby again, visits on Thursdays and teaches all ten recipes.
"""
import pathlib, re
import basement, fishpond, goddess, rings, romance, steps
ROOT = pathlib.Path(__file__).resolve().parent.parent
S = ROOT / "analysis/scripts"; OUT = ROOT / "mod/gen"
read = lambda p: p.read_text(encoding="latin-1")
WON, FRIENDSHIP, GOLDEN_LUMBER_PRICE = 29, 100, 100000

def bookshelf():
    t = read(S / "fomt/0316.mary")
    flags = {535, *range(537, 572)}
    t, n = re.subn(r"Func03E\((\d+)\) == 0", lambda m: "var_1 < 0" if int(m[1]) in flags else m[0], t)
    assert n == 72, n
    t = t.replace('"Player"', '"Connor"')
    (OUT / "0316_valley_books.mary").write_text(t, encoding="latin-1")

def defs(name):
    out = {}
    for l in read(ROOT / f"fomt/data/item/{name}.def").splitlines():
        m = re.match(r'/\*\s*([0-9A-Fa-f]+)\s*\*/\s*o\(\s*(\w+),.*?"(.*?)"', l)
        if m: out[int(m[1], 16)] = (m[2], re.sub(r"Souffl[^ ]*", "Souffle", m[3]))
    return out

def mfomt_prices():
    """{(kind, mfomt id): (price, bonus category)}; price None = refuses."""
    t = read(S / "mfomt/0934.mary")
    start, end = t.index("switch Func041()"), t.index("if var_1 == 0\n")
    prices, kind, sub = {}, None, None
    for l in t[start:end].splitlines():
        if m := re.match(r"( *)case (\d+)$", l):
            if len(m[1]) == 12: kind = int(m[2])
            else: sub = int(m[2]); prices[kind, sub] = [None, 0]
        elif (m := re.match(r"\s*var_([13]) = (\d+)$", l)) and (kind, sub) in prices:
            prices[kind, sub][0 if m[1] == "1" else 1] = int(m[2])
    adjust = t[end:t.index("    Proc039(1, var_1)")]
    return prices, adjust

def won():
    prices, adjust = mfomt_prices()
    food, art = defs("food"), defs("article")
    assert len(food) == 171 and len(art) == 95 and art[90][0] == "GOLDEN_LUMBER"
    tag = {v[0]: k for k, v in art.items()}
    # FoMT article id -> MFoMT article id. Ids agree for ordinary goods below 59.
    amap = {i: i for i in range(59) if i not in (40, 41, 42, 43, 51, 52)}
    amap |= {tag[f"ALBUM_{n}"]: 63 + n for n in range(1, 11)}
    amap |= {tag[a]: b for a, b in dict(PERFUME=86, INVITATION=89, DRESS=90, FACIAL_PACK=91, SKIN_LOTION=92,
             SUNBLOCK=93, LUMBER=94, GOLDEN_LUMBER=95, ANIMAL_FODDER=96, CHICKEN_FEED=97).items()}
    consts, cases = [], {0: [], 1: []}
    for kind, table, mapping in ((0, food, {i: i for i in food}), (1, art, amap)):
        for i, (_, name) in table.items():
            price, cat = prices.get((kind, mapping.get(i)), (None, 0))
            if price is None: continue
            if kind == 1 and i == tag["GOLDEN_LUMBER"]: price, cat = GOLDEN_LUMBER_PRICE, 99
            c = f"NAME_{kind}_{i}"; consts.append(f'    const {c} = "{name}"')
            cases[kind].append(f"case {i}\n{{\nProc03B(0, {c})\nvar_1 = {price}\nvar_3 = {cat}\n}}")
    guard = re.search(r"if (Func03E\(70\) == 1 \|\|.*)", read(S / "fomt/0467.mary"))[1]
    nl = "\n"
    (OUT / "0467_won_counter.mary").write_text(f'''#include "tools/mary/goodies/lib_fomt.txt"

script 467 EventScript_467
{{
    const BOX = "Box of Oranges\\x05"
    const HELLO = "Welcome!\\r\\n\\x05"
    const HELLO_FRIEND = "Ah, my favorite farmer!\\r\\nBuying or selling today?\\x05"
    const BUY = "Buy"
    const SELL = "Sell"
    const EMPTY = "Hold up what you want to\\r\\nsell, so I can see it.\\x05"
    const REFUSE = "Sorry, friend. I can't put\\r\\na price on that one.\\x05"
    const WORTHLESS = "That? Even I couldn't\\r\\nfind a buyer for that!\\x05"
    const OFFER = "\\xFF%, is it?\\r\\nI can pay you \\xFF&G.\\x05"
    const DEAL = "Deal"
    const NO_DEAL = "No deal"
    const THANKS = "A pleasure, as always!\\x05"
    const DECLINED = "No? My offer may change\\r\\ntomorrow, you know.\\x05"
{nl.join(consts)}
    var var_0, var_1, var_2, var_3, var_4
    if {guard}
    {{
        TalkOpen()
        TalkMessage(BOX)
        TalkClose()
        exit
    }}
    if GetEntityFacing(0) != 3 || GetEntityLocation({WON}) != 13
    {{
        TalkOpen()
        TalkMessage(BOX)
        TalkClose()
        exit
    }}
    Proc083({WON})
    TalkOpen()
    Proc030(115)
    Proc02D({WON})
    var_0 = 1
    if Func07F({WON}) >= {FRIENDSHIP}
    {{
        TalkMessage(HELLO_FRIEND)
        var_0 = TalkChoice2(BUY, SELL)
    }}
    else
    {{
        TalkMessage(HELLO)
    }}
    if var_0 == 1
    {{
        TalkClose()
        Proc034(3, 1)
        Proc090()
        Proc035(3, 1)
        exit
    }}
    if var_0 != 2
    {{
        TalkClose()
        exit
    }}
    if Func040()
    {{
        TalkMessage(EMPTY)
        TalkClose()
        exit
    }}
    var_1 = 0
    var_3 = 0
    var_4 = 1
    switch Func041()
    {{
        case 0
        {{
            var_4 = 0
            switch Func043()
            {{
{nl.join(cases[0])}
                default
                {{
                    var_4 = 1
                }}
            }}
        }}
        case 1
        {{
            var_4 = 0
            switch Func044()
            {{
{nl.join(cases[1])}
                default
                {{
                    var_4 = 1
                }}
            }}
        }}
    }}
    if var_3 != 99
    {{
{adjust}
    }}
    if var_4 == 1
    {{
        TalkMessage(REFUSE)
    }}
    else if var_1 <= 0
    {{
        TalkMessage(WORTHLESS)
    }}
    else
    {{
        Proc039(1, var_1)
        TalkMessage(OFFER)
        var_0 = TalkChoice2(DEAL, NO_DEAL)
        if var_0 == 1
        {{
            TalkMessage(THANKS)
            TalkClose()
            Proc046()
            Proc0F0(var_1)
            Proc08A({WON}, 10)
            exit
        }}
        TalkMessage(DECLINED)
    }}
    TalkClose()
}}
''', encoding="latin-1")
    print("Won buys", len(cases[0]), "foods and", len(cases[1]), "articles; refuses",
          [v[0] for k, v in art.items() if f"NAME_1_{k} " not in nl.join(consts)])

OUTFITS = ["Blue", "Red", "Green", "Yellow", "Purple", "Orange", "Pink", "Black", "White"]

def mirror():
    """0350: vanilla remarks, plus changing clothes. Outfit number is kept in flags 570/571."""
    t = read(S / "fomt/0350.mary")
    names = "".join(f'    const C_{n.upper()} = "{n}"\n' for n in OUTFITS)
    wear = "\n".join(f"case {i}\n{{\nProc03F(570, {i % 4})\nProc03F(571, {i // 4})\n}}" for i in range(len(OUTFITS)))
    head = f'''    const M_LOOK = "Look in the mirror"
    const M_CHANGE = "Change clothes"
    const M_MORE = "More"
    const M_BACK = "Never mind"
    const M_DONE = "That's more like it!\\x05"
{names}    var pick, color
    TalkOpen()
    pick = TalkChoice2(M_LOOK, M_CHANGE)
    if pick == 2
    {{
        color = 0 - 1
        pick = TalkChoice6(C_BLUE, C_RED, C_GREEN, C_YELLOW, C_PURPLE, M_MORE)
        if pick >= 1 && pick <= 5
        {{
            color = pick - 1
        }}
        else if pick == 6
        {{
            pick = TalkChoice5(C_ORANGE, C_PINK, C_BLACK, C_WHITE, M_BACK)
            if pick >= 1 && pick <= 4
            {{
                color = pick + 4
            }}
        }}
        TalkClose()
        if color < 0
        {{
            exit
        }}
        Proc034(2, 1)
        switch color
        {{
{wear}
        }}
        SetEntityFacing(0, 0)
        Proc037(10)
        Proc035(2, 1)
        TalkOpen()
        TalkMessage(M_DONE)
        TalkClose()
        exit
    }}
    TalkClose()
    if pick != 1
    {{
        exit
    }}
'''
    marker = "    if !(Func03E(3) == 0 && Func03E(4) == 0)\n"
    assert t.count(marker) == 1
    (OUT / "0350_mirror.mary").write_text(t.replace(marker, head + marker), encoding="latin-1")

def ruby():
    """0814 introduction and 1012 conversation of the Inn's Thursday visitor."""
    t = read(S / "fomt/0814.mary")
    for old, new in (("My name's Lou.", "My name's Ruby."),
                     (r"""I'm at the Inn here every \r\nMonday, so come by if you\r\nwant to sell something! \x05""",
                      r"""I'm at the Inn here every\r\nThursday. Come and see me,\r\nI know lots of recipes!\x05""")):
        assert t.count(old) == 1, old
        t = t.replace(old, new)
    (OUT / "0814_ruby_intro.mary").write_text(t, encoding="latin-1")
    # Recipes were handed out one per GameCube link; now she teaches the next one whenever asked.
    t = read(S / "fomt/1012.mary")
    for old, new in (("Func07A(1) == 0 && Func03E(509) >= 1 && Func03E(508) != 10", "Func03E(508) < 10"),
                     ("if Func03E(510) > 0 && Func03E(508) != 10", "if Func03E(508) < 10"),
                     ("        Proc07C(1)\n        Proc03F(509, Func03E(509) - 1)\n", ""),
                     ("            Proc03F(510, Func03E(510) - 1)\n        }\n    }\n    else\n", "        }\n    }\n    else\n")):
        assert t.count(old) == 1, old
        t = t.replace(old, new)
    t = re.sub(r"(?m)^(\s*)case *$", r"\1default", t)
    (OUT / "1012_ruby.mary").write_text(t, encoding="latin-1")

def patched(sid, name, *subs, consts=None):
    """Copy a vanilla script, replacing exact snippets (old, new[, count])."""
    t = read(S / f"fomt/{sid:04}.mary")
    for old, new, *n in subs:
        assert t.count(old) == (n[0] if n else 1), (sid, old, t.count(old))
        t = t.replace(old, new)
    if consts:
        i = t.index("{\n") + 2
        t = t[:i] + "".join(f'    const {k} = "{v}"\n' for k, v in consts.items()) + t[i:]
    t = re.sub(r"(?m)^(\s*)case *$", r"\1default", t)
    (OUT / f"{sid:04}_{name}.mary").write_text(t, encoding="latin-1")

# Beach house: variable 19 = owned (engine), 569 = Kai lives there. Keep in step with mod/asm/beach.s.
HOUSE, RESIDENT = "Func03E(19) == 1", "Func03E(569) == 1"
MARRIED = "Func03E(126) == 2 || Func03E(127) == 2"

def beach_house():
    # Ordering and building it is in mod/asm/gotz.s. Gotz's lines while he works on the beach:
    patched(1028, "gotz",
            ("                            var_2 == 1\n", ""),  # vanilla typo, see Kai
            ("                case 7, 17, 29, 37\n", """                case 1
                {
                    if Func085(27) == 0
                    {
                        Proc030(172)
                        TalkMessage(G_WORK)
                    }
                    else
                    {
                        Proc030(173)
                        TalkMessage(G_WORK_TWO)
                    }
                }
                case 7, 17, 29, 37
"""),
            consts=dict(
        G_WORK=r"Building on sand is tricky.\r\nGotta set the posts deep.\x05",
        G_WORK_TWO=r"Kai keeps coming by to\r\nwatch. He must really like\r\nthis spot.\x05"))
    # Kai asks to move in, once a day until the player agrees
    ask = f"""        else if {HOUSE} && Func03E(569) == 0 && Func085(26) == 0
        {{
            Proc030(153)
            TalkMessage(K_ASK)
            if {MARRIED}
            {{
                TalkMessage(K_ASK_TWO)
            }}
            else
            {{
                TalkMessage(K_ASK_ONE)
            }}
            var_0 = TalkChoice2(K_YES, K_NO)
            if var_0 == 1
            {{
                Proc03F(569, 1)
                Proc030(154)
                TalkMessage(K_THANKS)
            }}
            else
            {{
                TalkMessage(K_OK)
            }}
            Proc083(26)
        }}
        else
        {{
            switch GetEntityLocation(26)
            {{
                case 35
                {{
                    Proc030(154)
                    if Func085(26) == 0
                    {{
                        TalkMessage(K_HOME)
                    }}
                    else if {MARRIED}
                    {{
                        TalkMessage(K_HOME_TWO)
                    }}
                    else
                    {{
                        TalkMessage(K_HOME_ONE)
                    }}
                }}
"""
    patched(1025, "kai",
            ("                            var_2 == 1\n", ""),  # vanilla typo: a comparison with no effect, which mary rejects
            ("        else\n        {\n            switch GetEntityLocation(26)\n            {\n", ask),
            ("                        Proc030(153)\n                        TalkMessage(MESSAGE_31)\n",
             f"""                        Proc030(153)
                        if {RESIDENT}
                        {{
                            TalkMessage(K_BEACH)
                        }}
                        else
                        {{
                            TalkMessage(MESSAGE_31)
                        }}
"""),
            consts=dict(
        K_ASK=r"Hey, \xFF!! That new\r\nhouse on the beach is yours,\r\nright? What a place!\x05\x0CI've always dreamed of\r\nliving on this beach all\r\nyear long.\x05",
        K_ASK_ONE=r"What do you say? Could I\r\nlive there?\x05",
        K_ASK_TWO=r"What do you say? Could\r\nPopuri and I live there?\x05",
        K_YES="Sure, move in!", K_NO="Not right now",
        K_THANKS=r"Really?! You're the best,\r\n\xFF!!\x05\x0CI'll keep the Beach House\r\nopen all year, too!\x05",
        K_OK=r"That's cool. Just tell me\r\nif you change your mind.\x05",
        K_HOME=r"Come on in! It's your house,\r\nafter all!\x05",
        K_HOME_ONE=r"I fall asleep to the sound\r\nof the waves every night.\x05",
        K_HOME_TWO=r"Popuri loves it here. And\r\nnow she can see her family\r\nany time she wants!\x05",
        K_BEACH=r"I get to see this beach in\r\nevery season now. Thanks,\r\n\xFF!!\x05"))
    home = """            switch GetEntityLocation(3)
            {
                case 35
                {
                    Proc030(8)
                    if Func085(3) == 0
                    {
                        TalkMessage(P_HOME)
                    }
                    else
                    {
                        TalkMessage(P_HOME_2)
                    }
                }
                case 29
"""
    patched(993, "popuri", ("            switch GetEntityLocation(3)\n            {\n                case 29\n", home),
            consts=dict(P_HOME=r"Hi, \xFF!!\r\nIsn't it pretty here?\x05",
                        P_HOME_2=r"I don't have to leave town\r\nanymore. I'm so happy!\r\nThank you!\x05"))
    sid, old, new = fishpond.SIGN; patched(sid, "pond_sign", (old, new))
    # sign, and Kai's hello and goodbye around summer
    patched(493, "lodge_sign", ("    Proc024(MESSAGE_0)\n", f"    if {RESIDENT}\n    {{\n        Proc024(OPEN)\n    }}\n    else\n    {{\n        Proc024(MESSAGE_0)\n    }}\n"),
            consts=dict(OPEN=r"Kai's Beach House\r\nOpen All Year\r\nClosed Sunday\x05\x0CHours: 11AM-1PM and\r\n5-7PM. \x05"))
    patched(797, "kai_hello", ("    TalkMessage(MESSAGE_0)\n", f"    if {RESIDENT}\n    {{\n        TalkMessage(SUMMER)\n    }}\n    else\n    {{\n        TalkMessage(MESSAGE_0)\n    }}\n"),
            consts=dict(SUMMER=r"It's summer, \xFF!!\r\nThe best time of year! Come\r\nand see me at the beach.\x05"))
    patched(798, "kai_goodbye",
            (f"    if {MARRIED}\n", f"    if {RESIDENT}\n    {{\n        TalkMessage(STAY)\n    }}\n    else if {MARRIED}\n"),
            ("    TalkMessage(MESSAGE_2)\n", f"    if {RESIDENT}\n    {{\n        TalkMessage(STAY_BYE)\n    }}\n    else\n    {{\n        TalkMessage(MESSAGE_2)\n    }}\n"),
            consts=dict(STAY=r"Summer's over, but this\r\nyear I'm not going anywhere!\x05\x0CThanks for the house,\r\n\xFF!!\x05", STAY_BYE=r"See you at the beach!\x05"))

    # his bed and diary once he lives there (426 is the calendar, which anyone may read)
    theirs = lambda rest: (rest, f"""    if {RESIDENT}
    {{
        TalkOpen()
        if {MARRIED}
        {{
            TalkMessage(THEIRS)
        }}
        else
        {{
            TalkMessage(HIS)
        }}
        TalkClose()
        exit
    }}
""" + rest)
    patched(425, "beach_bed", theirs("    if GetEntityFacing(0) == 3\n"),
            consts=dict(THEIRS=r"This is Kai and Popuri's\r\nbed now.\x05", HIS=r"This is Kai's bed now.\x05"))
    patched(428, "beach_diary", theirs("    Proc034(3, 1)\n"),
            consts=dict(THEIRS=r"It's Kai and Popuri's diary.\r\nBetter not read it!\x05", HIS=r"It's Kai's diary.\r\nBetter not read it!\x05"))

# Variable 568 = 1 when the player is a girl. mod/asm/hooks.s reads it to draw her. 3 asks map_hook to fill in
# what was picked on the boy or girl page (mod/asm/gender.c), which ran before this game's variables existed.
def opening():
    patched(867, "opening", ("    Proc016(2, 330, 150)\n", "    Proc03F(568, 3)\n    Proc016(2, 330, 150)\n"))

# Back to Nature: at the altar the bride turns out to be the girl the player met as a child.
# She says it before her own vow.
VOWS = {"popuri": [(r"I will make a \r\ngreat wife. \x05",  # stiff on its own, odd after the promise
                    r"And you really came back!\r\nI'm going to be the best\r\nwife ever!\x05")],
        "ann": [(r"I'll do my best. \x05",
                 r"No more waiting, OK? I'll\r\ncook for you and make you\r\nlaugh every single day!\x05")],
        "mary": [(r"Let\x81fs make a happy family.\x05",  # Seth's wording
                  r"I knew I loved you from\r\nthe day I met you,\r\n\xFF!.\x05")],
        "karen": [(r"I know you'll make \r\nboth of us very happy. \x05",
                   r"You sure made me wait!\r\nNow you're stuck with me\r\nfor good!\x05")],
        "elli": [(r"Let\x81fs make a happy family!\x05",
                  r"You kept your promise.\r\nNow let me take care of\r\nyou, always!\x05")]}

def weddings():
    for sid, name in ((34, "karen"), (44, "popuri"), (55, "ann"), (64, "mary"), (78, "elli")):
        patched(sid, f"wedding_{name}",
                ("    TalkMessage(MESSAGE_1)\n", "    TalkMessage(PROMISE)\n    TalkMessage(MESSAGE_1)\n"),
                *VOWS.get(name, []),
                consts=dict(PROMISE=goddess.PROMISE))

# The birth: the original stands Elli (the nurse) half under the storage chest; the girl's scenes are moved in romance.py
def births():
    for sid, name in ((659, "popuri"), (660, "ann"), (662, "karen"), (663, "mary")):
        patched(sid, f"birth_{name}", ("SetEntityPosition(21, 430, 148, 1)", "SetEntityPosition(21, 406, 148, 1)"),
                (r"Women really are stronger\r\nthan men!...\x05", r"This is the miracle of \r\nlife.\x05"))      # the Doctor; Seth's wording

# The bed: a wife leaves chocolate on Winter 14, a husband (script 1299 is his in the girl's game) cookies on Spring 14
# (the Kappa, Won and the Gourmet, and so the valley's husbands, were not asked after here: More Friends' 351 asks, 2026-12-26)
def bed():
    import romance
    special = " || ".join(f"Func03E({romance.FLAG[m]}) == 2" for m in (379, 390, 401))
    patched(342, "bed", ("Func03E(111) == 2 || Func03E(371) == 2)\n                {\n                    Proc038(1299)", f"Func03E(111) == 2 || Func03E(371) == 2 || Func03E(568) == 1 && ({special}))\n                {{\n                    Proc038(1299)"),
            ("if var_0 == 3 && (var_1 == 14 ", "if (Func03E(568) == 1 && var_0 == 0 || Func03E(568) != 1 && var_0 == 3) && (var_1 == 14 "))

# Fall 14, Year 1: telling Carter about the winery's part-time job. Three lines were left in German.
def carter():
    patched(1024, "carter", ("                            var_2 == 1\n", ""),     # a slip of the game's, does nothing; mary refuses it
            (r"Ein Teilzeitjob auf dem\r\nWeingut h[o]rt sich nach\r\neiner Menge Spa[b] an.\x05",
                             r"Is something on your mind?\x05"),          # he no longer knows of the job before he is told
            (r'"I think Cliff needs that job\r\nmore than I do. \x05', r'"A part-time job at the\r\nwinery? That sounds like\r\na lot of fun.\x05\x0C'
                             r"But I think Cliff needs it\r\nmore than I do.\x05"),
            ("Von Job erz[a]hlen.", "Tell him about the job."), ("Nicht erz[a]hlen.", "Don't tell him."))

# Mary's first line of the day for the 60 days after the birth was still a guess from the pregnancy
def mary():
    patched(1014, "mary", (r"I have an intuition it's \r\ngoing to be a boy.\x05", r"My intuition was right...\r\nI knew he'd be a boy.\x05"))

# The TV at 4:44 AM: a page full of fours (unlucky in Japan) and curses that nothing could leave, and which this game's
# font cannot draw. Now it flickers, shows its fours, and switches itself off. One script run is one broadcast.
def tv_444():
    flicker = "".join(f"    Proc0FF({n})\n    Proc037(5)\n" for n in (16, 3, 0, 12, 16, 8, 1, 26, 16))
    (OUT / "1032_tv_444.mary").write_text("""#include "tools/mary/goodies/lib_fomt.txt"

script 1032 EventScript_1032
{
    const MESSAGE_0 = "444444444444444444444444\\r\\n444444444444444444444444\\r\\n4444444444 4:44 44444444\\x05"
    const MESSAGE_1 = "4444 CURSE 4444444444444\\r\\n4444444444444 CURSE 4444\\r\\n4444444 CURSE 4444444444\\x05"
    const MESSAGE_2 = "......\\x05\\x0CThe TV switched itself\\r\\noff...\\x05"
""" + flicker + """    TalkMessage(MESSAGE_0)
    TalkMessage(MESSAGE_1)
    Proc100()
    TalkMessage(MESSAGE_2)
    TalkClose()
}
""", encoding="latin-1")

# The Harvest Goddess lives with her husband (goddess.py)
def harvest_goddess():
    for name, text in goddess.scenes(romance.GODDESS_NAMED).items(): (OUT / f"{name}.mary").write_text(text, encoding="latin-1")

# The child's first steps with each of the five wives (steps.py)
def first_steps():
    for sid, (name, who) in steps.WIVES.items(): patched(sid, f"steps_{name}", *steps.edits(who))

# The seven rings (rings.py): added to the scripts above and to the game's own
def seven_rings():
    made = lambda sid: next(iter(OUT.glob(f"{sid:04}_*.mary")), None)
    def source(sid): return made(sid).read_text(encoding="latin-1") if made(sid) else re.sub(r"(?m)^(\s*)case *$", r"\1default", read(S / f"fomt/{sid:04}.mary"))
    for sid, text in rings.his(source, romance.RINGS).items(): (made(sid) or OUT / f"{sid:04}_rings.mary").write_text(text, encoding="latin-1")

OUT.mkdir(exist_ok=True); [p.unlink() for p in OUT.glob("*_rings.mary")]; harvest_goddess(); first_steps(); carter(); mary(); tv_444(); births(); bed(); bookshelf(); won(); mirror(); ruby(); beach_house(); weddings(); opening(); basement.ending(patched, romance.STAND_FLAGS); seven_rings()
