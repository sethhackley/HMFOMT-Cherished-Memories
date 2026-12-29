"""The Harvest Goddess as a wife who lives in the farmhouse and calls the farmer what he asks her to.

In the original she turns every nickname down, leaves on the wedding day and only drops in for a scene now and then.
Here she has a wife's day (mod/asm/husband.c: in the main room, the kitchen from 11:00 to 18:00, in bed from 20:00), a
daily talk, presents and a picture in bed, and her scenes no longer begin and end with her appearing and vanishing.
gen_scripts.py calls scenes(), romance.py talk() and build.py raw() and bed()."""
import pathlib, re, struct
import steps

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARRIED = "Func03E(371) == 2"
STAND, GIVE, ASLEEP, AWAKE = 1641, 1649, 2700, 2704    # the last two: four directions each, drawn by bed(), only for the boy
BYTES = [(0x21C6, 7, 1)]                               # 1 = she has asked what to call him (older saves: 0)
LOVED, LIKED = (3, 9, 41, 56, 66, 143), (*range(0, 3), *range(4, 15), 40, 42, 43, *range(47, 54), 55, 62, 75, *range(84, 93), 100, 101, 104, 113, 115, 139, 140, 142, 144, 145, 148, 150, 169)
BAD = (45, 54, *range(154, 160))                       # foods; the rest is fine
G_LIKED, G_BAD, G_JUNK = (4, *range(24, 37), 63), (89, 91, 92), (17, 48, 49, 50, 56, 57, 58)
G_NO = (37, 38, 39, *range(59, 63), *range(64, 79), 80, 82, 84, 93, 94)    # not for giving away, as with the other wives

