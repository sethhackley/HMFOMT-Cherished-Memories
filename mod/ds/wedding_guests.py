"""What everyone says at the valley's two beach weddings (rock.wedding, bar_married.wedding) while they still stand there after
it, till the farmer leaves the beach (Seth, 2026-12-28: "the characters in the crowd don't have any unique comments on the
wedding"). Neither DS game has lines for it: these are ours, in their voices. None says who is whose sweetheart: a guest may be
the farmer's husband or married to another by then. The scene's end tells which wedding it was (lumina.AGAIN_FLAG: people.c's
hold, 0 again when the farmer leaves)"""
from . import lumina
from .duck_festival import choose

ROCKS, MUFFYS = 3, 4                             # people.c: held as 1 is
DIGGERS = 6                                      # Carter's and Flora's (dig_married.wedding; Seth, 2026-12-30)
TOLD_FLORA, TOLD_CARTER = 7, 8                   # nor these: in the tent, the other told that Flora, or Carter, marries the farmer (dig_married.feather_yes)
WALKED = 5                                       # and no wedding: Flora walked home to the tent (dig_events.IN_TENT; Seth, 2026-12-30)
END = lambda which, i: f"{i}Proc03F({lumina.AGAIN_FLAG}, {which})\n"
IS = lambda which: f"Func03E({lumina.AGAIN_FLAG}) == {which}"
ME = b"\xff$"                                    # the farmer's name
LINES = {                                        # name: {wedding: (text, expression)}
    "Rock": {ROCKS: (b"Ha ha ha! I'm a married man! Can you believe it?\x05\x0cThanks for coming, " + ME + b"! This is the best day ever!\x05", 1),
             MUFFYS: (b"I love weddings! Everybody's happy, and nobody has to work!\x05\x0cHa ha ha ha!\x05", 1)},
    "Lumina": {ROCKS: (b"Thank you for coming, " + ME + b". I'm so happy today.\x05\x0cGrandma was trying so hard not to cry. Did you see her?\x05", 1),
               MUFFYS: (b"Muffy looked so happy. I almost cried during the vows.\x05\x0cWeddings are wonderful, aren't they?\x05", 1)},
    "Romana": {ROCKS: (b"My little Lumina is all grown up. I am glad I lived to see this day.\x05\x0cThat boy had better be good to her. Hmmpf!\x05", 1)},
    "Sebastian": {ROCKS: (b"Miss Lumina was a beautiful bride. Ms. Romana is so proud.\x05\x0cPlease excuse me. I seem to have something in my eye.\x05", 1)},
    "Nami": {ROCKS: (b"Rock, married... I never thought I'd see the day.\x05\x0cIt was a nice ceremony, though. I'm glad I came.\x05", 0)},
    "Ruby": {ROCKS: (b"My boy's all grown up! I'm so proud I could burst!\x05\x0cAnd now I have a daughter, too. Isn't that wonderful?\x05", 1),
             MUFFYS: (b"My, what a lovely wedding! Those two look so happy together.\x05\x0cI'll have to cook them something special!\x05", 1),
             DIGGERS: (b"My, what a lovely wedding! And they'll still live in that little tent, can you imagine?\x05\x0cI'll bring them a good hot meal tomorrow!\x05", 1)},
    "Muffy": {MUFFYS: (b"I'm really Griffin's wife! Somebody pinch me!\x05\x0cThank you so much for coming, " + ME + b"!\x05", 4),
              DIGGERS: (b"Flora looks so happy! I wonder what they'll do for a honeymoon.\x05\x0cProbably dig somewhere else! Hee hee!\x05", 1)},
    "Griffin": {MUFFYS: (b"Hahaha... Everybody's looking at me. It's kind of embarrassing.\x05\x0cThanks for coming, " + ME + b". It means a lot to us.\x05", 4),
                DIGGERS: (b"Good for him. That man's spent half his life looking down holes.\x05\x0cThe drinks are on me tonight. Hahaha...\x05", 1)},
    "Vesta": {MUFFYS: (b"Well, it's about time! Those two were made for each other.\x05\x0cYou'd better treat her right, Griffin! Ha ha ha!\x05", 1),
              DIGGERS: (b"I knew it! Nobody eats that girl's cooking for years unless it's love!\x05\x0cHa ha ha ha!\x05", 1)},
    "Flora": {WALKED: (b"I'm so glad it was you, " + ME + b". I'd have been scared all alone.\x05\x0cPlease don't tell the professor I almost hit you, okay?\x05", 5),
              DIGGERS: (b"I'm really the professor's wife! What should I call him now?\x05\x0cThank you so much for coming, " + ME + b"!\x05", 4),
              TOLD_FLORA: (b"I was so nervous about telling the professor!\x05\x0cI'm going to be your bride, " + ME + b". I can't wait!\x05", 4),
              TOLD_CARTER: (b"Look, the professor's blushing! I've never seen that before.\x05\x0cPlease make him eat his vegetables, " + ME + b".\x05", 1)},
    "Carter": {WALKED: (b"You walked Flora home? Thank you, " + ME + b"!\x05\x0cShe says she's tough, but she's scared of the dark. Don't tell her I said so!\x05", 1),
               DIGGERS: (b"Hahahaha! My greatest discovery was beside me all along!\x05\x0cThank you for coming, " + ME + b"!\x05", 4),
               TOLD_FLORA: (b"Flora, a bride... It feels like she was my student only yesterday.\x05\x0cMake her happy, " + ME + b". That's an order from her professor!\x05", 0),
               TOLD_CARTER: (b"Me, a groom! I've dug up a lot of things in my life, but never a surprise like this!\x05\x0cI'll make you happy, " + ME + b".\x05", 4)}}


