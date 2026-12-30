// The valley's mine (Seth, 2026-12-28; mod/ds/mine.py): its floors are locations of FoMT's spring mine (52-307), so FoMT's
// engine digs, breaks and draws them. Here: which of the four mines one is in and how deep (the save's tail), the location
// that stands for a depth (one with a floor of the same shape), the DS game's maps for them, what lies in them, and the holes.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define F(type, at) ((type)((at) | 1))
#define NOW_GAME (*(u8 *volatile *)0x03000CE0)
#define STR_(x) #x
#define STR(x) STR_(x)
#define rand_ F(u32 (*)(void), 0x080D11E4)
#define wide F(int (*)(const u8 *), 0x0809D8A4)                          // a floor's cells across, down
#define high F(int (*)(const u8 *), 0x0809D8B8)
typedef struct { u8 year, season, day, weekday; } Date;                  // from 0, 0, 1, 0
#define read_date F(void (*)(Date *, const u8 *), 0x0803D52C)
#define state_ F(u32 (*)(const u8 *, u32, u32), 0x0809D8D4)              // a cell's state
enum { FIRST = 52, LAST = 307, LEVELS = 240 };                           // 240: FoMT's shapes come round every 15 floors
enum { PLAIN, DUG, DOWN, UP, ROCK, HOLE };                               // a cell's states: FoMT's, and ours, a hole
enum { STAIRS = 1, MONEY = 2, CURSED = 4, GRASS = 0xB, JUNK = 0xC, COPPER, SILVER, GOLD, MYSTRILE, ORICHALC, ADAMANTITE, MOONSTONE,
       SAND_ROSE, PINK_DIAMOND, ALEXANDRITE, MYTHIC, DIAMOND, EMERALD, RUBY, TOPAZ, PERIDOT, FLUORITE, AGATE, AMETHYST,
       LITHOGRAPH = 0x22, SITE_FINDS, PIT = 0x3F };                      // a cell's finds: FoMT's numbers, and ours: the dig site's nine
                                                                         // (site_articles), a hole
enum { GRID = 0x2E58, SITE_KIND = 5, SITE_W = 14, SITE_H = 7, SITE_X = 2, SITE_Y = 8 };    // the dig site's ground: cells, and tiles to it

typedef struct { u8 mine, open; u16 depth, fall, note, best[4]; u8 cleared, rocks; } Mine;   // mine: 1-4, 0 none; open: how many are; fall: floors the next
#define M(g) ((Mine *)((g) + MINE_AT))                                  // way down goes (0: one); note: what the Goddess comes for (below);
                                                                         // cleared: the last floors' animals all beaten once, a bit a mine;
                                                                         // 16 the sword given; 32, 64 the chambers' floors beaten (opened)
static const u16 floors[4] = { MINE_FLOORS }, falls[4] = { 1, 10, 100, 300 }, notes[10] = { 100, 200, 300, 400, 500, 1000, 2000, 3000, 4000, 5000 };

static Mine *in(void) { u8 *g = NOW_GAME; return g && M(g)->mine - 1u < 4 ? M(g) : 0; }
static u32 roll(u32 n) { return (rand_() >> 4) % n; }
static int bottom(const Mine *m) { return m->depth >= floors[m->mine - 1]; }
// the floor with a chamber behind its wall (Seth, 2026-12-29: 25 of mine 2, the sword; 30 of mine 3, Keira; HMDS's are the last): 0 none
static u32 chamber(const Mine *m) { static const u8 at[4] = { CHAMBERS }; return at[m->mine - 1]; }
static int hides(const Mine *m) { return m->depth && m->depth == chamber(m); }
static u32 level(const Mine *m) {                                        // FoMT's level that stands for a depth. Keira's floor: one of the
    return m->mine == 3 && hides(m) ? KEIRA_LEVEL : 1 + (m->depth - 1) % LEVELS;      // shape its map has, that no other depth has
}

