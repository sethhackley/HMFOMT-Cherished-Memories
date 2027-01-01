"""What Lumina, Romana and Sebastian think of each FoMT item given to them: Harvest Moon DS's own table, read from
roms/HMDS.nds at build time (nothing of it is kept here), for the FoMT items of the same names.

HMDS asks its engine (script call 0x80, 020B6960) for a reaction category: a few items by their own rule (the four
pieces of jewellery 10, the four beauty things 11, Perfume 12), the rest from a table of 138 people to a row
(0219B7F0, a byte per row and person). Rows run in the order of the item names (message/itemmsgE.bin) but for a few
names that have none; ROWS says which row a name has. Lumina is person 7 (column 5), Romana 5 (3), Sebastian 6 (4),
Daryl 22 (22), Leia 49 (50),
Keira 50 (51): the jump table at 020B621C, a branch per person from 020B622C. (Until 2026-12-30 Daryl was read from 20 and Leia
from 47, others' columns: she hated fish, her favourite.)"""
import re, struct
from . import nds

TABLE, PEOPLE = 0x0219B7F0, 138                      # the table: a row of PEOPLE bytes per item
COLUMN = {"Lumina": 5, "Romana": 3, "Sebastian": 4, "Daryl": 22, "Leia": 50, "Carter": 11, "Flora": 12, "Keira": 51}  # (020B621C's answers for HMDS's persons 7, 5, 6, 22, 49, -, -, 50)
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


