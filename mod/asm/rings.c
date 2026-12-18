// The seven rings and the Farm Degree page of More Friends of Mineral Town (mod/rings.py), part of basement.c.
// STORE: the rings, a bit each in More Friends' order; whether one waits in the mailbox; the contests won.
#define least(a, b) ((a) < (b) ? (a) : (b))
enum { RING_MARK = 1026, WALKER_ASKED = 1030, ALL_RINGS = 7 };
enum { ANNIVERSARY, WALKER, BIRTHDAY, WEDDING, MAILBOX, STARRY, THANKS };
static const u8 ring_mark[4] = { 'R', 'I', 'N', 'G' };

// A script variable (hooks: romance.s); the function takes the game from its script's state
static u32 var(u8 *g, u32 n) {
    u8 *game = g;
    return F(u32 (*)(const u8 *, u32), 0x0804590C)((const u8 *)&game - 0x350, n);
}
static void rings_ready(u8 *g) {                                // a save from before the rings has none
    int ok = 1;
    for (int i = 0; i < 4; i++) if (STORE(g, RING_MARK + i) != ring_mark[i]) { ok = 0; STORE(g, RING_MARK + i) = ring_mark[i]; }
    if (!ok) { for (int i = RINGS; i < RING_MARK; i++) STORE(g, i) = 0; STORE(g, WALKER_ASKED) = STORE(g, RING_NOW) = 0; }
    if (!(STORE(g, RINGS) >> WEDDING & 1)) {                    // the farmer is married
        static const u16 wed[] = { 76, 85, 95, 103, 111, 371 };
        for (int i = 0; i < 6; i++) if (var(g, wed[i]) == 2) STORE(g, RINGS) |= 1 << WEDDING;
    }
}
static void rings_night(u8 *g) {
    rings_ready(g);
    if (!(STORE(g, RINGS) >> MAILBOX & 1) && (rand_() >> 8) % MAIL_CHANCE == 0) STORE(g, RING_MAIL) = 1;
    STORE(g, WALKER_ASKED) = 0;                                 // if the scene was missed, it comes again tomorrow
}
// The steps, where the game looks for 10^4, 10^5... exactly: who walked past ten million before the rings (the scene of
// ten million is over) hears it once more and gets the ring. The count itself is never touched
u32 steps_hook(const u8 *farmer) {
    u8 *g = GAME;
    u32 n = F(u32 (*)(const u8 *), 0x0800E958)(farmer);
    if (n < 10000000 || STORE(g, RINGS) >> WALKER & 1 || STORE(g, WALKER_ASKED)) return n;
    STORE(g, WALKER_ASKED) = 1;                                 // once: the game's own ten million counts too
    return 10000000;
}

// --- pages of the menu: the text's map, what is copied to the screen's memory, icons
typedef struct { u32 w[4]; } Item;
typedef struct { Item *first, *end; u32 unused; Item *room; } Items;
static Item *more(Items *l) {                                   // one more at the end, or 0
    int n = l->end - l->first;
    if (l->end == l->room) {
        Item *m = F(Item *(*)(u32), 0x080D01F8)((n + 8) * sizeof(Item));
        if (!m) return 0;
        for (int i = 0; i < n; i++) m[i] = l->first[i];
        if (l->first) F(void (*)(void *), 0x080D0260)(l->first);
        l->first = m; l->end = m + n; l->room = m + n + 8;
    }
    return l->end++;
}
static void upload(u8 *app, const void *from, u32 to, u32 size) {
    Item *i = more(F(Items *(*)(u8 *), 0x08008910)(app));
    if (i) F(void (*)(Item *, const void *, u32, u32), 0x08008F0C)(i, from, to, size);
}
#define row_of(text, row) (*(u16 **)((text) + 0x18) + (row) * 32)
#define put_tiles F(void (*)(u16 *, u32, u32, u32, u32, u32), 0x0804E9F4)
#define number F(void (*)(u32, u16 *, u32, u32, u32), 0x0804EDB4)

