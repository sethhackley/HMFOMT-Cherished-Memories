"""What Lumina, Romana and Sebastian think of each FoMT item given to them: Harvest Moon DS's own table, read from
roms/HMDS.nds at build time (nothing of it is kept here), for the FoMT items of the same names.

HMDS asks its engine (script call 0x80, 020B6960) for a reaction category: a few items by their own rule (the four
pieces of jewellery 10, the four beauty things 11, Perfume 12), the rest from a table of 138 people to a row
(0219B7F0, a byte per row and person). Rows run in the order of the item names (message/itemmsgE.bin) but for a few
names that have none; ROWS says which row a name has. Lumina is person 7 (column 5), Romana 5 (3), Sebastian 6 (4),
Daryl 22 (20), Leia 49 (47)."""
import re, struct
from . import nds

TABLE, PEOPLE = 0x0219B7F0, 138                      # the table: a row of PEOPLE bytes per item
COLUMN = {"Lumina": 5, "Romana": 3, "Sebastian": 4, "Daryl": 20, "Leia": 47}  # (HMDS's own person numbers 7, 5, 6, 22, 49: 020B621C)
JEWELLERY, BEAUTY, PERFUME = 10, 11, 12             # 020B6960's own rule, before the table
RULE = {"Bracelet": JEWELLERY, "Choker": JEWELLERY, "Earrings": JEWELLERY, "Brooch": JEWELLERY,
        "Dress": BEAUTY, "Facial Pack": BEAUTY, "Skin Lotion": BEAUTY, "Sun Block": BEAUTY, "Perfume": PERFUME}
NONE = 7                                             # what the engine says for an item without a row: none of the three answers it


def names():
    """HMDS's item names in their order (message/itemmsgE.bin: 110 names, then a table of 334 more)"""
    b = nds.files()["message/itemmsgE.bin"]
    top = struct.unpack_from("<111I", b, 0); more = struct.unpack_from("<334I", b, top[0])
    name = lambda o: b[o:b.find(b"\0", o)].split(b"\n")[0].decode("latin-1").replace("\xff", "").replace("\x81@", "").strip()
    return [name(o) for o in top[1:]] + [name(o) for o in more]


def row(n):
    """The table's row for item name n, or None. Worked out from where the table's rows agree with each other:
    raw goods from name 87 (Turnip) are rows from 0; among the dishes Butter (198), Spaghetti (216), Shaved Ice (229)
    and Water (280) have none (the six Failed Dishes are six alike rows, the nine curries nine, the juices, jams, noodles
    and fish dishes keep together, and Lumina's own answer for Relaxation Tea falls on Relax Tea); the second of the
    two Alexandrites (322) shares the first's row, and Book (351) has none (from the engine's own item numbers)."""
    if n < 87 or n > 375 or n in (198, 216, 229, 280, 351): return None
    return n - 87 - sum(n > k for k in (198, 216, 229, 280)) - (n >= 322) - (n > 351)


# FoMT's names (fomt/data/item/*.def) -> HMDS's, where they differ; None: HMDS has no such item
FOOD = {"Green Pepper": "Bell Pepper", "Sweet Potato": "Yam", "Regular Quality Egg": "Chicken Egg S",
        "Good Quality Egg": "Chicken Egg M", "High Quality Egg": "Chicken Egg L", "Golden Egg": "Chicken Egg L",
        "P Egg": "Chicken Egg L", "X Egg": "Chicken Egg L", "Wild Grapes": "Wild Grape", "Mushroom": "Shiitake M",
        "Poisonous Mushroom": "Toadstool M", "Truffle": "Matsutake M", "Flower": "Flour", "Muffin Mix": "Dumpling Mix",
        "SUGDW Apple": "Apple", "HMSGB Apple": "Apple", "AEPFE Apple": "Apple", "Wild Grape Juice": "Wild Grape Wine",
        "Mixed Juice": "Mix Juice", "Mixed Latte": "Mix Latte", "Pickles": "Pickled Cucumber", "Baked Sweet Potato": "Baked Yam",
        "Greens": "Boiled Spinach", "Truffle Rice": "Matsutake Rice", "Dinner Role": "Dinner Roll", "Relaxation Tea": "Relax Tea",
        "Failed Drink": "Failed Dish", "Failed Pot Dish": "Failed Dish", "Failed Dessert": "Failed Dish",
        "Failed Bread": "Failed Dish", "Failed Noodles": "Failed Dish", "Small Fish": "Fish S", "Medium Fish": "Fish M",
        "Large Fish": "Fish L", "Rice Gruel": "Rice Soup", "Pancakes": "Pancake", "Honey": None, "Queen of the Night": None,
        "Miso Soup": None, "Potato Pancakes": None}
# FoMT's 134 and 137 are both "Fried Noodles": its noodles run as HMDS's (Noodles, Curry, Tempura, Fried Thick,
# Buckwheat, Tempura B., Fried)
FOOD_BY_NUMBER = {117: "Apple Souffle", 134: "Fried Thick Noodles", 136: "Tempura B. Noodles", 137: "Fried Noodles"}
ARTICLE = {"Moon Drop Grass": "Moondrop Flower", "Pink Cat Grass": "Pinkcat Flower", "Blue Magic Grass": "Blue Magic Flower",
           "Red Magic Grass": "Red Magic Flower", "Toy Flower": "Toyflower", "The Autumn Sun": "The Fall Sun",
           "Necklace": "Choker", "Broach": "Brooch", "Weeds": "Weed", "Stones": "Stone", "Branches": "Branch",
           "Message in a Bottle": "Bottle", "Boots": "Boot", "Sunblock": "Sun Block", "Animal Fodder": "Fodder",
           "Chicken Feed": "Bird Feed"}


def fomt_items(kind):
    """[(number, name)] of FoMT's foods or articles"""
    root = nds.ROOT / "fomt/data/item"
    out = []
    for l in (root / f"{kind}.def").read_text(encoding="latin-1").splitlines():
        m = re.match(r'/\*\s*([0-9A-Fa-f]+)\s*\*/\s*o\(\s*(\w+),.*?"(.*?)"', l)
        if m: out.append((int(m[1], 16), m[3]))
    return out


def size(name):
    """FoMT's quality letters as HMDS's sizes: Wool (G) -> Wool L"""
    m = re.match(r"(.*) \(([SMLGPX])\)$", name)
    return f"{m[1]} {'S' if m[2] == 'S' else 'M' if m[2] == 'M' else 'L'}" if m else name


def categories(person):
    """{(0 food | 1 article, FoMT number): HMDS category} for person; items HMDS lacks are left out"""
    a9 = nds.arm9(); hm = names(); index = {}
    for i, n in enumerate(hm): index.setdefault(n, i)
    col = COLUMN[person]; out = {}
    for kind, table in ((0, FOOD), (1, ARTICLE)):
        for number, name in fomt_items("food" if kind == 0 else "article"):
            hname = FOOD_BY_NUMBER.get(number) if kind == 0 and number in FOOD_BY_NUMBER else table.get(name, size(name))
            if hname is None or hname not in index: continue
            if hname in RULE: out[kind, number] = RULE[hname]; continue
            r = row(index[hname])
            out[kind, number] = NONE if r is None else a9[TABLE - 0x02000000 + PEOPLE * r + col]
    return out
