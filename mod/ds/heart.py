"""The heart by the name of the farmer's wife or husband of the valley (Seth, 2026-12-26: they had none once married; Mineral
Town's show theirs at nearly every line: 589, 598, 610). The game draws it for the love of the number Proc032 gets
(080127A0; never for 31, the Goddess's), and theirs is by their portraits' (people.c's ds_love_hook): after each of them."""
import re


def show(src, faces):
    """src with the heart after each portrait of faces, or a variable's that is given one of them"""
    kept = {v for v, n in re.findall(r"(?m)^ *(var_\d+) = (\d+)$", src) if int(n) in faces}
    ours = lambda f: f in kept or f.isdigit() and int(f) in faces
    # (some scripts have a whole block on one line; a heart asked for already there, by a person's number, gives way)
    return re.sub(r"Proc030\((\w+)\)(\s+)((?:Proc02D\(\w+\)\s+)?)(?:Proc032\(\w+\)[ ]*\n?\s*)?",
                  lambda m: f"Proc030({m[1]}){m[2]}{m[3]}Proc032({m[1]}){m[2]}" if ours(m[1]) else m[0], src)
