// The dark animals of the valley's mines (Seth, 2026-12-28; mod/ds/dark.py), after HMDS's own (its program: the floors' table
// 0215D3D8, filled at 020EB..., moved at 020EBD54, hit at 020ECD58). Part of mine.c. What they are is kept in the save's tail
// (the map's scene is made anew after each screen of the bag); their pictures are things of FoMT's, 16 beside its own 100 places.
enum { DARKS = 16, KINDS = 10, WALKERS = 4 };                            // kinds below WALKERS fly
enum { WALKING, HIT, TOUCHING, DYING };
enum { FACE_DOWN, FACE_UP, FACE_LEFT, FACE_RIGHT };
typedef struct { u8 kind; signed char hp; short x, y;                    // kind: 1 on, 0 none; x, y: 1/16 pixels, on the map
                 u8 face, state, time, steps, way, spare; } Dark;       // way: pushed where to
typedef struct { u8 fresh, safe, push, way, swing, tool, was, spare; short x, y; Dark of[DARKS]; } Darks;
#define DARK(g) ((Darks *)((g) + DARK_AT))                              // fresh: a new floor, to be filled; safe: frames till the farmer can
                                                                        // be hurt again; push: frames he is still pushed, from x, y
_Static_assert(sizeof(Darks) == 12 + 12 * DARKS, "the save's tail");
typedef struct { u8 *scene; u16 map, held; int x, y; u8 *thing; u32 of, dx, dy; u8 face, layer; u16 anim, frames, again; u32 walk[2]; } Body;     // FoMT's entity
_Static_assert(sizeof(Body) == 0x30, "an entity");
typedef struct { u8 *scene; Body body[DARKS]; } Things;
#define THINGS (*(Things *volatile *)0x03000FF0)
extern const u8 dark_rows[29][KINDS][2];                                 // HMDS's: the least and the most of each kind
static const u8 dark_hp[KINDS] = { 3, 3, 10, 10, 5, 15, 20, 30, 50, 100 };
#define new_ F(void *(*)(u32), 0x080005D4)
#define delete_ F(void (*)(void *), 0x08000608)
#define attach F(void *(*)(void *, void *, int, int, int, int, int, int), 0x080324BC)
#define set_anim F(void (*)(void *, u32), 0x080321B0)
#define play F(void (*)(u8 *, u32), 0x080200C4)                         // a sound, by the farmer
#define VT(o, n) ((void *const *)*(void *const *)(o))[(n) / 4]
#define FARMER(scene) (*(u8 **)((scene) + 8))
#define farmer_stamina F(u32 (*)(const u8 *), 0x0800E4F0)
#define farmer_tired F(void (*)(u8 *, int), 0x0800EA38)                 // less stamina
#define farmer_worn F(void (*)(u8 *, int), 0x0800EA68)                  // more fatigue
enum { FIELD_X = 16, FIELD_Y = 56 };                                     // a floor's cells start there (0801C198)

__attribute__((used)) void *memset(void *to, int v, u32 n) { u8 *p = to; while (n--) *p++ = v; return to; }           // (what gcc calls)
__attribute__((used)) void *memcpy(void *to, const void *from, u32 n) { u8 *p = to; const u8 *q = from; while (n--) *p++ = *q++; return to; }

static int hidden_time(int t) { return t % 10 < 5; }                     // (dying: 5 frames there, 5 not)