// --- going down
static u32 clamp(const Mine *m, u32 n) {                                 // n floors down from here, no deeper than the last; never as
    u32 left = floors[m->mine - 1] - m->depth;                           // many as come back to the same location
    if (n > left) n = left;
    return n && n % LEVELS == 0 ? n - 1 : n;
}
static u32 fallen(const Mine *m, u32 n) {                                // a fall ends at the chamber's floor, not past it (the sword's:
    u32 c = chamber(m);                                                  // till the farmer has it)
    if (m->depth < c && m->depth + n > c && !(m->mine == 2 && m->cleared & 16)) n = c - m->depth;
    return clamp(m, n);
}
u32 mine_next(u32 location) {                                            // 08015E64: the location below this one
    Mine *m = in();
    if (!m) return location + 1;
    u32 was = m->best[m->mine - 1];
    m->depth += clamp(m, m->fall ? m->fall : 1); m->fall = 0;
    if (m->depth > was) {
        m->best[m->mine - 1] = m->depth; m->note = 0;
        for (int i = 0; i < 10; i++) if (was < notes[i] && notes[i] <= m->depth) m->note = notes[i];
        if (bottom(m)) m->note = 1;
    }
    return m->depth ? FIRST + level(m) : FIRST;
}
static void site_fill(u8 *g);
#define OPENED(m) (16 << ((m)->mine - 1))
static int opened(const Mine *m) {                                       // mines 2 and 3: the boulder is gone (or their last floor was beaten
    return m->mine - 2u < 2 && m->cleared & (OPENED(m) | 1 << (m->mine - 1));         // when the chamber was still there)
}
static u32 pass_x(const Mine *m) { return m->mine == 2 ? 28 : 13; }      // the passage's first column (mine.py's PASS_X), 4 wide
static void unblock(u8 *map, const Mine *m) {                            // the boulder in the passage goes, before the farmer's eyes
    static const u16 nothing[6] = { 0x3FF, 0x3FF, 0x3FF, 0x3FF, 0x3FF, 0x3FF }, scripts[2] = { PASS_SCRIPTS };
    u32 w = m->mine == 2 ? 60 : 30, x = pass_x(m), *ground = *(u32 **)(map + 0x2C);
    for (u32 y = 1; y < 6; y += 2) for (u32 i = 0; i < 4; i += 2) F(void (*)(void *, u32, u32, u32, const u16 *), 0x080AA540)(map, x + i, y, 6, nothing);
    for (u32 i = 0; i < 4; i++) ground[6 * w + x + i] = scripts[m->mine - 2] << 2;
}
#include "dark.c"
#include "rocks.c"
#include "bath.c"
int mine_placed(int location) {                                          // 08017128, 080D8120: the farmer is put somewhere: the level FoMT keeps as
    u8 *g = NOW_GAME;                                                    // the deepest of its own mines (0: none of them)
    if (location >= FIRST && location <= LAST) return g && M(g)->mine ? 0 : location - FIRST;
    if (location == SWORD_ROOM || location == KEIRA_ROOM) return 0;      // (behind a floor: still in that mine, its floor as it was)
    if (g) M(g)->mine = 0, M(g)->depth = 0, M(g)->fall = 0, none(g);
    if (g && location == HUB_LOCATION) site_fill(g);
    return location > 308 && location <= 563 ? location - 308 : 0;
}

// --- what it looks like
static const u16 floor_maps[4] = { MINE_MAPS }, hub_maps[5] = { HUB_MAPS },
                 last_maps[4] = { LAST_MAPS };   // by FoMT's kinds of floor; by how many mines are open
