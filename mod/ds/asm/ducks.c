// Ducks (Seth, 2026-12-26; mod/ds/ducks.py): a duck is one of the coop's chickens whose spot is marked in the save's tail
// (savetail.py), so FoMT's own engine feeds, ages, heals, sells and saves it. What differs is here: its pictures, its eggs
// (foods after FoMT's 171, with what is made of them), the ducklings its eggs hatch, and buying one (a script's flags).
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed char s8;
#define F(type, at) ((type)((at) | 1))
#define NOW_GAME (*(u8 *volatile *)0x03000CE0)
#define COOP(g) ((g) + 0x410)
#define STR_(x) #x
#define STR(x) STR_(x)
enum { SPOTS = 8, HENS = 0x18 + 4, HEN = 48, EGGS = 0x198, HATCHERS = 0x1D8, NOWHERE = 0x234, IN_COOP = 0x11 };

typedef struct { u8 ducks, eggs, hatching, held, taken, bought, rest, entered, result, asked; } Ducks; // bits by spot (rest: it laid this morning); bits by incubator; the item a
#define D(g) ((Ducks *)((g) + DUCKS_AT))                                       // script last asked about, the egg last picked up, 1 + a new duck's spot; the festival's (below)

static u32 capacity(const u8 *coop) { return F(u32 (*)(const u8 *), 0x0800C570)(coop); }
static u8 *hen(u8 *coop, u32 i) { return F(u8 *(*)(u8 *, u32), 0x0800C894)(coop, i); }
static u32 stage(const u8 *hen_) { return F(u32 (*)(const u8 *), 0x0809BCAC)(hen_); }
static int in_coop(const u8 *coop) { u8 *g = NOW_GAME; return g && coop == COOP(g); }

static int is_duck(const u8 *hen_) {
    u8 *g = NOW_GAME;
    if (!g) return 0;
    u32 o = hen_ - (COOP(g) + HENS);
    return o < SPOTS * HEN && D(g)->ducks >> o / HEN & 1;
}

// --- its pictures (people.py's animations): FoMT's five things a hen does, by age
u32 duck_anim(u8 *entity, u32 doing) {                                         // 08022980
    static const u16 duckling[5] = { 0, 4, 0, 0, 0 }, duck[5] = { 8, 12, 16, 24, 20 };
    const u8 *h = *(u8 **)(entity + 0x34); u32 s = stage(h);
    if (is_duck(h)) return DUCK_ANIM + (s ? duck : duckling)[doing];
    return ((const u16 *)0x080F0A68)[5 * s + doing];
}
__attribute__((used)) static void duck_carried(u8 *e, u8 *item) {              // 0802A714: the hen over the farmer's head
    const u8 *h = hen(COOP(NOW_GAME), F(u32 (*)(u8 *), 0x0800F344)(item)); u32 s = stage(h);
    u32 anim = is_duck(h) ? DUCK_ANIM + (s ? 26 : 2) : s ? 0x734 : 0x73D;
    void **scene = **(void ****)e;
    void *sprites = (*(void *(**)(void *))((u8 *)*scene + 0x68))(scene);
    F(void (*)(void *, void *, u32), 0x0805E850)(e + 0xB4, sprites, anim);
    e[0xC8] = 1; e[0xCA] = 0; e[0xCB] = 1;
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global duck_carried_hook\nduck_carried_hook:\n"
        " movs r0, r5\n movs r1, r4\n bl duck_carried\n ldr r3, =0x0802A7CB\n bx r3\n.ltorg\n");