// --- the Farm Degree, in hundredths, as More Friends counts it
#define PEOPLE (g + 0x1CD4)
#define HOUSE (g + 500)
#define COOP (g + 0x410)
#define BARN (g + 0x5F0)
#define FARMER (g + 0x1BD8)
#define BAG (g + 0x1C38)
#define ask(at, ...) ((F(u32 (*)(const u8 *, ...), at)(__VA_ARGS__)))
#define yes(at, ...) (ask(at, __VA_ARGS__) & 0xFF)
static u32 was(u8 *g, u32 n) { return var(g, n) == 2; }
static u32 won(u8 *g, u32 k) { return STORE(g, WINS + k); }

static u32 shipment(u8 *g) {
    u32 s = 0;
    for (u32 i = 0; i < 0x67; i++) if (yes(0x0800B124, g + 0x54, i)) {
        u32 n = ask(0x0800B140, g + 0x54, i); if (n) s += 500 + least(n, 10000);
    }
    return s + 1000 * was(g, 357);
}
static u32 fishing(u8 *g) {
    u32 s = 0;
    for (u32 i = 0; i < 59; i++) {
        u32 n = ask(0x0809CE1C, g + 0x2C80, i);
        if (n) s += i < 53 ? 500 + 10 * ask(0x0809CE24, g + 0x2C80, i) + least(n, 10000) : 1000;
    }
    return s + 1000 * was(g, 364);
}
static u32 animals(u8 *g) {
    const u8 *p = g + 0x1C70;
    u32 s = ask(0x0809B228, p) + ask(0x0809B374, p), n;
    if ((p = (const u8 *)ask(0x08009B00, g + 0x14))) s += ask(0x0809B228, p) + ask(0x0809B374, p);
    n = ask(0x0800CE74, BARN);
    for (u32 i = 0; i < n; i++) if ((p = (const u8 *)ask(0x0800CF10, BARN, i)) || (p = (const u8 *)ask(0x0800CF38, BARN, i))) s += ask(0x0809B228, p);
    n = ask(0x0800C570, COOP);
    for (u32 i = 0; i < n; i++) if ((p = (const u8 *)ask(0x0800C5CC, COOP, i))) s += ask(0x0809B228, p);
    return 10 * s + 1000 * (won(g, 0) + won(g, 1) + won(g, 2) + won(g, 3) + won(g, 4));
}
static u32 people(u8 *g) {
    int s = 0, love = 0;
    for (u32 i = 1; i <= 0x2A; i++) {
        const u8 *p;
        if ((i != 0x23 || g[0x1CD4 + 3] & 2) && (p = (const u8 *)ask(0x080A06B0, PEOPLE, i))) s += ((int)yes(0x0809E33C, p) - 50) * 10;
        if (i > 0x23 && (p = (const u8 *)ask(0x080A0930, PEOPLE, i))) for (u32 k = 0; k < 3; k++) s += 10 * yes(0x0809E66C, p, k);
        if ((p = (const u8 *)ask(0x080A01F8, PEOPLE, i))) { int n = ask(0x0809E498, p) & 0xFFFF; if (n > love) love = n; }
    }
    s += love;
    return s < 0 ? 0 : s;
}
static u32 cooking(u8 *g) {
    u32 s = 500 * ask(0x0809AA28, g + 0x2214) + 1000 * won(g, 5) + 1000 * var(g, 508);
    for (u32 n = 467; n <= 481; n++) s += 1000 * var(g, n);
    return s;
}
static u32 building(u8 *g) {
    static const u32 parts[] = { 0x0800BFAC, 0x0800BFB4, 0x0800BFCC, 0x0800BF8C, 0x0800BF94, 0x0800BFD4, 0x0800BFDC, 0x0800BFE4, 0x0800BFEC, 0x0800BFF4, 0x0800BFFC, 0x0800C004, 0x0800C00C };
    u32 s = 5000 * (ask(0x0800BF14, HOUSE) + ask(0x0800C560, COOP) + ask(0x0800CE64, BARN) + yes(0x0800BF84, HOUSE) + yes(0x0800BF9C, HOUSE) + yes(0x0800BFBC, HOUSE));
    for (u32 i = 0; i < 13; i++) s += 3000 * yes(parts[i], HOUSE);
    if (ask(0x0800BF1C, HOUSE)) s += 3000;
    if (ask(0x0800BF34, HOUSE)) s += 3000;
    if (ask(0x0800BF50, HOUSE)) s += 2000;
    return s + 4000 * (yes(0x0800C5C4, COOP) + yes(0x0800CF00, BARN) + yes(0x0800CF08, BARN)) + 2000 * (yes(0x08010E48, g) + yes(0x08010E50, g) + yes(0x08010E58, g));
}
static u32 tools(u8 *g) {
    u32 s = 0, n = ask(0x0800F5F8, BAG), skill = 0; const u8 *p;
    for (u32 i = 0; i < n; i++) {
        s += !yes(0x0800F06C, (const u8 *)ask(0x0800F5FC, BAG, i));
        s += !yes(0x0800DC34, (const u8 *)ask(0x0800F868, BAG, i));
    }
    s += !yes(0x0800DC34, FARMER + 0x5C);
    for (u32 i = 0; i < 64; i++) s += !yes(0x0800DC34, (const u8 *)ask(0x0800B408, g + 0x380, i));
    if ((p = (const u8 *)ask(0x0800BF1C, HOUSE))) for (u32 i = 0; i < 64; i++) s += !yes(0x0800DEDC, (const u8 *)ask(0x0800B684, p, i));
    if ((p = (const u8 *)ask(0x0800BF34, HOUSE))) for (u32 i = 0; i < 64; i++) s += !yes(0x0800E07C, (const u8 *)ask(0x0800B908, p, i));
    for (u32 i = 0; i < 6; i++) skill += ask(0x0800EF68, (const u8 *)ask(0x0800E548, FARMER, i));
    return 100 * s + 3000 * !!yes(0x0800E934, FARMER) + 2000 * ask(0x0800F5D8, BAG) + skill / 5;
}
static u32 letters(u8 *g) { return 1100 * ask(0x0800BD6C, g + 0x400); }
static u32 events(u8 *g) {
    u32 s = 0;
    for (const u16 *p = EVENT_SETS; *p != 0xFFFF; p++) {         // any of a set
        u32 any = 0;
        for (; *p; p++) any |= was(g, *p);
        s += 5000 * any;
    }
    for (const u16 *p = EVENTS; *p; p += 2) for (u32 n = p[0]; n <= p[1]; n++) s += 500 * was(g, n);
    for (const u16 *p = MEMORIES; *p; p += 2) for (u32 n = p[0]; n <= p[1]; n++) s += 100 * !!var(g, n);
    return s + 100 * (STORE(g, RINGS) >> ALL_RINGS & 1);
}
static u32 hero(u8 *g) {
    u32 days = (g[16] >> 3) * 7 + (g[16] & 7), s = 100 * least(days, 200) + 1000 * ask(0x0800E530, FARMER), steps = ask(0x0800E958, FARMER);
    if (yes(0x0800E53C, FARMER)) s += 5000;
    for (u32 k = 0; k < 7; k++) s += 3000 * (STORE(g, RINGS) >> k & 1);
    return s + least(steps, 10000) + ask(0x0800E988, FARMER) + 100 * ask(0x0800E97C, FARMER);
}

