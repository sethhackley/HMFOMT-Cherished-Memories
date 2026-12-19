// The basement under the farmhouse (data and hooks: mod/basement.py): three greenhouses and the mushroom room.
//
// The greenhouses' beds are 11x7 plots and borrow the same plots of the farm's field: while the farmer is in one, that
// corner of the field and the room's plots change places (sync), so every tool works there as it does outside. What is
// not in the field is kept in the top byte of the 1,075 plots, which the game saves but never uses (STORE).
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define F(type, at) ((type)((at) | 1))
#define GAME (*(u8 *volatile *)0x03000CE0)                  // kept by map_hook

#define FIELD 0x9DC
#define STORE(g, i) ((g)[FIELD + 4 * (i) + 3])
enum { COLS = 43, BED_W = 11, BED_H = 7, PLOTS = BED_W * BED_H };
// STORE: 0-692 the plots of the rooms, 3 bytes each; then
enum { ACTIVE = 693, STANDS = 694, MISSING = 710, MAGIC = 1000, TOTAL = 1075 };
#ifndef WIPE_END
#define WIPE_END 1004              // the first level built clears STORE below this (the DS build keeps 713 on: mod/ds/people.py)
#endif      // the room that is in the field now (0: none); 4 x {state, age, harvests}; levels not built yet
static const u8 magic[4] = { 'B', 'A', 'S', 'E' };

#define SOIL(p) ((p) & 3)
#define TYPE(p) ((p) >> 2 & 31)
#define STAGE(p) ((p) >> 8 & 15)
#define AGE(p) ((p) >> 12 & 31)

typedef struct { u32 location, index, camera[2]; u16 *layer[3]; u8 _1c[0x94 - 0x1C]; u8 *game; u8 _98[0xB4 - 0x98]; u8 drawn[2], _b6[2], drawn2[2]; } Map;
typedef struct { u32 *plot; u16 tx, ty, px, py; } Found;
typedef struct Scene { const struct { u32 _0[5]; u32 (*location)(struct Scene *); } *v; Map *map; } Scene;

#define rand_ F(u32 (*)(void), 0x080D11E4)
#define house_level F(u32 (*)(const u8 *), 0x0800BF14)
#define plot_picture F(const u16 *(*)(const u32 *, const u32 *, const u32 *), 0x0800AF5C)
#define draw_plot F(void (*)(Map *, u32, u32, const u32 *, const u16 *), 0x080AA6D0)
#define paste F(void (*)(Map *, const void *, u32, u32), 0x080A5BD8)
#define map_frame F(void (*)(Map *), 0x080A64B8)
#define map_load F(void (*)(Map *, u32, u32, u32), 0x080A6640)
#define map_overlay F(void (*)(Map *), 0x080A6660)
#define stage_at ((const u32 (*)[21])0x080E8D14)             // by kind of crop and days watered

#include "basement_data.h"     // LOCATION, WIDTH, days and chances, stand_at[], stand_tiles, stairs

static int built(const u8 *g) {
    for (int i = 0; i < 4; i++) if (STORE(g, MAGIC + i) != magic[i]) return 0;
    return 1;
}
// Gotz's item (21-24) for the next level, or 0
int can_build(const u8 *g) {
    if (house_level(g + 500) != 2) return 0;
    if (!built(g)) return 21;
    u32 missing = STORE(g, MISSING);
    return missing ? 25 - missing : 0;
}
int is_house_big(const u8 *g) { return house_level(g + 500) == 2; }

void finish(u8 *g) {                                            // one more level
    if (built(g)) { if (STORE(g, MISSING)) STORE(g, MISSING)--; return; }
    for (int i = 0; i < WIPE_END; i++) STORE(g, i) = 0;  // not 1004 on: stones (stone.c), fish (fishpond.c), rings (rings.c), Kai, Popuri, special.py
    for (int i = 0; i < 4; i++) STORE(g, MAGIC + i) = magic[i];
    STORE(g, MISSING) = 3;
}

static u32 *field(u8 *g) { return (u32 *)(g + FIELD); }

static void swap(u8 *g, u32 room) {
    for (u32 i = 0; i < PLOTS; i++) {
        u8 *p = (u8 *)&field(g)[i / BED_W * COLS + i % BED_W];
        for (u32 b = 0; b < 3; b++) { u8 *s = &STORE(g, 3 * (PLOTS * room + i) + b), t = *s; *s = p[b]; p[b] = t; }
    }
}

// Puts a room's plots (1-3) in the field, or the farm's own back (0)
static void sync(u8 *g, u32 room) {
    if (!built(g)) return;
    u32 now = STORE(g, ACTIVE);
    if (now == room) return;
    if (now) swap(g, now - 1);
    if (room) swap(g, room - 1);
    STORE(g, ACTIVE) = room;
}

static int season_of(u32 type) {
    return type <= 4 || type == 0x0F || type == 0x13 ? 0 : type <= 9 || type == 0x10 ? 1 : type <= 0x12 ? 2 : -1;
}

