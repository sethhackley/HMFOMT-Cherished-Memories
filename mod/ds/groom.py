"""Griffin and Rock (and Carter the archaeologist, 2026-12-30: in Gray's suit) in tuxedos for their church weddings with the girl (Seth, 2026-12-28; at the beach they keep their own
clothes), as the girl's game's own grooms wear them. HMDS has no picture of either in one; made of the games' own pixels:
More Friends' suits (Gray's dark one for Griffin, the Doctor's white one for Rock; both with a red bow tie) under their own
heads (HMDS's standing cells), moved as those grooms' are from frame to frame; Griffin's ponytail over the back of it. What
showed of their own clothes at the neck is the suit's collar. 15 colours each, the nearest for the few pixels over."""
import collections, struct
from . import bride, chara

PACK = 0x522C48                                  # More Friends' people (mod/build.py's MFOMT_PEOPLE)
STAND, WALK, KISS = 0, 4, 8                      # from people.groom_anim: 4 facings each, as those grooms' 12
FIRST = {"Griffin": 2885, "Rock": 1237, "Carter": 2885}          # Gray's frames (animations 2525-2536), the Doctor's (836-847)
# each frame: (his cell, how far his head is moved in it, the way he faces)
FRAMES = [(0, 0, 0, "front"), (1, 0, 0, "back"), (2, 0, 0, "left"), (3, 0, 0, "right"), (0, 0, 1, "front"), (0, 0, 1, "front"),
          (2, 0, 1, "left"), (2, 0, 1, "left"), (3, 0, 1, "right"), (3, 0, 1, "right"), (3, 1, 0, "right"), (3, 1, 1, "right")]
WALKING = lambda a, stand, b: [(a, 12), (stand, 12), (b, 12), (stand, 12)]
ANIMS = [[(i, 0)] for i in range(4)] + [WALKING(4, 0, 5)] * 2 + [WALKING(6, 2, 7), WALKING(8, 3, 9)] + [[(3, 30), (10, 30), (11, 30)]] * 4   # as 2525-2536
c5 = lambda r, g, b: r | g << 5 | b << 10
NECK = -12                                       # the last row of the head; the suit from the next
GREY, DARK, WHITE = c5(17, 17, 17), c5(11, 11, 11), c5(31, 31, 31)
# his own clothes' colours, and what of the suit's is there instead, from this row down
CLOTHES = {"Griffin": (-14, {c5(19, 14, 8): DARK, c5(26, 19, 9): GREY, c5(28, 25, 15): GREY, c5(30, 30, 24): GREY}),
           "Rock": (-13, {c5(6, 16, 10): WHITE, c5(8, 22, 12): WHITE, c5(14, 26, 17): WHITE, c5(26, 26, 26): WHITE, c5(21, 21, 22): WHITE}),
           "Carter": (-13, {c5(31, 31, 31): GREY, c5(27, 26, 23): GREY, c5(19, 18, 16): GREY, c5(25, 19, 16): DARK, c5(28, 24, 20): DARK, c5(21, 15, 12): DARK})}
PONYTAIL = {c5(12, 6, 3), c5(16, 10, 7), c5(21, 17, 11), c5(20, 14, 12)}
BOW = {"Griffin": c5(27, 0, 0), "Rock": c5(29, 0, 0), "Carter": c5(27, 0, 0)}    # kept, few pixels as it is
SHADES = {"Griffin": {}, "Carter": {}, "Rock": {c5(17, 14, 13): GREY + c5(0, 0, 1), c5(15, 13, 13): GREY + c5(0, 0, 1)}}   # the Doctor's hair's, in his suit


def tail(side, x, y):
    return side == "back" and -4 <= x <= 3 and y <= -7 or side == "left" and x >= 3 and y <= -7 or side == "right" and x <= -4 and y <= -7


def dressed(name, suits, heads):
    top, clothes = CLOTHES[name]; out = []
    for suit, (c, dx, dy, side) in zip(suits, FRAMES):
        px = {q: SHADES[name].get(p, p) for q, p in suit.items() if q[1] > NECK + dy}
        for (x, y), p in heads[c].items():
            if y > NECK:
                if name != "Griffin" or p not in PONYTAIL or not tail(side, x, y): continue
            elif y >= top and p in clothes:
                if side in ("front", "back") and not -5 < x < 4: continue     # his shoulders
                p = clothes[p]
            px[x + dx, y + dy] = p
        out.append(px)
    count = collections.Counter(p for px in out for p in px.values()); bow = BOW[name]; assert bow in count
    keep = [bow] + [p for p, _ in count.most_common() if p != bow][:14]
    near = {p: min(keep, key=lambda q: sum((a - b) ** 2 for a, b in zip(bride.rgb(p), bride.rgb(q)))) for p in count}
    return [{q: near[p] for q, p in px.items()} for px in out], keep


def pictures(name, b, block, ext_row, box):
    """as bride.pictures"""
    from . import places
    rom = (places.ROOT / "roms/mfomt.gba").read_bytes()
    return bride.packed(*dressed(name, bride.gowns(rom, FIRST[name], len(FRAMES), PACK), bride.standing(b, block, ext_row)), box)