extern const u16 mine_words[6][6][6];                                    // a cell's tile words by floor and state (mine.py); 4, 5: the chambers'
extern const u16 site_words[5][2][6];                                    // the dig site's cells, by how many mines are open: plain, dug
// 0803A8A4's caller, from what it pushed (r4, r5, r6, lr): a save written in a place and loaded there asks for the map before
// map_hook has kept the game's address, so it is kept here: the four callers that ask for the game in play have it in r4's word
static void whose(const u32 *pushed) {
    static const u32 callers[4] = { 0x08019FCF, 0x0801A03B, 0x0801A0FB, 0x080AAF8F };
    for (int i = 0; i < 4; i++) if (pushed[3] == callers[i]) NOW_GAME = **(u8 *const *const *)pushed;
}
int mine_map(int lake, int level, const u32 *pushed) {                   // 0803A8D0: the map of a mine's level (-1: FoMT's)
    whose(pushed);
    const Mine *m = in();
    if (lake || !m) return -1;
    if (hides(m)) return last_maps[2 * (m->mine - 2) + opened(m)];
    return floor_maps[!level ? 0 : level % 5 == 0 ? 1 : level % 3 == 0 ? 2 : 3];
}
int mine_hub(int location, u32 season, const u32 *pushed) {              // the dig site's map, the grove's (0: another place)
    whose(pushed); u8 *g = NOW_GAME;
    if (location == GROVE) return bath(g) ? BATH_MAPS + season : 0;
    if (location != HUB_LOCATION) return 0;
    return hub_maps[g && M(g)->open < 5 ? M(g)->open : 0];
}
const u16 *mine_cell(const u8 *grid, u32 x, u32 y) {                     // 0809E0AC: a cell's tile words
    u32 s = state_(grid, x, y), kind = *(const u32 *)grid;
    if (kind == SITE_KIND) return site_words[M(NOW_GAME)->open % 5][s == DUG];
    const Mine *m = in(); if (m && s < 6 && kind < 4) return mine_words[hides(m) ? m->mine + 2 : kind][s];
    return s < 5 ? (const u16 *)0x086DC3C4 + 6 * s : 0;
}
int mine_site(u32 map) { for (int i = 0; i < 5; i++) if (map == hub_maps[i]) return 1; return 0; }
void site_draw(void *scene, const u8 *g) {                               // the dig site's dug cells, as its map is put up
    const u8 *grid = g + GRID;
    if (*(const u32 *)grid != SITE_KIND) return;
    for (u32 y = 0; y < SITE_H; y++) for (u32 x = 0; x < SITE_W; x++)
        if (state_(grid, x, y) == DUG) F(void (*)(void *, u32, u32, u32, const u16 *), 0x080AA540)(scene, SITE_X + 2 * x, SITE_Y + 2 * y, DUG, mine_cell(grid, x, y));
}
int mine_floor(u32 map) { return map - floor_maps[0] < 4 || map - last_maps[0] < 4; }        // whether map is one of the floors' (in a row)

