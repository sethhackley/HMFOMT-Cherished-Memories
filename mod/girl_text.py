"""What the townspeople say differently when the farmer is a girl.

LINES: "script.message" (numbered as in analysis/scripts/fomt) -> replacements inside that message. build() writes a
second copy of every script concerned; load_hook in mod/asm/hooks.s loads that copy for a girl, so the boy's
scripts are untouched. Wording follows More Friends of Mineral Town where it has the same line.
Marriage, childbirth and "your wife" lines are not here: they depend on whom she can marry (romance.py).
"""
import re, struct

GUY, HIM, HIS, HE = ("guy", "girl"), ("him", "her"), ("his", "her"), ("he", "she")
LINES = {
    # first meetings
    "16.2": [GUY], "36.5": [GUY], "57.3": [("fellow", "girl")], "66.8": [("fellow", "girl")], "992.0": [GUY],
    "996.1": [GUY], "1009.0": [("lad", "girl")], "1010.0": [("lad", "girl")], "1011.0": [GUY], "1014.0": [GUY],
    "1015.0": [("boy", "girl")], "1020.0": [("lad", "girl")],
    # scenes
    "16.9": [HIM], "16.12": [HIM], "29.16": [HIM], "29.33": [("He's", "She's")], "29.37": [HE],
    "38.16": [GUY], "39.12": [HE], "46.22": [("working man", "working woman")],
    "49.7": [("What is it with men?...", "Am I the only one who\r\nlikes it?...")],
    "52.4": [("boys at all", "anybody at all")],
    "66.20": [("You're a boy, like me.", "You like bugs too, right?")],
    "711.4": [("man", "girl"), ("handsome", "so pretty"), ("see for", "meet her")],
    "712.5": [("He", "She")],
    "731.17": [("Don't you know that women \r\nlove a man who knows\x05\r\nhow to cook?", "You can't keep avoiding\r\ncooking!\x05\x0cIt's good to know how to\r\ncook, anyway.")],
    "731.18": [("he's", "she's")], "738.16": [("man I", "girl I")],
    "750.6": [("an older brother", "a big sister")], "751.7": [("He", "She")],
    "811.18": [("sir", "lady")], "811.19": [("man", "girl")], "819.0": [("man", "lady")],
    "587.0": [("A man's", "A girl's"), HIS],
    "1111.0": [("men cook", "people cook")],
    "1302.2": [("he'll", "she'll")],
    "1307.1": [("he remembered", "she remembered"), ("is his!", "is hers!")],
    # presents hidden in her Rucksack
    "1299.1": [HIS], "1299.2": [("does he", "does she"), HIS, ("when he's", "when she's")], "1299.5": [HE, HIS], "1299.10": [HIS], "1299.7": [HIS],
    "1299.8": [("he didn't", "she didn't")], "1299.9": [("His", "Her")], "1299.11": [("His", "Her"), HIM], "1299.12": [HIS],
    "1299.13": [("He's", "She's")], "1299.14": [HIS], "1299.15": [("He's", "She's"), HIS],
    # everyday talk and thanks for gifts
    "992.2": [("really good guy", "really nice person")],
    "993.133": [("handsome men, but now I \r\nthink I like quiet men, ", "talkative people, but now\r\nI think I like quiet ones,")],
    "994.9": [("a man gave", "anyone gave")], "994.19": [("he's", "she's")],   # Rick's daughter
    "996.3": [("You're a great guy!", "You're really nice!")],
    "1006.2": [("gifts from young men", "such nice gifts")], "1006.10": [("young man", "young lady")], "1006.12": [("young man", "young lady")],
    "1007.3": [("swell guy", "swell gal")],
    "1009.1": [("gentleman", "young lady")],
    "1009.10": [("how to win\r\na girl's heart, ", "how to pick\r\nout a present, "), ("the girls", "the boys")],
    "1010.3": [("good guy", "good kid")],
    "1011.6": [("a great guy", "the best")],
    "1012.2": [("gentleman", "sweetheart")],
    "1014.1": [("You're a really sweet guy", "You're really so sweet")], "1014.3": [("You're a really sweet guy", "You're really so sweet")],
    "1014.36": [("for the important\x05\r\ngirl", "for that special\x05\r\nsomeone")],
    "1014.109": [("life as a bachelor", "being single")],
    "1015.10": [("Unlike my husband, you \r\nknow what women want!", "My husband would never\r\nthink to give me this!")],
    "1017.11": [("lucky girl", "lucky one")],
    "1018.33": [("really are a \r\ngentleman", "really are \r\nthoughtful")],
    "1021.1": [GUY], "1021.9": [("pretty girls", "cute boys")], "1021.10": [("boy", "girl")],
    "1021.21": [("girls", "boys")], "1021.23": [("lucky girl", "lucky one")],
    "1025.1": [("I've never received a \r\nbirthday present from \r\nanother guy before...", "You just made my \r\nbirthday, you know that?")],
    "1025.2": [("You're the only guy who's\r\never nice to me", "You're always so nice to\r\nme")],
    "1026.1": [("a classy guy like you\r\ndoing in a place like this", "a classy girl\r\nlike you doing in a place\r\nlike this")],
    "1027.4": [("generous man", "generous lady")], "1027.16": [("son", "young lady")], "1027.18": [("man", "lady")],
    "1030.3": [("\r\nman!", "\r\nlady!")], "1030.13": [("lucky girl", "lucky one")],
}

