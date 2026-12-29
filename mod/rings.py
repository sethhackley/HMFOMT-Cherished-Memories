"""The seven rings of More Friends of Mineral Town, for both farmers, and what the Farm Degree page counts (mod/asm/rings.c).

Wedding (granted in rings.c for the boy), first birthday, tenth anniversary, Winter or Spring Thanksgiving, Starry Night,
one in the mailbox and one for ten million steps. Her scripts are More Friends' own with small corrections (EDITS); his get
the same here. gen_scripts.py calls his(), romance.py uses EDITS, BYTES and flags(), build.py raw()."""
import re, struct

FIELD, RINGS, MAIL, WINS, NOW = 0x9DC, 1018, 1019, 1020, 1031   # STORE in basement.c: one bit each (then bit 7: "all seven" said); a ring waits in the mailbox; contests won; the one in the farmer's hands
ANNIVERSARY, WALKER, BIRTHDAY, WEDDING, MAILBOX, STARRY, THANKS, ALL = range(8)
byte = lambda i: FIELD + 4 * i + 3
BYTES = [(byte(RINGS), b, 1) for b in range(8)] + [(byte(WINS + k), 0, 255) for k in range(6)] + [(byte(MAIL), 0, 255), (byte(NOW), 0, 255)]
SNOW_CONE, SNOW_CONE_ICON = 8, 247                                              # NOW's value for Kai's Snow-cone (husband.c's item_icon), after the rings'
HELD = 41                                                  # The Summer Sun, unused: the ring the farmer holds up
def flags(first):
    """More Friends' variables -> ours"""
    return {721 + b: first + b for b in range(7)} | {708: first + ALL} | {682 + k: first + 8 + k for k in range(6)} | {721 + len(BYTES) - 1: first + len(BYTES) - 1}   # the last: the ring held up (show)

GOT = r"Got a ring.\x05"
SEVEN = r"Tadaaaaa!\x05\x0CYou have collected all\r\n7 rings.\r\nCongratulations!\x05\x0CThat's all. You don't\r\nget a prize, or anything\r\nlike that.\x05"
TEN_MILLION = r"Ta-daaaa!\x05\x0CYour pedometer has just\r\ncounted 10,000,000.\x05\x0CCongratulations!\x05\x0CThat's a lot of steps, so\r\nhere is a ring for you.\x05"
def all_seven(v, fade=True):
    """v: the variable of the first ring here, or More Friends' numbers (721)"""
    last = 708 if v == 721 else v + ALL
    dark, light = ("Proc036(1, 0) Proc036(1, 0) Proc034(1, 1)", "Proc035(1, 1)") if fade else ("", "")
    return f"""if {" && ".join(f"Func03E({v + b}) == 1" for b in range(7))} && Func03E({last}) != 1 {{
    {dark} PlaySong(0, 190) TalkOpen() Proc02D(31) Proc030(57) TalkMessage(RING_SEVEN) TalkClose() Proc083(31) Proc03F({last}, 1) {light} }}
"""
def show(v, ring):
    held = v + len(BYTES) - 1
    return f"""Proc06B() TalkOpen() TalkMessage(RING_GOT) TalkClose()
    if Func040() {{ Proc03F({held}, {ring}) Proc049({HELD}) SetEntityFacing(0, 0) SetEntityAnim(0, 402) Proc037(2) SetEntityAnim(0, 66) Proc037(60) Proc046() SetEntityAnim(0, 402) }}
    Proc06C()
    Proc03F({v + ring}, 1)
    """ + all_seven(v)
def given(v, ring, who, face, when=""):
    """Someone says a line (RING_LINE) and gives it, unless the farmer has it"""
    return f"""if Func03E({v + ring}) == 0{when} {{
    TalkOpen() Proc02D({who}) Proc030({face}) Proc032({who}) TalkMessage(RING_LINE) TalkClose()
    {show(v, ring)}}}
"""