TEXT = {
    # presents
    "BIRTHDAY": r"You remembered my birthday!\r\nI've had so many of them...\x05\x0CThis one's the best yet.\r\nThank you, \xFF)!\x05",
    "LOVE": r"For me? Oh, this is my\r\nvery favorite!\x05\x0CI used to wait by the spring\r\nhoping for one of these!\x05",
    "LIKE": r"What a lovely offering...\r\nI mean, present!\r\nThank you!\x05",
    "FINE": r"Thank you, \xFF).\r\nThat's sweet of you.\x05",
    "BAD": r"Um... Is this an offering?\r\nI'm not sure what to do\r\nwith it.\x05",
    "JUNK": r"You know, people throw\r\nthings like this in my\r\nspring, too... Hmph!\x05",
    "JEWEL": r"How pretty! Does it suit\r\nme? I'll wear it while I\r\nbless the crops!\x05",
    "DRESS": r"A dress? I've worn this one\r\nfor three hundred years!\x05\x0CIt's about time I had\r\nsomething new. Thank you!\x05",
    "LOTION": r"Goddesses don't get\r\nwrinkles, you know...\x05\x0CBut I'm happy that you\r\nthought of me!\x05",
    "PERFUME": r"It smells just like a field\r\nof flowers in Spring!\r\nI love it!\x05",
    "COOKIES": r"Are these for the Spring\r\nThanksgiving Festival?\r\nYou made them for me?\x05\x0CTee hee! I'll eat them\r\nall by myself!\x05",
    "ANIMAL": r"Animals tell me\r\neverything, you know.\x05\x0CThis one says you're\r\nvery kind!\x05",
    "FEATHER": r"A Blue Feather? But we're\r\nalready married, silly!\x05",
    # the nickname, on the wedding day or, in a game in which they already were married, at the next talk
    "ASK": r"I've been thinking... You\r\nwanted me to call you\r\nsomething special, right?\x05\x0CI was just shy back then.\r\nSo, what should I call you?\x05",
    "SELF": "Just my name", "HONEY": "Honey", "DARLING": "Darling", "OTHER": "Other",
    "N_SELF": r"\xFF! is\r\na cute name, come to\r\nthink of it.\x05",
    "N_HONEY": r"Honey...? Mmm, that sounds\r\nso sweet! I like it!\x05",
    "N_DARLING": r"Darling...! Ooh, just saying\r\nit makes flowers bloom in\r\nmy heart!\x05",
    "N_WHAT": r"Something else is better?\r\nLike what?\x05",
    "N_OTHER": r"\xFF)? What a\r\nwonderful name! It suits\r\nyou perfectly.\x05",
    "N_DONE": r"So, from now on I'll call\r\nyou \xFF).\x05",
    # at home
    "WALKS": r"Did you see that?\r\n\xFF* is walking!\x05",
    "STARRY": r"Tomorrow is the Starry Night\r\nFestival. Let's spend it\r\ntogether, OK?\x05",
    "P1": r"We're going to be parents!\r\nEven I didn't see that\r\ncoming!\x05",
    "P1B": r"The Harvest Sprites are so\r\nexcited, they won't stop\r\ndancing.\x05",
    "P2": r"Do you think our child will\r\nhave green hair?\x05",
    "P2B": r"I can hear a tiny heart\r\nbeating. It sounds like\r\nrain on the leaves.\x05",
    "P3": r"My tummy is getting so big!\r\nIt's a lot harder to float\r\nnow.\x05",
    "P3B": r"The flowers lean toward me\r\nwhen I walk by. They know,\r\ntoo!\x05",
    "P4": r"I have a feeling we'll meet\r\nour baby very soon.\x05",
    "P4B": r"Stay close to me today, OK,\r\n\xFF)?\x05",
    "C1": r"Shh... \xFF* is\r\nfast asleep.\x05",
    "C1B": r"\xFF* smiles when I\r\nmake flowers bloom over his\r\nbed.\x05",
    "C2": r"\xFF* gets into\r\neverything! I looked away\r\nand he was under the table!\x05",
    "C2B": r"He crawls so fast. Maybe he\r\nwants to help you in the\r\nfield?\x05",
    "C3": r"He pulls himself up on the\r\nchairs. He'll be walking\r\nany day now!\x05",
    "C3B": r"Should I help him with a\r\nlittle magic? Just a\r\nteensy bit?\x05",
    "C4": r"\xFF* follows me\r\neverywhere on his little\r\nlegs!\x05",
    "C4B": r"He toddled up to a flower\r\nand said hello to it. He\r\ntakes after me!\x05",
    "C5": r"\xFF* was talking to\r\nthe Harvest Sprites! I think\r\nhe can see them.\x05",
    "C5B": r"Do you think he'll be a\r\nfarmer, like you? Or a god,\r\nlike me?\x05",
    "SAD": r"Hmph. Even a goddess gets\r\nlonely, you know.\x05",
    "SADB": r"I left my spring to live\r\nhere with you. Talk to me a\r\nlittle more, OK?\x05",
    "SUN": r"Good morning, \xFF)!\r\nThe sun feels wonderful\r\ntoday.\x05",
    "RAIN": r"Good morning, \xFF)!\r\nThe crops are so happy\r\nabout the rain.\x05",
    "SNOW": r"Good morning, \xFF)!\r\nThe whole farm is asleep\r\nunder the snow.\x05",
    "M1": r"Don't work too hard today.\r\nGoddess's orders!\x05",
    "M2": r"I asked the soil to be nice\r\nto you today.\x05",
    "M3": r"I can bless a whole harvest,\r\nbut I still can't make\r\ntoast...\x05",
    "HOME": r"Welcome home, \xFF)!\x05",
    "HOME2": r"You're back! Are you hungry?\r\nI picked some berries.\x05",
    "D1": r"Living in a house is so much\r\nfun! There's a roof and\r\neverything!\x05",
    "D2": r"The Harvest Sprites asked\r\nwhen I'm coming home. I told\r\nthem I AM home!\x05",
    "D3": r"I still look after the\r\nspring, you know. I can hear\r\nit from here.\x05",
    # in bed, in a scene
    "NIGHT": r"Good night, \xFF).\r\nSweet dreams!\x05", "NIGHTB": r"I'll ask the stars to watch\r\nover you tonight.\x05", "NIGHT_SAD": r"I'm going to sleep now.\r\nHmph.\x05",
    "PUMPKIN": r"Today is the Pumpkin\r\nFestival! I made treats out\r\nof a giant pumpkin!\x05\x0CIt grew when I sneezed.\r\nEat up, \xFF)!\x05",
    "GOO": r"Goo-goo!\x05",
    # fireworks and full moon
    "FIREDAY": r"The fireworks are tonight!\r\nLet's watch them together\r\nat the beach, OK?\x05",
    "MOONDAY": r"The moon will be full\r\ntonight. Meet me on top of\r\nMother's Hill after six!\x05",
    "FIRE_HI": r"There you are, \xFF)!\r\nI saved you a spot. Look,\r\nthey're starting!\x05",
    "FIRE_A": r"They bloom like flowers,\r\nall over the sky!\x05\x0CI've never made any that\r\nbig. I'm a little jealous!\x05",
    "FIRE_B": r"I used to watch them from\r\nmy spring, all by myself.\x05\x0CIt's so much nicer here\r\nwith you, \xFF).\x05",
    "MOON_ASK": r"Look, \xFF)! The moon\r\nis showing off tonight.\r\nShall we sit together?\x05",
    "MOON_YES": r"Yay! I know the best spot\r\non the whole mountain.\x05",
    "MOON_NO": r"Oh... Even the moon looks\r\nsad now.\x05",
    "MOON_A": r"It's so beautiful...\r\nLike a big, round egg!\x05",
    "MOON_B": r"The moon and I are old\r\nfriends, you know. She says\r\nhello!\x05",
    "MOON_C": r"I've watched a thousand\r\nmoons, but this is my\r\nfavorite one, \xFF).\x05",
    "MOON_EAT": r"Moon Dumplings? For me?\r\nThis beats any offering\r\nI've ever had!\x05",
}

def check(key, t):
    """28 characters a line, with the longest names (12), 3 lines a page."""
    for page in re.split(r"\\x05\\x0C|\\x05\\r\\n|\\x05", t):
        lines = page.split(r"\r\n"); assert len(lines) <= 3, (key, page)
        for l in lines: assert len(re.sub(r"\\xFF[!)*]", "N" * 12, l)) <= 28, (key, l)