static u32 night(u32 p, int season) {
    u32 type = TYPE(p), stage = STAGE(p), age = AGE(p);
    if (stage == 1 && type < 0x14 && season_of(type) != season) stage = 0;      // as outside: the wrong season's seeds are gone
    if (stage >= 1 && stage <= 4 && type < 0x14 && SOIL(p) == 2 && age < 20) stage = stage_at[type][++age];
    if (type == 0x14 && stage && stage != 5 && stage != 8 && age < 20) stage = stage_at[type][++age];
    u32 soil = SOIL(p) == 2 ? 1 : SOIL(p);
    return (p & ~0x1FF03u) | soil | stage << 8 | age << 12;
}

static void grow(u8 *g) {
    for (u32 i = 0; i < 3 * PLOTS; i++) {
        u32 p = STORE(g, 3 * i) | STORE(g, 3 * i + 1) << 8 | STORE(g, 3 * i + 2) << 16;
        p = night(p, i / PLOTS);
        for (u32 b = 0; b < 3; b++) STORE(g, 3 * i + b) = p >> 8 * b;
    }
    for (u32 n = 0; n < 4; n++) {
        u32 at = STANDS + 4 * n, state = STORE(g, at);
        if (state != 1 && state != 2) continue;
        u32 age = ++STORE(g, at + 1);
        if (age >= DAYS_RIPE) {
            u32 r = rand_() >> 12 & 63;             // the low bits of this generator just alternate
            state = !((rand_() >> 8) % LEGEND) ? 6 : r < TRUFFLES ? 5 : r < TRUFFLES + POISONOUS ? 4 : 3;
        } else state = age >= DAYS_SMALL ? 2 : 1;
        STORE(g, at) = state;
    }
}

__attribute__((naked, used)) static void original_day(void *farm, u32 weather, const void *date) {
    __asm__("push {r4, r5, r6, r7, lr}\nmov r7, r10\nmov r6, r9\nmov r5, r8\nldr r3, =0x08009C75\nbx r3\n.pool");
}
#include "stone.c"
#include "fishpond.c"
#include "rings.c"

void day_hook(u8 *farm, u32 weather, const void *date) {
    u8 *g = farm - 0x14;
    if (built(g)) { sync(g, 0); grow(g); }
    fish_night(g); rings_night(g);
    original_day(farm, weather, date);
}

// The plot at a position, for every tool; 0801C0F8
int plot_hook(Scene *s, const u16 *pos, Found *out) {
    const u8 *b = (const u8 *)pos; u32 at = pos[0] & 0x3FF;
    int x = (short)((pos[1] & 0x3FF) << 6 | b[1] >> 2) / 8, y = (short)((pos[2] & 0x3FF) << 6 | b[3] >> 2) / 8;
    u32 cols = COLS, rows = 25;
    if (at - LOCATION < 3) { cols = BED_W; rows = BED_H; } else if (at != 2) return 0;
    if (x < 34 || y < 22) return 0;
    u32 px = (x - 34) / 2, py = (y - 22) / 2;
    if (px >= cols || py >= rows) return 0;
    out->plot = &field(*(u8 **)((u8 *)s + 0x1038))[py * COLS + px];
    out->tx = 34 + 2 * px; out->ty = 22 + 2 * py; out->px = px; out->py = py;
    return 1;
}
// "Is this the farm?" when a tool draws what it did
u32 farm_hook(Scene *s) { u32 at = s->v->location(s); return at - LOCATION < 3 ? 2 : at; }

static u8 *drawn(Map *m, u32 n) { return n < 2 ? &m->drawn[n] : &m->drawn2[n - 2]; }
static void draw_stand(Map *m, u32 n) {
    u32 state = STORE(m->game, STANDS + 4 * n); *drawn(m, n) = state + 1;
    const u16 *t = stand_tiles[state > 3 ? 3 : state][0];
    for (u32 y = 0; y < 4; y++)                                   // the first row can hide the farmer
        for (u32 x = 0; x < 6; x++) m->layer[y ? 1 : 2][(stand_at[n][1] + y) * WIDTH + stand_at[n][0] + x] = *t++;
    ((u8 *)m)[0x29] = 1;
}