// --- which of them, and where
static int row_of(const Mine *m) {
    u32 d = m->depth;
    switch (m->mine) {
    case 1: return !d ? 0 : d < 10 ? 1 : 2;
    case 2: return !d ? 3 : d == 255 ? 4 : d % 50 == 0 ? 5 : d % 10 == 0 ? 6 : d % 3 == 0 ? 7 : d <= 10 ? 8 : d <= 50 ? 9 : d <= 100 ? 10 : d <= 200 ? 11 : 12;
                                                                         // (51-100: HMDS leaves its row 10 unused and them empty, a slip)
    case 3: return !d ? 13 : d == 999 ? 20 : d % 50 == 0 ? 14 : d % 10 == 0 ? (d < 255 ? 15 : 18) : d < 255 ? 16 : d == 255 ? 17 : 19;
    }
    return !d ? 21 : d == 9999 ? 22 : d % 1000 == 0 ? 23 : d % 100 == 0 ? (d < 950 ? 24 : d < 5000 ? 25 : 26) : d % 10 == 0 ? 27 : 28;
}                                                                        // (HMDS's row 26 from 9,950 on, of 65,535 floors: ours has 9,999)
static int cell_free(const u8 *grid, int x, int y) {                     // whether one can walk on the cell at a point (pixels)
    x -= FIELD_X; y -= FIELD_Y;
    if (x < 0 || y < 0 || x >= 16 * wide(grid) || y >= 16 * high(grid)) return 0;
    return state_(grid, x >> 4, y >> 4) <= DUG;
}
static void add(u8 *g, Darks *a, int i, u32 kind, int fx, int fy) {
    const u8 *grid = g + GRID; int w = wide(grid), h = high(grid); Dark *d = &a->of[i];
    for (int n = w * h, c = roll(n), t = 0; t < n; t++, c = c + 1 < n ? c + 1 : 0) {
        int x = FIELD_X + 16 * (c % w) + 8, y = FIELD_Y + 16 * (c / w) + 8, taken = 0;
        if (x >= fx - 48 && x <= fx + 48 && y >= fy - 48 && y <= fy + 48) continue;                   // not by the farmer
        if (kind >= WALKERS && !cell_free(grid, x, y)) continue;
        for (int j = 0; j < i; j++) if (a->of[j].x == x << 4 && a->of[j].y == y << 4) taken = 1;
        if (taken) continue;
        *d = (Dark){ .kind = kind + 1, .hp = dark_hp[kind], .x = x << 4, .y = y << 4,
                     .face = kind >= WALKERS ? FACE_DOWN : kind & 1 ? roll(2) : 2 + roll(2) };
        return;
    }
}
static void fill(u8 *g, Darks *a, const Mine *m, int fx, int fy) {
    const u8 (*row)[2] = dark_rows[row_of(m)]; int n = 0, more = 0; u8 extra[KINDS];
    for (u32 k = 0; k < KINDS; k++) {
        for (int i = row[k][0]; i && n < DARKS; i--) add(g, a, n++, k, fx, fy);
        more += extra[k] = row[k][1] - row[k][0];
    }
    for (u32 k = roll(KINDS); more && n < DARKS;) {                      // each of the rest there half the time
        if (!extra[k]) { k = k + 1 < KINDS ? k + 1 : 0; continue; }
        extra[k]--; more--;
        if (roll(2)) { add(g, a, n++, k, fx, fy); k = roll(KINDS); } else k = k + 1 < KINDS ? k + 1 : 0;
    }
}
static void none(u8 *g) { u8 *p = (u8 *)DARK(g); for (u32 i = 0; i < sizeof(Darks); i++) p[i] = 0; }

