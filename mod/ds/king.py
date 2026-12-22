"""The Harvest King (Seth's wish, 2026-12-22): his pictures, his portrait and his scene at the spring by the big tree.

His sprite is new pixel art (Seth's exception to the rule of the games' own graphics, 2026-12-22), drawn here as shapes
at the Harvest Goddess's size (her frames 1899-1926: 20 x 30): 24 x 34 canvases of KING's colours, one outline round
the silhouette. His frames go as hers: standing; walking (stand, A, stand, B at 12); C (his arms let down, for talking)
with standing at 24; over the spring three raised frames (1, 2, 3, 2 at 12). The left is the right mirrored.
His portrait is made at build time from Seth's picture of him (ROOT / "Harvest King.png", never in the repository)."""
import pathlib, struct

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
KING = [None,
        (248, 176, 88), (232, 104, 40), (184, 56, 24), (104, 32, 16),    # 1-4 hair: light, mid, dark, outline
        (240, 200, 152), (208, 152, 104), (136, 80, 48),                 # 5-7 skin: light, shade, dark
        (248, 248, 240), (216, 208, 200), (152, 136, 128),               # 8-10 robe: white, shade, outline
        (208, 40, 32), (136, 24, 24),                                    # 11-12 vest: red, dark
        (240, 200, 72), (168, 120, 40),                                  # 13-14 gold, gold dark
        (64, 32, 32)]                                                    # 15 eyes, lines


# --- drawing
W,H=24,34
OUT={1:4,2:4,3:4,4:4, 5:7,6:7,7:7, 8:10,9:10,10:10, 11:12,12:12, 13:14,14:14, 15:15}
class Canvas:
    def __init__(s): s.g=[[0]*W for _ in range(H)]; s.oy=0
    def put(s,x,y,c):
        y+=s.oy
        if 0<=x<W and 0<=y<H: s.g[y][x]=c
    def rect(s,x0,y0,x1,y1,c):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1): s.put(x,y,c)
    def poly(s,pts,c):
        ys=[p[1] for p in pts]
        for y in range(min(ys),max(ys)+1):
            xs=sorted(x0+(y+.5-y0)*(x1-x0)/(y1-y0) for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1]) if min(y0,y1)<=y+.5<max(y0,y1))
            for a,b in zip(xs[::2],xs[1::2]):
                for x in range(round(a),round(b)): s.put(x,y,c)
    def line(s,x0,y0,x1,y1,c):
        n=max(abs(x1-x0),abs(y1-y0),1)
        for i in range(n+1): s.put(round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n),c)
    def pix(s,pts,c):
        for x,y in pts: s.put(x,y,c)
    def outline(s):
        src=[r[:] for r in s.g]
        for y in range(H):
            for x in range(W):
                if src[y][x]: continue
                n=[src[y+dy][x+dx] for dx,dy in ((0,-1),(1,0),(-1,0),(0,1)) if 0<=x+dx<W and 0<=y+dy<H and src[y+dy][x+dx]]
                if n: s.g[y][x]=OUT[n[0]]
    def mirror(s):
        c=Canvas(); c.g=[r[::-1] for r in s.g]; return c


