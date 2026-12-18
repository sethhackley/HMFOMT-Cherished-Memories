"""More Friends' special bachelors for the girl: Won, the Gourmet and the Kappa (Seth's wish, 2026-12-18: all three; the Kappa
lives at the farm after the wedding and keeps his long list of requirements).

This game has Won (character 29) but no Gourmet and no Kappa to walk about, and none of the three has a love record. Here:
- the Gourmet and the Kappa are places GOURMET and KAPPA of the game's list of characters (husband.c makes them, as the puppy);
  More Friends calls them 30 and 32, which are a Harvest Sprite and the child here, so her scripts use our numbers (ENTITY);
  their names and pictures (Proc02D) keep 30 and 32
- love records for all three, and friendship records for the two new ones, are kept in RAM (RECORDS) and saved in STORE
- More Friends' flags of the three (378-410 and a few more) are saved in STORE, 2 bits each
"""
FIELD = 0x9DC
GOURMET, KAPPA = 97, 98                       # places in the list of characters (the puppy is 99)
ENTITY = {30: GOURMET, 32: KAPPA}
KEEP = {(581, 32)}                             # at the lake he stays the actor the boy's game uses there; his love is his
WON = 29
PEOPLE = (WON, GOURMET, KAPPA)                 # whose records are kept here, in this order
FLAGS = [*range(378, 411), 433, 498, 694, 695, 703, 704, 706, 707]
FIRST = 1034                                   # STORE numbers (basement.c): flags, then records, then a mark
RECORD_AT = FIRST + (len(FLAGS) + 3) // 4      # 7 bytes each: love (2), friendship, day bits at +9 and +10, family bytes +22 and +23
RECORD = 7
WEDDING_AT = RECORD_AT + RECORD * len(PEOPLE)        # 2 bytes: the wedding's season and day (+1; 0: none), a week after the proposal
MAGIC_AT = WEDDING_AT + 2                      # "SPCL" once these bytes are ours (older saves have leftovers there)
LAST = MAGIC_AT + 3
assert LAST <= 1074
RECORDS = 0x03004000                           # 24 bytes each, in IWRAM nothing else uses (HUSBAND_NOTES.md)
ALWAYS = (690, 704)                            # 690: one of the Gourmet's conditions, set by no More Friends script; 704: below
# More Friends' scripts: proposals 856-858, weddings 859-861, married life 862-922, the Gourmet's daily talk 1075
SCRIPTS = [*range(856, 916), 917, 919, 921, 922, 1075,   # (916, 918, 920: not about them)
           931, 934]                               # Won's heart events at the Inn (her 105 calls them)
# 932/933, his guessing game, needs More Friends' Mystery Ticket and records, which this game lacks: its flag 704 is
# always set (ALWAYS), so her 105 never starts it and his proposal does not wait for it. Items only More Friends has,
# in the two above: a number no item has, so "is she holding ...?" says no
TOLERANT = {931, 934}
# hers in place of the boy's: the Kappa's lake (cucumbers), Won's daily talk (his proposal)
OVERLAY = [[572, 581], [1016, 1086]]