# --- for rings.c: the pictures from More Friends' game, and the story's variables the Farm Degree looks at
PICTURES = ((0x6F87C8, 0x6F8A28), (0x6F85E8, 0x6F8668), (0x6F8688, 0x6F8708), (0x6F8728, 0x6F87A8), (0x6F87C8, 0x6F8848), (0x6F8868, 0x6F88E8), (0x6F8908, 0x6F8988))   # More Friends', in bit order
MAIL_CHANCE = 30                                           # one night in so many the ring is in the mailbox
ART, GIRL_HEAD = 0x087FF200, 0x087FF200 + 7 * 0xA0
def art(rom, mfomt, place):
    data = b"".join(mfomt[a:a + 128] + mfomt[p:p + 32] for a, p in PICTURES)
    place(rom, ART, data + mfomt[0x6F7BA8:0x6F7C48])
SETS = [[70, 78, 87, 97, 105], [71, 79, 88, 98, 106], [73, 80, 90, 100, 107], [74, 82, 92, 101, 110], [75, 84, 94, 102, 109, 370], [76, 85, 95, 103, 111, 371],
        [*range(195, 200), 377], [*range(200, 205), 378], [*range(205, 210), 379], [*range(215, 220), 380], [*range(210, 215)], [171, 173, 175, 177, 179, 373]]
EVENTS = [(113, 119), (122, 127), (130, 135), (138, 143), (146, 151), (606, 610)]
MEMORIES = [(154, 169), (220, 220), (223, 223), (228, 228), (230, 236), (238, 243), (249, 253), (255, 256), (258, 258), (260, 262), (267, 267), (270, 274), (277, 289), (291, 291),
            (294, 294), (296, 296), (298, 301), (304, 304), (306, 311), (322, 323), (325, 326), (328, 330), (332, 332), (339, 339), (341, 341), (344, 369), (526, 526), (529, 535), (537, 545), (547, 561), (563, 571)]
def header():
    row = lambda l: ", ".join(map(str, l))
    return f"""#define RING_ART {ART:#x}
#define GIRL_HEAD {GIRL_HEAD:#x}
enum {{ RINGS = {RINGS}, RING_MAIL = {MAIL}, WINS = {WINS}, RING_NOW = {NOW}, MAIL_CHANCE = {MAIL_CHANCE}, RING_HELD = {HELD}, RING_ANIM = {ANIM} }};
static const u16 EVENT_SETS[] = {{ {row(n for s in SETS for n in [*s, 0])}, 0xFFFF }};
static const u16 EVENTS[] = {{ {row(n for s in EVENTS for n in s)}, 0 }};
static const u16 MEMORIES[] = {{ {row(n for s in MEMORIES for n in s)}, 0 }};
"""
ANIM = None
def icons(pack, mfomt):
    """The rings among the pictures of things held up: as golden lumber's, with their own tiles and colours. pack: as stone.icon"""
    global ANIM
    def frame(anim): n, step = struct.unpack("<HH", pack[0][anim]); assert n == 1; return struct.unpack_from("<H", pack[6][step])[0]
    gold = list(struct.unpack("<8H", pack[1][frame(210)])); assert gold[2] == 4 and gold[4] == 1, gold
    _, rest = struct.unpack("<HH", pack[6][struct.unpack("<HH", pack[0][210])[1]])
    ANIM = len(pack[0])
    for a, p in PICTURES:
        gold[3], gold[5] = len(pack[3]), len(pack[4])
        pack[3] += [mfomt[a + 32 * k:a + 32 * k + 32] for k in range(4)]; pack[4].append(mfomt[p:p + 32])
        pack[0].append(struct.pack("<HH", 1, len(pack[6]))); pack[6].append(struct.pack("<HH", len(pack[1]), rest)); pack[1].append(struct.pack("<8H", *gold))