# --- his three views
def front(outline=True):
    c=Canvas(); c.oy=1
    # the mane behind, falling down his left (the viewer's right) to the hip
    c.poly([(4,6),(19,4),(21,10),(22,15),(21,20),(23,25),(20,27),(19,20),(18,16),(5,16),(3,12)],3)
    c.line(20,10,21,18,2); c.line(20,19,22,25,2); c.line(21,11,21,14,1); c.line(4,8,4,12,2)
    # the robe, white to the floor
    c.poly([(7,15),(17,15),(18,23),(19,30),(4,30),(6,23)],8)
    c.line(16,20,17,29,9); c.line(14,25,14,29,9); c.line(8,26,7,29,9)
    # the vest's red panels, gold at their inner edges
    c.poly([(6,15),(10,15),(10,26),(5,26)],11); c.poly([(14,15),(18,15),(19,26),(14,26)],11)
    c.line(9,16,9,25,13); c.line(14,16,14,25,13); c.line(5,25,9,25,13); c.line(14,25,18,25,13)
    c.line(6,17,6,24,12); c.line(17,17,18,24,12)
    # the bare chest, the torc and its cross
    c.poly([(10,15),(14,15),(13,20),(11,20)],5); c.pix([(12,18),(12,19)],6)
    c.rect(8,14,15,14,13); c.pix([(8,14),(15,14)],14); c.pix([(11,15),(12,15)],14); c.pix([(11,16),(12,16)],13)
    # the belt and its gear
    c.rect(9,21,14,21,13); c.rect(10,20,13,22,14); c.pix([(11,21),(12,21)],13)
    # bare arms, gold banded, hands at the sides
    c.poly([(4,16),(6,16),(6,24),(4,24),(3,20)],5); c.poly([(18,16),(20,16),(21,20),(20,24),(18,24)],5)
    c.rect(3,18,5,18,13); c.rect(4,22,5,22,13); c.rect(18,18,20,18,13); c.rect(18,22,19,22,13)
    c.rect(4,24,5,25,5); c.rect(18,24,19,25,5); c.pix([(5,25),(18,25)],6)
    # the head
    c.poly([(6,5),(18,5),(19,10),(17,14),(14,15),(10,15),(7,14),(5,10)],5)
    c.line(17,9,17,12,6); c.line(16,13,14,14,6); c.pix([(6,12)],6)
    # pointed ears
    c.pix([(5,10),(4,9),(3,8),(2,7),(18,10),(19,9),(20,8),(21,7)],5); c.pix([(5,11),(18,11)],6)
    # the face: stern brows, red eyes, a small straight mouth
    c.pix([(7,9),(8,9),(9,10),(16,9),(15,9),(14,10)],15)
    c.pix([(8,10),(15,10),(8,11),(15,11)],15); c.pix([(9,11),(14,11)],11)
    c.pix([(11,13),(12,13)],6)
    # the hair in front: bangs swept to his left, spikes up and back
    c.poly([(5,4),(9,2),(13,1),(18,3),(19,8),(17,8),(15,7),(12,8),(10,9),(7,10),(5,9)],2)
    c.line(7,4,11,2,1); c.line(12,2,16,3,1); c.line(10,6,15,5,1)
    c.poly([(10,2),(11,-1),(13,2)],2); c.poly([(15,3),(19,0),(17,5)],2); c.poly([(18,4),(22,3),(19,8)],3); c.poly([(5,4),(2,3),(5,8)],3)
    c.line(13,7,16,7,3); c.pix([(8,9),(6,9)],3)
    # the braid: from his left hip down across to his right knee, a brush at its end
    for i,(x,y) in enumerate(((19,23),(18,24),(17,25),(16,25),(15,26),(14,26),(13,27),(12,27),(11,28),(10,28))):
        c.put(x,y,2 if i%2 else 1); c.put(x,y+1,3)
    c.pix([(9,28),(9,29)],14); c.poly([(9,27),(6,28),(5,30),(9,30)],2); c.line(8,28,6,29,1)
    if outline: c.outline()
    return c