void duck_sound(u8 *entity, u32 sound) {                                       // eating (08022A6A, 08022B20): a grown hen's is 166
    if (sound == 166 && is_duck(*(u8 **)(entity + 0x34))) sound = QUACK;
    F(void (*)(u8 *, u32), 0x080200C4)(entity, sound);
}
__attribute__((used)) static u32 held_sound(u32 sound, const u8 *hen_) {       // set down, the day's first time (0802F7E2): a grown hen's is 204
    return sound == 204 && is_duck(hen_) ? QUACK : sound;
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global duck_held_sound_hook\nduck_held_sound_hook:\n"       // (FoMT jumps on within the function by a bl)
        " push {r0}\n movs r0, r1\n ldr r1, [sp, #0xFC]\n bl held_sound\n movs r1, r0\n pop {r0}\n ldr r3, =0x08031D75\n bx r3\n.ltorg\n");

// --- the spots: a hen put in one is a hen until said otherwise
#define OLD(name, first, back) __asm__(".syntax unified\n.thumb\n.thumb_func\n.global " #name "\n" #name ":\n" first "\n ldr r3, =" #back "\n bx r3\n.ltorg\n");
int old_insert(u8 *coop, const u8 *new_);
OLD(old_insert, " push {r4, r5, r6, lr}\n adds r5, r0, #0\n adds r6, r1, #0\n movs r1, #0", 0x0800C8C5)
int duck_insert(u8 *coop, const u8 *new_) {                                    // 0800C8BC
    int i = old_insert(coop, new_);
    if (i >= 0 && in_coop(coop)) { D(NOW_GAME)->ducks &= ~(1 << i); D(NOW_GAME)->rest &= ~(1 << i); }
    return i;
}

// --- the Duck Festival (duck_festival.py): the duck Popuri took along, 1 + its spot, away from the coop as FoMT's hen is on
// the way to the Chicken Festival; how it did (1-4, 5: judged without one of the farmer's). Both gone once its days are
enum { EVE = 24 - 1, DAY = 25 - 1 };                                           // of spring (duck_festival.py's too)
static u32 date(const u8 *g) { return g[0x11] & 0x7F; }                        // season | day - 1 << 2
static void festival_over(u8 *g) {
    Ducks *d = D(g);
    if (!(d->entered | d->result | d->asked) || date(g) == EVE << 2 || date(g) == DAY << 2) return;
    if (d->entered) COOP(g)[2] &= ~0x10;                                       // it is back (0800CBC0)
    d->entered = d->result = d->asked = 0;
}
static u32 affection(const u8 *hen_) { return F(u32 (*)(const u8 *), 0x0809B228)(hen_); }
static u32 place(u8 *g) {                                                      // first from what FoMT's own contests ask of a winner
    if (!D(g)->entered) return 5;
    u32 love = affection(hen(COOP(g), D(g)->entered - 1));
    return love >= 200 ? 1 : love >= 160 ? 2 : love >= 100 ? 3 : 4;
}
static void judged(u8 *g, u32 result) {
    D(g)->result = result;
    if (!D(g)->entered || result - 1 > 3) return;
    static const u8 gain[4] = { 25, 12, 6, 3 };                                // HMDS's 100, 50, 25, 10 of its 1000
    u8 *h = hen(COOP(g), D(g)->entered - 1); u32 love = affection(h) + gain[result - 1];
    if (result == 1) F(void (*)(u8 *), 0x0809B26C)(h);                         // a champion: with the love for it, golden eggs
    u32 *w = (u32 *)(h + 0x18); *w = (*w & ~(0xFFu << 13)) | (love > 255 ? 255 : love) << 13;
}

