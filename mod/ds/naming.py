"""Back from a naming screen (the child's name, a nickname of her own: Proc0A6) the game makes the place anew, and our people
of the valley are at their hour's spot again, not where the scene had them (Seth, 2026-12-26: Muffy out of the bed and at the
table once the child had its name). Mineral Town's keep theirs."""
import re


def back(src, who):
    """src with who put, before the picture comes back, where the scene last had them (a script without places: as it is)"""
    out = []; x = y = facing = anim = None; named = False
    for line in src.split("\n"):
        t = line.strip()
        if m := re.fullmatch(rf"SetEntityPosition\({who}, (-?\d+), (-?\d+), (\d)\)", t): x, y, facing = m.groups()
        elif m := re.fullmatch(rf"Proc008\({who}, (-?\d+), \d+\)", t): x = m[1]
        elif m := re.fullmatch(rf"Proc00A\({who}, (-?\d+), \d+\)", t): y = m[1]
        elif m := re.fullmatch(rf"SetEntityFacing\({who}, (\d)\)", t): facing = m[1]
        elif m := re.fullmatch(rf"SetEntityAnim\({who}, (\d+)\)", t): anim = m[1]
        if t.startswith("Proc0A6("): named = True
        if named and re.fullmatch(r"Proc035\(\d, 1\)", t):
            named = False; i = line[:len(line) - len(line.lstrip())]
            if x is not None:                                            # a moment first: people.c swaps them in a frame or so later
                assert anim is not None; out += [f"{i}Proc037(12)", f"{i}SetEntityPosition({who}, {x}, {y}, {facing})", f"{i}SetEntityAnim({who}, {anim})"]
        out.append(line)
    assert not named; return "\n".join(out)