def back(outline=True):
    c=Canvas(); c.oy=1
    # the robe, white to the floor, the vest's red back over it to the thighs
    c.poly([(7,15),(17,15),(18,23),(19,30),(4,30),(6,23)],8)
    c.line(7,24,6,29,9); c.line(16,24,17,29,9); c.line(11,27,11,29,9)
    c.poly([(6,15),(18,15),(19,26),(5,26)],11); c.line(5,25,19,25,13); c.line(6,17,6,24,12); c.line(18,17,18,24,12)
    # bare arms, gold banded
    c.poly([(4,16),(6,16),(6,24),(4,24),(3,20)],5); c.poly([(18,16),(20,16),(21,20),(20,24),(18,24)],5)
    c.rect(3,18,5,18,13); c.rect(4,22,5,22,13); c.rect(18,18,20,18,13); c.rect(18,22,19,22,13)
    c.rect(4,24,5,25,5); c.rect(18,24,19,25,5); c.pix([(4,23),(19,23)],6)
    # ear tips at the sides
    c.pix([(4,9),(3,8),(2,7),(19,9),(20,8),(21,7)],5)
    # the hair: the whole head, then the mane down the back to the hips, longer on his left (the viewer's left)
    c.poly([(5,4),(9,2),(13,1),(18,3),(19,9),(18,14),(17,22),(14,24),(9,25),(4,27),(2,24),(4,18),(5,12)],3)
    c.poly([(5,4),(9,2),(13,1),(18,3),(19,8),(16,7),(12,7),(8,8),(5,8)],2)
    for x0,y0,x1,y1 in ((7,4,11,2),(12,2,16,3),(8,9,7,20),(11,9,11,22),(14,9,15,20),(5,13,4,23),(17,10,17,17)): c.line(x0,y0,x1,y1,2)
    for x0,y0,x1,y1 in ((9,5,14,4),(9,11,9,17),(13,11,13,18),(6,15,5,21)): c.line(x0,y0,x1,y1,1)
    c.poly([(10,2),(11,-1),(13,2)],2); c.poly([(15,3),(19,0),(17,5)],2); c.poly([(18,4),(22,3),(19,8)],3); c.poly([(5,4),(2,3),(5,8)],3)
    # the braid down the middle, banded in gold, its brush at the hem
    for i,y in enumerate(range(24,29)): c.put(11,y,1 if i%2 else 2); c.put(12,y,3)
    c.pix([(11,28),(12,28)],14); c.poly([(10,28),(14,28),(15,30),(9,30)],2); c.pix([(11,29),(13,29)],1)
    if outline: c.outline()
    return c


def side(outline=True):
    """facing right (the left is its mirror)"""
    c=Canvas(); c.oy=1
    # the mane behind, flowing down his back to the hips
    c.poly([(4,5),(11,4),(10,14),(9,20),(7,25),(4,27),(2,24),(3,18),(2,10)],3)
    c.line(4,9,3,20,2); c.line(7,10,6,22,2); c.line(5,12,4,18,1); c.line(8,14,7,19,1)
    # the robe, white to the floor
    c.poly([(8,15),(15,15),(16,23),(17,30),(6,30),(7,23)],8)
    c.line(14,24,15,29,9); c.line(9,25,8,29,9)
    # the vest, red, his chest bare at its front edge, gold trimmed
    c.poly([(8,15),(14,15),(15,26),(7,26)],11); c.line(14,15,15,25,13); c.line(7,25,15,25,13); c.line(8,17,8,24,12)
    c.pix([(15,15),(15,16),(15,17),(16,15)],5)
    # the arm in front, gold banded
    c.poly([(10,16),(12,16),(13,20),(12,24),(10,24)],5); c.line(12,17,12,23,6)
    c.rect(10,18,12,18,13); c.rect(10,22,12,22,13); c.rect(10,24,12,25,5); c.pix([(12,25)],6); c.line(9,17,9,24,12)
    # the head in profile
    c.poly([(8,5),(16,5),(17,8),(18,10),(17,12),(16,14),(13,15),(10,14),(9,11)],5)
    c.pix([(18,11)],5); c.pix([(17,12)],6); c.line(16,13,14,14,6)
    # the torc at his throat
    c.rect(12,14,15,14,13); c.pix([(15,14)],14)
    # the face: a stern brow, a red eye, a small mouth
    c.pix([(14,8),(15,8),(16,9)],15); c.pix([(15,10)],15); c.pix([(15,11)],11); c.pix([(16,13)],6)
    # the hair: over the head and back, bangs to the brow, spikes up and back
    c.poly([(5,4),(9,2),(13,1),(17,2),(18,6),(16,7),(14,6),(13,8),(11,9),(10,12),(9,15),(7,16),(5,12)],2)
    c.line(7,4,11,2,1); c.line(12,2,16,3,1); c.line(9,6,12,4,1)
    c.poly([(8,2),(7,-1),(11,1)],2); c.poly([(13,1),(15,-2),(16,2)],2); c.poly([(5,4),(1,2),(4,8)],3); c.poly([(17,2),(20,3),(18,6)],2)
    c.line(12,7,15,6,3); c.line(9,9,8,13,3)
    # the pointed ear, sweeping back
    c.pix([(10,10),(9,9),(8,8),(7,7),(6,6),(10,11),(9,10)],5); c.pix([(8,9),(7,8),(9,11)],6)
    c.pix([(5,5),(6,5),(7,6),(8,7),(9,8),(10,9),(5,6),(6,7),(7,9),(8,10),(9,12),(10,12)],7)
    # the braid below the mane, banded in gold, its brush at the hem
    for i,y in enumerate(range(24,27)): c.put(5,y,1 if i%2 else 2); c.put(6,y,3)
    c.pix([(5,27),(6,27)],14); c.poly([(4,28),(8,28),(8,30),(3,30)],2); c.pix([(5,29)],1)
    if outline: c.outline()
    return c