// --- what lies in it
static u8 *cell(u8 *grid, int x, int y) { return grid + 4 + 2 * x + 56 * y; }
static void bury(u8 *c, u32 item) { c[1] = (c[1] & 3) | item << 2; }
static int by_stairs(const u8 *grid, int x, int y) {
    for (int b = y - 1; b < y + 2; b++) for (int a = x - 1; a < x + 2; a++) if (state_(grid, a, b) == UP) return 1;
    return 0;
}
static u32 rock(const Mine *m) {                                         // what a rock holds (HMDS's, as the fan guides list them by floor)
    static const u8 gems[][3] = { { AMETHYST, 0, 40 }, { AGATE, 1, 50 }, { FLUORITE, 10, 60 }, { PERIDOT, 20, 70 }, { TOPAZ, 30, 80 },
                                  { RUBY, 40, 100 }, { EMERALD, 50, 100 }, { SAND_ROSE, 60, 100 }, { MOONSTONE, 70, 100 }, { DIAMOND, 80, 100 } };
    static const u8 tens[10] = { 0, AMETHYST, AGATE, FLUORITE, PERIDOT, TOPAZ, EMERALD, RUBY, MOONSTONE, DIAMOND };
    static const u8 ores[7] = { 90, 60, 45, 25, 15, 9, 6 };
    u32 d = m->depth, r = roll(256);
    if (m->mine == 1 || m->mine == 3) {
        if (m->mine == 3 && d >= 100 && r == 255) return MYTHIC;
        for (u32 i = 0; i < (m->mine == 1 ? d >= 6 ? 5 : d >= 3 ? 4 : 3 : 7); i++) { if (r < ores[i]) return JUNK + i; r -= ores[i]; }
        return 0;
    }
    if (r < 100) return JUNK;
    if (m->mine == 2) {
        if (d <= 100) {
            u8 there[10]; u32 n = 0;
            for (u32 i = 0; i < 10; i++) if (d >= gems[i][1] && d <= gems[i][2]) there[n++] = gems[i][0];
            return r < 200 ? there[roll(n)] : 0;
        }
        if (d % 10 == 0 && r < 125) return ALEXANDRITE;
        if (d % 3 == 2 && r < 125) return PINK_DIAMOND;
        return d % 3 == 0 && r < 160 ? DIAMOND : 0;
    }
    if (d && d % 100 == 0) return r < 125 ? PINK_DIAMOND : r < 150 ? ALEXANDRITE : 0;     // (the fourth's own finds, the wonderful stones,
    return d % 10 == 0 && r < 200 ? tens[d / 10 % 10] : 0;                             // are not in FoMT: a gem by the floor's ten)
}
void orig_fill(u8 *grid, int level, int rocks, const u8 *kept);
__attribute__((used)) void mine_fill(u8 *grid, int level, int rocks, const u8 *kept) {       // 0809D168: a floor's finds and rocks
    static const u8 cursed[18] = { 24, 35, 48, 52, 68, 71, 87, 99, 106, 118, 124, 135, 142, 153, 162, 178, 185, 197 };
    const Mine *m = in();
    if (!m) { orig_fill(grid, level, rocks, kept); return; }
    int w = wide(grid), h = high(grid), stairs = 0, last = bottom(m); u32 d = m->depth;
    u32 down = w > 13 ? 14 : 34, coins = m->mine == 4 ? 60 : 30;
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
        if (state_(grid, x, y) > DUG) continue;
        u32 r = roll(256), item = 0; int inner = x && y && x < w - 1 && y < h - 1 && !by_stairs(grid, x, y);
        if (inner && !last && r < down) item = STAIRS, stairs = 1;
        else if (inner && !last && d && r >= 250) item = PIT;
        else if (r >= down && r < down + 40) item = GRASS;
        else if (r >= down + 40 && r < down + 40 + coins) item = MONEY;
        bury(cell(grid, x, y), item);
    }
    for (int i = 0; !stairs && !last && i < 500; i++) {                  // always a way down
        int x = 1 + roll(w - 2), y = 1 + roll(h - 2);
        if (state_(grid, x, y) > DUG || by_stairs(grid, x, y)) continue;
        bury(cell(grid, x, y), STAIRS); stairs = 1;
    }
    u32 one = 0;                                                         // one of these in the floor
    if (m->mine > 1 && d && d % 50 == 0) one = LITHOGRAPH;
    if (m->mine == 3) for (u32 i = 0; i < 18; i++) if (cursed[i] == d) one = CURSED + i % 6;
    for (int i = 0; one && i < 500; i++) {
        int x = roll(w), y = roll(h); u8 *c = cell(grid, x, y);
        if (state_(grid, x, y) > DUG || c[1] >> 2 == STAIRS) continue;
        bury(c, one); one = 0;
    }
    for (int i = 0; i < rocks; i++) for (int t = 0; t < 9; t++) {
        int x = roll(w), y = roll(h), free = state_(grid, x, y) == PLAIN;
        if (!free) continue;
        if (hides(m) && y < 2 && 2 * x + 5u > pass_x(m) && 2 * x < pass_x(m) + 2) free = 0;      // before the passage, where one comes out
        for (int k = 0; k < 12; k++) if (kept[4 * k] == x && kept[4 * k + 1] == y) free = 0;     // someone stands there
        if (!free) continue;
        u16 *c = (u16 *)cell(grid, x, y); *c = (*c & 0xFC00) | rock(m) << 4 | ROCK; break;
    }
    DARK(NOW_GAME)->fresh = 1;
}
extern const u8 site_odds[6][10][2];                                     // HMDS's (mine.py's finds): the least and the most of each
static void site_fill(u8 *g) {                                           // the dig site's ground, filled each time one comes in (HMDS's)
    u8 *grid = g + GRID; Date d; read_date(&d, g + 0x10); u32 season = d.season & 3, year = d.year ? d.year - 1 : 0;            // (FoMT's first year is 1)
    const u8 (*odds)[2] = site_odds[year < 4 ? season : year == 4 ? 4 : 5];
    *(u32 *)grid = SITE_KIND;
    for (int y = 0; y < SITE_H; y++) for (int x = 0; x < SITE_W; x++) *(u16 *)cell(grid, x, y) = PLAIN;
    for (int i = 0; i < 10; i++) for (u32 n = odds[i][0] + roll(odds[i][1] - odds[i][0] + 1); n; n--)
        for (;;) {
            u8 *c = cell(grid, roll(SITE_W), roll(SITE_H));              // (68 finds at most in 98 cells)
            if (!(c[1] >> 2)) { bury(c, i < 9 ? SITE_FINDS + i : MONEY); break; }
        }
}
static const u8 site_articles[9] = { 44, 45, 46, 47, 85, 86, 87, 88, 81 };   // FoMT's numbers of them
int mine_article(u32 item) { return item - SITE_FINDS < 9u ? site_articles[item - SITE_FINDS] : 0; }
int mine_ground(int location) { return (location >= FIRST && location <= 563) || location == HUB_LOCATION; }   // 0802FC3A
typedef struct { u16 tx, ty, x, y; } Cell;
int orig_at(void *engine, const u16 *pos, Cell *out);
int mine_at(void *engine, const u16 *pos, Cell *out) {                   // 0801C198: the cell a tool falls on (0: none)
    if ((pos[0] & 0x3FF) != HUB_LOCATION) return orig_at(engine, pos, out);
    const u8 *p = (const u8 *)pos; int px = (pos[1] & 0x3FF) << 6 | p[1] >> 2, py = (pos[2] & 0x3FF) << 6 | p[3] >> 2;
    u32 x = ((px >> 3) - SITE_X) >> 1, y = ((py >> 3) - SITE_Y) >> 1;
    if (x >= SITE_W || y >= SITE_H || *(u32 *)(*(u8 **)((u8 *)engine + 0x1038) + GRID) != SITE_KIND) return 0;
    out->tx = SITE_X + 2 * x; out->ty = SITE_Y + 2 * y; out->x = x; out->y = y;
    return 1;
}
u32 orig_item(u8 *grid, u32 item, u8 *g);
__attribute__((used)) u32 mine_item(u8 *grid, u32 item, u8 *g) {         // 0809DA00: what comes of a find (0: nothing): FoMT keeps which
    if (*(u32 *)grid == SITE_KIND) return item;
    if (!in()) return orig_item(grid, item, g);                          // of its mines' it has given: not ours, but for the cursed tools
    if (item - CURSED < 6u) {                                            // (none twice)
        u8 *b = grid + 0x624, was[3] = { b[0], b[1], b[2] }; u32 r = orig_item(grid, item, g);
        for (int i = 0; i < 3; i++) b[i] = was[i];
        return r;
    }
    return item == PIT ? 0 : item;
}
u32 orig_dig(u8 *grid, u32 x, u32 y, u8 *g);
__attribute__((used)) u32 mine_dig(u8 *grid, u32 x, u32 y, u8 *g) {      // 0809D8E8: a cell dug
    u8 *c = cell(grid, x, y); int pit = in() && (c[0] & 15) == PLAIN && c[1] >> 2 == PIT; u32 r = orig_dig(grid, x, y, g);
    if (pit) c[0] = (c[0] & 0xF0) | HOLE;
    return r;
}