// --- FoMT's picker of an animal for a festival, while Popuri asks for a duck (the Chicken Festival's visit is on another day):
// her face (to her own husband Rick's, as FoMT has it) and words, ducks only; the rest of it as FoMT's. pick: its job, box: its
// talk box, state: that box's (3: ready for the next text)
enum { PICK_BOX = 0x134, PICK_KIND = 0x138, PICK_ROW = 0x40AC, PICK_SPOT = 0x406C, PICK_STATE = 0x4174 };
static int picking(const u8 *pick) { const u8 *g = NOW_GAME; return g && date(g) == EVE << 2 && !*(const u32 *)(pick + 0x10); }
static int pick_says(u8 *pick, const char *text, u32 next) {
    F(void (*)(u8 *, const char *), 0x08050D8C)(pick + PICK_BOX, text); *(u32 *)(pick + PICK_STATE) = next; return 1;
}
static void pick_face(u8 *pick) {
    F(void (*)(u8 *, u32), 0x08050E50)(pick + PICK_BOX, F(u32 (*)(const u8 *), 0x080A0490)(NOW_GAME + 0x1CD4) == 3 ? 0 : 7);
}
__attribute__((used)) static int pick_leaves(u8 *pick) { if (picking(pick)) pick_face(pick); return 0; }     // 0806CB98: "So you don't want to enter?"
__attribute__((used)) static int pick_asks(u8 *pick, u32 state) {              // 0806C8B0; 1: done with
    if (!picking(pick)) return 0;
    u8 *g = NOW_GAME; u32 kind = *(u32 *)(pick + PICK_KIND);                   // 1: a grown one, 2: a young one, 3: sick
    pick_face(pick);
    if (state != 3 || kind - 1 > 2) return 0;
    if (!is_duck(hen(COOP(g), *(u32 *)(pick + PICK_SPOT + 4 * *(u32 *)(pick + PICK_ROW)))))
        return pick_says(pick, "That's a chicken!\r\nPlease choose a duck.\x05", 2);
    if (kind == 2) return pick_says(pick, "Only an adult duck can\r\nparticipate. Choose another.\x05", 2);
    if (kind == 3) return pick_says(pick, "Sick ducks can't\r\nparticipate. Choose another.\x05", 2);
    F(void (*)(u8 *, const char *, const char *, const char *, u32, u32, u32), 0x08050E30)(pick + PICK_BOX, "Is this duck OK?",
        (const char *)0x080FB9DC, (const char *)0x080FB9E0, 0, 0, 0);          // FoMT's "Yes", "No"
    *(u32 *)(pick + PICK_STATE) = 3; return 1;
}
__attribute__((used)) static int pick_answered(u8 *pick, u32 state) {          // 0806CAA4
    if (state != 3 || !picking(pick)) return 0;
    u32 answer = F(u32 (*)(const u8 *), 0x08050DF0)(pick + PICK_BOX);
    if (answer == 1) return pick_says(pick, "Okay, I'll take her with me.\r\nCome tomorrow for sure.\x05", 8);
    if (answer == 2) return pick_says(pick, "In that case, select a\r\nduck to compete.\x05", 6);
    return 0;
}
#define PICK(name, back) __asm__(".syntax unified\n.thumb\n.thumb_func\n.global " #name "_hook\n" #name "_hook:\n" \
        " movs r0, r7\n mov r1, r8\n bl " #name "\n cmp r0, #0\n bne 1f\n ldr r3, =" #back "\n bx r3\n1: ldr r3, =0x0806CDEB\n bx r3\n.ltorg\n");
PICK(pick_asks, 0x0806C8B1)                                                  // (three of its jump table's ways: r7 its job, r8 the box's state)
PICK(pick_answered, 0x0806CAA5)
PICK(pick_leaves, 0x0806CB99)

