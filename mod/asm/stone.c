// The stone shed (mod/stone.py), part of basement.c: stones are counted like lumber, up to 999, in the spare bytes of the field.
// They come out as Fine Stones (article 40, an unused one). On the field that is a piece of fence: the field's small stone
// (type 0x16) whose age, which only crops use, is 31. It is never golden lumber (0x1A), the one thing that upsets the town.
enum { STONE_MARK = 1004, STONES = 1008, TYPE_STONE = 0x16, AS_FENCE = 31, STONES_ARTICLE = 49, FINE_STONE = 40 };
static const u8 stone_mark[4] = { 'S', 'T', 'O', 'N' };
#define FENCE_BITS (TYPE_STONE << 2 | 8 << 8 | AS_FENCE << 12)
#define KIND(p) ((p) >> 2 & 63)

static void stones_ready(u8 *g) {                               // a save from before the shed has none
    int ok = 1;
    for (int i = 0; i < 4; i++) if (STORE(g, STONE_MARK + i) != stone_mark[i]) { ok = 0; STORE(g, STONE_MARK + i) = stone_mark[i]; }
    if (!ok) STORE(g, STONES) = STORE(g, STONES + 1) = 0;
}
static u32 stones(u8 *g) { stones_ready(g); return STORE(g, STONES) | STORE(g, STONES + 1) << 8; }
static void set_stones(u8 *g, int n) {
    n = n < 0 ? 0 : n > 999 ? 999 : n;
    STORE(g, STONES) = n; STORE(g, STONES + 1) = n >> 8;
}
static void add_stones(int n) { u8 *g = GAME; set_stones(g, stones(g) + n); }

// A new game's farm: the spare bytes still hold whatever was in memory, such as the last game's
__attribute__((naked, used)) static void *original_farm(u8 *farm, const char *name) {
    __asm__("push {r4, r5, r6, r7, lr}\nmovs r6, r0\nmovs r5, r1\nmovs r0, r5\nldr r3, =0x08009A51\nbx r3\n.pool");
}
void *new_farm_hook(u8 *farm, const char *name) {
    u8 *g = farm - 0x14;
    void *r = original_farm(farm, name);
    for (int i = 0; i < TOTAL; i++) STORE(g, i) = 0;
    return r;
}