def talk(name, where, const, say_):
    """people.talk's (as duck_festival.talk): what they say (where), at a wedding theirs of it"""
    parts = []
    for which, (line, e) in LINES.get(name, {}).items():
        const(f"WED_{which}", [line]); parts.append((IS(which), say_(f"WED_{which}", e)))
    return choose(parts + [(None, where)]) if parts else where


def NOT(name):
    """and not at one of theirs: the first meeting's words are for elsewhere (Sebastian's "Welcome to the villa" on the beach)"""
    return "".join(f" && Func03E({lumina.AGAIN_FLAG}) != {which}" for which in LINES.get(name, {}) if which in (ROCKS, MUFFYS, DIGGERS))


def extra(name, face, consts, text):
    """(the consts, the script's saying) of an extra's talk (rock.py's, bar.py's extra_talk) with theirs in front"""
    from . import people
    def const(c, lines):
        nonlocal consts
        consts += f'    const {c} = "{people.fomt_text([], lines)}"\n'
    text = talk(name, text, const, lambda c, e: f"    Proc030({face(name, e)})\n    TalkMessage({c})\n")
    return consts, text


CARTER = b"What a wonderful ceremony. May the Harvest Goddess always watch over them.\x05\x0cI'd never held one on a beach before. The sea air is lovely!\x05"
def carter(b):
    """Pastor Carter, who stays too (Seth, 2026-12-28: "carter disappears after the vows"; people.c's ds_carter_update): his own
    talk (1024) wrapped. With something in the farmer's hands, his usual answers to it"""
    import romance
    from . import people, rock
    e = rock.PRIEST[0]; name, faces = rock.FOMT["Carter"]
    b.wrap(1024, romance.TRUE, b.script(f"""    const LINE = "{people.fomt_text([], [CARTER])}"
    var var_0
    if ({IS(ROCKS)} || {IS(MUFFYS)} || {IS(DIGGERS)}) && Func040() == 1
    {{
        var_0 = GetEntityFacing({e})
        SetEntityFacing({e}, GetOppositeFacing(GetEntityFacing(0)))
        TalkOpen()
        Proc02D({name})
        Proc030({faces[1]})
        TalkMessage(LINE)
        TalkClose()
        SetEntityFacing({e}, var_0)
    }}
    else
    {{
        Proc038(MOVED(1024))
    }}
"""))
