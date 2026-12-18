"""Barley borrows the grown dog so that Hannah can have puppies, and the farmer gives one to May or Stu.

One script of three morning visits, started by the way out of the farmhouse (358 the boy's, More Friends' 367 the girl's)
when nothing else happens that day. The game does not return to a script that starts another: without a visit, this one
must show the farm again. Its state is kept in spare bits of the dog's record (EXTRA_TABLE in romance.py), and
dog_day (mod/asm/husband.c) counts the days. The numbers to play with:"""
import struct
import translate

FRIENDSHIP = 150              # Barley's friendship, out of 255, before he asks
AWAY, BIRTH = 3, 21           # days the dog stays with Hannah; days after that until a puppy can leave her
ASK_AGAIN = 10                # days after a "no"
FOR_CHILD, FOR_BARLEY = 50, 10

# state: 0 nothing yet, 1 the dog is with Hannah, 2 Hannah is expecting, 3 the puppy is given. DAYS: since the state began.
# child: 1 May, 2 Stu. A "no" keeps state 0 and sets DAYS to count up from 1; 0 = he never asked
BYTES = [(0x1C9E, 5, 7), (0x1C9F, 0, 63), (0x1C9F, 6, 3)]

TEXT = {
    "ASK": r"Good morning, \xFF!.\x05\x0C\xFF# has grown into\r\na fine big dog, I see.\x05\x0CI've got a favor I'd\r\nlike to ask of you.\x05",
    "ASK_2": r"My Hannah is all grown up,\r\ntoo, and I'd love for her\r\nto have puppies.\x05\x0CWould you lend me \xFF#\r\nfor a few days? I'll take\r\ngood care of him.\x05",
    "YES": "Lend him", "NO": "Don't lend him",
    "REFUSED": r"I see... Well, he's\r\nyour dog, after all.\x05\x0CI'll ask you again some\r\nother time. Bye now.\x05",
    "THANKS": r"That's great!\r\nThanks so much!\x05\x0CHannah will be so happy\r\nto have company.\x05",
    "LEAVE": r"I'll bring him back in\r\na few days.\x05\x0CCome along, \xFF#!\x05",
    "BACK": r"Good morning, \xFF!.\r\nI've brought \xFF#\r\nback to you.\x05",
    "BACK_2": r"He was a perfect gentleman!\r\nHe and Hannah got along\r\njust fine.\x05\x0CIf there are puppies,\r\nyou'll be the first one\r\nto know. Bye now.\x05",
    "BORN": r"\xFF!, good news!\r\nHannah had her puppies!\x05\x0CThe others have all found\r\na home, but this little one\r\nstill needs somebody.\x05",
    "BORN_2": r"He takes after \xFF#,\r\ndon't you think?\x05",
    "MAY": r"He's so cuuute!\r\nCan I have him, Grampa?\r\nPleeease?\x05",
    "STU": r"No fair! I want a puppy,\r\ntoo!\x05",
    "DECIDE": r"Now, now, you two.\x05\x0C\xFF# is the father, so\r\nI think \xFF! should\r\nbe the one to decide.\x05",
    "WHO": r"Who should get the puppy?\x05",
    "TO_MAY": "Give him to May", "TO_STU": "Give him to Stu",
    "MAY_YES": r"Really!? Yaaay!\r\nThank you, \xFF!!\x05\x0CI'll love him and feed him\r\nevery single day!\x05",
    "STU_NO": r"Aw, man... Can I come over\r\nand play with him, May?\x05",
    "MAY_SURE": r"Of course you can!\x05",
    "STU_YES": r"Wow! You mean it!?\r\nThanks, \xFF!!\x05\x0CI won't be bored any more!\r\nI'll teach him all kinds\r\nof tricks!\x05",
    "MAY_NO": r"Aww... Bring him over to\r\nplay with Hannah and me,\r\nOK, Stu?\x05",
    "STU_SURE": r"You bet!\x05",
    # once, the next time the farmer just talks to the new owner
    "TALK_MAY": r"Hi, \xFF!!\r\nThank you for the puppy!\x05\x0CHe follows me everywhere,\r\nand Hannah looks so happy\r\nto have him at home.\x05\x0CCome and see him any time\r\nyou like, OK?\x05",
    "TALK_STU": r"Hey, \xFF!! Thanks\r\nfor the puppy!\x05\x0CI'm teaching him to sit.\r\nGrandma says he listens\r\nbetter than I do!\x05\x0CCome and play with him any\r\ntime you like!\x05",
    "PET": r"Arf! Arf!\r\nHe's wagging his tail.\x05",
    "END": r"He'll have a good home.\r\nThank you, \xFF!.\r\nAnd thank you, \xFF#!\x05",
}

def check_text():
    """28 characters a line, with the longest names (farmer 6, dog 6 + a little air), 3 lines a page."""
    for key, t in TEXT.items():
        for page in t.replace(r"\x05", "").split(r"\x0C"):
            lines = page.split(r"\r\n"); assert len(lines) <= 3, (key, page)
            for l in lines: assert len(l.replace(r"\xFF!", "N" * 6).replace(r"\xFF#", "D" * 6)) <= 28, (key, l)

