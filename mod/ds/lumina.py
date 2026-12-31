"""Lumina as the boy's to marry (Seth, 2026-12-23: her heart, her HMDS heart events, the Blue Feather, Mineral Town's
church, the farmhouse, a family; Rock her rival). HMDS's own lines and scenes (dsscript.py reads who says what), staged
anew in FoMT's engine.

Once she has said yes (people.c's DS_LUMINA_FLAG) the boy is engaged to her by the Harvest Goddess's flags (370 engaged,
371 married: FoMT's own way for a wife who is no townsperson), so the wedding, the wife's days at the farm and the family
are the Goddess's (goddess.py, husband.c), with Lumina in them: her lines, her name, her portraits and her pictures.

The Blue Feather: used with B on her (people.c's ds_feather_person: FoMT starts a person's script only for its own 1-42).
As HMDS (fogu's notes): her love 60000 or more (her heart red), the Big Bed (FoMT's large bed, flag 25), her four heart
events seen; the boy engaged or married to no one. Yes: HMDS's 215 (her answer, then Romana and Sebastian told in the
mansion's hall); no: her line 3 of HMDS's 1226; to another: its line 2."""
from . import dsscript, dstext, mansion, valley

FLAG = 2001                                      # people.c: she has said yes to the boy (no table: people.c answers it)
EVENTS_FLAG = 2002                               # people.c: how many of her heart events he has seen (STORE, in order)
TALK = 1226                                      # HMDS's script of her talk
ACCEPT = 215                                     # HMDS's: her answer, then the mansion's hall
WHO = {7: "Lumina", 5: "Romana", 6: "Sebastian", 26: "Van"}   # HMDS's person numbers (Van: FoMT's own, VAN)
VAN, VAN_FACE = 33, 142                          # FoMT's Van: his person (name, entity) and portrait
# FoMT has no DVD player: what she wants to see, and to buy from Van, is the farmer's TV (every farmhouse has one)
SUBS = {(212, 2): [(b"bought a DVD player,", b"have a TV,")],
        (214, 4): [(b"watch DVD's at home", b"watch TV at home"), (b"buy a DVD player from", b"buy a TV from")],
        (214, 9): [(b"buy the DVD\nplayer that", b"buy the TV\nthat")]}
ENGAGED = (75, 84, 94, 102, 110, 370)            # the boy's: the five brides' and the Goddess's
MARRIED = (76, 85, 95, 103, 111, 371)
# the hall (mansion.HALL, cells of 8 pixels): Romana and Sebastian facing down, the farmer and Lumina below them facing up
HALL_AT = {"farmer": (20, 28, 1), "Lumina": (24, 28, 1), "Romana": (20, 25, 0), "Sebastian": (24, 25, 0)}


SCENES = (210, 212, 213, 214, 215, 216)            # HMDS's scripts whose lines lumina.py's scenes show


def expressions(name):
    """the portraits (HMDS's expressions) of name that HMDS's own scenes here show, for people.faces_used"""
    from . import people
    out = []
    for k in SCENES:
        for _, who, e in dsscript.dialogue(k):
            if WHO.get(who) == name and e not in out: out.append(e)
    return out


def lines(face, title, place):
    """face(name, expression) -> Proc030's number, title(name) -> Proc02D's, place(name) -> its entity"""
    from . import people
    talk = dstext.strings(TALK); acc = dstext.strings(ACCEPT)
    consts = {"NO": people.fomt_text(talk, [3]), "OTHER": people.fomt_text(talk, [2]),
              "KEPT": people.fomt_text(talk, [b"We're already engaged,\n\xff$.\nI'll keep my promise.\x05"]),
              "GIRL": people.fomt_text(talk, [b"A Blue Feather?\nIt's so pretty\x81c\nBut I can't take it.\x05"])}
    said = []
    for n, who, e in dsscript.dialogue(ACCEPT):
        if (n, who) in [(a, b) for a, b, _ in said]: continue        # HMDS shows "Of course." twice (two speakers): once here
        said.append((n, who, e)); consts[f"A{n}"] = people.fomt_text(acc, [n])
    return consts, said


