"""A girl's romance: the bachelors' scenes, dates, weddings and married life of More Friends of Mineral Town.

Her game runs More Friends' version of about 300 scripts, renumbered for this game (translate.py; the tables in
mod/data/mfomt_maps.json come from comparing the two games, see analysis/). The boy's game does not change: the engine
picks her version when a script is loaded (load_hook). Scripts only More Friends has get new numbers after the last one.
"""
import json, pathlib, re, struct, subprocess, tempfile
import basement, girl_text, goddess, puppies, rings, special, steps, translate, typos

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARY = ROOT / "tools/mary/target/release/mary"
M = {k: ({int(a): b for a, b in v.items()} if isinstance(v, dict) else v) for k, v in json.loads((ROOT / "mod/data/mfomt_maps.json").read_text()).items()}
MF_SCRIPTS = 1420
FIRST_NEW = 1328                                  # the table has 1328 scripts
# More Friends scripts without a counterpart: the bachelors' scenes (16-74), meeting the ladies (75-87),
# presents on the Winter Harvest day (1153-1157) and dinners on Starry Night (1384-1391)
NEW = [*range(16, 88), 1153, 1154, 1155, 1156, 1157, 1384, 1386, 1388, 1391,
       1095, 1062,                                # Kai's and Popuri's daily talk, called by hers below
       *special.SCRIPTS]                          # Won, the Gourmet and the Kappa: proposals, weddings, married life
PUPPIES = FIRST_NEW + len(NEW); PET = PUPPIES + 5    # puppies.py, for both farmers
GODDESS = PUPPIES + 6; SPRING = GODDESS + 1; BASEMENT = SPRING + 3; KAPPA_TALK = BASEMENT + basement.COUNT; COUNT = KAPPA_TALK + 1        # goddess.py: her daily talk, only in the boy's game
# ... and May's and Stu's daily talk: the puppy's lines, which take its number, then the original under a new one
STAND_INS = {571: SPRING}      # SPRING picks SPRING + 1, the talk at her spring as it was, or + 2, the same to her husband
TALKS = {1029: (PUPPIES + 1, PUPPIES + 2), 1019: (PUPPIES + 3, PUPPIES + 4)}
SCRIPT = M["script"] | {m: FIRST_NEW + i for i, m in enumerate(NEW)}
FIRST_ANIM = 2551                                 # the pack has 2551 animations; hers gets the bachelors asleep in bed
ANIM = M["anim"] | {a: FIRST_ANIM + i for i, a in enumerate(M["anims"])}
ANIM_SOURCES = M["anims"]
# gifts of the bachelors take the numbers of the bachelorettes' (names: KEEPSAKES)
ARTICLE = M["article"] | {100: 59, 101: 60, 102: 61, 103: 62, 104: 63}

# --- script flags 600 and up: bits the game's own flags leave free in the save: (byte, first bit, bits)
FREE = [(0x21C4, 5, 3), (0x21C5, 0, 8), (0x21C6, 0, 8), (0x21C7, 0, 1), (0x21C7, 2, 2), (0x2186, 2, 3), (0x2189, 6, 2), (0x218A, 0, 2),
        (0x218B, 5, 3), (0x218E, 5, 1), (0x21AB, 6, 2), (0x21C8, 4, 4), (0x2175, 6, 1), (0x21AA, 1, 1), (0x21AA, 5, 1), (0x21AB, 0, 1), (0x21C1, 7, 1)]
EXTRA = {501: 4} | {m: 2 for m in (428, 429, 430, 431, 432, 528, 529, 530, 531, 532)} | {m: 1 for m in (422, 423, 424, 425,
         493, 494, 495, 496, 497, 507, 508, 509, 510, 511, 541, 544, 566, 112, 117)}
# quests and spouses only More Friends has: always 0 (but the three special bachelors' flags: special.py)

def extra_flags():
    free, table, flags = [list(f) for f in FREE], [], {}
    for m, bits in sorted(EXTRA.items(), key=lambda e: -e[1]):
        f = min((f for f in free if f[2] >= bits), key=lambda f: (f[2] - bits, f[0]))
        flags[m] = 600 + len(table); table.append((f[0], f[1], (1 << bits) - 1)); f[1] += bits; f[2] -= bits
    table += [(0xFFFF, 0, 0), (0xFFFF, 1, 0)]             # ZERO, TRUE: constants (romance.s)
    return flags, table