def consts(*keys): return "".join(f'    const {k} = "{TEXT[k]}"\n' for k in keys)

# --- pieces of script
def say(who, *lines): return "TalkOpen()\n" + "".join(f"Proc02D({who})\nProc030({face})\nTalkMessage({k})\n" for face, k in lines) + "TalkClose()\n"
NOD = "SetEntityAnim(0, 510)\nProc037(60)\nif Func040()\n{\nSetEntityAnim(0, 402)\n}\nelse\n{\nSetEntityAnim(0, 338)\n}\n"
NAME_KEYS = ("SELF", "HONEY", "DARLING", "OTHER", "N_SELF", "N_HONEY", "N_DARLING", "N_WHAT", "N_OTHER", "N_DONE")
def nickname(named):
    case = lambda n, body: f"case {n}\n{{\n{body}}}\n"
    return (f"TalkOpen()\nvar_0 = TalkChoice4(SELF, HONEY, DARLING, OTHER)\nTalkClose()\nswitch var_0\n{{\n"
            + case(1, 'Proc129("\\xFF!")\n' + say(31, (57, "N_SELF"), (57, "N_DONE")))
            + case(2, 'Proc129("Honey")\n' + say(31, (57, "N_HONEY"), (57, "N_DONE")))
            + case(3, 'Proc129("Darling")\n' + say(31, (57, "N_DARLING"), (57, "N_DONE")))
            + case(4, say(31, (56, "N_WHAT")) + "Proc034(3, 1)\nProc0A6(5, 0)\nProc06B()\nProc035(3, 1)\n" + say(31, (57, "N_OTHER"), (57, "N_DONE")))
            + f"}}\nProc03F({named}, 1)\n" + NOD)

# --- her scenes, from the original's source
VANISH = re.compile(r" *PlaySong\(0, 190\)\n *SetEntityPosition\(70, GetEntityX\(31\), GetEntityY\(31\) \+ \d, 0\)\n *Proc010\(70, 3\)\n *SetEntityAnim\(70, 1068\)\n"
                    r" *Proc036\(1, 0\)\n *Proc036\(1, 0\)\n *Proc034\(1, 1\)\n *Proc00F\(70\)\n *Proc00F\(31\)\n *Proc037\(30\)\n *Proc035\(1, 1\)\n")
APPEAR = re.compile(r" *PlaySong\(0, 190\)\n *SetEntityPosition\(70, GetEntityX\(0\).*\n *Proc010\(70, 3\)\n *SetEntityAnim\(70, 1068\)\n *Proc036\(1, 0\)\n *Proc036\(1, 0\)\n"
                    r" *Proc034\(1, 1\)\n *Proc00F\(70\)\n( *SetEntityPosition\(31, .*\n *SetEntityAnim\(31, 1641\)\n) *Proc035\(1, 1\)\n(?: *Proc037\(60\)\n)?(?: *Proc011\(0, 2, 0\)\n *Proc037\(60\)\n)?")
HMM = (r'Hmm...\r\nBye now.\x05', r'Hmm...\r\nThink again!\x05')

def read(sid): return (ROOT / f"analysis/scripts/fomt/{sid:04}.mary").read_text(encoding="latin-1")

def scene(sid, name, *subs, vanish=0, appear=0, add="", var=None):
    t = read(sid)
    for old, new in subs: assert t.count(old) == 1, (sid, old, t.count(old)); t = t.replace(old, new)
    t, n = VANISH.subn("", t); assert n == vanish, (sid, n)
    if appear:                                          # she is there when the picture comes up
        her = APPEAR.search(t)[1]; t, n = APPEAR.subn("", t); assert n == 1, (sid, n)
        t = t.replace("    Proc035(2, 1)\n", her + "    Proc035(2, 1)\n", 1)
    i = t.index("{\n") + 2; t = t[:i] + add + t[i:]
    if var: t = re.sub(r"(?m)^(?=    (?!const|var)\S)", f"    var {var}\n", t, count=1)
    for k, v in re.findall(r'(?m)^    const (\w+) = "(.*)"$', t):
        if v not in read(sid): check((sid, k), v)
    t = re.sub(r"(?m)^(\s*)case *$", r"\1default", t)
    return f"{sid:04}_goddess_{name}", t

def partner(sid, name, var, anim, face, *keys):
    """The moon festival scripts: whoever was picked, the Goddess takes the place when she is the wife. One case for her in every switch."""
    t = read(sid); last = re.compile(rf"( *)case 21\n *{{\n(?:.*\n)*?\1}}\n"); i = t.index(f"    switch {var}\n")
    head, t = t[:i] + f"    if {MARRIED}\n    {{\n        {var} = 31\n    }}\n", t[i:]
    bodies = iter(([] if not face else ["".join(f"var_{n} = 57\n" for n in range(3, 10))]) + [f"{anim} = {STAND}\n"] + [f"Proc030({f})\nTalkMessage({k})\n" for f, k in keys])
    t = last.sub(lambda m: m[0] + f"case 31\n{{\n{next(bodies)}}}\n", t); assert next(bodies, None) is None, sid
    t = head + t; i = t.index("{\n") + 2
    return f"{sid:04}_goddess_{name}", re.sub(r"(?m)^(\s*)case *$", r"\1default", t[:i] + consts(*dict.fromkeys(k for _, k in keys)) + t[i:])

