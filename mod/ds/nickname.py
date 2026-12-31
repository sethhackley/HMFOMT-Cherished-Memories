"""What her husband calls her (Seth, 2026-12-26): the Harvest King, Rock and Griffin are married in the Kappa's wedding, the
only one of More Friends' with no question of a nickname. They ask as the other husbands (859) and the Goddess (goddess.py's
nickname) do: the first evening at home, or, already married and never asked, at the next talk. Flag 635 (goddess.py's, the
boy's; the girl's game has no use of it): asked. The nickname is the game's own (Proc129; \\xFF) in the lines)."""
ASKED = 635
SCENE_ASKED = 9635                               # in king_scenes.py's sources, whose flags are More Friends': its map's name for it

# WED: at the wedding, ASK: at a talk; SELF .. OTHER: the four choices, HONEY's and DARLING's are the names (8 characters at most)
LINES = {
    "Griffin": {"WED": r"Now that we're married,\r\nwhat should I call you?\x05", "ASK": r"Say, I never did ask.\r\nWhat should I call you now\r\nthat we're married?\x05",
                "HONEY": "Honey", "DARLING": "Darling", "N_SELF": r"\xFF!, huh? I've\r\nalways liked that name.\x05",
                "N_HONEY": r"Honey, huh? Hahaha...\r\nThat's a little\r\nembarrassing.\x05", "N_DARLING": r"Darling, huh? The regulars\r\nwill never let me hear the\r\nend of it.\x05",
                "N_WHAT": r"Something else? All right,\r\nlet's hear it.\x05", "N_OTHER": r"\xFF)...\r\nYeah. That suits you.\x05",
                "N_DONE": r"Then from now on, I'll call\r\nyou \xFF).\x05"},
    "Rock": {"WED": r"Hey, we're married! We need\r\nnicknames! What should I\r\ncall you?\x05", "ASK": r"Hey, I just thought of\r\nsomething! You don't have a\r\nnickname yet!\x05\x0CWhat should I call you?\x05",
             "HONEY": "Honey", "DARLING": "Darling", "N_SELF": r"Just \xFF!?\r\nWell, it's a great name!\x05",
             "N_HONEY": r"Honey! Heh heh, that's\r\nsweet!\x05", "N_DARLING": r"Darling! Ooh, we sound so\r\ngrown-up!\x05",
             "N_WHAT": r"You've got a better one?\r\nTell me, tell me!\x05", "N_OTHER": r"\xFF)!\r\nThat's so cool!\x05",
             "N_DONE": r"Okay! From now on, you're\r\n\xFF)!\x05"},
    "Carter": {"WED": r"Why don't we invent some\r\nsnazzy nicknames? You can\r\ncall me Carter.\x05\x0CWhat should I call you?\x05", "ASK": r"It strikes me I still call\r\nyou by your name, as if you\r\nwere my assistant.\x05\x0CWhat should I call you,\r\nmy dear?\x05",
               "HONEY": "Honey", "DARLING": "Darling", "N_SELF": r"\xFF! it is.\r\nA classic! The classics\r\nlast for centuries.\x05",
               "N_HONEY": r"Honey! Did you know that\r\nhoney keeps for thousands of\r\nyears? It's perfect!\x05", "N_DARLING": r"Darling! Oh my.\r\nI'm blushing like a\r\nschoolboy.\x05",
               "N_WHAT": r"You have another idea?\r\nLet's unearth it!\x05", "N_OTHER": r"\xFF)...\r\nMarvelous! A true find!\x05",
               "N_DONE": r"All right then. I'll call\r\nyou \xFF) from now\r\non.\x05"},
    "King": {"WED": r"My bride should have a name\r\nonly I use. What shall I\r\ncall you?\x05", "ASK": r"It occurs to me that I never\r\nasked. What shall your King\r\ncall you?\x05",
             "HONEY": "My Queen", "DARLING": "Darling", "N_SELF": r"\xFF!. Hmph.\r\nA fine name needs nothing\r\nadded.\x05",
             "N_HONEY": r"Ha! Naturally. What else\r\nwould a king's wife be?\x05", "N_DARLING": r"D-Darling...? Hmph. Only\r\nwhen no one is listening.\x05",
             "N_WHAT": r"You have your own idea?\r\nSpeak.\x05", "N_OTHER": r"\xFF)...\r\nI'll allow it.\x05",
             "N_DONE": r"Then it is decreed. You are\r\n\xFF).\x05"},
}


def consts(name, ask):
    from . import king
    lines = {"SELF": "Just my name", "OTHER": "Other", **LINES[name]}
    for k, t in lines.items():
        if t.endswith(r"\x05"): king.check(t)
    assert all(len(lines[k]) <= 8 for k in ("HONEY", "DARLING"))
    return "".join(f'    const NICK_{k} = "{t}"\n' for k, t in lines.items() if k not in ("WED", "ASK") or k == ask)


def question(ask, title, faces, var, asked, i):
    """the script, no talk box open before or after; faces: asking, pleased; var: one to keep the choice in; asked: the flag"""
    say = lambda *lines: f"{i}TalkOpen()\n" + "".join(f"{i}Proc02D({title})\n{i}Proc030({f})\n{i}Proc032({f})\n{i}TalkMessage(NICK_{k})\n" for f, k in lines) + f"{i}TalkClose()\n"
    plain, glad = faces
    case = lambda n, body: f"{i}case {n}\n{i}{{\n{body}{i}}}\n"
    return (say((plain, ask)) + f"{i}TalkOpen()\n{i}{var} = TalkChoice4(NICK_SELF, NICK_HONEY, NICK_DARLING, NICK_OTHER)\n{i}TalkClose()\n{i}switch {var}\n{i}{{\n"
            + case(1, f'{i}Proc129("\\xFF!")\n' + say((glad, "N_SELF"), (glad, "N_DONE")))
            + case(2, f"{i}Proc129(NICK_HONEY)\n" + say((glad, "N_HONEY"), (glad, "N_DONE")))
            + case(3, f"{i}Proc129(NICK_DARLING)\n" + say((glad, "N_DARLING"), (glad, "N_DONE")))
            + case(4, say((plain, "N_WHAT")) + f"{i}Proc034(3, 1)\n{i}Proc0A6(5, 0)\n{i}Proc06B()\n{i}Proc035(3, 1)\n" + say((glad, "N_OTHER"), (glad, "N_DONE")))
            + f"{i}}}\n{i}Proc03F({asked}, 1)\n{i}SetEntityAnim(0, 510)\n{i}Proc037(60)\n{i}SetEntityAnim(0, 402)\n")


def at_talk(name, married, entity, title, faces):
    """in his talk script, once he faces her (var_0: how he stood; var_1: free till then)"""
    return f"    if {married} && Func03E({ASKED}) == 0\n    {{\n{question('ASK', title, faces, 'var_1', ASKED, '        ')}        SetEntityFacing({entity}, var_0)\n        exit\n    }}\n"


def in_wedding(text, name, title, faces):
    """More Friends' 860: after his first words at home"""
    old = "    TalkMessage(MESSAGE_4)\n    TalkClose()\n"; assert text.count(old) == 1
    text = text.replace(old, old + question("WED", title, faces, "var_0", SCENE_ASKED, "    "))
    i = text.index("    const "); text = text[:i] + consts(name, "WED") + text[i:]
    if "var var_0" not in text:
        j = text.index("\n", text.rindex("    const ")) + 1; text = text[:j] + "    var var_0\n" + text[j:]
    return text