EXTRA_FLAG, EXTRA_TABLE = extra_flags()
ZERO, TRUE = 600 + len(EXTRA_TABLE) - 2, 600 + len(EXTRA_TABLE) - 1
PUPPY_FLAGS = [600 + len(EXTRA_TABLE) + i for i in range(3)]; EXTRA_TABLE += puppies.BYTES
GODDESS_NAMED = 600 + len(EXTRA_TABLE); EXTRA_TABLE += goddess.BYTES
STAND_FLAGS = 600 + len(EXTRA_TABLE); EXTRA_TABLE += basement.BYTES
RINGS = 600 + len(EXTRA_TABLE); EXTRA_TABLE += rings.BYTES
SPECIAL = 600 + len(EXTRA_TABLE); EXTRA_TABLE += special.BYTES
FLAG = M["flag"] | EXTRA_FLAG | rings.flags(RINGS) | special.flags(SPECIAL) | {m: TRUE for m in special.ALWAYS}

# --- small changes to More Friends' source before it is translated: {script: [(old, new), ...]}
def anims(text):
    return [(str(a), str(ANIM[a])) for a in text]
EDITS = {
    # these numbers pass through a variable, so the translator does not see them
    352: [(f"= {a}\n", f"= {ANIM[a]}\n") for a in (563, 567, 2394, 2398, 691, 695, 2541, 2545, 852, 856, 2195, 2199, 1709, 1713)],
    1081: [("I'm sure she's waiting", "I'm sure he's waiting")],   # Ann, shown the Blue Feather
}
# the moon festival (1322 who waits at the top, 1323): the bachelors' pictures, in a variable too
EDITS |= {sid: [(f"{v} = {a}\n", f"{v} = {ANIM[a]}\n") for a in (647, 2366, 2513, 824)] for sid, v in ((1322, "var_1"), (1323, "var_3"))}
EDITS |= special.EDITS
EDITS |= {sid: steps.edits(who) for sid, who in steps.HUSBANDS.items()} | {steps.KAPPA: steps.kappa()}   # the child's first steps

# Back to Nature: at the altar he turns out to be the boy she met as a child (the ladies' version: gen_scripts.py)
PROMISE = (r"Do you remember when you\r\nfirst came to Mineral Town\r\nas a kid...?\x05\x0CYou met a boy who played\r\nwith you all day and made\r\n"
           r"you promise to come back.\x05\x0CI want you to know...\r\nThat boy was me.\x05")
# and his own vow after it: More Friends' line, the new one
VOWS = {30: (r"Let's make a happy family.\x05", r"I waited all this time.\r\nI'll never let you down,\r\nI promise!\x05"),                             # Rick
        39: (r"I'm totally gonna make\r\nyou happy.\x05", r"I've sailed all over, but\r\nyou're the one I kept\r\ncoming back for!\x05"),        # Kai
        47: (r"We have each other\r\nfrom now on.\x05", r"I was alone for so long.\r\nNow I'm finally home.\x05"),                              # Cliff
        58: (r"We'll be together forever.\x05", r"I'm no good with words...\r\nbut I never forgot you.\x05"),                                   # Gray
        73: (r"Let's work hard to make\r\na happy family together.\x05", r"There's no cure for how I\r\nfeel about you.\r\nI don't want one.\x05")}  # Doctor
for wedding in VOWS:
    EDITS[wedding] = [("    const MESSAGE_0 =", f'    const PROMISE = "{PROMISE}"\n    const MESSAGE_0 ='),
                      ("    TalkMessage(MESSAGE_1)\n", "    TalkMessage(PROMISE)\n    TalkMessage(MESSAGE_1)\n"), VOWS[wedding]]

def visitors(parts):
    """Script 367: Van and Ruby come from Year 2, on Wednesday and Thursday (as VISITORS in build.py does for the boy)."""
    code = bytearray(dict(parts)[b"CODE"])
    for met, flag, day in ((323, 597, None), (326, 598, 4)):
        at = code.index(struct.pack("<BH", 0x22, flag), code.index(struct.pack("<BH", 0x22, met)))
        assert at - code.index(struct.pack("<BH", 0x22, met)) < 30
        code[at + 1:at + 3] = b"\0\0"; assert code[at + 11] == 0x1B; code[at + 11] = 0x1E
        if day: assert code[at + 31:at + 33] == b"\x23\0"; code[at + 32] = day
    return [[n, bytes(code) if n == b"CODE" else d] for n, d in parts]

# The Clinic: the clock jumps to 17:00 and everyone moves on; set the flag first, so husband.c keeps the husband at home
for k in range(5): EDITS[663 + k] = [(f"    Proc03F({203 + k}, 2)\n", ""), ("    Proc12A()\n", f"    Proc03F({203 + k}, 2)\n    Proc12A()\n")]
# The birth: both games stand Elli half under the storage chest
for birth in (668, 669, 671, 672): EDITS[birth] = [("SetEntityPosition(21, 430, 148, 1)", "SetEntityPosition(21, 406, 148, 1)")]