typedef struct { const char *name; u32 (*points)(u8 *); u32 tiles, colours; } Degree;
static const Degree degrees[] = { { "Shipment", shipment, 0x0867648C, 0x086626C0 }, { "Fishing", fishing, 0x0866E4EC, 0x08677BB0 }, { "Animals", animals, 0x08751B4C, 0x08751BCC },
    { "People", people, 0x0875240C, 0x0875248C }, { "Cooking", cooking, 0x0866D6EC, 0x08677710 }, { "Building", building, 0x0867056C, 0x085298D4 },
    { "Tools", tools, 0x086735AC, 0x08678FB0 }, { "Letters", letters, 0x0866FD6C, 0x086780B0 }, { "Events", events, RING_ART, RING_ART + 0x80 },
    { 0, hero, 0, 0 }, { "Rings", 0, 1, 0 }, { "Total", 0, 0, 0 } };
enum { PAGE = 0x427C, TILES = 0x180, LINES = sizeof degrees / sizeof *degrees };

static u32 tiles_of(u8 *page, const char *s, u32 *used) {       // a word's picture: its first tile
    u32 w = 0, at = *used;
    while (s[w]) w++;
    u8 *buf = page + PAGE + 32 * at;
    F(void (*)(u32, u8 *, u32), 0x0804E7A0)(w | 2 << 16, buf, 0);
    F(void (*)(u32, u8 *, u32, u32, const char *), 0x0804E8F0)(w | 2 << 16, buf, 0, 0, s);
    upload(*(u8 **)page, buf, 0x06000000 + 32 * (TILES + at), 64 * w);
    *used = at + 2 * w;
    return TILES + at;
}
static void *degree_page(u8 *menu) {
    u8 *g = *(u8 **)(menu + 0x120), *page = F(u8 *(*)(u32), 0x080005D4)(PAGE + 32 * 170);
    u32 used = 0, total = 0, is_girl = g[0x21B3] >> 6 == 1, rows = 4 + 3 * LINES;
    if (!page) return 0;
    rings_ready(g);
    F(void (*)(u8 *, u8 *, u8 *, u32, const char *), 0x08070C24)(page, menu, g, rows, "Farm Degree");
    *(u32 *)(page + 0x5B4) = 0x080E7AFC;
    u8 *text = *(u8 **)(page + 4);
    u32 pts = tiles_of(page, "Pts", &used);
    for (u32 i = 0; i < LINES; i++) {
        const Degree *d = &degrees[i];
        const char *name = d->name ? d->name : is_girl ? "Heroine" : "Hero";
        u32 n = total, w = 0, row = 4 + 3 * i, tiles = d->tiles, colours = d->colours;
        while (name[w]) w++;
        if (d->points) { n = d->points(g) / 100; if (n > 1000) n = 1000; total += n; }
        if (d->tiles == 1) {                                    // the rings the farmer has, in a row
            put_tiles(row_of(text, row) + 4, tiles_of(page, name, &used), w, 2, 0, 32);
            for (u32 k = 0, x = 11; k < 7; k++) if (STORE(g, RINGS) >> k & 1) {  // as the background, in its free colours 5-11
                const u8 *art = (const u8 *)RING_ART + 0xA0 * k;
                upload(*(u8 **)page, art, 0x06000000 + 32 * (TILES + used), 0x80);
                upload(*(u8 **)page, art + 0x80, 0x05000000 + 32 * (5 + k), 0x20);
                put_tiles(row_of(text, row) + x, TILES + used, 2, 2, 5 + k, 32); used += 4; x += 2;
            }
            continue;
        }
        if (!d->name) { tiles = is_girl ? GIRL_HEAD : 0x087518CC; colours = tiles + 0x80; }
        put_tiles(row_of(text, row) + 4, tiles_of(page, name, &used), w, 2, 0, 32);
        number(n, row_of(text, row) + 23, 0x120, 0, 32);
        put_tiles(row_of(text, row) + 24, pts, 3, 2, 0, 32);
        if (tiles) F(void (*)(u8 *, u32, u32, u32, u32), 0x08075334)(page, 16, 8 * row, tiles, colours);
    }
    F(void (*)(u8 *, u32), 0x08075E24)(text, rows * 8);
    return page;
}
// The Memo opens a page: 0-2 are the game's
void memo_show(u8 *menu, u32 page) {
    if (page != 3) { F(void (*)(u8 *, u32), 0x0807549C)(menu, page); return; }
    void *p = degree_page(menu);
    F(void (*)(u8 *, void **), 0x08076B94)(menu, &p);
}
// ... and its first: the Farm Degree comes before the others
void memo_start(u8 *menu, u32 page) {
    struct { u32 count; struct { u32 page; short scroll, _; } at[10]; } *l = (void *)(menu + 0x124);
    for (u32 i = l->count; i > 0; i--) l->at[i] = l->at[i - 1];
    l->at[0].page = 3; l->at[0].scroll = 0; l->count++;
    memo_show(menu, 3);
}