// --- the eggs: each morning's as its hen; the one picked up; the one put in an incubator
void old_day(u8 *coop);
OLD(old_day, " push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, sb\n mov r5, r8", 0x0800C9F5)
void duck_day(u8 *coop) {                                                      // 0800C9EC; a duck lays every other day (Seth, 2026-12-27)
    if (!in_coop(coop)) { old_day(coop); return; }
    festival_over(NOW_GAME);
    u16 was[SPOTS][4]; u16 (*egg)[4] = (u16 (*)[4])(coop + EGGS);
    for (u32 i = 0; i < SPOTS; i++) for (u32 k = 0; k < 4; k++) was[i][k] = egg[i][k];
    old_day(coop);
    Ducks *d = D(NOW_GAME);
    for (u32 i = 0; i < capacity(coop); i++) {
        const u8 *h = hen(coop, i); u32 bit = 1 << i, duck = d->ducks & bit;
        u32 laid = h && F(u8 (*)(const u8 *), 0x0809BCC0)(h);
        if (laid && duck && d->rest & bit) {                                   // it did yesterday: what lay there stays
            for (u32 k = 0; k < 4; k++) egg[i][k] = was[i][k];
            laid = 0;
        } else if (laid) d->eggs = (d->eggs & ~bit) | duck;
        d->rest = (d->rest & ~bit) | (laid && duck ? bit : 0);
    }
}
void duck_egg_gone(u8 *coop, u32 i) {                                          // 0800C9B8, all of it
    if (i >= capacity(coop)) return;
    u16 *at = (u16 *)(coop + EGGS + 8 * i); *at = (*at & ~0x3FF) | NOWHERE;
    if (!in_coop(coop)) return;
    Ducks *d = D(NOW_GAME); d->taken = d->eggs >> i & 1; d->eggs &= ~(1 << i);
}
void duck_egg_food(u8 *food, u32 id) {                                         // the food made of it, right after (two places)
    u8 *g = NOW_GAME;
    if (g && D(g)->taken) { D(g)->taken = 0; id = id - 18 < 3 ? DUCK_GOLD + id - 18 : DUCK_EGG + (id - 15 < 2 ? id - 15 : 2); }
    F(void (*)(u8 *, u32), 0x0800DCA8)(food, id);
}
static u32 as_hens(u32 id) {
    static const u8 hens[] = { DUCK_AS_HENS }; id -= DUCK_EGG;                 // (ducks.py's HENS)
    return id < sizeof hens ? hens[id] : id + DUCK_EGG;
}
static int is_egg(u32 id) { return id - DUCK_EGG < 3 || id - DUCK_GOLD < 3; }
u32 duck_food_asked(const u8 *food) {                                          // what a script is told is in hand: a hen's egg
    u8 *g = NOW_GAME; if (g) D(g)->held = is_egg(*food);
    return as_hens(*food);
}
u32 duck_food_plain(const u8 *food) { return as_hens(*food); }                 // the hot spring
void duck_spa(u8 *food, u32 id) {                                              // 0801EF48: boiled there; the egg is in the word two before
    F(void (*)(u8 *, u32), 0x0800DCA8)(food, is_egg(food[-8]) ? DUCK_SPA : id);
}
u8 *old_product(u8 *product, u32 food);
OLD(old_product, " push {r4, lr}\n sub sp, #4\n adds r4, r0, #0\n str r1, [sp]", 0x0800E105)
u8 *duck_product(u8 *product, u32 food) {                                      // shipped, as the hen's, but marked: twice its price
    u32 id = food & 0xFF, hens = as_hens(id);
    old_product(product, (food & ~0xFF) | hens);
    if (hens != id && *product < 103) *product |= 0x80;
    return product;
}
u32 duck_price(const u8 *product) {                                            // 0800E198, all of it (0800E194 gives the number without the mark)
    u32 id = *product & 0x7F, price = id < 103 ? *(const u16 *)(0x080F0348 + 4 * id) & 0x7FFF : 0;
    return *product & 0x80 ? 2 * price : price;
}

void duck_incubate(u8 *coop, u32 i) {                                          // 0800C994, all of it
    if (i >= F(u32 (*)(const u8 *), 0x0800C660)(coop)) return;
    F(void (*)(u8 *), 0x0800CD78)(coop + HATCHERS + 4 * i);
    if (!in_coop(coop)) return;
    Ducks *d = D(NOW_GAME); d->hatching = (d->hatching & ~(1 << i)) | (d->held ? 1 << i : 0); d->held = 0;
}
int old_hatch(u8 *coop, u32 i);
OLD(old_hatch, " push {r4, r5, r6, r7, lr}\n mov r7, sb\n mov r6, r8\n push {r6, r7}", 0x0800CBD5)
int duck_hatch(u8 *coop, u32 i) {                                              // 0800CBCC
    int at = old_hatch(coop, i);
    if (at >= 0 && in_coop(coop)) {
        Ducks *d = D(NOW_GAME);
        if (d->hatching >> i & 1) { d->ducks |= 1 << at; d->hatching &= ~(1 << i); }
    }
    return at;
}