# --- his frames
def shift_rows(g,y0,dx):
    for y in range(y0,H):
        r=g[y]; g[y]=([0]*dx+r[:W-dx]) if dx>0 else (r[-dx:]+[0]*(-dx)) if dx<0 else r
def move(g,x0,x1,y0,y1,dx,dy):
    got=[(x,y,g[y][x]) for y in range(y0,y1+1) for x in range(x0,x1+1) if g[y][x]]
    for x,y,v in got: g[y][x]=0
    for x,y,v in got:
        if 0<=x+dx<W and 0<=y+dy<H: g[y+dy][x+dx]=v
def bob(g): g.insert(0,[0]*W); g.pop()
# the forearms and hands (on the canvas, rows counted with its 1-row offset)
ARMS={'front':((2,5),(18,21)),'back':((2,5),(18,21)),'side':((9,13),)}
VIEWS={'front':front,'back':back,'side':side}
def frame(view,pose):
    c=VIEWS[view](False); g=c.g
    arms=ARMS[view]
    if pose in 'AB':
        sway=1 if pose=='A' else -1
        if view=='side':
            move(g,*arms[0],21,26,sway,0)
        else:
            x0,x1=arms[0] if pose=='A' else arms[1]; move(g,x0,x1,21,26,0,-1)
        shift_rows(g,28,sway); bob(g)
    if pose=='C':
        for x0,x1 in arms: move(g,x0,x1,21,26,0,1)
    c.outline(); return c
DIRS={'down':('front',False),'up':('back',False),'left':('side',True),'right':('side',False)}
def frames(direction):
    view,flip=DIRS[direction]
    out={p:frame(view,p) for p in 'SABC'}
    return {p:(c.mirror() if flip else c) for p,c in out.items()}


# --- over the spring, as the Goddess's 1915-1926 (played 1, 2, 3, 2 at 12): raised 9, 8, 7 pixels, below the vest a wisp
# of robe, longer as he sinks. On a canvas RISE rows taller, the standing frames' feet at the same place.
RISE=9
def hover(view,k):
    """k 0-2: raised RISE - k pixels, the tail 4 + k rows below the vest"""
    c=VIEWS[view](False); g=c.g
    cut=28
    for y in range(cut,H): g[y]=[0]*W
    back=-1 if view=='side' else 0
    xs=[x for x in range(W) if g[cut-1][x] in (8,9,11,12,13)] or [8,15]
    x0,x1=min(xs),max(xs); L=4+k; mid=(x0+x1)/2+back
    for i in range(L+1):
        y=cut+i
        if y>=H: break
        half=(x1-x0)/2*(1-i/(L+1))
        a,b=round(mid-half),round(mid+half)
        for x in range(a,b+1): g[y][x]=9 if x>=b-1 or i==L else 8
    if view!='side':   # the mane's end, to a point
        for y in range(cut-2,cut):
            for x in range(18,W):
                if g[y][x] in (1,2,3) and x>=W-3+y-cut: g[y][x]=0
    c.outline()
    tall=[[0]*W for _ in range(RISE)]+[r[:] for r in c.g]
    raise_=RISE-k
    out=tall[raise_:]+[[0]*W for _ in range(raise_)]
    return out