def feather(face, title, place, rom=None):
    """the script for the Blue Feather used on her (people.c's DS_LUMINA_FEATHER)"""
    from . import people
    consts, said = lines(face, title, place)
    say = lambda key, who, e, i="    ": f"{i}Proc02D({title(who)})\n{i}Proc030({face(who, e)})\n{i}TalkMessage({key})\n"
    me = "Lumina"; f0 = face(me, 0)
    heart = lambda who, e: f"        Proc032({face(who, e)})\n" if who == me else ""      # her heart, as in her events (Seth, 2026-12-30)
    told = lambda n, w, e: say(f"A{n}", WHO[w], e, "        ").replace("        TalkMessage(", heart(WHO[w], e) + "        TalkMessage(")
    first = hearts("".join(told(*l) for l in said if l[0] <= 7))
    rest = hearts("".join(told(*l) for l in said if l[0] > 7))
    hall = mansion.LOCATION[mansion.HALL]
    put = lambda who, ent: (lambda x, y, f: f"        SetEntityPosition({ent}, {8 * x}, {8 * y}, {f})\n        SetEntityFacing({ent}, {f})\n")(*HALL_AT[who])
    free = f"Func03E({RES_CHOSEN_FLAG}) == 0 && " + " && ".join(f"Func03E({f}) == 0" for f in ENGAGED + MARRIED) + f" && Func03E({ROCK_RIVAL_FLAG}) != 5"   # (Rock's wife: "OTHER")
    body = f"""    TalkOpen()
    if Func03E(568) == 1
    {{
{say("GIRL", me, 0, "        ")}    }}
    else if Func03E({FLAG}) == 1
    {{
{say("KEPT", me, 4, "        ")}    }}
    else if !({free})
    {{
{say("OTHER", me, 0, "        ")}    }}
    else if Func089({f0}) >= 60000 && Func03E(25) == 1 && Func03E({EVENTS_FLAG}) >= 4
    {{
{first}        TalkClose()
        Proc052()
        Proc03F({FLAG}, 1)
        Proc03F(370, 2)
        Proc037(30)
        Proc034(2, 1)
        Proc016({hall}, {8 * HALL_AT['farmer'][0]}, {8 * HALL_AT['farmer'][1]})
{put('farmer', 0)}        Proc037(2)
{put('Lumina', place('Lumina'))}{put('Romana', place('Romana'))}{put('Sebastian', place('Sebastian'))}        Proc035(2, 1)
        Proc037(30)
        TalkOpen()
{rest}        TalkClose()
{AGAIN("        ")}    }}
    else
    {{
{say("NO", me, 2, "        ")}    }}
    TalkClose()
"""
    return "".join(f'    const {k} = "{v}"\n' for k, v in consts.items()) + body


# --- her heart events (HMDS's 210, 212, 213, 214; fogu's notes for when), each once and in order (EVENTS_FLAG counts them),
# for the boy unmarried. What they are worth is in HMDS's scripts (its calls 0x8B love, 0x88 friendship).
def dialogue_of(k, face, title, numbers=None, indent="    "):
    """HMDS's script k's lines (dsscript.dialogue), each by its speaker: consts and the script lines; numbers: only these"""
    from . import people
    s = strings(k); consts, out, seen = {}, "", set()
    for n, who, e in dsscript.dialogue(k):
        if numbers is not None and n not in numbers: continue
        if (n, who) in seen: continue
        name = WHO[who]; t, f = (VAN, VAN_FACE) if name == "Van" else (title(name), face(name, e))
        seen.add((n, who)); consts[f"E{k}_{n}"] = people.fomt_text(s, [n])
        heart = f"{indent}Proc032({f})\n" if name == "Lumina" else ""      # her heart, as in FoMT's own events (Seth, 2026-12-26)
        out += f"{indent}Proc02D({t})\n{indent}Proc030({f})\n{heart}{indent}TalkMessage(E{k}_{n})\n"
    return consts, out