// --- the Legendary Sword (sword.py): FoMT's tool 82
enum { SWORD = 82, HAND = 0x1C34, RUCKSACK = 0x1C38, TOOLS = RUCKSACK + 0x24, TOOL_BOX = 0x380, BOXED = 64, KNOWS = 0x1BD8 + 0x2C };    // KNOWS: how well the farmer
static int sword(const u8 *g) {                                          // knows each kind of tool. 0: none well enough (HMDS's: one of them to
    if (M((u8 *)g)->cleared & 16) return 3;                              // the full), 1: it may be the farmer's, 2: but the Rucksack is full (it goes to the
    int knows = 0, room = !g[HAND + 1], box = 0;                         // Tool Box: Seth, 2026-12-29), 3: it is, 4: that is full too
                                                                         // (an empty place: how many are 0, whatever the tool)
    for (int i = 0; i < 6; i++) knows |= *(const u16 *)(g + KNOWS + 4 * i) >= 65500;
    for (u32 i = 0; i < g[TOOLS] && i < 8; i++) room |= !g[TOOLS + 4 + 2 * i + 1];
    for (int i = 0; i < BOXED; i++) box |= !g[TOOL_BOX + 2 * i + 1];
    return !knows ? 0 : room ? 1 : box ? 2 : 4;
}
static void sword_give(u8 *g) {
    if (M(g)->cleared & 16) return;
    if (F(u32 (*)(u8 *, int, u32), 0x0800FEC8)(g + RUCKSACK, SWORD, 1)) {
        if (!g[HAND + 1]) g[HAND] = SWORD, g[HAND + 1] = 1;
        else if (F(u32 (*)(u8 *, int, u32), 0x0800B5A8)(g + TOOL_BOX, SWORD, 1)) return;
    }
    M(g)->cleared |= 16;
}
// 0802FD9A: a tool comes down on what is ahead (farmer +0x3F: how it is swung). Nothing for the sword (as for one FoMT has no use for)
static int sword_out(const u8 *f) { return f[0x3F] == 0 && (*(const u8 *const *)(f + 0x38))[0x5C] == SWORD; }
// but weeds: cut as by the sickle (Seth, 2026-12-30), on the field and on the valley's yellow plots (patches.c's in front of the
// plot lookup, 0801C0F8), and only when they are what is ahead: a crop or the grass is left alone
static int weeds_ahead(const u8 *f) {
    int x = *(const short *)(f + 10), y = *(const short *)(f + 14); u32 way = f[0x20];
    if (way == 0) y += 16; else if (way == 1) y -= 16; else if (way == 2) x -= 16; else x += 16;
    if (x < 0 || y < 0) return 0;
    u16 at[4] = {(*(const u16 *)(f + 4) & 0x3FF) | (x & 63) << 10, (x >> 6 & 0x3FF) | (y & 63) << 10, y >> 6 & 0x3FF, 0};
    struct { const u32 *plot; u16 of[4]; } found;
    if (!F(int (*)(void *, const u16 *, void *), 0x0801C0F8)(*(void *const *)f, at, &found)) return 0;
    return (*found.plot >> 8 & 15) == 8 && (*found.plot >> 2 & 63) == 0x15;
}
__attribute__((used)) int sword_down(const u8 *f) { return sword_out(f) && !weeds_ahead(f); }