def hovers(direction):
    view,flip=DIRS[direction]
    return [[r[::-1] for r in hover(view,k)] if flip else hover(view,k) for k in range(3)]


# --- in the game: frames as people.py's (objects, tiles, the palette), his portrait
ANCHOR = (12, 29)                                # his feet on the standing canvas: the robe's hem 2 rows below, as hers
ORDER = ("down", "up", "left", "right")          # FoMT's facings
POSES = ("S", "A", "B", "C", "H0", "H1", "H2")  # each facing's frames, in this order


def palette():
    return struct.pack("<16H", 0, *((r >> 3) | (g >> 3) << 5 | (b >> 3) << 10 for r, g, b in KING[1:]))


def objects(grid, anchor):
    """(objects: (attr0, attr1, first tile), tiles) of a frame: a 16 x 32 and an 8 x 32 part from the top of what is drawn,
    a 32 x 8 below them if it is taller (16 tiles at most, as people.py's 32 x 32)"""
    rows = [y for y, r in enumerate(grid) if any(r)]; cols = [x for x in range(W) if any(r[x] for r in grid)]
    y0, x0 = rows[0], cols[0]
    assert rows[-1] - y0 < 40 and cols[-1] - x0 < 24, (rows, cols)
    get = lambda x, y: grid[y][x] if 0 <= y < len(grid) and 0 <= x < W else 0
    out, tiles = [], []
    parts = [(0, 0, 16, 32, 2, 2), (16, 0, 8, 32, 2, 1)] + ([(0, 32, 32, 8, 1, 1)] if rows[-1] - y0 >= 32 else [])
    for dx, dy, pw, ph, shape, size in parts:
        ax, ay = x0 + dx, y0 + dy
        out.append((((ay - anchor[1]) & 255) | shape << 14, ((ax - anchor[0]) & 511) | size << 14, len(tiles)))
        for ty in range(ph // 8):
            for tx in range(pw // 8):
                t = bytearray(32)
                for y in range(8):
                    for x in range(8): t[4 * y + x // 2] |= get(ax + 8 * tx + x, ay + 8 * ty + y) << 4 * (x & 1)
                tiles.append(bytes(t))
    return out, tiles


def pictures():
    """[(objects, tiles)] of his frames: POSES for each of ORDER"""
    out = []
    for dn in ORDER:
        f, h = frames(dn), hovers(dn)
        for p in "SABC": out.append(objects(f[p].g, ANCHOR))
        for g in h: out.append(objects(g, (ANCHOR[0], RISE + ANCHOR[1])))
    return out


def animations(first):
    """his animations' steps (frame number, frames shown) by facing: standing, walking, talking (as her 1649), over the
    spring (as her 1653); first: the number of his first frame"""
    f = lambda dn, p: first + len(POSES) * ORDER.index(dn) + POSES.index(p)
    return {"stand": [[(f(d, "S"), 0)] for d in ORDER],
            "walk": [[(f(d, "S"), 12), (f(d, "A"), 12), (f(d, "S"), 12), (f(d, "B"), 12)] for d in ORDER],
            "talk": [[(f(d, "S"), 24), (f(d, "C"), 24)] for d in ORDER],
            "hover": [[(f(d, "H0"), 12), (f(d, "H1"), 12), (f(d, "H2"), 12), (f(d, "H1"), 12)] for d in ORDER]}


PICTURE = ROOT / "Harvest King.png"              # Seth's: official art, so read at build time and never committed
FIGURE = (470, 80, 840, 688)                     # the King in it
PORTRAIT = (66, 10, 273, 240)                    # his head and shoulders in FIGURE (Seth's choice of four, 2026-12-22),
                                                 # 72 x 80 when made smaller: at most faces.TILES tiles


def figure():
    """FIGURE as RGBA: the background (bluish, or pale and grey) taken away from the edges in, and bluish pixels it encloses"""
    from PIL import Image
    from collections import deque
    im = Image.open(PICTURE).convert("RGB").crop(FIGURE); w, h = im.size; px = im.load()
    def bgish(c):
        r, g, b = c
        return b > r + 6 or ((r * 3 + g * 6 + b) / 10 > 200 and max(c) - min(c) < 60)
    seen = {(x, y) for x in range(w) for y in (0, h - 1)} | {(x, y) for y in range(h) for x in (0, w - 1)}
    q = deque(seen)
    while q:
        x, y = q.popleft()
        for a in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= a[0] < w and 0 <= a[1] < h and a not in seen and bgish(px[a]): seen.add(a); q.append(a)
    alpha = Image.new("L", (w, h), 255); k = alpha.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if (x, y) in seen or b > r + 6: k[x, y] = 0
    out = im.convert("RGBA"); out.putalpha(alpha); return out


def portrait():
    """(objects, tiles, palette) as faces.pack: PORTRAIT made 80 tall, a little sharper and more colourful"""
    from PIL import Image, ImageFilter, ImageEnhance
    from . import faces
    c = figure().crop(PORTRAIT); s = faces.HEIGHT / c.height
    c = c.resize((round(c.width * s), faces.HEIGHT), Image.LANCZOS)
    rgb = ImageEnhance.Color(c.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1, percent=80, threshold=2))).enhance(1.15)
    rgb.putalpha(c.getchannel("A"))
    out = faces.pack(rgb)
    assert len(out[1]) <= faces.TILES, len(out[1])
    return out


# --- his lines (Seth's choice, 2026-12-22: new, proud and gruff); 28 characters a line (the farmer's name as 12), 3 a page
BIRTHDAY = (2, 1)                                # (season from 0, day): Fall 1, the harvest's first day (ours: no game gives one)
INTRO = (r"Who dares disturb my\r\nspring?!\x05\x0CHmph. An offering, is it?\r\nAt least you know your\r\nmanners.\x05\x0C"
         r"I am the Harvest King,\r\nlord of this valley's\r\nharvests!\x05\x0CRemember my name,\r\n\xFF!.\x05\x0C"
         r"Bring me offerings, and I\r\nmay look kindly on your\r\nfields.\x05")
GREETINGS = [
    r"Hmph. You again,\r\n\xFF!?\x05\x0CVery well. Your offering\r\nis accepted.\x05",
    r"An offering! Not bad.\r\nNot bad at all.\x05\x0CDon't let it go to your\r\nhead, farmer.\x05",
    r"The Harvest Goddess has\r\nher spring, and I have mine.\x05\x0CMine is better. Don't tell\r\nher I said that.\x05",
    r"Work your fields well. I am\r\nwatching, \xFF!.\x05\x0CAlways watching.\x05",
    r"Hm? The soil here grows\r\nricher with every harvest.\x05\x0CThat's my doing, of course.\r\nYou're welcome.\x05",
]
KEPT = (37, 38, 39, 40, 59, 60, 61, 62, 63, 89, 90, 94)   # not thrown into water (fishpond.KEPT: the game's own refusals)


def check(text):
    for page in text.split(r"\x05\x0C"):
        lines = page.replace(r"\x05", "").split(r"\r\n")
        assert len(lines) <= 3, page
        for l in lines: assert len(l.replace(r"\xFF!", "N" * 12)) <= 28, l


def consts():
    for t in [INTRO] + GREETINGS: check(t)
    return f'    const INTRO = "{INTRO}"\n' + "".join(f'    const HELLO_{i} = "{t}"\n' for i, t in enumerate(GREETINGS))


def hello(indent):
    """one of GREETINGS, at random"""
    n = len(GREETINGS)
    cases = "".join(f"{indent}case {i}\n{indent}{{\n{indent}    TalkMessage(HELLO_{i})\n{indent}}}\n" for i in range(n - 1))
    cases += f"{indent}default\n{indent}{{\n{indent}    TalkMessage(HELLO_{n - 1})\n{indent}}}\n"
    return f"{indent}switch Func03D(0, {n - 1})\n{indent}{{\n{cases}{indent}}}\n"


def talk(place, rec, title, face):
    """people.py's talk script for him (he is in his spring all day: only for a scene that leaves him out)"""
    return f"""{consts()}    var var_0
    var_0 = GetEntityFacing({place})
    SetEntityFacing({place}, GetOppositeFacing(GetEntityFacing(0)))
    TalkOpen()
    Proc02D({title})
    Proc030({face})
{hello("    ")}    TalkClose()
    Proc083({rec})
    SetEntityFacing({place}, var_0)
"""


def spring(place, rec, title, face, hover):
    """The spring's water (valley.PRESS_WATER): something thrown in (what the game lets one throw into water, as
    fishpond.py's), then he rises as the Goddess does from hers (vanilla script 571: two flashes, a fade to white with her
    chime, there 16 pixels in front of the farmer, gliding 16 more), says who he is the first time (FoMT's met mark,
    Func086 / Proc083, on his record), after that one of his greetings, and goes back as she does (away 100, a fade to
    white, gone). place: his place (the scripts' entity), hover: his animation over the water (4 facings from it)"""
    X, Y = "GetEntityX(0)", "GetEntityY(0)"
    at = [(1, X, f"{Y} - 16", X, f"{Y} - 32", X, f"{Y} - 132"), (0, X, f"{Y} + 16", X, f"{Y} + 32", X, f"{Y} + 132"),
          (2, f"{X} - 16", Y, f"{X} - 32", Y, f"{X} - 132", Y), (3, f"{X} + 16", Y, f"{X} + 32", Y, f"{X} + 132", Y)]
    move = lambda x, y, vertical: f"Proc00A({place}, {y}, 1)" if vertical else f"Proc008({place}, {x}, 1)"
    branch = lambda k, body: "".join(f"    {'if' if i == 0 else 'else if' if i < 3 else 'else'}{f' GetEntityFacing(0) == {f}' if i < 3 else ''}\n    {{\n{body(f, *xy)}    }}\n"
                                     for i, (f, *xy) in enumerate(at))
    appear = branch(0, lambda f, x0, y0, x1, y1, x2, y2: f"        SetEntityPosition({place}, {x0}, {y0}, {[1, 0, 3, 2][f]})\n")
    glide = branch(0, lambda f, x0, y0, x1, y1, x2, y2: f"        {move(x1, y1, f < 2)}\n")
    leave = branch(0, lambda f, x0, y0, x1, y1, x2, y2: f"        SetEntityFacing({place}, {f})\n        {move(x2, y2, f < 2)}\n")
    return f"""{consts()}    if Func064() == 1
    {{
        exit
    }}
    if Func040() == 1 || Func041() > 1
    {{
        exit
    }}
    if Func041() == 1 && ({" || ".join(f"Func044() == {a}" for a in KEPT)})
    {{
        exit
    }}
    PlaySong(0, 108)
    Proc04E()
    PlaySong(0, 109)
    SetEntityAnim(0, 402)
    Proc036(1, 0)
    Proc036(1, 0)
    Proc034(1, 1)
    PlaySong(0, 190)
{appear}    SetEntityAnim({place}, {hover})
    Proc035(1, 1)
{glide}    Proc00C({place})
    SetEntityFacing({place}, GetOppositeFacing(GetEntityFacing(0)))
    SetEntityAnim({place}, {hover})
    TalkOpen()
    Proc02D({title})
    Proc030({face})
    if Func086({rec}) == 0
    {{
        TalkMessage(INTRO)
    }}
    else
    {{
{hello("        ")}    }}
    TalkClose()
    Proc083({rec})
{leave}    SetEntityAnim({place}, {hover})
    Proc034(1, 1)
    PlaySong(0, 190)
    Proc037(30)
    Proc00F({place})
    Proc035(1, 1)
"""