def strings(k):
    """HMDS's lines of script k, with SUBS's changes"""
    s = list(dstext.strings(k))
    for (sid, n), subs in SUBS.items():
        if sid != k: continue
        for old, new in subs: assert old in s[n], (k, n, old); s[n] = s[n].replace(old, new)
    return s


def choice(k, numbers):
    """a choice's options (HMDS's lines, without their end mark); FoMT's TalkChoice gives 1 for the first"""
    s = strings(k)
    return {f"C{k}_{n}": s[n].decode("latin-1").replace("\x05", "").strip() for n in numbers}


QUARREL = 210                                    # black: walking into the mansion 19:30-20:00 (fogu)
QUARREL_AT = {"farmer": (22, 29, 1), "Lumina": (20, 26, 3), "Romana": (24, 26, 2), "Sebastian": (22, 24, 0)}


def quarrel(face, title, place, hall_warp):
    """the mansion's front mat: Lumina and Romana's quarrel over the back support, Sebastian between them; hall_warp: the
    mat's own way in (otherwise). His answer: Lumina wrong -2000 her love, -10 theirs; Romana wrong -10 theirs;
    Sebastian wrong +3000 her love, +20 theirs (HMDS's)"""
    hall = mansion.LOCATION[mansion.HALL]
    consts, opening = dialogue_of(QUARREL, face, title, range(0, 24), "        ")
    c1, lumina_ = dialogue_of(QUARREL, face, title, range(27, 32), "            ")
    c2, romana_ = dialogue_of(QUARREL, face, title, range(32, 35), "            ")
    c3, sebastian_ = dialogue_of(QUARREL, face, title, range(35, 41), "            ")
    _, oops = dialogue_of(QUARREL, face, title, [31], "            ")
    consts.update(c1); consts.update(c2); consts.update(c3); opts = choice(QUARREL, (24, 25, 26)); consts.update(opts)
    put = lambda who, ent: (lambda x, y, f: f"        SetEntityPosition({ent}, {8 * x}, {8 * y}, {f})\n        SetEntityFacing({ent}, {f})\n")(*QUARREL_AT[who])
    friends = lambda n: f"            Proc080({place('Romana')}, {n})\n            Proc080({place('Sebastian')}, {n})\n"
    cond = f"Func03E(568) != 1 && Func03E({FLAG}) == 0 && Func03E({ROCK_RIVAL_FLAG}) != 5 && Func03E({EVENTS_FLAG}) == 0 && Func03E(3) == 19 && Func03E(4) >= 30 && " + \
           " && ".join(f"Func03E({f}) == 0" for f in MARRIED)
    body = f"""if {cond}
{{
    Proc034(2, 1)
    Proc016({hall}, {8 * QUARREL_AT['farmer'][0]}, {8 * QUARREL_AT['farmer'][1]})
{EVENT('    ')}{put('farmer', 0)}    Proc037(2)
{put('Lumina', place('Lumina'))}{put('Romana', place('Romana'))}{put('Sebastian', place('Sebastian'))}    Proc035(2, 1)
    Proc037(30)
    TalkOpen()
{opening}    var_0 = TalkChoice3(C{QUARREL}_24, C{QUARREL}_25, C{QUARREL}_26)
    switch var_0
    {{
        case 1
        {{
{lumina_}{LOVE(face, -2000, '            ')}{friends(-10)}        }}
        case 2
        {{
{romana_}{oops}{friends(-10)}        }}
        default
        {{
{sebastian_}            Proc08A({face('Lumina', 0)}, 3000)
{friends(20)}        }}
    }}
    TalkClose()
    Proc03F({EVENTS_FLAG}, 1)
{AGAIN("    ")}}}
else
{{
{hall_warp}}}
"""
    return "".join(f'    const {k} = "{v}"\n' for k, v in consts.items()) + "    var var_0\n", hearts(body)