def ask_once(parts):
    """Script 1067: the Doctor's invitation to the Starry Night Festival asks twice, first with a choice left in Japanese."""
    code = dict(parts)[b"CODE"]; ask = lambda a, b: bytes((0x23, 4, 0x23, a, 0x23, b, 0x21))     # var_4 = TalkChoice2(a, b)
    at = code.index(ask(36, 37)); assert code[at + 13:at + 20] == ask(38, 39) and code.count(ask(36, 37)) == 1
    return [[n, d[:at] + b"\0" * 13 + d[at + 13:] if n == b"CODE" else d] for n, d in parts]

RUNNING = 208                                    # her child with Kai (this game's 200): 1 while his birth scene runs
def keep_music(text):
    """The scene's music goes on after a naming screen. The place is made anew then, and its own music starts (the farm's: Seth,
    2026-12-28, Griffin's birth) unless the game knows a scene is running: a flag of its own scenes at 1 (0804E08C puts it in the
    list at +0x214C, which 08019ECC and the like ask for). The scenes of husbands with flags of ours are not known so: one of the
    game's that is always 0 for a wife of theirs, at 1 for a wedding's naming screen (a nickname), and for a birth from its first
    music on, as the game has it for its own (else the farm's is heard between the two rooms, and the scene's starts over)."""
    naming = re.search(r"(?m)^( *)Proc0A6\(([45]), 0\)\n(?:.*\n)*?(?= *Proc035\(3, 1\)\n)", text); start = text.index("PlayBGM(")
    assert text.count("Proc0A6(") == 1 and start < naming.start()
    at = text.rindex("\n", 0, start) + 1 if naming[2] == "4" else naming.start(); i = naming[1]
    assert at == naming.start() or "exit" not in text[at:naming.end()]
    return f"{text[:at]}{i}Proc03F({RUNNING}, 1)\n{text[at:naming.end()]}{i}Proc03F({RUNNING}, 0)\n{text[naming.end():]}"
NAMING = (859, 861, 904, 905, 906)               # the Gourmet's and the Kappa's weddings (a nickname) and births
for sid in NAMING: EDITS.setdefault(sid, [])     # compiled again

def compile_source(sid):
    text = (ROOT / f"analysis/scripts/mfomt/{sid:04}.mary").read_text(encoding="latin-1")
    for old, new in EDITS.get(sid, []):
        assert text.count(old) == 1, (sid, old, text.count(old)); text = text.replace(old, new)
    if sid in rings.HERS: text = rings.HERS[sid](text)
    if sid in NAMING: text = keep_music(text)
    return compile_text(text)

def compile_text(text):
    text = subprocess.run(["cpp", "-P", "-I", str(ROOT), "-"], input=text.encode("latin-1"), check=True, capture_output=True).stdout
    with tempfile.TemporaryDirectory() as tmp:
        a, b = pathlib.Path(tmp, "a.mary"), pathlib.Path(tmp, "b.bin"); a.write_bytes(text)
        subprocess.run([str(MARY), "compile", str(a), "-o", str(b), "--binary"], check=True)
        return b.read_bytes()

def her_script(other, sid):
    """More Friends' script sid, for this game."""
    if sid in EDITS or sid in rings.HERS: parts = girl_text.chunks(compile_source(sid), 0)
    else: parts = girl_text.chunks(other, struct.unpack_from("<I", other, translate.MF_TABLE + 4 * sid)[0] - 0x08000000)
    parts = typos.fix("mfomt", sid, parts)
    if sid == 367: parts = visitors(parts)
    if sid == 1067: parts = ask_once(parts)
    gaps = set()
    maps = {"entity": lambda v: special.ENTITY.get(v, v) if (sid, v) not in special.KEEP else v, "person": lambda v: special.ENTITY.get(v, v), "flag": lambda v: FLAG.get(v, v if v < 56 else ZERO), "anim": ANIM.get, "article": lambda v: ARTICLE.get(v, 1000 + v if sid in special.TOLERANT else None), "script": lambda v: SCRIPT.get(v, 0)}
    parts = translate.translate(parts, maps, lambda k, v: gaps.add((k, v)))
    gaps = {g for g in gaps if not str(g[1]).startswith("computed")}
    assert not gaps, (sid, gaps)
    parts = rings.held_up(parts, compile_text, RINGS)
    if sid == 367: parts = puppies.start(parts, PUPPIES)
    return translate.pack(parts)