// --- their pictures: entities FoMT's list does not know, each with its thing on the map (+0x10)
#define THING(t, i) (t)->body[i].thing
#define SLOT(thing) (thing)[8 + 0x14]                                    // its colours' place, and how many places it holds
#define SLOTS(thing) (*(u32 *)((thing) + 8 + 0x10))
static int alike(const Dark *a, const Dark *b) { return a->kind && a->kind == b->kind; }
static void unshow(Things *t, const Darks *a, int i) {
    u8 *thing = THING(t, i); if (!thing) return;
    for (int j = 0; j < DARKS; j++) if (j != i && THING(t, j) && SLOT(THING(t, j)) == SLOT(thing)) SLOTS(thing) = 0;       // the others keep it
    F(void (*)(void *, int), (u32)((void **)*(void **)(thing + 4))[2])(thing, 3); THING(t, i) = 0;
}
static u32 anim_of(const Dark *d, int moving) {
    return DARK_ANIM + 12 * (d->kind - 1) + (d->state == TOUCHING ? 8 : d->state == WALKING && moving ? 4 : 0);
}
static void look(Things *t, int i, const Dark *d, int moving) {          // its picture as it now is
    Body *b = &t->body[i]; u32 anim = anim_of(d, moving);
    b->x = d->x << 12; b->y = d->y << 12;
    if (b->face == d->face && b->anim == anim) return;
    b->face = d->face; set_anim(b, anim);
}
static void show(Things *t, const Darks *a, int i) {
    const Dark *d = &a->of[i]; Body *b = &t->body[i];
    *b = (Body){ .scene = t->scene, .x = d->x << 12, .y = d->y << 12, .face = d->face, .layer = 2, .anim = anim_of(d, 0) };
    u8 *thing = new_(0x8C); if (!thing) return;
    attach(thing, b, d->kind - 1 >= 7 ? 4 : 2, 27, d->kind == KINDS ? 1 : d->kind > 7 ? 2 : 0, 0, 0, 0);          // 27: colours of its own; its shadow
    for (int j = 0; j < DARKS; j++) if (j != i && THING(t, j) && alike(d, &a->of[j])) {                  // or those of one of its kind
        F(void (*)(void *, u32), (u32)VT(t->scene, 0x4C))(t->scene, SLOT(thing)); SLOT(thing) = SLOT(THING(t, j)); break;
    }
    THING(t, i) = thing;
}
static void drop(void) {                                                 // all of them off the map
    Things *t = THINGS; u8 *g = NOW_GAME;
    if (!t) return;
    for (int i = 0; i < DARKS; i++) unshow(t, DARK(g), i);
    delete_(t); THINGS = 0;
}
void dark_end(u8 *scene, int how) {                                      // the scene's end (its vtable's +8)
    if (THINGS && THINGS->scene == scene) drop();
    F(void (*)(u8 *, int), OLD_SCENE_END)(scene, how);
}