ROCK_RIVAL_FLAG = 2007                            # rock.RIVAL_FLAG: 5 once she has married Rock (rock.py's wedding)
RES_CHOSEN_FLAG = 2013                           # bar_married.CHOSEN_FLAG: the boy's is Muffy
FREE = (f"Func03E(568) != 1 && Func03E({FLAG}) == 0 && Func03E({RES_CHOSEN_FLAG}) == 0 && Func03E({ROCK_RIVAL_FLAG}) != 5 && "
        + " && ".join(f"Func03E({f}) == 0" for f in ENGAGED + MARRIED))
SUNNY = "Func03E(6) == 0"
HEART_STEP = 10000                               # FoMT's hearts change colour at every so much love (08012770: 9999, 19999 ... 59999)
def loves(who, n, i):
    """the script giving love to who (a face's number). A wrong answer in a heart event (n under 0; the DS games' -2000) takes no more
    than the heart has over its colour's least: love is lost, never a colour (Seth, 2026-12-30, for all the valley's)"""
    if n >= 0: return f"{i}Proc08A({who}, {n})\n"
    over = f"Func089({who}) % {HEART_STEP}"
    return (f"{i}if {over} < {-n}\n{i}{{\n{i}    Proc08A({who}, 0 - {over})\n{i}}}\n{i}else\n{i}{{\n{i}    Proc08A({who}, {n})\n{i}}}\n")
LOVE = lambda face, n, i: loves(face("Lumina", 0), n, i)
FADE = lambda i, wait=60: f"{i}TalkClose()\n{i}Proc034(2, 1)\n{i}Proc037({wait})\n{i}Proc035(2, 1)\n{i}TalkOpen()\n"
# a moment gone by without the screen going dark: at the big tree a fade let the camera drift back to where the way in
# had put it (the scene's people at the screen's edge after it)
PAUSE = lambda i, wait=60: f"{i}TalkClose()\n{i}Proc037({wait})\n{i}TalkOpen()\n"
# after a scene that put people where their day does not (Seth saw Sebastian, left in the hall by the proposal, walk off
# into Romana's room; Romana and Lumina stood on where the scene had them, even after going out and in): they stay where
# the scene left them while the farmer is there, and are put where the clock says once he has gone (people.c's hold); he
# leaves when he likes, as after FoMT's heart events (Seth, 2026-12-23: no fade, no leaving made for him)
AGAIN = lambda i: f"{i}Proc03F({AGAIN_FLAG}, 1)\n"
EVENT = lambda i, song=17: f"{i}PlayBGM(1, {song})\n{i}SetEntityAnim(0, 402)\n"   # FoMT's heart events' start: their music (17),
                                                 # the farmer standing, not walking on the spot (Seth, 2026-12-24)
BY_CLOCK = lambda i: f"{i}Proc03F({AGAIN_FLAG}, 2)\n"   # people.c: everyone put where the clock says, now


def hearts(text):
    """a scene's script with the talk box closed and opened anew before anyone speaks after one shown with a heart: it stays
    on the box, on the next one's portrait too (Dr. Hardy had Griffin's, 2026-12-26); FoMT's own scenes do so. A branch's
    start and what follows it count as with the heart if they may be"""
    lines, out, on, before = text.split("\n"), [], False, []
    for j, l in enumerate(lines):
        w = l.strip()
        if w == "{": before.append(on)
        elif w == "}": on = before.pop() or on if before else on
        elif w in ("TalkOpen()", "TalkClose()"): on = False
        elif w.startswith("Proc032("): on = True
        elif w.startswith("Proc030(") and on and not lines[j + 1].strip().startswith("Proc032("):
            i = l[:len(l) - len(l.lstrip())]; assert out[-1].strip().startswith("Proc02D("), out[-1]
            out[-1:] = [f"{i}TalkClose()", f"{i}TalkOpen()", out[-1]]; on = False
        out.append(l)
    return "\n".join(out)


def heads(consts, names="var_0, var_9"):
    return "".join(f'    const {k} = "{v}"\n' for k, v in consts.items()) + f"    var {names}\n"