def byte(i): return FIELD + 4 * i + 3
BYTES = [(byte(FIRST + k // 4), 2 * (k % 4), 3) for k in range(len(FLAGS))]

def flags(first):
    """More Friends' numbers of these flags -> ours, the first being number first"""
    return {m: first + k for k, m in enumerate(FLAGS)}

def defines():
    k = FLAGS.index
    return [f"-DSPECIAL_GOURMET={GOURMET}", f"-DSPECIAL_KAPPA={KAPPA}", f"-DSPECIAL_RECORDS={RECORDS:#x}", f"-DSPECIAL_RECORD_AT={RECORD_AT}",
            f"-DSPECIAL_FIRST={FIRST}", f"-DSPECIAL_RECORD={RECORD}", f"-DSPECIAL_MAGIC_AT={MAGIC_AT}", f"-DSPECIAL_WEDDING_AT={WEDDING_AT}", f"-DFLAG_ENGAGED={k(389)},{k(400)},{k(378)}", f"-DFLAG_MARRIED={k(390)},{k(401)},{k(379)}"]

def nightly(flag):
    """More Friends' 1050 for the three, for her 982 (romance.nightly): anniversaries, the day's lines, the seasons' flags."""
    f = lambda m: flag[m] if m >= 56 else m
    put = lambda ms, v: "".join(f"        Proc03F({f(m)}, {v})\n" for m in ms)
    out = ""
    for married, lines, once, who in ((379, (380, 382, 383, 384), 387, KAPPA), (390, (391, 393, 394, 395), 398, WON), (401, (402, 404, 405, 406), 409, GOURMET)):
        either = " || ".join(f"Func03E({f(m)}) == 1" for m in (*lines, once))
        out += f"""    if Func03E({f(married)}) == 2
    {{
        if Func03E(51) == var_1 && Func03E(52) == var_2
        {{
            Proc03F({f(678)}, Func03E({f(678)}) + 1)
        }}
        if {either}
        {{
            Proc0F3()
            Proc13E(0)
            Proc13E(1)
        }}
        Proc08D({who})
        Proc08D(35)
{put(lines, 2)}        if Func03E({f(once)}) == 1
        {{
            Proc03F({f(once)}, 2)
        }}
    }}
"""
    out += f"""    if Func03E(1) == 3 && (Func03E(2) == 15 || Func03E(2) == 16)
    {{
{put([433], 0)}    }}
    if Func03E(2) == 30 || Func03E(2) == 1
    {{
{put([694, 695], 0)}    }}
    if Func0C9()
    {{
{put([380, 391, 402, 382, 393, 404, 383, 394, 405, 384, 395, 406], 0)}    }}
    if Func03E(1) == 0 && (Func03E(2) == 15 || Func03E(2) == 16)
    {{
{put([498], 0)}    }}
"""
    return out

# --- the Kappa at home. More Friends has no talk for him (he goes back to the lake); his lines here keep his few words
KAPPA_LINES = {
    "HELLO": r"......\r\nWelcome home.\x05",
    "LAKE": r"The lake was quiet.\r\nThis house is noisy.\x05\x0C......\r\nI like it.\x05",
    "FAR": r"......\r\nDon't go too far.\r\nCome back.\x05",
    "ASK": r"......\r\nCucumbers...?\x05",
    "CUCUMBER": r"Cucumber...!\x05\x0C......\r\nThank you.\x05",
    "GIFT": r"......\r\nNot a cucumber.\x05\x0C......\r\nI'll take it.\x05",
    "ANIMAL": r"......\r\nCute.\x05",
}

def kappa_talk(number):
    k = KAPPA
    consts = "".join(f'    const {n} = "{t}"\n' for n, t in KAPPA_LINES.items())
    return f"""#include "tools/mary/goodies/lib_fomt.txt"
script {number} KappaTalk
{{
{consts}    var var_0, var_1
    var_0 = GetEntityFacing({k})
    SetEntityFacing({k}, GetOppositeFacing(GetEntityFacing(0)))
    var_1 = 0
    switch Func041()
    {{
        case 0
        {{
            if Func043() == 2
            {{
                var_1 = 1
            }}
            else
            {{
                var_1 = 2
            }}
        }}
        case 1
        {{
            var_1 = 2
        }}
        case 2, 3
        {{
            var_1 = 3
        }}
    }}
    TalkOpen()
    Proc02D(32)
    Proc030(98)
    switch var_1
    {{
        case 1
        {{
            TalkMessage(CUCUMBER)
        }}
        case 2
        {{
            TalkMessage(GIFT)
        }}
        case 3
        {{
            TalkMessage(ANIMAL)
        }}
        default
        {{
            switch Func03D(0, 3)
            {{
                case 0
                {{
                    TalkMessage(HELLO)
                }}
                case 1
                {{
                    TalkMessage(LAKE)
                }}
                case 2
                {{
                    TalkMessage(FAR)
                }}
                default
                {{
                    TalkMessage(ASK)
                }}
            }}
        }}
    }}
    TalkClose()
    if var_1 != 0
    {{
        if Func088({k}) == 0
        {{
            if var_1 == 1
            {{
                Proc08A({k}, 800)
            }}
            else
            {{
                Proc08A({k}, 100)
            }}
        }}
        if var_1 != 3
        {{
            Proc046()
        }}
        Proc087({k})
    }}
    else
    {{
        Proc083({k})
    }}
    SetEntityFacing({k}, var_0)
}}
"""

KAPPA_ASLEEP = 2708                            # his picture in bed: after the Goddess's two (goddess.ASLEEP, mod/asm/hooks.s)

# --- his picture in bed (data/kappa_bed.txt, drawn by analysis/kappa_bed.py from his own head on the bed of hers): 32 x 32
KAPPA_PALETTE = [(0, 0, 0), (176, 136, 56), (200, 160, 112), (224, 184, 128), (208, 200, 64), (224, 216, 104), (232, 224, 136), (240, 232, 176), (248, 240, 208),
                 (40, 128, 32), (48, 176, 40), (96, 216, 64), (152, 240, 120), (176, 208, 232), (72, 80, 48), (248, 240, 40)]
def bed():
    """Colours (32 bytes), then his tiles (512)."""
    import pathlib, struct
    rows = (pathlib.Path(__file__).parent / "data/kappa_bed.txt").read_text().split(); assert len(rows) == 32 and all(len(r) == 32 for r in rows)
    v = [[0 if c == "." else int(c, 16) for c in r] for r in rows]
    out = struct.pack("<16H", *(r >> 3 | g >> 3 << 5 | b >> 3 << 10 for r, g, b in KAPPA_PALETTE))
    for ty in range(4):
        for tx in range(4):
            for y in range(8): out += bytes(v[ty * 8 + y][tx * 8 + x] | v[ty * 8 + y][tx * 8 + x + 1] << 4 for x in range(0, 8, 2))
    return out

# The Kappa stays at the farm (Seth): More Friends has him go back to the lake after the wedding (860); here he says the pond
# by the field will do, and does not walk out
STAY = r"......\x05\x0CThe pond by your field\r\nwill do.\x05\x0CI'll stay here.\x05"
EDITS = {860: [
    (r'''    const MESSAGE_4 = "I can only live in\r\nthe water...\x05\x0CI'm going back to the\r\nlake...\x05"''', f'''    const MESSAGE_4 = "{STAY}"'''),
    (r'''    const MESSAGE_5 = "......\r\nWhy did he marry me?\x05"''', r'''    const MESSAGE_5 = "......\r\nI married the Kappa.\x05"'''),
    ("""    TalkClose()
    Proc036(0, 0)
    Proc036(0, 0)
    Proc034(0, 1)
    Proc00F(32)
    Proc037(30)
    Proc035(0, 1)
    Proc037(30)
    Proc011(0, 6, 0)
    Proc037(60)
""", """    TalkClose()
    Proc037(60)
"""),
]}