// --- how it is shown elsewhere: the egg on the floor, the little head in the lists, the naming screen's title
extern const u8 duck_heads[2][160];                                            // ducks.py's: 128 bytes of tiles, 32 of colours; duckling, duck
__attribute__((used)) static u32 egg_icon(const u8 *egg) {                     // 08037D42: the thing on the floor, by where it is
    u8 *g = NOW_GAME;
    if (g) for (u32 i = 0; i < SPOTS; i++) {
        const u16 *at = (const u16 *)(COOP(g) + EGGS + 8 * i); u32 size = at[3] & 7;
        if (D(g)->eggs >> i & 1 && (at[0] & 0x3FF) == *(const u16 *)(egg + 4)
            && (u16)(at[0] >> 10 | at[1] << 6) == *(const u16 *)(egg + 10) && (u16)(at[1] >> 10 | at[2] << 6) == *(const u16 *)(egg + 14))
            return size == 0 ? DUCK_ICON_S : size == 2 ? DUCK_ICON_L : DUCK_ICON_M;       // (a golden one like any there, as the hen's)
    }
    return 125;
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global duck_egg_icon_hook\nduck_egg_icon_hook:\n"           // r7: its picture, whose first word it is; r3: where to go on
        " push {r0, r1, r3, lr}\n ldr r0, [r7]\n bl egg_icon\n movs r2, r0\n ldr r0, [sp, #12]\n mov lr, r0\n pop {r0, r1, r3}\n add sp, #4\n bx r3\n");
static const u8 *head(const u8 *hen_, const u8 *hens) { return is_duck(hen_) ? duck_heads[stage(hen_) != 0] : hens; }
void duck_row(void *list, u32 row, const u8 *hen_, const u8 *tiles, const u8 *colours) {                      // 080643A8: the farm's list
    const u8 *t = head(hen_, tiles);
    F(void (*)(void *, u32, const u8 *, const u8 *, const u8 *), 0x08063EB8)(list, row, hen_, t, t == tiles ? colours : t + 128);
}
__attribute__((used)) static void list_head(const u8 *hen_, const u8 **picture) {                             // [2]: the tiles, already the hen's; [3]: colours
    picture[2] = head(hen_, picture[2]); picture[3] = picture[2] + 128;        // (FoMT's own lie so too)
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global duck_page_hook\nduck_page_hook:\n"                   // 0806B650, 0806B66A: a hen's own page
        " push {lr}\n mov r0, r9\n ldr r1, [sp, #0x2C0]\n bl list_head\n pop {r1}\n bx r1\n"
        ".thumb_func\n.global duck_sell_hook\nduck_sell_hook:\n"                                            // 0807B416: the shop's list
        " push {lr}\n ldr r0, [sp, #0x54]\n add r1, sp, #16\n bl list_head\n pop {r1}\n bx r1\n"
        ".thumb_func\n.global duck_row_hook\nduck_row_hook:\n ldr r2, =duck_row + 1\n mov ip, r2\n movs r2, r4\n bx ip\n.ltorg\n"                       // (r2 brought us here)
        ".thumb_func\n.global duck_title_hook\nduck_title_hook:\n ldr r3, =duck_title + 1\n mov ip, r3\n movs r3, r5\n bx ip\n.ltorg\n");          // 080A3D68: r5: the naming's job
void *duck_title(void *text, const char *title, u32 z, const u8 *job) {
    if (*(const u32 *)(job + 12) == 3 && is_duck(hen(COOP(*(u8 *const *)(job + 8)), job[16]))) title = "Duck's";
    return F(void *(*)(void *, const char *, u32), 0x08007078)(text, title, z);
}