# Ways in and out of an area, and the bath: they start the bachelors' scenes and end the ones that run until she leaves.
# 409 Rose Square to the beach, 106 the beach to Rose Square, 410/411 the square's other exits, 532 the mountain top, 341 the bath
EXITS = [[409, 418], [106, 114], [410, 419], [411, 420], [532, 541], [341, 350]]
# her child calls her Mama; her husband, not his old sweetheart, sleeps beside her when Thomas comes down the chimney
EXITS += [[995, 1064], [1307, 1393], [1299, 1158]]
EXITS += [[1242, 1322]]                           # a bachelor waits at the top for the moon, not the lady of the same number

def in_laws():
    """The townspeople who are grandparents to a boy's child, recompiled for her {number: script}: Lillia is, if she married
    Rick; Ellen asks after any child of hers; Karen's, Ann's and Mary's parents are not. Their lines are in girl_text.py."""
    child, never = lambda *flags: " || ".join(f"Func03E({f}) == 2" for f in flags), "Func03E(568) == 0"
    out = {}
    for sid, old, new in ((994, child(200), child(FLAG[211])), (1006, child(202), child(*(FLAG[m] for m in range(208, 213)))),
                          (1007, child(203), never), (1009, child(203), never), (1010, child(95), never), (1015, child(204), never)):
        text = (ROOT / f"analysis/scripts/fomt/{sid:04d}.mary").read_text(encoding="latin-1")
        text = re.sub(r"(?m)^ *var_2 == 1\n", "", text)      # Ellen: a slip of the game's, which does nothing and which mary refuses
        assert text.count(f"if {old}\n") == 1, sid
        out[sid] = compile_text(text.replace(f"if {old}\n", f"if {new}\n"))
    return out

def scripts(other):
    """Her versions of this game's scripts {number: data}, and the new ones [data]."""
    own = {f: her_script(other, m) for f, m in M["overlay"] + EXITS + special.OVERLAY}
    own |= beach_house()
    own[982] = compile_text(nightly((ROOT / "analysis/scripts/fomt/0982.mary").read_text(encoding="latin-1")))
    return own, [her_script(other, m) for m in NEW] + [compile_text(puppies.source(PUPPIES, *PUPPY_FLAGS))] + [
        x for sid, (here, original) in TALKS.items() for x in (compile_text(puppies.talk(here, sid, original, *PUPPY_FLAGS)), sid)] + [compile_text(puppies.pet(PET)), compile_text(goddess.talk(GODDESS, GODDESS_NAMED)),
        compile_text(goddess.spring_pick(SPRING)), 571, goddess.spring()] + [compile_text(s) for s in basement.sources(BASEMENT, STAND_FLAGS)] + [compile_text(special.kappa_talk(KAPPA_TALK))]