def arrival(warp, before, after):
    """a place's way in (places.warp) with an event: before, while the screen is dark (putting people); after, once seen"""
    assert warp.count("Proc035(2, 1)\n") >= 1                         # the way in's own fade is the first (a scene's after it)
    return warp.replace("Proc035(2, 1)\n", before + "Proc035(2, 1)\n", 1) + after


VISIT = 212                                       # purple: waking on a sunny morning, she comes to the farmhouse (fogu)
VISIT_FLAG = 2003                                 # people.c: her visit may be due (a boy, her first event seen): 983 wrapped
SCENE_FLAG = 2004                                 # people.c: 1 while a scene has her where the King is a guest (his spring
                                                  # at the big tree, 604): her place holds her, not him (STORE 996)
                                                  # 2 while his own scene there has him (king.spring): his, though her day has her there
AGAIN_FLAG = 2005                                 # people.c: set by a scene's end: everyone held where it left them, and put
                                                  # where the clock says when the farmer goes to another place


def visit(face, title, place, then):
    """the morning dispatcher (FoMT's 983) wrapped: her visit, then on to it (then: the wrapped one's number, MOVED)"""
    consts, ask = dialogue_of(VISIT, face, title, range(0, 4), "        ")
    c1, yes1 = dialogue_of(VISIT, face, title, [6, 7], "                ")
    c2, yes2 = dialogue_of(VISIT, face, title, [8, 9, 10], "                ")
    c3, no = dialogue_of(VISIT, face, title, [11], "                ")
    for c in (c1, c2, c3, choice(VISIT, (4, 5))): consts.update(c)
    me = place("Lumina")
    return heads(consts) + f"""    if {FREE} && {SUNNY} && Func03E({EVENTS_FLAG}) == 1
    {{
{EVENT('        ')}        SetEntityPosition({me}, GetEntityX(0) - 24, GetEntityY(0), 3)
        SetEntityFacing({me}, 3)
        SetEntityFacing(0, 2)
        TalkOpen()
{ask}        var_0 = TalkChoice2(C{VISIT}_4, C{VISIT}_5)
        switch var_0
        {{
            case 1
            {{
{yes1}{LOVE(face, 3000, "                ")}{FADE("                ")}{yes2}            }}
            default
            {{
{no}{LOVE(face, -2000, "                ")}            }}
        }}
        TalkClose()
        Proc034(2, 1)
        Proc00F({me})
        Proc03F({EVENTS_FLAG}, 2)
        Proc035(2, 1)
    }}
    Proc038({then})
"""


CHOKER = 213                                      # blue: coming to the spring by the big tree 15:30-18:00, sunny (HMDS:
CHOKER_AT = {"farmer": (22, 23, 3), "Lumina": (25, 23, 2)}   # out of the Sprite Company's tree to the Goddess Pond)