// --- for the scripts (ducks.py)
static u32 room(u8 *coop) {                                                    // spots neither taken nor waited for by an egg
    u32 n = capacity(coop) - F(u32 (*)(const u8 *), 0x0800C630)(coop), k = 0;
    for (u32 i = 0; i < 2; i++) k += F(u8 (*)(const u8 *, u32), 0x0800C678)(coop, i);
    return n > k ? n - k : 0;
}
static void buy(u8 *g) {                                                       // as FoMT's shop: a grown one, in the coop
    __attribute__((aligned(4))) u8 new_[HEN]; static const u16 at[4] = { IN_COOP | 36 << 10, 1 | 36 << 10, 1, 0 };
    for (int i = 0; i < HEN; i++) new_[i] = 0;
    F(u8 *(*)(u8 *, const char *, const u16 *, u32, u32), 0x0809BC64)(new_, (const char *)0x080FD964, at, 7, 7);
    int i = duck_insert(COOP(g), new_);
    if (i >= 0) D(g)->ducks |= 1 << i;
    D(g)->bought = i + 1;
}
int duck_get_flag(const u8 *engine, u32 flag) {
    if (flag - DUCK_FLAGS >= 17) return -1;
    u8 *g = *(u8 *const *)(engine + 0x350); if (!g) return 0;
    flag -= DUCK_FLAGS;
    if (flag < SPOTS) return D(g)->ducks >> flag & 1;
    if (flag == 8) return D(g)->bought;
    if (flag == 11) return D(g)->held;
    if (flag == 12) return D(g)->entered;
    if (flag == 13) return D(g)->result;
    if (flag == 14) return place(g);
    if (flag == 15) {                                                          // the festival today: 1 later, 2 now, 3 over
        if (date(g) != DAY << 2) return 0;
        u32 hour = g[0x12] & 31; return hour < 10 ? 1 : hour < 18 ? 2 : 3;
    }
    if (flag == 16) { u32 hour = g[0x12] & 31; return date(g) == EVE << 2 && hour >= 6 && hour < 12 && !D(g)->asked; }   // is the visit due
    if (flag == 9) return room(COOP(g));
    if (flag == 10) for (u32 i = 0; i < 2; i++) if (D(g)->hatching >> i & 1 && F(u8 (*)(u8 *, u32), 0x0800C720)(COOP(g), i)) return 1;
    return 0;
}
int duck_set_flag(const u8 *engine, u32 flag, u32 value) {
    if (flag - DUCK_FLAGS >= 17) return 0;
    u8 *g = *(u8 *const *)(engine + 0x350); if (!g) return 1;
    if (flag == DUCK_FLAGS + 8) buy(g);
    if (flag == DUCK_FLAGS + 12) D(g)->entered = value;
    if (flag == DUCK_FLAGS + 13) judged(g, value);
    if (flag == DUCK_FLAGS + 16) D(g)->asked = value;
    return 1;
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global duck_get_flag_hook\nduck_get_flag_hook:\n"
        " push {r0, r1, r2, lr}\n bl duck_get_flag\n adds r3, r0, #1\n bne 1f\n"
        " pop {r0, r1, r2}\n pop {r3}\n mov lr, r3\n ldr r3, =" STR(OLD_GET) "\n bx r3\n"
        "1: add sp, #12\n pop {r1}\n bx r1\n.ltorg\n"
        ".thumb_func\n.global duck_set_flag_hook\nduck_set_flag_hook:\n"
        " push {r0, r1, r2, lr}\n bl duck_set_flag\n cmp r0, #0\n bne 1f\n"
        " pop {r0, r1, r2}\n pop {r3}\n mov lr, r3\n ldr r3, =" STR(OLD_SET) "\n bx r3\n"
        "1: add sp, #12\n pop {r1}\n bx r1\n.ltorg\n");