ROCKETS = "".join(f"PlaySong(0, 177)\nProc037(60 * 3)\nPlaySong(0, 178)\nProc12B({c})\n" for c in ("31, 0, 0", "0, 0, 31", "0, 31, 0"))
def festivals():
    beach = f"    else if Func03E(415) == 6\n    {{\n        SetEntityPosition(31, 385, 142, 3)\n        SetEntityAnim(31, {STAND})\n    }}\n"
    karen = "        SetEntityPosition(25, 385, 142, 3)\n        SetEntityAnim(25, 1982)\n    }\n"
    after = f"""    else if Func03E(415) == 6
    {{
        {say(31, (57, "FIRE_A"))}{ROCKETS}SetEntityFacing(31, 1)
        SetEntityFacing(0, 0)
        {say(31, (57, "FIRE_B"))}Proc08A(31, 1000)
        Proc034(2, 1)
        TalkOpen()
        TalkMessage(MESSAGE_2)
        TalkClose()
        Proc0F3()
        {"".join(f"Proc08D({n})" + chr(10) for n in (21, 20, 7, 25, 23, 19, 26, 12, 2, 3))}Proc03F(414, 2)
    }}
"""
    end = "    else\n    {\n        PlaySong(0, 177)\n"
    return [
        scene(1191, "fireworks_day", ("    Proc035(2, 1)\n", f"    if {MARRIED}\n    {{\n        SetEntityPosition(31, 112, 256, 3)\n        SetEntityAnim(31, {STAND})\n    }}\n    Proc035(2, 1)\n")),
        scene(1192, "fireworks", ("    Proc016(1, 385, 124)\n", f"    if {MARRIED} && Func03E(415) == 0\n    {{\n        Proc03F(415, 6)\n    }}\n    Proc016(1, 385, 124)\n"),
              (karen, karen + beach), (end, after + end), add=consts("FIRE_A", "FIRE_B")),
        scene(93, "moon_gate", ("&& Func089(21) >= 30000 || Func03E(111) == 2)\n", f"&& Func089(21) >= 30000 || Func03E(111) == 2) || {MARRIED}\n")),
        scene(991, "moon_gate", ("|| Func03E(111) == 2) && Func089(21) >= 30000)\n", f"|| Func03E(111) == 2) && Func089(21) >= 30000) || {MARRIED}\n")),
        partner(1242, "moon_day", "var_0", "var_1", False),
        partner(1243, "moon", "var_1", "var_2", True, (57, "MOON_A"), (57, "MOON_B"), *[(57, f"MOON_{k}") for k in ("C", "EAT", "C", "EAT", "C", "C", "C")]),
        partner(1244, "moon_ask", "var_1", "var_2", True, (57, "MOON_ASK"), (57, "MOON_YES"), (58, "MOON_NO")),
    ]

# every bride's words before her vow (the other five: weddings() in gen_scripts.py)
PROMISE = (r"Do you remember when you\r\nfirst came to Mineral Town\r\nas a kid...?\x05"
           r"\x0CYou met a girl who played\r\nwith you all day and made\r\nyou promise to come back.\x05"
           r"\x0CI want you to know...\r\nThat girl was me.\x05")