def chunks(rom, at):
    """The chunks [name, data] of the script at a file offset."""
    assert rom[at:at + 4] == b"RIFF" and rom[at + 8:at + 12] == b"SCR "
    out, n, end = [], 12, struct.unpack_from("<I", rom, at + 4)[0]
    while n + 8 <= end:
        size = struct.unpack_from("<I", rom, at + n + 4)[0]
        if rom[at + n:at + n + 4] not in (b"CODE", b"JUMP", b"STR "): break
        out.append([bytes(rom[at + n:at + n + 4]), bytes(rom[at + n + 8:at + n + 8 + size])]); n += 8 + size
    return out

def strings(data):
    n = struct.unpack_from("<I", data)[0]; pool = data[4 + 4 * n:]
    return [pool[o:pool.index(0, o)] for o in struct.unpack_from(f"<{n}I", data, 4)]

def build(vanilla, rom, table, at, own={}, changed={}):
    """Returns the data to place at file offset `at`: a list of {script, her script}, 0, then her scripts.
    own: scripts {number: data} she gets whole (romance.py); their lines are More Friends' already.
    changed: scripts {number: data} recompiled with other conditions; LINES applies to them."""
    import typos                                     # it needs this module too
    edits = {}
    for key, subs in LINES.items():
        sid, n = map(int, key.split("."))
        start = struct.unpack_from("<I", vanilla, table + sid * 4)[0] - 0x08000000
        old = strings(dict(chunks(vanilla, start))[b"STR "])[n].decode("latin1"); old = new = typos.text("fomt", sid, n, old)
        for a, b in subs:
            word = r"(?<![A-Za-z])" * a[0].isalpha() + re.escape(a) + r"(?![A-Za-z])" * a[-1].isalpha()
            new, count = re.subn(word, lambda m: b, new); assert count == 1, (key, a, count, old)
        for line in new.replace("\x05", "").replace("\x0c", "\r\n").split("\r\n"):
            assert len(line.rstrip()) <= 28, (key, line)
        edits.setdefault(sid, {})[old.encode("latin1")] = new.encode("latin1")
    for sid in changed: edits.setdefault(sid, {})
    edits = {sid: lines for sid, lines in edits.items() if sid not in own}
    pairs, blob, base = b"", b"", at + 8 * (len(edits) + len(own)) + 4
    for sid, data in own.items():
        pairs += struct.pack("<II", struct.unpack_from("<I", rom, table + sid * 4)[0], 0x08000000 + base + len(blob))
        blob += data + b"\0" * (-len(data) % 4)
    for sid, lines in edits.items():
        src = struct.unpack_from("<I", rom, table + sid * 4)[0]
        parts = typos.fix("fomt", sid, chunks(changed[sid], 0)) if sid in changed else chunks(rom, src - 0x08000000)
        for part in parts:
            if part[0] == b"STR ":
                texts = strings(part[1])
                assert all(t in texts for t in lines), (sid, [t for t in lines if t not in texts])
                texts = [lines.get(t, t) + b"\0" for t in texts]
                offs = [sum(map(len, texts[:i])) for i in range(len(texts))]
                part[1] = struct.pack(f"<{len(texts) + 1}I", len(texts), *offs) + b"".join(texts)
        body = b"SCR " + b"".join(name + struct.pack("<I", len(d)) + d for name, d in parts)
        pairs += struct.pack("<II", src, 0x08000000 + base + len(blob))
        blob += b"RIFF" + struct.pack("<I", len(body) + 8) + body  # this length includes the header
        blob += b"\0" * (-len(blob) % 4)
    return pairs + b"\0" * 4 + blob