// --- the field
static void put_plot(u32 *p, u32 kind, u32 stage) {
    u32 v = (*p & ~0xFFCu) | kind << 2 | stage << 8;
    if (kind == TYPE_STONE) v &= ~(31u << 12);
    *p = v; v = (v & ~(7u << 17)) | F(u32 (*)(const u32 *), 0x0800A014)(p) << 17;
    if (stage == 8 && SOIL(v) != 3) v &= ~3u;
    *p = v;
}
void put_hook(u32 *p, u32 kind, u32 stage) { put_plot(p, kind, stage); }
int can_place_hook(const u32 *p, const u8 *article) {
    u32 a = *article;
    return (*p >> 8 & 15) == 0 && (a == FINE_STONE || a == STONES_ARTICLE || a == 50 || a == 89 || a == 90);
}
void place_hook(u32 *p, const u8 *article) {
    u32 a = *article;
    if (!can_place_hook(p, article)) return;
    put_plot(p, a == STONES_ARTICLE || a == FINE_STONE ? TYPE_STONE : a == 50 ? 0x17 : a == 89 ? 0x18 : 0x1A, 8);
    if (a == FINE_STONE) *p |= AS_FENCE << 12;
}
__attribute__((naked, used)) static void *original_pick(void *item, u32 *p) {
    __asm__("push {r4, r5, lr}\nsub sp, #8\nmovs r5, r0\nmovs r3, r1\nldr r2, =0x0800A4AD\nbx r2\n.pool");
}
void *pick_hook(void *item, u32 *p) {
    int fence = (*p & 0x1FFFC) == FENCE_BITS;
    original_pick(item, p);
    if (fence) { *p &= ~(31u << 12); F(void (*)(void *, u32), 0x0800F040)(item, FINE_STONE); }
    return item;
}
u32 as_stone(const u8 *article) { return *article == FINE_STONE ? STONES_ARTICLE : *article; }
// Off the field the game never lets go of Stones (49). Now they drop and are gone, like branches; building material is kept
u32 kept_in_hand(const u8 *article) { u32 a = *article; return a == FINE_STONE || a == 89 || a == 90 ? STONES_ARTICLE : 0; }
// What scripts are told is in the farmer's hands: Fine Stone counts as Stones, so nobody likes it as a gift, it is not
// shipped, and the shed takes both
__attribute__((naked)) void article_hook(void) {
    __asm__("cmp r0, #40\nbne 1f\nmovs r0, #49\n1: movs r4, r0\nmovs r2, r5\nadds r2, #36\nmovs r3, #218\nldr r1, =0x08041479\nbx r1\n.pool");
}
// A storm does not drop its stumps and boulders on the fence. (On a full field it gives up by itself.)
int storm_hook(const u32 *p) { return (*p & 0x1FFFC) == FENCE_BITS || F(u8 (*)(const u32 *), 0x0800A78C)(p); }
__attribute__((naked, used)) static u32 original_hammer(u32 *p, int power) {
    __asm__("push {r4, lr}\nmovs r3, r0\nmovs r2, r1\nldr r1, [r3]\nldr r0, =0x0800A241\nbx r0\n.pool");
}
u32 hammer_hook(u32 *p, int power) {
    u32 kind = KIND(*p), r = original_hammer(p, power);
    if (r == 3) add_stones(STONE);
    if (r == 7 && kind == 0x1F) add_stones(BOULDER);            // each has four plots, hit together
    if (r == 8 && kind == 0x23) add_stones(BIG_BOULDER);
    return r;
}
__attribute__((naked, used)) static u32 original_mine(void *floor, u32 x, u32 y, void *g) {
    __asm__("push {r4, r5, r6, lr}\nmovs r5, r0\nmovs r6, #0\nlsls r1, r1, #1\nlsls r0, r2, #3\nsubs r0, r0, r2\nlsls r0, r0, #3\nadds r1, r1, r0\nldr r4, =0x0809D9C5\nbx r4\n.pool");
}
// The hammer on a mine's floor; 4: there is a rock, which breaks
u32 mine_hook(void *floor, u32 x, u32 y, void *g) {
    if (F(u32 (*)(void *, u32, u32), 0x0809D8D4)(floor, x, y) == 4) add_stones(STONE);
    return original_mine(floor, x, y, g);
}
__attribute__((used)) static u32 rock(u32 kind) {               // on the mountain and the beach
    add_stones(kind == 0x13 ? BOULDER : BIG_BOULDER); return kind == 0x13 ? 6 : 9;
}
__attribute__((naked)) void rock_hook(void) { __asm__("bl rock\nmov r1, r8\nstr r0, [r1, #4]\nldr r1, =0x0801759D\nbx r1\n.pool"); }
static const u16 fence_picture[12] = { 0x93FF, 0x93FF, FENCE_TILES, 0xA3FF, 0xA3FF, FENCE_TILES };
__attribute__((used)) static const u16 *const fence_at = fence_picture;
__attribute__((naked)) void picture_hook(void) {
    __asm__("push {r4, r5, r6, r7, lr}\nldr r3, [r0]\nldr r4, =0x1FFFC\nands r3, r4\nldr r4, =%c0\ncmp r3, r4\nbne 1f\nldr r0, =fence_at\nldr r0, [r0]\npop {r4, r5, r6, r7}\npop {r1}\nbx r1\n"
            "1: movs r5, r0\nmovs r7, r1\nmovs r6, r2\nldr r3, =0x0800AF65\nbx r3\n.pool" :: "i"(FENCE_BITS));
}