def scenes(named):
    """Sources for mod/gen {file name: text}."""
    wed = read(848); a = wed.index("    TalkOpen()\n    var_0 = TalkChoice4("); b = wed.index("    Proc011(0, 6, 0)\n", a)
    fallen = "    else if Func03E(111) == 2\n    {\n        SetEntityPosition(21, 440, -48, 0)\n        SetEntityAnim(21, 2204)\n    }\n"
    in_bed = (fallen, fallen + f"    else if {MARRIED}\n    {{\n        SetEntityPosition(31, 440, -48, 0)\n        SetEntityAnim(31, {ASLEEP})\n    }}\n")
    still = "if Func040()\n{\nSetEntityAnim(0, 402)\n}\nelse\n{\nSetEntityAnim(0, 338)\n}\n"
    pumpkin = f"""    if {MARRIED}
    {{
        Proc016(29, 288, 148)
        SetEntityPosition(0, 304, 208, 1)
        {still}SetEntityPosition(31, 288, 99, 0)
        SetEntityAnim(31, {STAND})
        if Func03E(378) == 2 && Func03E(46) >= 60
        {{
            SetEntityPosition(35, 304, 96, 0)
            if Func03E(47) == 1
            {{
                SetEntityAnim(35, 615)
            }}
            else
            {{
                SetEntityAnim(35, 619)
            }}
        }}
        Proc13D(0, 288, 120, 2, Func13F(143))
        Proc13D(1, 304, 121, 2, Func13F(139))
        Proc035(2, 1)
        {still.replace("402", "454").replace("338", "342")}Proc00A(0, 148, 1)
        Proc00C(0)
        Proc008(0, 295, 1)
        Proc00C(0)
        {still}SetEntityFacing(0, 1)
        Proc037(60)
        {say(31, (57, "PUMPKIN"))}if Func03E(378) == 2 && Func03E(46) >= 60
        {{
            {say(35, (19, "GOO"))}Proc080(35, 20)
        }}
        Proc083(31)
        Proc08A(31, 1000)
        {NOD}Proc037(60)
        Proc034(2, 1)
        Proc13E(0)
        Proc13E(1)
        TalkOpen()
        TalkMessage(MESSAGE_10)
        TalkClose()
        Proc03F(437, 2)
        Proc038(988)
        exit
    }}
"""
    night = f"""    if {MARRIED} && var_4 >= 20 && !(var_1 == 2 && var_2 == 13)
    {{
        SetEntityAnim(31, {AWAKE})
        Proc037(15)
        if Func089(31) < 40000
        {{
            {say(31, (58, "NIGHT_SAD"))}}}
        else if Func085(31) == 0
        {{
            {say(31, (57, "NIGHT"))}}}
        else
        {{
            {say(31, (57, "NIGHTB"))}}}
        Proc083(31)
        SetEntityAnim(31, {ASLEEP})
        Proc037(15)
        exit
    }}
"""
    out = [
        scene(848, "wedding", (wed[a:b], nickname(named)), ("    TalkMessage(MESSAGE_1)\n", "    TalkMessage(PROMISE)\n    TalkMessage(MESSAGE_1)\n"),
              (r"I love you, \r\n\xFF!. \x05", r"A goddess never forgets a\r\npromise. I love you,\r\n\xFF!.\x05"), ("    Proc011(0, 6, 0)\n    Proc037(60)\n    TalkOpen()\n", "    TalkOpen()\n"),
              ("    Proc011(0, 2, 0)\n    Proc037(60)\n", "    Proc037(30)\n"), ("    Proc037(30)\n    Proc011(0, 6, 0)\n    Proc037(60)\n", NOD),
              (r"I forgot to tell you, but\r\nI\x81fm very busy with Harvest\r\nGoddess duties. \x05\x0CI won't be able to come\r\nhome much, so you'll have\r\nto do everything, OK? \x05",
               r"I'll still have my Harvest\r\nGoddess duties, but I can do\r\nthose from anywhere.\x05\x0CFrom now on, I'm going to\r\nlive right here with you!\x05"),
              (r"Bye, now!\x05", r"I've never had a house\r\nbefore. This will be fun!\x05"),
              (r".......\r\nI wonder when she'll come \r\nhome...?\x05", r"Tomorrow is the first day\r\nof our new life together!\x05"), vanish=1, add=consts(*NAME_KEYS) + f'    const PROMISE = "{PROMISE}"\n'),
        scene(849, "day", (r"\xFF!, \r\nDo you", r"\xFF), \r\nDo you"), *[(f"{who} birthday? \\r\\nHmm...\\r\\nBye now.", f"{who} birthday? \\r\\nHmm...\\r\\nThink again!") for who in ("My", "Your")], vanish=3, appear=1),
        scene(851, "present", vanish=1),
        scene(852, "cottage", (r"Good morning, \xFF!.", r"Good morning, \xFF)."), vanish=1, appear=1),
        scene(862, "news", (r"It seems as though I'm \r\npregnant, \xFF!. \r\nBye now. \x05", r"\xFF), guess what!\r\nIt seems as though I'm\r\npregnant.\x05\x0CYou're going to be a father!\x05"),
              ("    Proc011(0, 6, 0)\n    Proc037(60)\n    Proc083(31)\n", "    Proc011(0, 2, 0)\n    Proc037(60)\n" + NOD + "    Proc083(31)\n"), vanish=1, appear=1),
        scene(863, "birth", (r"That's a good name. \x05\x0CPlease look after him. \r\nI have to get back to being\r\nthe Harvest Goddess now.\x05",
                             r"That's a good name. \x05\x0CWelcome to the world,\r\nlittle one. We'll take good\r\ncare of you!\x05"),
              ("    Proc011(0, 6, 0)\n    Proc037(60)\n", NOD), vanish=1, appear=1),
        scene(864, "steps", (r"Well, now that \r\n\xFF* is \r\nstanding, I'll be off. \x05", r"Look at him go! Oh, I'm so\r\nproud of both my boys!\x05"), ("SetEntityPosition(31, 348, 148, 1)", "SetEntityPosition(31, 364, 148, 1)"), vanish=1, appear=1),
        scene(866, "fall", (r"Now that \xFF*'s\r\nboo-boo has been healed,\r\nI' ll be going now. Bye.\x05", r"Now that \xFF*'s\r\nboo-boo has been healed,\r\nlet's all go back to bed.\x05"), vanish=1, appear=1),
        scene(1306, "starry", (r"with you forever, \r\n\xFF!.\x05", r"with you forever, \r\n\xFF).\x05")),
        scene(1299, "present_bed", in_bed, (r"\xFF!, I brought \r\nsomething nice for you!", r"\xFF), I made \r\nsomething nice for you!")),
        scene(1307, "stocking", in_bed),
        scene(341, "bath", ("        Proc030(56)\n        Proc02D(31)\n        TalkMessage(MESSAGE_1)\n        TalkClose()\n        exit\n    }\n    else if Func03E(180)",
                            "        Proc030(56)\n        Proc02D(31)\n        TalkMessage(MESSAGE_0)\n        TalkClose()\n        exit\n    }\n    else if Func03E(180)")),
        scene(343, "bed", ("    if var_0 == 1\n    {\n        if Func03E(76) == 2\n", night + "    if var_0 == 1\n    {\n        if Func03E(76) == 2\n"), add=consts("NIGHT", "NIGHTB", "NIGHT_SAD")),
        scene(1293, "pumpkin", ("    Proc016(29, 288, 148)\n", pumpkin + "    Proc016(29, 288, 148)\n"), add=consts("PUMPKIN", "GOO")),
        scene(168, "door", ("            if Func03E(76) == 2 || Func03E(85) == 2 || Func03E(95) == 2 || Func03E(103) == 2 || Func03E(111) == 2\n",
                            f"            if Func03E(76) == 2 || Func03E(85) == 2 || Func03E(95) == 2 || Func03E(103) == 2 || Func03E(111) == 2 || {MARRIED}\n")),
    ] + festivals()
    out = dict(out); at = next(k for k in out if k.startswith("0864")); out[at] = steps.goddess(out[at])
    return out