// 08025068: the farmer's stamina and weariness change: not by swinging the sword (Seth, 2026-12-29; HMDS's costs as any tool)
void orig_change(u8 *f, int stamina, int worn);
__attribute__((used)) void farmer_change(u8 *f, int stamina, int worn) {
    if (stamina <= 0 && worn >= 0 && (f[0x3C] == 9 || f[0x3C] == 2) && sword_out(f)) return;      // (2: held back, 9: swung)
    orig_change(f, stamina, worn);
}

// --- the scripts' (MINE_FLAG on: mine.py's FLAG)
__attribute__((used)) int mine_get(const u8 *engine, u32 flag) {
    u8 *g = *(u8 *const *)(engine + 0x350); flag -= MINE_FLAG;
    if (flag > 14 || !g) return -1;
    Mine *m = M(g); u32 n = m->mine - 1u;
    switch (flag) {
    case 0: return m->mine;
    case 1: return m->depth;
    case 2: return m->open;
    case 3: if (!m->fall && n < 4) m->fall = fallen(m, 1 + roll(falls[n])); return m->fall;
    case 11: return sword(g);
    case 12: return n < 4 && opened(m);
    case 13: return sword_held(g);
    case 14: return bath(g);
    case 8: return n < 4;
    case 9: { int r = m->note; m->note = 0; return r; }
    case 10:                                                             // Carter finds the next (2: and the farmer has a hammer)
        if (m->open && (m->open > 3 || m->best[m->open - 1] < floors[m->open - 1])) return 0;
        if (m->open == 2 && !(m->cleared & 2)) return 0;                   // the third: the animals of floor 255 beaten too, as in HMDS
        if (g[0x1C34] >> 3 == 3 && g[0x1C35]) return 2;                    // in hand, or in the rucksack
        for (u32 i = 0; i < g[0x1C5C] && i < 8; i++) if (g[0x1C60 + 2 * i] >> 3 == 3 && g[0x1C61 + 2 * i]) return 2;
        return 1;
    }
    return m->best[flag - 4];
}
__attribute__((used)) int mine_set(const u8 *engine, u32 flag, u32 value) {
    u8 *g = *(u8 *const *)(engine + 0x350); flag -= MINE_FLAG;
    if (flag > 14) return 0;
    if (!g) return 1;
    Mine *m = M(g);
    if (flag == 0) { m->mine = value; m->depth = m->fall = m->note = 0; }
    if (flag == 2 && value < 5) m->open = value;
    if (flag == 11 && value) sword_give(g);
    if (flag == 13) rocks_do(engine, g, value);
    if (flag == 14) bath_do(engine, g, value);
    return 1;
}

