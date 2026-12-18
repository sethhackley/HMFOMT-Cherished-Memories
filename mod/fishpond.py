"""The farm's pond holds fish, as in More Friends: its script 165 (all three sizes together, up to 100; a menu to take one
out) and the sign beside it. More Friends only stores them: that they multiply is ours, in mod/asm/fishpond.c. The pond and its
sign are on this game's map already. basement.py and stone.py call everything here."""
import re, struct

LIMIT = 100                                        # fish in all
CHANCE, MOST = 10, 50                              # percent a night that a size has one more: for each pair of it, and at most
SIZES = [("S", 160), ("M", 161), ("L", 162)]       # as in the menu, with their number as food
FIELD, FISH = 0x9DC, 1015                          # see fishpond.c; then the item in the farmer's hands
BYTES = [(FIELD + 4 * (FISH + k) + 3, 0, 255) for k in range(3)] + [(0x1BD8 + 0x56, 0, 255)]
KEPT = (37, 38, 39, 40, 59, 60, 61, 62, 63, 89, 90, 94)  # not thrown into water: jewels, Fine Stone, the girls' gifts, lumber, golden lumber, the frisbee
WATER, POND = 2, (26, 38, 31, 44)                  # in the farm map's tiles
COUNT = 1

def source(number, first):
    """first: the variable of the small fish"""
    n = [f"Func03E({first + k})" for k in range(3)]; held = f"Func03E({first + 3})"
    slots = "".join(f"Proc03A({k}, {v}, 3)\n" for k, v in enumerate(n))
    take = "".join(f"""
                case {k + 1}
                {{
                    var_1 = {first + k}
                    var_2 = {food}
                }}""" for k, (_, food) in enumerate(SIZES))
    put = "".join(f"""
        if Func043() == {food}
        {{
            Proc03F({first + k}, {n[k]} + 1)
        }}""" for k, (_, food) in enumerate(SIZES))
    names = "".join(f'    const FISH_{s} = "Fish ({s}) \\xFF{c}"\n' for (s, _), c in zip(SIZES, "%&'"))
    return f"""#include "tools/mary/goodies/lib_fomt.txt"
script {number} Pond
{{
    const ASK = "Which fish?"
{names}    const QUIT = "Quit"
    const NONE = "No fish.\\x05"
    const FULL = "The pond is full...\\x05"
    var var_0, var_1, var_2
    if Func064() == 1
    {{
        exit
    }}
    if Func040() == 1
    {{
        if {" && ".join(v + " == 0" for v in n)}
        {{
            exit
        }}
        {slots}
        TalkOpen()
        var_0 = Func027(ASK, FISH_S, FISH_M, FISH_L, QUIT)
        TalkClose()
        switch var_0
        {{{take}
            default
            {{
                exit
            }}
        }}
        if Func03E(var_1) == 0
        {{
            TalkOpen()
            TalkMessage(NONE)
            TalkClose()
            Proc038({number})
            exit
        }}
        Proc03F(var_1, Func03E(var_1) - 1)
        Proc048(var_2)
        exit
    }}
    if Func041() == 0 && Func043() >= {SIZES[0][1]} && Func043() <= {SIZES[-1][1]}
    {{
        if Func042() == 1
        {{
            exit
        }}
        if {" + ".join(n)} >= {LIMIT}
        {{
            TalkOpen()
            TalkMessage(FULL)
            TalkClose()
            exit
        }}{put}
    }}
    else if Func041() > 1
    {{
        exit
    }}
    else if Func041() == 1 && ({" || ".join(f"{held} == {a}" for a in KEPT)})
    {{
        exit
    }}
    PlaySong(0, 108)
    Proc04E()
    PlaySong(0, 109)
}}
"""

SIGN = (161, r"\x81\xAAWater Drawing Spot\x05", r"\x81\xAAFish Pond\x05")

def water(numbers, codes, width, script):
    """The pond's water in the farm's map also runs the script -> the new tile numbers and codes"""
    t, x0, y0, x1, y1 = bytearray(numbers), *POND; n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if codes[t[y * width + x]] == WATER: t[y * width + x] = len(codes); n += 1
    assert n == 28, n
    return bytes(t), codes + [script << 17 | WATER]

def header(): return f"enum {{ FISH = {FISH}, FISH_LIMIT = {LIMIT}, FISH_CHANCE = {CHANCE}, FISH_MOST = {MOST} }};\n"

def keep(rom):
    """What is kept in hand off the field is not thrown into water either: the same question (kept_in_hand in stone.c) first"""
    assert rom[0x2A99C:0x2A99E] == bytes.fromhex("50e0"); struct.pack_into("<H", rom, 0x2A99C, 0xE000 | (0x2AA36 - 0x2A9A0) >> 1)