# --- the three dinners' talks, which the decompiler cannot read: the vanishing is blanked out in the code itself
PUFF = re.compile(rb"\x23\x00\x22\xbe\x00\x21\x1b\0\0\0\x23\x46\x23\x1f\x21\x03\0\0\0\x23\x1f\x21\x04\0\0\0\x23..\x23\x00\x21\x02\0\0\0.{20,60}?\x23\x1f\x21\x0f\0\0\0\x23\x1e\x21\x36\0\0\0\x23\x01\x23\x01\x21\x34\0\0\0", re.S)
def raw(sid, parts):
    if sid not in (855, 858, 861): return parts
    out, seen = [], 0
    for name, d in parts:
        if name == b"CODE":
            d, seen = PUFF.subn(lambda m: b"\0" * len(m[0]), d)
        elif name == b"STR ":
            n = struct.unpack_from("<I", d)[0]; offs = struct.unpack_from(f"<{n}I", d, 4); base = 4 + 4 * n
            lines = [d[base + o:d.index(b"\0", base + o)].replace(b"\xff!, ", b"\xff), ").replace(b"Bye now.", b"Think again!").replace(b"My anniversary", b"My birthday") for o in offs]
            new, body = [], b""
            for l in lines: new.append(len(body)); body += l + b"\0"
            d = struct.pack(f"<I{n}I", n, *new) + body
        out.append([name, d])
    assert seen == {855: 2, 858: 4, 861: 4}[sid], (sid, seen)
    return out

# --- at her spring: the talk cannot be decompiled, so her husband gets a copy of it with other lines {number: (beginning of the old, new)}
SPRING = {
    0: ("Well, if it isn't", r"Boo! It's me, \xFF)!\x05\x0CAn offering on my birthday?\r\nYou're so sweet!\x05\x0C"),
    1: ("Well, if it isn't", r"Boo! It's me, \xFF)!\x05\x0CYou know you can just give\r\nme presents at home, right?\x05\x0CBut thank you for the\r\noffering!\x05\x0C"),
    2: ("Well, if it isn't", r"Hi, \xFF)!\r\nI heard you coming up the\r\npath.\x05\x0CAn offering on my birthday,\r\njust like old times!\x05\x0C"),
    3: ("Well, if it isn't", r"Hi, \xFF)!\r\nI felt you by my spring, so\r\nI came running.\x05\x0CThank you for the offering!\x05\x0C"),
    59: ("Since you've come", r"You've brought me so many\r\nofferings, \xFF).\x05\x0CTake this Power Berry, with\r\nall my love!\x05"),
    60: ("I won't be giving", r"That was the last one, but\r\ncome visit me here anyway!\x05"),
    61: ("Since you've come", r"You've brought me so many\r\nofferings, I should grant\r\nyou a wish.\x05\x0CIs there a girl you like?\r\nJust asking!\x05"),
    62: ("Oh! I see you are", r"It's me? Hee hee! I knew it!\x05\x0CHere, take this instead.\x05"),
    63: ("Come again any", r"Come by any time. It's your\r\nspring, too!\x05\x0C"),
    89: ("Since you've come", r"You've brought me so many\r\nofferings, \xFF).\x05\x0CI picked this White Grass\r\njust for you!\x05"),
    90: ("By the way, I just", r"By the way, I just loved\r\nthat last offering!\x05\x0CSee you at home!\x05"),
    91: ("By the way, I really", r"By the way, I really liked\r\nthat last offering.\x05\x0CSee you at home!\x05"),
    92: ("By the way, I didn't", r"By the way, that last\r\noffering was all right.\x05\x0CSee you at home!\x05"),
    93: ("By the way, I really didn't", r"By the way, I didn't really\r\nlike that last offering.\x05\x0CSee you at home.\x05"),
    94: ("By the way, I really", r"By the way, I hated that\r\nlast offering! You should\r\nknow me better by now!\x05\x0CSee you at home. Hmph!\x05"),
    96: ("By the way, that last", r"By the way, that last\r\noffering left me cold.\x05\x0CSee you at home!\x05"),
}
def spring():
    import girl_text, translate, typos
    d = (ROOT / "roms/fomt.gba").read_bytes(); parts = typos.fix("fomt", 571, girl_text.chunks(d, struct.unpack_from("<I", d, 0xF89D4 + 4 * 571)[0] - 0x08000000))
    for part in parts:
        if part[0] != b"STR ": continue
        lines = girl_text.strings(part[1])
        for k, (old, new) in SPRING.items():
            assert lines[k].startswith(old.encode()), (k, lines[k]); check(k, new); lines[k] = new.encode().decode("unicode_escape").encode("latin-1")
        pool = [l + b"\0" for l in lines]
        part[1] = struct.pack(f"<{len(pool) + 1}I", len(pool), *(sum(map(len, pool[:i])) for i in range(len(pool)))) + b"".join(pool)
    return translate.pack(parts)