def choker(face, title, place, warp):
    """the big tree's place (valley 17) come into (warp: the way in): she has lost her choker by the spring"""
    consts, ask = dialogue_of(CHOKER, face, title, range(0, 6), "        ")
    c1, yes1 = dialogue_of(CHOKER, face, title, [8], "                ")
    c2, yes2 = dialogue_of(CHOKER, face, title, range(9, 14), "                ")
    c3, yes3 = dialogue_of(CHOKER, face, title, range(14, 18), "                ")
    c4, no1 = dialogue_of(CHOKER, face, title, [18, 19], "                ")
    c5, no2 = dialogue_of(CHOKER, face, title, range(20, 24), "                ")
    for c in (c1, c2, c3, c4, c5, choice(CHOKER, (6, 7))): consts.update(c)
    me = place("Lumina")
    hours = "(Func03E(3) == 15 && Func03E(4) >= 30 || Func03E(3) == 16 || Func03E(3) == 17)"
    put = lambda who, ent: (lambda x, y, f: f"    SetEntityPosition({ent}, {8 * x}, {8 * y}, {f})\n    SetEntityFacing({ent}, {f})\n")(*CHOKER_AT[who])
    before = f"""var_9 = 0
if {FREE} && {SUNNY} && Func03E({EVENTS_FLAG}) == 2 && {hours}
{{
    var_9 = 1
    Proc03F({SCENE_FLAG}, 1)
    Proc016({valley.LOCATION[17]}, {8 * CHOKER_AT['farmer'][0]}, {8 * CHOKER_AT['farmer'][1]})
{EVENT('    ')}{put('farmer', 0)}    Proc037(2)
{put('Lumina', me)}}}
"""
    after = f"""if var_9 == 1
{{
    TalkOpen()
{ask}    var_0 = TalkChoice2(C{CHOKER}_6, C{CHOKER}_7)
    switch var_0
    {{
        case 1
        {{
{yes1}{LOVE(face, 3000, "                ")}{PAUSE("                ", 90)}{yes2}{PAUSE("                ", 90)}{yes3}        }}
        default
        {{
{no1}{LOVE(face, -2000, "                ")}{PAUSE("                ")}{no2}        }}
    }}
    TalkClose()
    Proc034(2, 1)
    Proc00F({me})
    Proc03F({EVENTS_FLAG}, 3)
    Proc03F({SCENE_FLAG}, 0)
    Proc035(2, 1)
}}
"""
    return heads(consts), arrival(warp, before, hearts(after))


VAN_NIGHT = 214                                   # yellow: her room 21:00-23:00, sunny (fogu): she waits for Van
VAN_AT = {"farmer": (17, 23, 2), "Lumina": (14, 23, 3), "Van": (15, 26, 1)}   # her room (mansion map 15): its door below


def van_night(face, title, place, warp, room_in):
    """her room come into (warp: the way in, room_in: where it puts the farmer): Van can't sell her a TV"""
    put = lambda who, ent, i="    ": (lambda x, y, f: f"{i}SetEntityPosition({ent}, {8 * x}, {8 * y}, {f})\n{i}SetEntityFacing({ent}, {f})\n")(*VAN_AT[who])
    fx, fy, _ = VAN_AT["farmer"]
    consts, wait = dialogue_of(VAN_NIGHT, face, title, range(0, 5), "        ")
    c1, knock = dialogue_of(VAN_NIGHT, face, title, [5, 6], "        ")
    c2, van = dialogue_of(VAN_NIGHT, face, title, range(7, 13), "        ")
    c3, ask = dialogue_of(VAN_NIGHT, face, title, [13], "        ")
    c4, yes = dialogue_of(VAN_NIGHT, face, title, [16, 17], "                ")
    c5, no = dialogue_of(VAN_NIGHT, face, title, [18], "                ")
    for c in (c1, c2, c3, c4, c5, choice(VAN_NIGHT, (14, 15))): consts.update(c)
    me = place("Lumina")
    hours = "Func03E(3) >= 21 && Func03E(3) < 23"
    before = f"""var_9 = 0
if {FREE} && {SUNNY} && Func03E({EVENTS_FLAG}) == 3 && {hours}
{{
    var_9 = 1
    Proc016({mansion.LOCATION[15]}, {8 * fx}, {8 * fy})
{EVENT('    ')}{put('farmer', 0)}    Proc037(2)
{put('Lumina', me)}}}
"""
    after = f"""if var_9 == 1
{{
    TalkOpen()
{wait}{knock}    TalkClose()
{put('Van', VAN)}    Proc037(20)
    TalkOpen()
{van}    TalkClose()
    Proc034(2, 1)
    Proc00F({VAN})
    SetEntityFacing({me}, 3)
    Proc035(2, 1)
    TalkOpen()
{ask}    var_0 = TalkChoice2(C{VAN_NIGHT}_14, C{VAN_NIGHT}_15)
    switch var_0
    {{
        case 1
        {{
{yes}{LOVE(face, 3000, "            ")}        }}
        default
        {{
{no}{LOVE(face, -2000, "            ")}        }}
    }}
    TalkClose()
    Proc03F({EVENTS_FLAG}, 4)
}}
"""
    return heads(consts), arrival(warp, before, hearts(after))