def source(number, STATE, DAYS, CHILD):
    say = lambda who, face, *lines: f"TalkOpen()\nProc030({face})\nProc02D({who})\n" + "".join(f"TalkMessage({l})\n" for l in lines) + "TalkClose()\n"
    walk = lambda e, anim, how, to: f"SetEntityAnim({e}, {anim})\n{how}({e}, {to}, 1)\n"
    put = lambda e, anim, x, y, face: f"SetEntityPosition({e}, {x}, {y}, {face})\nSetEntityAnim({e}, {anim})\n"
    prop = lambda e, anim, x, y, face: f"SetEntityPosition({e}, {x}, {y}, {face})\nProc010({e}, 0)\nSetEntityAnim({e}, {anim})\nProc012({e})\n"
    DOG, PUPPY = (824, 828), (942, 946)            # standing, walking; the same for every animal and person below
    BARLEY, MAY, STU = (2543, 2547), (2535, 2539), (2232, 2236)
    still = "if Func040() == 1\n{\nSetEntityAnim(0, 402)\n}\nelse\n{\nSetEntityAnim(0, 338)\n}\n"
    def leave(*who):
        """They walk to the path in a line, first to last, and up the road."""
        out = ""
        for k, (e, a) in enumerate(who): out += f"SetEntityFacing({e}, 3)\n" + walk(e, a[1], "Proc008", 337 - 24 * k)
        for e, a in who: out += f"Proc00C({e})\nSetEntityAnim({e}, {a[0]})\n"
        for k, (e, a) in enumerate(who):
            if k: out += walk(e, a[1], "Proc008", 337) + f"Proc00C({e})\n"
            out += f"SetEntityFacing({e}, 1)\n" + walk(e, a[1], "Proc00A", 0)
        return out + "".join(f"Proc00C({e})\nProc00F({e})\n" for e, _ in who)
    festivals = ((0, 1, 14, 18, 22), (1, 1, 7, 20, 24), (2, 3, 9, 13, 18, 21, 30), (3, 14, 24, 30))
    feast = " || ".join(f"Func03E(1) == {s} && Func03E(2) == {d}" for s, *days in festivals for d in days)
    good = f"Func03E(3) >= 6 && Func03E(3) < 12 && Func086(4) == 1 && !({feast})"
    # he asks, and brings the puppy, in clear weather; the dog comes home in the rain too
    check_text()
    return f"""#include "tools/mary/goodies/lib_fomt.txt"
script {number} Puppies
{{
""" + "".join(f'    const {k} = "{v}"\n' for k, v in TEXT.items()) + f"""    var var_0
    if {good}
    {{
        if Func03E({STATE}) == 0 && Func03E(6) == 0
        {{
            if Func03E(65) != 0 && Func03E(403) == 0 && Func07F(4) >= {FRIENDSHIP} && (Func03E({DAYS}) == 0 || Func03E({DAYS}) > {ASK_AGAIN}) && !(Func03E(1) == 0 && Func03E(2) >= 16)
            {{
                {still}{put(4, BARLEY[0], 228, 145, 1)}Proc035(2, 1)
                {say(4, 180, "ASK")}{say(4, 183, "ASK_2")}TalkOpen()
                var_0 = TalkChoice2(YES, NO)
                TalkClose()
                if var_0 == 1
                {{
                    {say(4, 181, "THANKS")}Proc034(2, 1)
                    if Func040() == 1
                    {{
                        SetEntityAnim(0, 402)
                    }}
                    else if Func041() == 2
                    {{
                        Proc046()
                        SetEntityAnim(0, 402)
                    }}
                    Proc00F(43)
                    Proc03F(403, 1)
                    Proc11B(4, 0)
                    Proc03F({STATE}, 1)
                    Proc03F({DAYS}, 0)
                    Proc080(4, {FOR_BARLEY})
                    {prop(70, DOG[0], 252, 124, 2)}Proc035(2, 1)
                    {say(4, 180, "LEAVE")}{leave((4, BARLEY), (70, DOG))}
                }}
                else
                {{
                    {say(4, 180, "REFUSED")}Proc03F({DAYS}, 1)
                    {leave((4, BARLEY))}
                }}
                SetEntityFacing(0, 0)
            }}
            else
            {{
                Proc035(2, 1)
            }}
        }}
        else if Func03E({STATE}) == 1 && Func03E({DAYS}) >= {AWAY}
        {{
            Proc00F(43)
            {still}{put(4, BARLEY[0], 228, 145, 1)}{prop(70, DOG[0], 252, 124, 2)}Proc035(2, 1)
            {say(4, 181, "BACK")}{say(4, 180, "BACK_2")}{leave((4, BARLEY))}
            Proc034(2, 1)
            Proc00F(70)
            Proc03F(403, 0)
            Proc11C(4)
            Proc03F({STATE}, 2)
            Proc03F({DAYS}, 0)
            SetEntityFacing(0, 0)
            Proc035(2, 1)
        }}
        else if Func03E({STATE}) == 2 && Func03E({DAYS}) >= {BIRTH} && Func03E(6) == 0
        {{
            {still}{put(4, BARLEY[0], 228, 145, 1)}{put(5, MAY[0], 276, 124, 2)}{put(16, STU[0], 300, 124, 2)}{prop(70, PUPPY[0], 252, 124, 2)}Proc035(2, 1)
            {say(4, 181, "BORN")}{say(4, 180, "BORN_2")}{say(5, 177, "MAY")}{say(16, 130, "STU")}SetEntityFacing(4, 3)
            {say(4, 180, "DECIDE")}SetEntityFacing(4, 1)
            {say(4, 180, "WHO")}TalkOpen()
            var_0 = TalkChoice2(TO_MAY, TO_STU)
            TalkClose()
            Proc03F({STATE}, 3)
            Proc03F({DAYS}, 0)
            Proc080(4, {FOR_BARLEY})
            if var_0 == 1
            {{
                Proc03F({CHILD}, 1)
                Proc080(5, {FOR_CHILD})
                {say(5, 177, "MAY_YES")}{say(16, 131, "STU_NO")}SetEntityFacing(5, 3)
                {say(5, 177, "MAY_SURE")}SetEntityFacing(5, 2)
                {say(4, 181, "END")}{leave((16, STU), (5, MAY), (70, PUPPY), (4, BARLEY))}
            }}
            else
            {{
                Proc03F({CHILD}, 2)
                Proc080(16, {FOR_CHILD})
                {say(16, 129, "STU_YES")}SetEntityFacing(5, 3)
                {say(5, 178, "MAY_NO")}{say(16, 129, "STU_SURE")}SetEntityFacing(5, 2)
                {say(4, 181, "END")}{leave((5, MAY), (16, STU), (70, PUPPY), (4, BARLEY))}
            }}
            Proc11C(99)
            SetEntityFacing(0, 0)
        }}
        else
        {{
            Proc035(2, 1)
        }}
    }}
    else
    {{
        Proc035(2, 1)
    }}
}}
"""