// --- Gotz: what a project can be paid with. 1 lumber, 2 stones (half as many), 3 either, 0 neither
static u32 in_stones(u32 lumber) { return (lumber + 1) / 2; }
static u32 pay_with(u8 *g, u32 lumber) {
    return ((*(u16 *)(g + 0x24) & 0x3FF) >= lumber) | (lumber && stones(g) >= in_stones(lumber)) << 1;
}
const char *pay_question(u8 *g, u32 lumber) {
    static const char *const ask[4] = { 0, (const char *)0x080FF968,
        "You're short on Lumber, but\r\nFine Stone will do, and only\r\nhalf as much. 3 days' work.\x05",
        "It'll take 3 days. Lumber or\r\nFine Stone? I'd need half as\r\nmany pieces of Fine Stone.\x05" };
    return ask[pay_with(g, lumber)];
}
// 0: the game's own menu is right
int pay_menu(u8 *g, u32 lumber, void *menu, const char *no) {
    static const char lumber_[] = "Use Lumber", stone_[] = "Use Fine Stone";
    u32 how = pay_with(g, lumber);
    if (how < 2) return 0;
    F(void (*)(void *, const char *, const char *, const char *, int, int, int, int), 0x08050E0C)(menu, how == 3 ? lumber_ : stone_, how == 3 ? stone_ : no, how == 3 ? no : 0, 0, 0, 0, 0);
    return 1;
}
enum { PAY = 1010 };                                            // STORE: 1 = with stones, from the menu to the payment
// the answer as the game knows it: 1 yes, 2 no
int pay_answer(u8 *g, u32 lumber, int answer) {
    u32 how = pay_with(g, lumber);
    STORE(g, PAY) = how == 3 ? answer == 2 : how == 2;
    return how == 3 && answer > 1 ? answer - 1 : answer;
}
void pay(u8 *g, u32 lumber) {
    if (STORE(g, PAY)) { set_stones(g, stones(g) - in_stones(lumber)); STORE(g, PAY) = 0; }
    else F(void (*)(u8 *, u32), 0x08009BAC)(g + 0x14, lumber);
}

// --- the earnings' first page: Fine Stone in the free place above the lumber, right of the sheep
typedef struct { short y, unused; u32 x; const void *tiles, *colours; } Icon;
typedef struct { Icon *first, *end; u32 unused; Icon *room; } Icons;
__attribute__((used)) static void fine_line(u8 *page, u8 *text, u32 last_row) {
    Icons *l = (Icons *)(page + 0x594);
    int n = l->end - l->first, at = n;
    u32 row = last_row / 64 - 3;
    if (l->end == l->room) {
        Icon *more = F(Icon *(*)(u32), 0x080D01F8)((n + 4) * sizeof(Icon));
        if (!more) return;
        for (int i = 0; i < n; i++) more[i] = l->first[i];
        if (l->first) F(void (*)(void *), 0x080D0260)(l->first);
        l->first = more; l->end = more + n; l->room = more + n + 4;
    }
    // the icons are in order from top to bottom: the game stops at the first one below the screen
    for (; at > 0 && l->first[at - 1].y > (int)row * 8; at--) l->first[at] = l->first[at - 1];
    l->first[at] = (Icon){ row * 8, 0, 0x94, (const void *)FINE_PICTURE, (const void *)(FINE_PICTURE + 128) };
    l->end++;
    F(void (*)(u32, u8 *, u32, u32, u32), 0x0804EDB4)(stones(GAME), *(u8 **)(text + 0x18) + row * 64 + 0x32, 0x120, 0, 32);
}
// in place of the page's last call (text, height); the page is at sp + 0x1C4, r5 = the lumber's row * 64
__attribute__((naked)) void earnings_hook(void) {
    __asm__("ldr r3, [sp, #0x1C4]\npush {r0, r1, r4, lr}\nmovs r1, r0\nmovs r0, r3\nmovs r2, r5\nbl fine_line\npop {r0, r1, r4}\npop {r3}\nmov lr, r3\nldr r3, =0x08075E25\nbx r3\n.pool");
}