def spring_pick(number): return f"""#include "tools/mary/goodies/lib_fomt.txt"
script {number} GoddessSpring
{{
    if {MARRIED}
    {{
        Proc038({number + 2})
    }}
    else
    {{
        Proc038({number + 1})
    }}
}}
"""

# --- her daily talk
def talk(number, named):
    cases = lambda nums, v: f"case {', '.join(map(str, nums))}\n{{\nvar_1 = {v}\n}}\n"
    H = "Func03E(3)"; block = lambda cond, body, word="else if": f"{word} {cond}\n{{\n{body}}}\n"
    line = lambda face, k: f"Proc030({face})\nProc032(31)\nTalkMessage({k})\n"
    pair = lambda a, b, fa=57, fb=57: f"if Func085(31) == 0\n{{\n{line(fa, a)}}}\nelse\n{{\n{line(fb, b)}}}\n"
    some = lambda *ks: f"switch Func03D(0, {len(ks) - 1})\n{{\n" + "".join(f"case {i}\n{{\n{line(f, k)}}}\n" for i, (f, k) in enumerate(ks)) + "}\n"
    gifts = [(1, 57, "LOVE", 9), (2, 57, "LIKE", 3), (3, 57, "FINE", 1), (4, 58, "BAD", -3), (5, 58, "JUNK", -9), (7, 57, "ANIMAL", 1),
             (9, 57, "JEWEL", 3), (10, 57, "DRESS", 3), (11, 57, "PERFUME", 9), (12, 56, "LOTION", 3), (14, 57, "COOKIES", 20)]
    love = {1: 500, 2: 300, 3: 100, 4: -500, 5: -800, 7: 100, 9: 300, 10: 300, 11: 800, 12: 300, 14: 1000}
    keys = [k for k in TEXT if k not in ("NIGHT", "NIGHTB", "NIGHT_SAD", "PUMPKIN", "GOO") and not k.startswith(("MOON_", "FIRE_A", "FIRE_B"))]
    return f"""#include "tools/mary/goodies/lib_fomt.txt"
script {number} GoddessTalk
{{
{consts(*keys)}    var var_0, var_1, var_2, var_3
    if {MARRIED} && Func03E(414) == 1 && GetEntityLocation(0) == 1
    {{
        SetEntityFacing(31, GetOppositeFacing(GetEntityFacing(0)))
        {say(31, (57, "FIRE_HI"))}Proc083(31)
        Proc03F(415, 6)
        Proc034(2, 1)
        Proc038(1192)
    }}
    else if {MARRIED} && Func03E(424) == 1 && GetEntityLocation(0) == 8
    {{
        Proc038(1244)
    }}
    else if {MARRIED}
    {{
        var_3 = GetEntityFacing(31)
        SetEntityAnim(31, {STAND})
        SetEntityFacing(31, GetOppositeFacing(GetEntityFacing(0)))
        var_1 = 0
        switch Func041()
        {{
            case 0
            {{
                switch Func043()
                {{
                    {cases(LOVED, 1)}{cases(sorted({*LIKED} - {139, 140}), 2)}{cases(BAD, 4)}case 139, 140
                    {{
                        if Func03E(1) == 0 && Func03E(2) == 14 && Func03E(388) == 0
                        {{
                            var_1 = 14
                        }}
                        else
                        {{
                            var_1 = 2
                        }}
                    }}
                    default
                    {{
                        var_1 = 3
                    }}
                }}
            }}
            case 1
            {{
                switch Func044()
                {{
                    {cases(G_LIKED, 2)}{cases(G_BAD, 4)}{cases(G_JUNK, 5)}{cases(G_NO, 0)}{cases((44, 45, 46, 47), 9)}{cases((85,), 10)}{cases((81,), 11)}{cases((86, 87, 88), 12)}default
                    {{
                        var_1 = 3
                    }}
                }}
            }}
            case 2, 3
            {{
                var_1 = 7
            }}
        }}
        if Func03E({named}) == 0 && Func03E(379) != 1
        {{
            {say(31, (56, "ASK"))}{nickname(named)}Proc083(31)
        }}
        else if var_1 != 0
        {{
            TalkOpen()
            Proc02D(31)
            if Func07E(31) && (var_1 == 1 || var_1 == 2 || var_1 == 3 || var_1 >= 9)
            {{
                {line(57, "BIRTHDAY")}}}
            else
            {{
                switch var_1
                {{
                    {"".join(f"case {n}{chr(10)}{{{chr(10)}{line(face, k)}}}{chr(10)}" for n, face, k, _ in gifts)}}}
            }}
            TalkClose()
            var_0 = 0
            var_2 = 0
            if Func088(31) == 0 || var_1 == 14
            {{
                switch var_1
                {{
                    {"".join(f"case {n}{chr(10)}{{{chr(10)}var_0 = {f}{chr(10)}var_2 = {love[n]}{chr(10)}}}{chr(10)}" for n, _, _, f in gifts)}}}
                if Func07E(31)
                {{
                    var_0 *= 5
                    var_2 *= 5
                }}
            }}
            Proc080(31, var_0)
            Proc08A(31, var_2)
            if var_1 == 14
            {{
                Proc03F(388, 1)
            }}
            if var_1 != 7
            {{
                Proc046()
            }}
            Proc087(31)
        }}
        else
        {{
            TalkOpen()
            Proc02D(31)
            if Func05D() && Func04F() == 75
            {{
                {line(57, "FEATHER")}}}
            {block("Func03E(379) == 1", line(57, "WALKS"))}{block("Func03E(1) == 3 && Func03E(2) == 23", line(57, "STARRY"))}{block("Func03E(6) == 0 && Func03E(1) == 1 && Func03E(2) == 24 && Func03E(414) == 0 && Func085(31) == 0", line(57, "FIREDAY"))}{block("Func03E(6) == 0 && Func03E(1) == 2 && Func03E(2) == 13 && Func03E(424) == 0 && Func085(31) == 0", line(57, "MOONDAY"))}{block("Func089(31) < 40000", pair("SAD", "SADB", 58, 58))}else if Func03E(377) == 2 && Func03E(378) == 0 && {H} < 12
            {{
                {block("Func03E(50) < 9", pair("P1", "P1B"), "if")}{block("Func03E(50) < 40", pair("P2", "P2B"))}{block("Func03E(50) < 59", pair("P3", "P3B"))}else
                {{
                    {pair("P4", "P4B")}}}
            }}
            else if Func03E(378) == 2 && {H} < 12
            {{
                {block("Func03E(46) < 60", pair("C1", "C1B"), "if")}{block("Func03E(46) < 110", pair("C2", "C2B"))}{block("Func03E(47) == 0", pair("C3", "C3B", 57, 56))}{block("Func03E(46) < 230", pair("C4", "C4B"))}else
                {{
                    {pair("C5", "C5B")}}}
            }}
            else if {H} < 12
            {{
                if Func085(31) == 0
                {{
                    {block("Func03E(6) == 0", line(57, "SUN"), "if")}{block("Func03E(1) == 3", line(57, "SNOW"))}else
                    {{
                        {line(57, "RAIN")}}}
                }}
                else
                {{
                    {some((57, "M1"), (56, "M2"), (58, "M3"))}}}
            }}
            else
            {{
                if Func085(31) == 0
                {{
                    {some((57, "HOME"), (57, "HOME2"))}}}
                else
                {{
                    {some((57, "D1"), (57, "D2"), (56, "D3"))}}}
            }}
            TalkClose()
            Proc083(31)
        }}
        SetEntityFacing(31, var_3)
    }}
}}
"""