# --- the beach house (gen_scripts.py) in her game (Kai only asks to move in once he has married Popuri): its lines first, else More Friends' script
def beach_house():
    gen = {sid: (ROOT / f"mod/gen/{name}.mary").read_text(encoding="latin-1") for sid, name in ((1025, "1025_kai"), (993, "0993_popuri"), (797, "0797_kai_hello"), (798, "0798_kai_goodbye"))}
    consts = lambda sid, *names: "".join(re.search(rf"(?m)^    const {n} = .*\n", gen[sid])[0] for n in names)
    head = lambda sid, who, texts: f"""#include "tools/mary/goodies/lib_fomt.txt"
script {sid} Her
{{
{texts}    var var_0, var_1, var_2
    if Func086({who}) == 0 || Func05D()
    {{
        var_0 = 1
    }}
    switch Func041()
    {{
        case 0, 1, 2, 3
        {{
            var_0 = 1
        }}
    }}
"""
    talk = lambda who, inner: f"""        var_2 = GetEntityFacing({who})
        SetEntityFacing({who}, GetOppositeFacing(GetEntityFacing(0)))
        TalkOpen()
        Proc02D({who})
{inner}        Proc083({who})
        TalkClose()
        SetEntityFacing({who}, var_2)
"""
    husband, wed = f"Func03E({FLAG[90]}) == 2", "(Func03E(126) == 2 || Func03E(127) == 2)"
    kai = head(1025, 26, consts(1025, "K_ASK", "K_ASK_TWO", "K_YES", "K_NO", "K_THANKS", "K_OK", "K_HOME", "K_HOME_ONE", "K_HOME_TWO", "K_BEACH")) + f"""
    if var_0 == 1 || {husband}
    {{
        Proc038({SCRIPT[1095]})
    }}
    else if {wed} && Func03E(19) == 1 && Func03E(569) == 0 && Func085(26) == 0
    {{
""" + talk(26, f"""        Proc030(153)
        TalkMessage(K_ASK)
        TalkMessage(K_ASK_TWO)
        var_1 = TalkChoice2(K_YES, K_NO)
        if var_1 == 1
        {{
            Proc03F(569, 1)
            Proc030(154)
            TalkMessage(K_THANKS)
        }}
        else
        {{
            TalkMessage(K_OK)
        }}
""") + """    }
    else if GetEntityLocation(26) == 35
    {
""" + talk(26, f"""        Proc030(154)
        if Func085(26) == 0
        {{
            TalkMessage(K_HOME)
        }}
        else if {wed}
        {{
            TalkMessage(K_HOME_TWO)
        }}
        else
        {{
            TalkMessage(K_HOME_ONE)
        }}
""") + """    }
    else if GetEntityLocation(26) == 1 && Func03E(569) == 1 && Func03E(1) != 1 && Func085(26) == 1
    {
""" + talk(26, "        Proc030(153)\n        TalkMessage(K_BEACH)\n") + f"""    }}
    else
    {{
        Proc038({SCRIPT[1095]})
    }}
}}
"""
    popuri = head(993, 3, consts(993, "P_HOME", "P_HOME_2")) + """
    if var_0 == 0 && GetEntityLocation(3) == 35
    {
""" + talk(3, """        Proc030(8)
        if Func085(3) == 0
        {
            TalkMessage(P_HOME)
        }
        else
        {
            TalkMessage(P_HOME_2)
        }
""") + f"""    }}
    else
    {{
        Proc038({SCRIPT[1062]})
    }}
}}
"""
    own = {1025: kai, 993: popuri}
    for sid, flag in ((797, 302), (798, 303)):  # he does not come and go if he is her husband
        at = gen[sid].index("    if Func040() == 1\n")
        own[sid] = gen[sid][:at] + f"    if {husband}\n    {{\n        Proc035(2, 1)\n        Proc03F({flag}, 2)\n        exit\n    }}\n" + gen[sid][at:]
    return {sid: compile_text(t) for sid, t in own.items()}

def check_flags():
    seen = set()
    for byte, shift, mask in EXTRA_TABLE:
        for b in range(mask.bit_length()):
            if byte != 0xFFFF: assert (byte, shift + b) not in seen and shift + b < 8; seen.add((byte, shift + b))
check_flags()

def flag_table():
    return b"".join(struct.pack("<HBB", *e) for e in EXTRA_TABLE)

# --- her 982 (every night) also clears the extra flags, on the days More Friends does
def nightly(text):
    put = lambda flags: "".join(f"Proc03F({FLAG[m]}, 0)\n" for m in flags)
    # after a birthday, an anniversary... the farmer's spouse has a line for that day only
    for flag, wife, husband in ((85, 3, 26), (95, 25, 23), (111, 21, 20), (76, 19, 2), (103, 12, 7)):
        a = text.index(f"    if Func03E({flag}) == 2\n    {{\n        if Func03E(51)"); b = text.index(f"        Proc08D({wife})\n        Proc08D(35)\n", a)
        assert b - a < 900; text = text[:b] + text[b:].replace(f"Proc08D({wife})", f"Proc08D({husband})", 1)
    # after the moon festival whoever was at the top with her goes home: the bachelor, not the lady
    a = text.index("        switch Func03E(425)\n"); b = text.index("        Proc08D(var_5)\n", a); part = text[a:b]
    for wife, husband in ((19, 2), (25, 23), (3, 26), (12, 7), (21, 20)):
        assert part.count(f"var_5 = {wife}\n") == 1; part = part.replace(f"var_5 = {wife}\n", f"var_5 = H{husband}\n")
    text = text[:a] + part.replace("= H", "= ") + text[b:]
    end = text.index("    if Func03E(227) == 2\n")
    return text[:end] + f"""
    if Func03E(1) == 3 && (Func03E(2) == 15 || Func03E(2) == 16)
    {{
        {put(range(428, 433))}
    }}
    if Func03E(1) == 0 && (Func03E(2) == 1 || Func03E(2) == 2)
    {{
        {put([422, 423, 424, 425, *range(428, 433), 501, *range(507, 512)])}
    }}
    if Func03E(1) == 0 && (Func03E(2) == 15 || Func03E(2) == 16)
    {{
        {put(range(493, 498))}
    }}
""" + special.nightly(FLAG) + text[end:]