# Rock's (Seth, 2026-12-23: HMDS Cute's list, not HMDS's table): by FoMT's names ("name#n": FoMT's item n of that name; a name
# with FoMT's quality letters counts for each); what the list has no FoMT item for (Yogurt, Risotto, Doria, the curries...)
# is left out, and everything not listed is fine to him (3). Categories as HMDS's: 0 his favourite, 1 loved, 2 liked,
# 3 fine, 4 disliked, 5 hated, 6 the worst, 9 the coloured grasses (his own line for them, disliked), 10 jewellery,
# 11 the beauty things, 12 Perfume (his own lines; jewellery and Perfume loved, the beauty things liked)
GRASS = ["Blue Grass", "Green Grass", "Red Grass", "Yellow Grass", "Orange Grass", "Purple Grass", "Indigo Grass", "Black Grass", "White Grass"]
SETH = {"Rock": {
    0: ["Cheese Fondue"],
    1: ["Truffle", "Cheese", "Diamond", "Pink Diamond", "French Fries", "Butter"],
    2: ["Wild Grapes", "Apple", "SUGDW Apple", "HMSGB Apple", "AEPFE Apple", "Moon Drop Grass", "Toy Flower", "Red Magic Grass",
        "Emerald", "Ruby", "Topaz", "Peridot", "Amethyst", "Wine", "Chocolate", "Ball", "Fried Noodles#137", "Noodles",
        "Curry Noodles", "Buckwheat Noodles", "Tempura Rice", "Egg Over Rice", "Curry Rice", "Pizza", "Cheese Cake",
        "Grape Juice", "Wild Grape Juice", "Strawberry Milk", "Fruit Juice", "Fruit Latte", "Mixed Juice", "Mixed Latte",
        "Curry Bread", "Salad"],
    4: ["Wool", "Yarn", "Agate", "Fluorite", "Weeds", "Stones", "Lumber", "Happy Eggplant", "Fried Noodles#134", "Tempura",
        "Pumpkin Stew", "Greens", "Tempura Noodles", "Noodles w/ Tempura"],
    5: ["Poisonous Mushroom", "Pirate Treasure", "Fossil of Fish", "Mythic Stone", "Lithograph", "Fish Bones", "Empty Can",
        "Boots", "Branches", "Golden Lumber", "Animal Fodder", "Chicken Feed", "Bodigizer", "Turbojolt", "Bodigizer XL",
        "Turbojolt XL", "Pickled Turnip", "Pickles"],
    6: ["Elli Leaves"],
    9: ["Blue Grass", "Green Grass", "Red Grass", "Yellow Grass", "Orange Grass", "Purple Grass", "Indigo Grass", "Black Grass", "White Grass"],
    10: ["Bracelet", "Necklace", "Earrings", "Broach"],
    11: ["Dress", "Facial Pack", "Skin Lotion", "Sunblock"],
    12: ["Perfume"],
},
    # Muffy's (Seth, 2026-12-24: HMDS's). Matsutake is FoMT's Truffle (its Japanese name); HMDS's fruit, Apples and Wild
    # Grapes; Flour FoMT's "Flower"; Baked Yam its Baked Sweet Potato; Pickled Cucumbers its Pickles. FoMT lacks Wild Grape
    # Wine, the curries but Curry Rice, Pot Stickers, Risotto, Hot Chocolate, the dumplings, Marmalade, Doria, Gratin,
    # Banana and Orange Juice, Fish Stew: left out (as anything else not named: a thing she thinks fine)
    "Muffy": {
    0: ["Apple Pie"],
    1: ["Diamond", "Wine", "Truffle", "Stir Fry", "Curry Rice", "Baked Sweet Potato", "Pizza", "Cake", "Chocolate Cake", "Butter",
        "Pumpkin Pudding", "Salad", "Mushroom Rice", "Ice Cream"],
    2: ["Apple", "SUGDW Apple", "HMSGB Apple", "AEPFE Apple", "Wild Grapes", "Moon Drop Grass", "Chocolate", "Bread", "Flower",
        "French Fries", "Popcorn", "Corn Flakes", "French Toast", "Pancakes", "Cheese Fondue", "Relaxation Tea", "Baked Corn",
        "Toast", "Sweet Potatoes", "Chocolate Cookies", "Cheese Cake", "Pineapple Juice", "Ketchup", "Pudding", "Sandwich",
        "Chirashi Sushi", "Relax Tea Leaves"],
    4: ['Blue Grass', 'Green Grass', 'Red Grass', 'Yellow Grass', 'Orange Grass', 'Purple Grass', 'Indigo Grass', 'Black Grass', 'White Grass'] + ["Stones", "Lumber", "Happy Eggplant", "Fried Noodles#134", "Fried Noodles#137", "Noodles", "Curry Noodles",
        "Tempura Noodles", "Buckwheat Noodles", "Noodles w/ Tempura", "Vegetable Juice", "Vegetable Latte", "Pickled Turnip"] + ['Bodigizer', 'Bodigizer XL', 'Turbojolt', 'Turbojolt XL'],
    5: ['Junk Ore', 'Copper', 'Silver', 'Gold', 'Mystrile', 'Orichalc', 'Adamantite'] + ["Moon Stone", "Sand Rose", "Pink Diamond", "Alexandrite", "Mythic Stone", "Emerald", "Ruby", "Topaz", "Peridot",
        "Fluorite", "Agate", "Amethyst"] + ['Poisonous Mushroom', 'Pirate Treasure', 'Fossil of Fish', 'Lithograph', 'Fish Bones', 'Empty Can', 'Boots', 'Weeds', 'Branches', 'Golden Lumber', 'Animal Fodder', 'Chicken Feed'] + ["Pickles", "Elli Leaves"],
    6: ["Small Fish"],
    10: ["Bracelet", "Necklace", "Earrings", "Broach"],
    11: ["Dress", "Facial Pack", "Skin Lotion", "Sunblock"],
    12: ["Perfume"],
},
    # Griffin's (Seth, 2026-12-24: HMDS's). Fish: the three sizes; Porridge FoMT's Rice Gruel; the curry dishes its Curry
    # Rice, Curry Noodles and Curry Bread; Boiled Spinach its Greens; Matsutake its Truffle. FoMT has no Fish Stew (his
    # favourite), Risotto (his horror), Wild Grape Wine, Dry Curry, Stone Lumber, Doria, Gratin
    "Griffin": {
    1: ["Red Magic Grass", "Small Fish", "Medium Fish", "Large Fish", "Wine", "Grilled Fish", "Rice Gruel", "Stew", "Sushi",
        "Sashimi", "Elli Leaves"],
    2: ['Junk Ore', 'Copper', 'Silver', 'Gold', 'Mystrile', 'Orichalc', 'Adamantite'] + ["Curry Rice", "Curry Noodles", "Curry Bread", "Moon Drop Grass", "Blue Magic Grass", "Regular Quality Egg",
        "Good Quality Egg", "High Quality Egg", "Golden Egg", "P Egg", "X Egg", "Moon Stone", "Sand Rose", "Alexandrite",
        "Mythic Stone", "Diamond", "Emerald", "Ruby", "Topaz", "Pink Diamond", "Peridot", "Fluorite", "Agate", "Amethyst",
        "Rice Cake", "French Fries", "Happy Eggplant", "Scrambled Eggs", "Tempura", "Pumpkin Stew", "Boiled Egg",
        "Roasted Rice Cake", "Baked Sweet Potato", "Moon Dumplings"],
    4: ['Blue Grass', 'Green Grass', 'Red Grass', 'Yellow Grass', 'Orange Grass', 'Purple Grass', 'Indigo Grass', 'Black Grass', 'White Grass'] + ["Truffle", "Stones", "Lumber"] + ['Bodigizer', 'Bodigizer XL', 'Turbojolt', 'Turbojolt XL'] + ["Pickled Turnip", "Pickles"],
    5: ['Poisonous Mushroom', 'Pirate Treasure', 'Fossil of Fish', 'Lithograph', 'Fish Bones', 'Empty Can', 'Boots', 'Weeds', 'Branches', 'Golden Lumber', 'Animal Fodder', 'Chicken Feed'] + ["Greens", "Apple Jam", "Grape Jam", "Jam Bun", "Apple Pie", "Butter"],
    10: ["Bracelet", "Necklace", "Earrings", "Broach"],
    11: ["Dress", "Facial Pack", "Skin Lotion", "Sunblock"],
    12: ["Perfume"],
},
    # Carter's and Flora's (Seth, 2026-12-29: the DS games'; HMDS's table has him love curry). By FoMT's names as above:
    # Matsutake Truffle, Shiitake Mushroom, Riceballs Rice Ball, Tempura Buckwheat Noodles "Noodles w/ Tempura", Baked Yam Baked
    # Sweet Potato, stone "Stones", trash what one fishes up. FoMT has no other curries (Flora's favourite is Rainbow Curry, his horror
    # Ultimate Curry), Wild Grape Wine, Pot Stickers, Dumplings, Fish Stew, steamed or curry buns, Yogurt, Doria, Gratin, Stone Lumber
    "Carter": {
    0: ["Candied Potato"],
    1: ["Lithograph", "Stir Fry", "Cheese Fondue", "Buckwheat Noodles", "Noodles w/ Tempura", "Vegetable Juice", "Vegetable Latte",
        "Truffle Rice", "Sashimi"],
    2: ["Truffle", "Eggplant", "Cheese", "Wool", "Yarn", "The Spring Sun", "The Summer Sun", "The Autumn Sun", "The Winter Sun",
        "Wine", "Rice Ball", "Grilled Fish", "Pizza", "Cheese Cake", "Salad", "Bamboo Rice", "Sushi"],
    4: GRASS + ["Strawberry", "Curry Bread", "Curry Noodles", "Bodigizer", "Turbojolt", "Bodigizer XL", "Turbojolt XL", "Elli Leaves"],
    5: ["Poisonous Mushroom", "Mushroom", "Pirate Treasure", "Fossil of Fish", "Fish Bones", "Empty Can", "Boots", "Weeds",
        "Branches", "Stones", "Golden Lumber", "Animal Fodder", "Chicken Feed", "Curry Rice", "Baked Sweet Potato", "Mushroom Rice"],
    10: ["Bracelet", "Necklace", "Earrings", "Broach"],
    11: ["Dress", "Facial Pack", "Skin Lotion", "Sunblock"],
    12: ["Perfume"],
},
    "Flora": {
    1: ["Curry Rice", "Fossil of Fish", "Diamond", "Pink Diamond", "Lithograph"],
    2: ["Turnip", "Potato", "Cucumber", "Strawberry", "Cabbage", "Tomato", "Corn", "Onion", "Pumpkin", "Pineapple", "Eggplant",
        "Carrot", "Sweet Potato", "Spinach", "Green Pepper", "Apple", "SUGDW Apple", "HMSGB Apple", "AEPFE Apple", "Wild Grapes",
        "Truffle", "Milk", "Cheese", "Wool", "Yarn", "Small Fish", "Medium Fish", "Large Fish", "The Spring Sun", "The Summer Sun",
        "The Autumn Sun", "The Winter Sun", "Wine", "Curry Powder", "Chocolate", "Curry Bread", "Grilled Fish", "Cheese Fondue",
        "Curry Noodles", "Pizza", "Cheese Cake", "Butter", "Sushi", "Sashimi"],
    4: [g for g in GRASS if g != "Red Grass"] + ["Stones", "Lumber", "Bodigizer", "Turbojolt", "Bodigizer XL", "Turbojolt XL"],
    5: ["Poisonous Mushroom", "Pirate Treasure", "Fish Bones", "Empty Can", "Boots", "Weeds", "Branches", "Golden Lumber",
        "Animal Fodder", "Chicken Feed"],
    6: ["Red Grass"],
    10: ["Bracelet", "Necklace", "Earrings", "Broach"],
    11: ["Dress", "Facial Pack", "Skin Lotion", "Sunblock"],
    12: ["Perfume"],
}}


def listed(person):
    """SETH's list as {(kind, FoMT number): category}: every name must be one of FoMT's"""
    out, found = {}, set()
    for kind in (0, 1):
        for number, name in fomt_items("food" if kind == 0 else "article"):
            plain = re.sub(r" \([SMLGPX]\)$", "", name)
            for c, ns in SETH[person].items():
                for n in ns:
                    if n == f"{name}#{number}" or ("#" not in n and n in (name, plain)): out[kind, number] = c; found.add(n)
    missing = [n for ns in SETH[person].values() for n in ns if n not in found]
    assert not missing, missing
    return out


def categories(person):
    """{(0 food | 1 article, FoMT number): HMDS category} for person; items HMDS lacks are left out"""
    if person in SETH: return listed(person)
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