__asm__(".syntax unified\n.thumb\n.align 2\n"
#define DISPLACED(name, body, to) ".thumb_func\n.global " name "\n" name ":\n" body " ldr r4, =" to " + 1\n bx r4\n.ltorg\n"
        DISPLACED("orig_fill", " push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, sb\n mov r5, r8\n push {r5, r6, r7}\n sub sp, #0x28\n mov sl, r0\n str r1, [sp]\n", "0x0809D178")
        DISPLACED("orig_dig", " push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, sb\n mov r5, r8\n push {r5, r6, r7}\n sub sp, #8\n adds r6, r0, #0\n mov sl, r2\n", "0x0809D8F8")
        ".thumb_func\n.global orig_item\norig_item:\n push {r4, r5, r6, r7, lr}\n mov r7, r8\n push {r7}\n sub sp, #0x10\n ldr r3, =0x0809DA09\n bx r3\n.ltorg\n"
        DISPLACED("orig_change", " push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, sb\n mov r5, r8\n", "0x08025070")
        DISPLACED("orig_at", " push {r4, r5, r6, r7, lr}\n mov r7, sb\n mov r6, r8\n push {r6, r7}\n", "0x0801C1A0")
        // 08025B64, r0 the farmer, r1 the find: the dig site's as the ores (08025CF8 on: r4 where the item's number goes)
        ".thumb_func\n.global mine_give_hook\nmine_give_hook:\n push {r4, r5, r6, lr}\n sub sp, #0x28\n adds r6, r0, #0\n adds r4, r1, #0\n adds r0, r1, #0\n bl mine_article\n adds r1, r0, #0\n beq 1f\n"
        " ldr r5, [r6, #0x14]\n mov r4, sp\n adds r4, #0xf\n adds r0, r4, #0\n ldr r2, =0x08025DF3\n bx r2\n1: adds r1, r4, #0\n ldr r2, =0x08025B6D\n cmp r1, #0x22\n bx r2\n.ltorg\n"
        // 0802FD9A, r7 how the tool is swung, sl the farmer
        ".thumb_func\n.global sword_hook\nsword_hook:\n mov r0, sl\n bl sword_down\n cmp r0, #0\n bne 1f\n ldrb r0, [r7]\n cmp r0, #0xd\n bhi 1f\n ldr r1, =0x0802FDA5\n bx r1\n1: ldr r1, =0x08031C7D\n bx r1\n.ltorg\n"
        // 0802FC3A, r2 the location: r3 whether it is a mine's
        ".thumb_func\n.global mine_ground_hook\nmine_ground_hook:\n adds r0, r2, #0\n bl mine_ground\n adds r3, r0, #0\n ldr r0, =0x0802FC47\n bx r0\n.ltorg\n"
        // 08015E64, r2 the location, r3 0: r8 the next, r6 its level (FoMT's own count)
        ".thumb_func\n.global mine_next_hook\nmine_next_hook:\n adds r0, r2, #0\n bl mine_next\n mov r8, r0\n adds r6, r0, #0\n subs r6, #52\n movs r3, #0\n ldr r0, =0x08015E6D\n bx r0\n"
        // 08017128 and 080D8120, sl the location: on at 08017150 and 080D8148 with r1 the level
        ".thumb_func\n.global mine_placed_hook\nmine_placed_hook:\n mov r0, sl\n bl mine_placed\n adds r1, r0, #0\n ldr r0, =0x08017151\n bx r0\n"
        ".thumb_func\n.global mine_warped_hook\nmine_warped_hook:\n mov r0, sl\n bl mine_placed\n adds r1, r0, #0\n ldr r0, =0x080D8149\n bx r0\n"
        // 0803A8D0, r0 1 in the lake's mine, r4 the level
        ".thumb_func\n.global mine_map_hook\nmine_map_hook:\n push {r0}\n adds r1, r4, #0\n add r2, sp, #4\n bl mine_map\n pop {r1}\n cmp r0, #0\n bge 2f\n adds r0, r1, #0\n cmp r4, #0\n bne 1f\n movs r0, #0x38\n"
        "2: ldr r1, =0x0803AB29\n bx r1\n1: ldr r1, =0x0803A8D9\n bx r1\n"
        // 0803A908, in front of places.s's: r5 the location, r4 the season, r2 the farmhouse's size (the house's map goes by it: r1-r3 kept)
        ".thumb_func\n.global mine_hub_hook\nmine_hub_hook:\n push {r1, r2, r3}\n adds r0, r5, #0\n adds r1, r4, #0\n add r2, sp, #12\n bl mine_hub\n pop {r1, r2, r3}\n cmp r0, #0\n beq 1f\n ldr r1, =0x0803AB29\n bx r1\n1: ldr r0, =" STR(OLD_LOCATION) "\n bx r0\n"
        // 080A6808, r3 the map scene: what is drawn over a map as it is put up (the cells, for the mines')
        ".thumb_func\n.global mine_redraw_hook\nmine_redraw_hook:\n ldr r2, [r3, #4]\n cmp r2, #0x3D\n bhi 1f\n ldr r0, =0x080A6813\n bx r0\n1: push {r2}\n adds r0, r2, #0\n bl mine_floor\n pop {r2}\n cmp r0, #0\n beq 1f\n"
        " ldr r0, =0x080A6AAB\n bx r0\n1: adds r0, r2, #0\n bl mine_site\n cmp r0, #0\n beq 1f\n mov r0, r8\n mov r1, sb\n ldr r1, [r1]\n bl site_draw\n1: ldr r0, =0x080A746F\n bx r0\n.ltorg\n"
        // 080AA540's sixth state, the hole: its cells' script (as 080AA5F0, the stairs')
        ".thumb_func\n.global mine_hole\nmine_hole:\n mov r6, r8\n muls r6, r7, r6\n mov r1, sl\n adds r2, r1, r6\n mov r3, sb\n ldr r0, [r3, #0x2c]\n lsls r2, r2, #2\n adds r2, r2, r0\n adds r5, r7, #1\n"
        " mov r1, r8\n muls r1, r5, r1\n add r1, sl\n lsls r1, r1, #2\n adds r1, r1, r0\n ldr r3, =0x080AA645\n mov ip, r3\n ldr r0, [r1, #4]\n ldr r4, =0xFFFE0003\n ands r0, r4\n ldr r3, =" STR(HOLE_SCRIPT) " << 2\n bx ip\n.ltorg\n"
        // the script flags, in front of the others'
        ".thumb_func\n.global mine_get_hook\nmine_get_hook:\n push {r0, r1, r2, lr}\n bl mine_get\n adds r3, r0, #1\n bne 1f\n pop {r0, r1, r2}\n pop {r3}\n mov lr, r3\n ldr r3, =" STR(OLD_GET) "\n bx r3\n"
        "1: add sp, #12\n pop {r1}\n bx r1\n"
        ".thumb_func\n.global mine_set_hook\nmine_set_hook:\n push {r0, r1, r2, lr}\n bl mine_set\n cmp r0, #0\n bne 1f\n pop {r0, r1, r2}\n pop {r3}\n mov lr, r3\n ldr r3, =" STR(OLD_SET) "\n bx r3\n"
        "1: add sp, #12\n pop {r1}\n bx r1\n.ltorg\n");