def hooks(rom, sym, far):
    """By way of the rest of a function stone.py replaced"""
    for at, old, via, name in ((0x2ADA2, 0xE958, 0xA714, "steps_hook"), (0x70C12, 0x7549C, 0xA71C, "memo_start"), (0x755CC, 0x7549C, 0xA724, "memo_show")):
        struct.pack_into("<HHI", rom, via, 0x4B00, 0x4718, sym[name] | 1)
        assert rom[at:at + 4] == far(at, old), hex(at); rom[at:at + 4] = far(at, via)

# --- what they say: Winter Thanksgiving, Starry Night, birthday, tenth anniversary
FACE = {3: 8, 25: 88, 21: 125, 19: 77, 12: 104, 31: 57}
LINES = {
    3: (r"Wait, there's more!\r\nI found this ring and it\r\nmade me think of you!\x05",
        r"Here, \xFF!!\r\nIt sparkles just like the\r\nstars tonight!\x05",
        r"And this is your present!\r\nTa-daa! A ring!\x05",
        r"Ten whole years, \xFF)!\r\nThat calls for a ring!\x05"),
    25: (r"Oh, and take this, too.\r\nDon't make a big deal out\r\nof it, OK?\x05",
         r"Before you go...\r\nDad says I should just give\r\nthis to you already!\x05",
         r"You didn't think the food\r\nwas your only present,\r\ndid you?\x05",
         r"Ten years of putting up\r\nwith me! I'd say you've\r\nearned this!\x05"),
    21: (r"And this is for always\r\nworking so hard.\r\nPlease take care, OK?\x05",
         r"I have something for you.\r\nGrandma helped me pick\r\nit out.\x05",
         r"I have a present for you,\r\ntoo. I hope it fits!\x05",
         r"Ten years already...\r\nI'm glad I spent every one\r\nof them with you.\x05"),
    19: (r"This, too. Unlike the wine,\r\nit won't be empty by\r\ntomorrow...\x05",
         r"Hold out your hand.\r\nI don't give these to just\r\nanyone, you know.\x05",
         r"And here's your present.\r\nIt looks good on you!\x05",
         r"Ten years, \xFF).\r\nLike a good wine, we just\r\nget better.\x05"),
    12: (r"And... um... this, too.\r\nI read that a ring brings\r\nits owner luck...\x05",
         r"\xFF!...\r\nI'd like you to have this.\r\nPlease don't laugh...\x05",
         r"And here's a present.\r\nI wrapped it three times to\r\nget it right...\x05",
         r"If our ten years were a\r\nbook, I'd read it again\r\nfrom the beginning.\x05"),
    31: ("", "",
         r"And this is your present!\r\nI blessed it myself!\x05",
         r"Ten years go by so fast for\r\na Goddess...\x05\x0CI want you to have something\r\nthat lasts, \xFF)!\x05"),
}
for texts in LINES.values():
    for t in texts:
        for line in re.split(r"\\r\\n|\\x05\\x0C|\\x05", t): assert len(re.sub(r"\\xFF.", "x" * 6, line)) <= 28, line
consts = lambda **k: {n: t for n, t in k.items()}
RICK = r"I've been meaning to give\r\nyou this, \xFF!.\r\nMom says it's about time!\x05"
PARCEL = r"There's a small parcel with\r\na note from Kai.\x05\x0C\"Hey! It's a long way till\r\nSummer, so keep this with\r\nyou until I get there!\"\x05"
IN_BED = r"There was a ring with it.\x05"
IN_BOX = r"Huh? There is a ring\r\nin the mailbox.\x05"

def head(text, **names):
    """Adds lines to a script"""
    for s in names.values():
        for line in re.split(r"\\r\\n|\\x05\\x0C|\\x05", s): assert len(re.sub(r"\\xFF.", "x" * 6, line).replace('\\"', '"')) <= 28, line
    i = text.index("{\n") + 2
    return text[:i] + "".join(f'    const {n} = "{t}"\n' for n, t in names.items()) + text[i:]