// --- what they do
static const signed char ahead[4][2] = { { 0, 1 }, { 0, -1 }, { -1, 0 }, { 1, 0 } };      // by facing
static int flies(const Dark *d) { return d->kind <= WALKERS; }
static int move(const u8 *grid, Dark *d, int way, int by) {              // by 1/16 pixels: 0 at a wall (or, on foot, at a rock)
    int x = d->x + ahead[way][0] * by, y = d->y + ahead[way][1] * by, px = x >> 4, py = y >> 4;
    if (flies(d)) {
        if (px < FIELD_X + 7 || px > FIELD_X + 16 * wide(grid) - 8 || py < FIELD_Y + 7 || py > FIELD_Y + 16 * high(grid) - 8) return 0;
    } else {
        px += way == FACE_LEFT ? -8 : way == FACE_RIGHT ? 7 : 0; py += way == FACE_UP ? -8 : way == FACE_DOWN ? 7 : 0;
        if (!cell_free(grid, px, py)) return 0;
    }
    d->x = x; d->y = y; return 1;
}
static int way_to(const u8 *grid, const Dark *d, int fx, int fy) {       // a step toward the farmer (HMDS's 020CCB68: the longer way
    int dx = fx - (d->x >> 4), dy = fy - (d->y >> 4), ax = dx < 0 ? -dx : dx, ay = dy < 0 ? -dy : dy;     // first, round what is there)
    int h = dx < 0 ? FACE_LEFT : FACE_RIGHT, v = dy < 0 ? FACE_UP : FACE_DOWN, a = ax > ay ? h : v, b = ax > ay ? v : h;
    if ((ax > ay ? ay : ax) < 8 && roll(2)) b ^= 1;                      // (straight ahead: either side)
    u8 ways[4] = { a, b, b ^ 1, a ^ 1 };
    for (int i = 0; i < 4; i++) {
        if (i && i < 3 && ways[i] == (d->face ^ 1) && d->steps == 0xFF) continue;                        // not back again
        Dark t = *d; if (move(grid, &t, ways[i], 16)) return ways[i];
    }
    return a;
}
static int push_speed(int n) { return 0x20 - 2 * n; }                    // 2 pixels a frame, less each time, 16 frames
static void hurt(u8 *g, u8 *f, Darks *a, Dark *d) {
    int dx = (*(int *)(f + 8) >> 16) - (d->x >> 4), dy = (*(int *)(f + 12) >> 16) - (d->y >> 4), cost = (d->hp + 9) / 10; u8 *who = g + 0x1BD8;
    d->state = TOUCHING; d->time = 60; d->hp = d->hp > 2 ? d->hp - 2 : 0;
    if (a->safe) return;
    if (farmer_stamina(who)) farmer_tired(who, cost); else farmer_worn(who, cost);
    a->safe = 60; a->push = 16; a->x = *(int *)(f + 8) >> 12; a->y = *(int *)(f + 12) >> 12;
    a->way = (dx < 0 ? -dx : dx) > (dy < 0 ? -dy : dy) ? (dx < 0 ? FACE_LEFT : FACE_RIGHT) : dy < 0 ? FACE_UP : FACE_DOWN;
}
enum { SHARP = 4 };                                                      // Darks' tool: the Legendary Sword (sword.py: FoMT's tool 82), else its kind
static void strike(u8 *f, Darks *a) {                                    // the tool in hand comes down: 32 pixels ahead, 8 to each side (the
    static const u8 harm[5] = { 7, 4, 7, 4, 14 };                        // sword 24). Sickle, hoe, axe, hammer, sword
    int way = f[0x20] & 3, fx = *(int *)(f + 8) >> 16, fy = *(int *)(f + 12) >> 16;
    int wide_ = a->tool == SHARP ? 24 : 8;
    if (a->tool > SHARP) return;
    for (int i = 0; i < DARKS; i++) {
        Dark *d = &a->of[i]; if (!d->kind || d->state == HIT || d->state == DYING) continue;
        int dx = (d->x >> 4) - fx, dy = (d->y >> 4) - fy, on = dx * ahead[way][0] + dy * ahead[way][1], off = ahead[way][0] ? dy : dx;
        int half = ahead[way][0] ? 8 : 4, side = ahead[way][0] ? 4 : 8;
        if (on < -half || on > 32 + half || off < -wide_ - side || off > wide_ + side) continue;
        d->hp -= harm[a->tool]; d->way = way; d->steps = 0;
        if (d->hp <= 0) d->state = DYING, d->time = 35; else d->state = HIT, d->time = 60, d->face = flies(d) ? d->face : way ^ 1;
    }
}
static void act(u8 *g, u8 *f, Darks *a, Things *t) {                     // a frame
    const u8 *grid = g + GRID; int fx = *(int *)(f + 8) >> 16, fy = *(int *)(f + 12) >> 16;
    if (a->safe) a->safe--;
    if (a->push) {                                                       // the farmer pushed back, whatever the buttons say
        int by = push_speed(16 - a->push--), x = a->x + ahead[a->way][0] * by, y = a->y + ahead[a->way][1] * by, px = x >> 4, py = y >> 4;
        if (cell_free(grid, px + 7 * ahead[a->way][0], py + 7 * ahead[a->way][1])) a->x = x, a->y = y;
        *(int *)(f + 8) = a->x << 12; *(int *)(f + 12) = a->y << 12; fx = a->x >> 4; fy = a->y >> 4;
    }
    u8 now = f[0x3C];                                                    // the farmer's doing: 9 a tool swung
    if (now == 9 && a->was != 9) a->swing = 8, a->tool = g[0x1C34] == 82 ? SHARP : g[0x1C34] < 32 ? g[0x1C34] >> 3 : 0xFF;
    a->was = now;
    if (a->swing && !--a->swing) strike(f, a);
    for (int i = 0; i < DARKS; i++) {
        Dark *d = &a->of[i]; int moving = 0; if (!d->kind) continue;
        switch (d->state) {
        case WALKING:
            if (flies(d)) { moving = 1; if (!move(grid, d, d->face, d->kind <= 2 ? 8 : 16)) d->face ^= 1; }
            else if (!d->steps) {
                int ax = fx - (d->x >> 4), ay = fy - (d->y >> 4);
                if (ax * ax + ay * ay >= 64) d->face = way_to(grid, d, fx, fy);
                d->steps = 16; moving = 1;
            } else { d->steps--; moving = 1; move(grid, d, d->face, d->kind == WALKERS + 1 ? 8 : 16); }
            break;
        case HIT:                                                        // still for 10 frames, pushed for 16, then dazed
            d->time--;
            if (d->time < 50 && d->time >= 34) move(grid, d, d->way, push_speed(49 - d->time));
            if (!d->time) d->state = WALKING;
            break;
        case TOUCHING:
            if (!--d->time) d->state = WALKING;
            break;
        case DYING:
            if (!--d->time) { unshow(t, a, i); d->kind = 0; play(f, 0x16); continue; }
        }
        int dx = (d->x >> 4) - fx, dy = (d->y >> 4) - fy;
        if (d->state == WALKING && !a->safe && dx >= -15 && dx <= 15 && dy >= -6 && dy <= 6) hurt(g, f, a, d);
        u8 *thing = THING(t, i); if (!thing) continue;
        look(t, i, d, moving); F(void (*)(void *), (u32)((void **)*(void **)(thing + 4))[3])(thing);          // its picture's next
    }
}
__attribute__((used)) void dark_tick(u8 *scene) {                        // 08018064: each frame, after FoMT's own people
    u8 *g = NOW_GAME, *f = FARMER(scene); Mine *m = in();
    if (!m) { drop(); return; }
    Darks *a = DARK(g); Things *t = THINGS;
    if (!f) return;
    if (*(u16 *)(f + 4) - (u32)FIRST > LAST - FIRST) {                   // in a chamber behind a floor (or not on a floor yet: the
        drop(); a->push = a->swing = 0; return;                          // game's own note of the place comes later): they stay on their
    }                                                                    // floor, unseen, and are there again when the farmer comes back
    if (a->fresh) {
        drop(); none(g); fill(g, a, m, *(int *)(f + 8) >> 16, *(int *)(f + 12) >> 16); t = 0;
    }
    if (t && t->scene != scene) { drop(); t = 0; }
    if (!t) {
        t = new_(sizeof(Things)); if (!t) return;
        t->scene = scene; for (int i = 0; i < DARKS; i++) THING(t, i) = 0;
        THINGS = t; for (int i = 0; i < DARKS; i++) if (a->of[i].kind) show(t, a, i);
    }
    if (scene[0x103C] || f[6]) return;                                   // a script runs, a box of text is up
    act(g, f, a, t);
    int left = 0; for (int i = 0; i < DARKS; i++) left |= a->of[i].kind;
    if (!left && bottom(m)) m->cleared |= 1 << (m->mine - 1);            // (mine 3 waits for mine 2's: mine.c's mine_get)
    if (!left && hides(m) && !opened(m)) {
        m->cleared |= OPENED(m); unblock(*(u8 **)(scene + 4), m); play(f, 128);         // (HMDS's sound of the wall, mine.py's CRASH)
    }
}
__attribute__((used)) void dark_draw(u8 *farmer, const u8 *to, u8 *scene) {                  // 0801846E: the farmer drawn, and they
    const Things *t = THINGS; u8 *g = NOW_GAME; const Darks *a = DARK(g); int here = in() && t && t->scene == scene && !a->fresh;
    if (!here || !(a->safe & 4)) F(void (*)(u8 *, const u8 *), (u32)((void **)*(void **)(farmer + 0x14))[7])(farmer, to);
    if (!here) return;
    for (int i = 0; i < DARKS; i++) {
        const Dark *d = &a->of[i]; u8 *thing = THING(t, i); if (!d->kind || !thing || (d->state == DYING && hidden_time(d->time))) continue;
        int x = (d->x >> 4) - *(const short *)(to + 12), y = (d->y >> 4) - *(const short *)(to + 14);
        if (x > -24 && x < 264 && y > -8 && y < 196) F(void (*)(u8 *, const u8 *), (u32)((void **)*(void **)(thing + 4))[4])(thing, to);
    }
}
__asm__(".syntax unified\n.thumb\n.align 2\n"
        ".thumb_func\n.global dark_tick_hook\ndark_tick_hook:\n mov r0, r8\n bl dark_tick\n ldr r0, =0x107C\n add r0, r8\n ldr r0, [r0]\n cmp r0, #0\n beq 1f\n ldr r3, =0x0803B2A9\n bl 2f\n"
        "1: ldr r0, =0x08018073\n bx r0\n2: bx r3\n"
        ".thumb_func\n.global dark_draw_hook\ndark_draw_hook:\n adds r0, r1, #0\n adds r1, r5, #0\n mov r2, sb\n bl dark_draw\n ldr r0, =0x0801847B\n bx r0\n.ltorg\n");