void overlay_hook(Map *m) {
    map_overlay(m);
    stones_ready(m->game); fish_ready(m->game); rings_ready(m->game);
    u8 *g = m->game; u32 room = m->location - LOCATION;
    if (m->location == 29 && m->index == 43 && built(g)) paste(m, &stairs, STAIRS_X, STAIRS_Y);
    if (room < 3) {
        sync(g, room + 1);
        if (STORE(g, MISSING) >= 3 - room) paste(m, &bare_wall, DOWN_X, DOWN_Y);
        for (int y = 0; y < BED_H; y++)
            for (int x = 0; x < BED_W; x++) {
                const u32 *p = &field(g)[y * COLS + x];
                draw_plot(m, 34 + 2 * x, 22 + 2 * y, p, plot_picture(p, y < BED_H - 1 ? p + COLS : 0, y ? p - COLS : 0));
            }
    }
    if (room == 3) for (u32 n = 0; n < 4; n++) draw_stand(m, n);
}
void load_hook(Map *m, u32 a, u32 b, u32 c) {
    u32 room = m->location - LOCATION;
    sync(m->game, room < 3 ? room + 1 : 0);
    map_load(m, a, b, c);
}
void (*const volatile special_next)(u8 *) = (void (*)(u8 *))0xFFFFFFFF;    // husband.c's special_sync, filled in by basement.py
void frame_hook(Map *m) {
    map_frame(m);
    special_next(m->game);
    if (m->location == LOCATION + 3)
        for (u32 n = 0; n < 4; n++) if (*drawn(m, n) != STORE(m->game, STANDS + 4 * n) + 1) draw_stand(m, n);
}

// The Lv99 Poison Mushroom, and the end it makes (ending() in basement.py)
typedef struct { const char *name; u32 _4[2]; const char *text; } FoodInfo;
#define foods ((const FoodInfo *)0x080EDCD8)
static int is_legend(const u8 *food) { return food[0] == POISON && food[1] == MARK; }
// the fridge's "are these the same food?", so that it never piles the two kinds of poisonous mushrooms
u32 food_kind(const u8 *food) { return food[0] | is_legend(food) << 8; }
const char *food_name(const u8 *food) {
    return is_legend(food) ? "Lv99 Poison Mushroom" : food[0] < 171 ? foods[food[0]].name : "Broken Food";
}
const char *food_text(const u8 *food) {
    const char *t = is_legend(food) ? "Lv99 Poison Mushroom\r\nOne bite could end it all.\r\nKeep it out of the stew!" : food[0] < 171 ? foods[food[0]].text : 0;
    return t ? t : "No Explanation";
}

// What follows the credits: the game as before, or its own restart (A+B+Start+Select)
static void restart(void) { F(void (*)(void), 0x08000240)(); }
static void nothing(void) {}
static void (*const restart_mode[])(void) = { 0, 0, nothing, restart };
static void (*const *const the_end)(void) = restart_mode;
__attribute__((used)) static const void *after_credits(const void **next) {
    const u8 *g = GAME; const void *n = *next; *next = 0;
    return STORE(g, 711) == END_A && STORE(g, 712) == END_B ? (const void *)&the_end : n;
}
__attribute__((naked)) void credits_hook(void) {
    __asm__("movs r0, r5\nbl after_credits\nstr r0, [r4, #8]\nmovs r0, r4\npop {r4, r5}\npop {r1}\nbx r1");
}

// Which map belongs to a location (r5), after the mines; 0803A908
__attribute__((naked)) void location_hook(void) {
    __asm__("cmp r5, #51\nbhi 1f\nlsls r0, r5, #2\nldr r1, =0x0803A911\nbx r1\n"
            "1: ldr r1, =%c0\nsubs r0, r5, r1\ncmp r0, #3\nbhi 2f\nadds r0, #%c1\nb 3f\n2: movs r0, #0\n3: ldr r1, =0x0803AB29\nbx r1\n.pool" :: "i"(LOCATION), "i"(FIRST_MAP));
}
// The walls and floors of a location (r9); the game knows none above the mines; 0801A068
__attribute__((naked)) void terrain_hook(void) {
    __asm__("mov r1, r9\ncmp r1, r0\nbls 1f\nldr r2, =%c0\nsubs r1, r1, r2\ncmp r1, #3\nbls 1f\nmovs r0, #0\nstr r0, [r7]\nldr r1, =0x0801A071\nbx r1\n"
            "1: ldr r1, =0x0801A07D\nbx r1\n.pool" :: "i"(LOCATION));
}

// Kai and Popuri pick their day's schedule only when a map is loaded (mode 3 and up). The day Kai is given the beach
// house (variable 569, GameData+0x21B4) they would keep the old one until the player left: pick again once it changes.
// STORE 1032 Kai, 1033 Popuri: what they last saw, plus 1 (0: nothing yet)
enum { KAI_SEEN = 1032, POPURI_SEEN = 1033 };
static int moved_in(u32 seen, int mode) {
    u8 *g = GAME; if (!g) return mode;
    u32 now = (g[0x21B4] & 3) + 1, was = STORE(g, seen);
    STORE(g, seen) = now;
    return was && was != now && mode < 3 ? 3 : mode;
}
typedef void (*Update)(u8 *, int);
Update const volatile kai_next = (Update)0xFFFFFFFF, popuri_next = (Update)0xFFFFFFFF;          // filled in by basement.py
void kai_update(u8 *npc, int mode) { kai_next(npc, moved_in(KAI_SEEN, mode)); }
void popuri_update(u8 *npc, int mode) { popuri_next(npc, moved_in(POPURI_SEEN, mode)); }