# --- her picture in bed (data/goddess_bed.txt, drawn by analysis/goddess_bed.py): asleep, awake; 32 x 32 each
PALETTE = [(0, 0, 0), (176, 136, 56), (200, 160, 112), (224, 184, 128), (208, 200, 64), (224, 216, 104), (232, 224, 136), (240, 232, 176), (248, 240, 208),
           (88, 224, 168), (32, 136, 120), (16, 88, 48), (48, 184, 128), (248, 184, 144), (248, 224, 184), (248, 248, 248)]
def bed():
    """Colours (32 bytes), then the tiles of both pictures (512 each)."""
    rows = (ROOT / "mod/data/goddess_bed.txt").read_text().split(); assert len(rows) == 64 and all(len(r) == 32 for r in rows)
    v = [[0 if c == "." else int(c, 16) for c in r] for r in rows]
    out = struct.pack("<16H", *(r >> 3 | g >> 3 << 5 | b >> 3 << 10 for r, g, b in PALETTE))
    for p in (0, 32):
        for ty in range(4):
            for tx in range(4):
                for y in range(8): out += bytes(v[p + ty * 8 + y][tx * 8 + x] | v[p + ty * 8 + y][tx * 8 + x + 1] << 4 for x in range(0, 8, 2))
    return out

for _k, _t in TEXT.items(): check(_k, _t)