def swap(text, old, new, count=1):
    assert text.count(old) == count, (old, text.count(old)); return text.replace(old, new)

PRESENT = re.compile(r"(?: *(?:PlaySong\(0, 106\)|SetEntityAnim\(0, 326\))\n){2} *(Proc04[9B]\(Func126\(\)\))\n *SetEntityAnim\(0, 338\)\n")
def anniversary(text, v, who=0):
    """The present after ten years of marriage is a ring. She (or he) has just said the line of the day"""
    years = 678 if v == 721 else 586
    say = f"TalkOpen() Proc02D({who}) Proc030({FACE[who]}) Proc032({who}) TalkMessage(RING_LINE) TalkClose()" if who else ""
    text, n = PRESENT.subn(lambda m: f"if Func03E({years}) >= 10 && Func03E({v + ANNIVERSARY}) == 0 {{ {say} {show(v, ANNIVERSARY)} }} else {{\n{m[0]}}}\n", text); assert n == 1, n
    return head(text, RING_GOT=GOT, RING_SEVEN=SEVEN, **({"RING_LINE": LINES[who][3]} if who else {}))

# --- his scripts {number: new source}. read(number): this game's, or what gen_scripts.py has made of it already
def his(read, v):
    out = {}
    lines = lambda who, n: dict(RING_LINE=LINES[who][n], RING_GOT=GOT, RING_SEVEN=SEVEN)
    for sid, who in ((1294, 3), (1295, 25), (1296, 21), (1297, 19), (1298, 12)):                   # they come to the farm
        out[sid] = head(swap(read(sid), "Proc04A(144)\n", given(v, THANKS, who, FACE[who]) + "SetEntityAnim(0, 326)\nProc04A(144)\n", 2), **lines(who, 0))
    for sid, who in ((1301, 3), (1302, 25), (1303, 21), (1304, 19), (1305, 12)):                   # dinner with her family
        out[sid] = head(swap(read(sid), f"    Proc08A({who}, 2000)\n", given(v, STARRY, who, FACE[who]) + f"    Proc08A({who}, 2000)\n"), **lines(who, 1))
    t = read(1306); end = "    if Func03E(76) == 2\n    {\n        Proc08A(19, 1000)\n"                  # or at home with his wife
    wives = ((3, 85), (25, 95), (21, 111), (19, 76), (12, 103), (31, 371))
    say = "".join(f"if Func03E({f}) == 2 {{ TalkOpen() Proc02D({w}) Proc030({FACE[w]}) Proc032({w}) TalkMessage(RING_LINE_{w}) TalkClose() }}\n" for w, f in wives)
    home = {w: LINES[w][1].replace(r"\xFF!", r"\xFF)") for w, _ in wives} | {25: r"Here! I was going to wait,\r\nbut I'm no good at keeping\r\nsecrets!\x05", 21: r"I have something for you.\r\nMerry Starry Night, dear.\x05",
            31: r"I caught a falling star for\r\nyou and made it into a ring!\r\n...Just kidding!\x05"}
    out[1306] = head(swap(t, end, f"if Func03E({v + STARRY}) == 0 {{ {say} {show(v, STARRY)} }}\n" + end), RING_GOT=GOT, RING_SEVEN=SEVEN, **{f"RING_LINE_{w}": l for w, l in home.items()})
    t = read(1299); end = "    Proc038(988)\n"                                                        # she puts it in his rucksack
    out[1299] = bed_gift(t, end, v)
    for sid, who in ((589, 3), (593, 25), (597, 21), (601, 19), (605, 12), (849, 31)):
        assert f"Proc02D({who})" in read(sid), (sid, who); out[sid] = anniversary(read(sid), v, who)
    for sid in (590, 595, 599, 603, 607, 851):                                                         # he came back with his hands free
        who = next(w for w in FACE if f"Proc032({w})" in read(sid) or f"Proc02D({w})" in read(sid)); out[sid] = anniversary(read(sid), v, who)
    out[825] = swap(swap(read(825), "    Proc03F(348, 1)\n", "    var var_0\n    var_0 = Func03E(348)\n    Proc03F(348, 1)\n"), "    Proc08A(31, 3000)\n", "    if var_0 == 0\n    {\n        Proc08A(31, 3000)\n    }\n")
    out[825] = swap(out[825], "    Proc077(0)\n", f"    Proc077(0)\n    {show(v, WALKER)}")    # the scene over: held up
    out[825] = head(re.sub(r'(const MESSAGE_0 = ").*(")', lambda m: m[1] + TEN_MILLION + m[2], out[825]), RING_GOT=GOT, RING_SEVEN=SEVEN)
    mail = v + len(BYTES) - 2
    box = f"""        if Func040() == 1 && Func03E({mail}) == 1 && Func03E({v + MAILBOX}) == 0
        {{
            TalkOpen() Proc024(RING_BOX) TalkClose()
            {show(v, MAILBOX)}
            Proc03F({mail}, 0)
            exit
        }}
        if Func040() == 1 && Func03E(1) == 0 && Func03E(2) >= 14 && Func03E(2) <= 20 && Func03E({v + THANKS}) == 0 && Func089(26) >= 40000 && Func03E({v + WEDDING}) == 0
        {{
            TalkOpen() Proc024(RING_KAI) TalkClose()
            {show(v, THANKS)}
            Proc08A(26, 1000)
            exit
        }}
"""
    out[157] = head(swap(read(157), "    if Func0FC() == 0\n    {\n", "    if Func0FC() == 0\n    {\n" + box), RING_BOX=IN_BOX, RING_KAI=PARCEL, RING_GOT=GOT, RING_SEVEN=SEVEN)
    # contests won, for the Farm Degree: dog, horse, hen, cow, sheep..., the cooking contest (More Friends' 682-687)
    won = lambda k: f"if Func03E({v + 8 + k}) < 100 {{ Proc03F({v + 8 + k}, Func03E({v + 8 + k}) + 1) }}\n"
    for sid, k in ((1145, 0), (1098, 1), (1264, 1), (1163, 2), (1190, 3), (1289, 4)):
        last = re.findall(r"    Proc038\(\d+\)\n", read(sid))[-1]; out[sid] = swap(read(sid), last, won(k) + last, read(sid).count(last))
    out[1129] = swap(read(1129), "        SetEntityFacing(0, 1)\n    }\n", "        SetEntityFacing(0, 1)\n" + won(5) + "    }\n", 2)
    return out