def talk(number, sid, original, STATE, DAYS, CHILD):
    """Script sid (1029 May, 1019 Stu) with the puppy's lines in front, for both farmers: an ordinary talk in an ordinary
    place, with empty hands, once (DAYS becomes 1; nobody counts days any more). Anything else is the original script."""
    who, child, stand, places, pages = {1029: (5, 1, 2535, (0, 5, 7, 41, 42), ((177, "TALK_MAY"),)), 1019: (16, 2, 2232, (5, 14), ((129, "TALK_STU"),))}[sid]
    here = " || ".join(f"GetEntityLocation({who}) == {p}" for p in places)
    return f"""#include "tools/mary/goodies/lib_fomt.txt"
script {number} PuppyTalk
{{
""" + "".join(f'    const {k} = "{TEXT[k]}"\n' for _, k in pages) + f"""    var var_0, var_2
    if Func086({who}) == 0 || Func05D() || !({here})
    {{
        var_0 = 1
    }}
    if Func03E(1) == 2 && Func03E(2) == 30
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
    if var_0 == 0 && Func03E({STATE}) == 3 && Func03E({CHILD}) == {child} && Func03E({DAYS}) == 0
    {{
        SetEntityAnim({who}, {stand})
        var_2 = GetEntityFacing({who})
        SetEntityFacing({who}, GetOppositeFacing(GetEntityFacing(0)))
        TalkOpen()
        Proc02D({who})
""" + "".join(f"        Proc030({face})\n        TalkMessage({k})\n" for face, k in pages) + f"""        Proc083({who})
        TalkClose()
        Proc03F({DAYS}, 1)
        SetEntityFacing({who}, var_2)
    }}
    else
    {{
        Proc038({original})
    }}
}}
"""

def pet(number):
    """Pressing A on the puppy in his new home (husband.c), as script 12 is for Hannah."""
    return f"""#include "tools/mary/goodies/lib_fomt.txt"
script {number} PuppyPet
{{
    const PET = "{TEXT['PET']}"
    PlaySong(0, 169)
    TalkOpen()
    TalkMessage(PET)
    TalkClose()
}}
"""

def start(parts, number):
    """Adds the script to the end of 358's (or 367's) list of morning events: where the last test fails."""
    code = bytearray(dict(parts)[b"CODE"])                                          # its length, then the code
    size = struct.unpack_from("<I", code)[0]; del code[4 + size:]
    fade_in = bytes((0x23, 2, 0x23, 1, 0x21, 0x34, 0, 0, 0, 0x20)); tail = code.rindex(fade_in) - 4; assert size - tail < 14
    test = struct.pack("<BI", 0x1B, tail); last = code.rindex(test); assert tail - last < 20    # "if not, go to the end"
    struct.pack_into("<I", code, last + 1, size)
    code += struct.pack("<BhBIB", 0x22, number, 0x21, 0x37, 0x20)
    struct.pack_into("<I", code, 0, len(code) - 4)
    return [[n, bytes(code) if n == b"CODE" else d] for n, d in parts]