def bed_gift(text, end, v):
    line = text.rindex(end)
    return head(text[:line] + f"if Func03E({v + THANKS}) == 0 {{ TalkOpen() TalkMessage(RING_BED) TalkClose() Proc03F({v + THANKS}, 1)\n{all_seven(v)} }}\n" + text[line:], RING_BED=IN_BED, RING_SEVEN=SEVEN)

# --- her scripts: More Friends' {script: [(old, new), ...]} or a function of the text
def spring(text):
    """The cookies come with the ring, not instead of it"""
    return re.sub(r" *else\n *\{\n( *Proc04A\(140\)\n) *\}\n", r"SetEntityAnim(0, 326)\n\1", text, count=1)
def her_bed(text):
    i = text.index("    if Func03E(727) == 0\n    {\n"); n = len("    if Func03E(727) == 0\n    {\n")
    return head(text[:i + n] + "        TalkOpen() TalkMessage(RING_BED) TalkClose()\n" + text[i + n:], RING_BED=IN_BED)
def rick(text):
    """In More Friends Rick alone never gives his ring"""
    return head(swap(text, "    SetEntityFacing(1, 2)\n    Proc08A(2, 2000)\n", "    SetEntityFacing(1, 2)\n" + given(721, STARRY, 2, 1) + "    Proc08A(2, 2000)\n"), RING_LINE=RICK, RING_GOT=GOT, RING_SEVEN=SEVEN)
def at_home(text):
    """In More Friends her husband waits until they have a child who walks"""
    nod = "        TalkClose()\n        SetEntityAnim(0, 510)\n        Proc037(30)\n"; i = text.index(nod) + len("        TalkClose()\n")
    say = "".join(f"if Func03E({f}) == 2 {{ Proc02D({w}) Proc030({face}) Proc032({w}) }}\n" for f, w, face in ((80, 2, 1), (90, 26, 154), (100, 23, 24), (109, 7, 161), (119, 20, 36), (379, 32, 98), (390, 29, 115), (401, 30, 60)))
    gift = "if Func03E(379) == 2 { TalkMessage(MESSAGE_19) } else { TalkMessage(MESSAGE_20) }"       # the Kappa's own words
    return head(text[:i] + f"if Func03E({721 + STARRY}) == 0 {{ TalkOpen() {say} {gift} TalkClose() {show(721, STARRY)} }}\n" + text[i:], RING_GOT=GOT, RING_SEVEN=SEVEN)
HERS = {s: spring for s in (1153, 1154, 1155, 1157)} | {1158: her_bed, 1388: rick, 1392: at_home} | {s: (lambda t: anniversary(t, 721)) for s in (600, 604, 608, 611, 616)}

# --- More Friends' own ring scenes: her arm goes up, but it has no picture of a ring. As show(): held up over her head
def held_up(parts, compile_text, first):
    """parts: one of More Friends' scripts, translated; first: the first ring's variable here. Compiled code, as raw() below:
    not all of them can be decompiled. With something in her hands already: as it was"""
    import girl_text, translate
    d = dict(parts); JUMPS = range(0x18, 0x1F); PUSH = (0x17, 0x22, 0x23)
    def listing(code, base):
        out, pc, code = [], 0, code[4:4 + struct.unpack_from("<I", code)[0]]
        while pc < len(code):
            op, n = code[pc], translate.SIZE.get(code[pc], 0); arg = int.from_bytes(code[pc + 1:pc + 1 + n], "little")
            if op in JUMPS: arg += base
            out.append([base + pc, op, arg, arg]); pc += 1 + n
        return out, base + pc
    anim, wait, flag = (translate.FO[n] for n in ("SetEntityAnim", "Proc037", "Proc03F"))
    ins, _ = listing(d[b"CODE"], 0); is_ = lambda k, *want: all(i[1] in PUSH and i[2] == w if isinstance(w, int) else i[1] == 0x21 and i[2] == w[0] for i, w in zip(ins[k:], want))
    spots = [k for k in range(len(ins) - 5) if is_(k, 0, 66, (anim,), 60, (wait,)) and not (ins[k - 1][1] == 0x21 and is_(k - 2, 2, (wait,)))]   # (not show()'s own)
    if not spots: return parts
    for n, k in reversed(list(enumerate(spots))):
        ring = next((ins[j][2] - first for j in range(k + 5, min(k + 16, len(ins) - 2)) if ins[j][1] in PUSH and first <= ins[j][2] < first + ALL and is_(j + 1, 1, (flag,))), None)
        if ring is None: continue                                                                    # her arm up for something else
        new = dict(girl_text.chunks(compile_text(f"""#include "tools/mary/goodies/lib_fomt.txt"
script 1 Ring
{{
    if Func040() {{ Proc03F({first + len(BYTES) - 1}, {ring}) Proc049({HELD}) SetEntityAnim(0, 402) Proc037(2) SetEntityAnim(0, 66) Proc037(60) Proc046() SetEntityAnim(0, 402) }}
    else {{ SetEntityAnim(0, 66) Proc037(60) }}
}}
"""), 0)); assert not new.get(b"JUMP")
        extra, end = listing(new[b"CODE"], 100000 * (n + 1))
        while extra[-1][1] in (0, 0x20): end = extra.pop()[0]                                        # the script's end, and what fills its last word
        start = extra[0][0]
        for e in extra:
            if e[1] in JUMPS: assert e[2] != start and e[2] <= end; e[2] = e[2] if e[2] < end else ins[k + 5][0]
        assert not any(i[1] in JUMPS and i[2] in [x[0] for x in ins[k + 1:k + 5]] for i in ins)
        extra[0][0] = ins[k][0]; ins[k:k + 5] = extra                                              # (what jumps to it still does)
    return translate.assemble(parts, ins, bytearray(d[b"JUMP"]) if d.get(b"JUMP") else None)

# --- the wives on his birthday: these scripts cannot be decompiled, so compiled code goes in after "Happy birthday!"
WISHES = {638: 12, 640: 3, 644: 25, 647: 21, 650: 19, 653: 12, 861: 31}
def raw(sid, parts, compile_text, v):
    import girl_text, translate
    if sid not in WISHES: return parts
    who = WISHES[sid]; d = dict(parts); JUMPS = range(0x18, 0x1F)
    def listing(code, base):
        out, pc, code = [], 0, code[4:4 + struct.unpack_from("<I", code)[0]]
        while pc < len(code):
            op, n = code[pc], translate.SIZE.get(code[pc], 0); arg = int.from_bytes(code[pc + 1:pc + 1 + n], "little")
            if op in JUMPS: arg += base
            out.append([base + pc, op, arg, arg]); pc += 1 + n
        return out, base + pc
    say, anim = translate.FO["TalkMessage"], translate.FO["SetEntityAnim"]
    text = f'#include "tools/mary/goodies/lib_fomt.txt"\nscript {sid} Ring\n{{\n' + given(v, BIRTHDAY, who, FACE[who]) + "}\n"
    new = dict(girl_text.chunks(compile_text(head(text, RING_LINE=LINES[who][2], RING_GOT=GOT, RING_SEVEN=SEVEN)), 0)); assert not new.get(b"JUMP")
    def strings(s): n = struct.unpack_from("<I", s)[0]; return [s[4 + 4 * n + o:s.index(b"\0", 4 + 4 * n + o)] for o in struct.unpack_from(f"<{n}I", s, 4)]
    old, mine = strings(d[b"STR "]), strings(new[b"STR "])
    ins, _ = listing(d[b"CODE"], 0); love, spots = [], []
    for k in range(len(ins) - 2):
        a, b, c = ins[k:k + 3]
        if a[2] == who and b[2] == 3000 and c[1] == 0x21: love.append(k)
        if a[1] == 0x23 and a[2] == 0 and b[2] == 510 and c[1:3] == [0x21, anim] and love and len(spots) < len(love): spots.append(k)
    assert 1 <= len(love) == len(spots) <= 2, (sid, love, spots)
    for n, k in reversed(list(enumerate(spots))):
        extra, end = listing(new[b"CODE"], 100000 * (n + 1))
        assert extra[-1][1] == 0x20                                                              # (no filling: held_up)
        while extra[-1][1] == 0x20: end = extra.pop()[0]                                           # the script's end
        for i, e in enumerate(extra):
            if e[1] == 0x21 and e[2] == say: extra[i - 1][2] += len(old)
            assert e[1] not in JUMPS or e[2] <= end
        for e in extra:                                                                              # past its end: on with the old code
            if e[1] in JUMPS and e[2] == end: e[2] = ins[k][0]
        ins[k:k] = extra
    off, body = [], b""
    for s in old + mine: off.append(len(body)); body += s + b"\0"
    parts = translate.assemble(parts, ins, bytearray(d[b"JUMP"]) if d.get(b"JUMP") else None)
    return [[n, struct.pack(f"<I{len(off)}I", len(off), *off) + body if n == b"STR " else x] for n, x in parts]
