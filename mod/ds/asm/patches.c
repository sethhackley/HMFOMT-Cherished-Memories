// The valley's yellow patches: FoMT's farm debris on them, cleared with FoMT's own tools (data: mod/ds/patches.py).
//
// The tools work on the farm's field (the plot one is used on: 0801C0F8), so while the farmer is in a valley place with
// spots a 43 x 25 window of its plots is in the field: the farm's own (their low 3 bytes; the top byte is the mod's
// STORE) wait in IWRAM and go back before another map is loaded, when a map's frame finds another place, and before the
// night. The window is put where a tool is used. The game's own drawing of plots does nothing there (some of it draws
// by the farm's places, some only on the farm): each frame the spots that changed are drawn again, in the place's own
// copy of the debris tiles, and a cell with debris on it is solid. Cleared spots are kept in the save.
// The hammer's and the axe's breaking effects are put by the field's place on the farm: moved to the window's place. The
// blessed tools' full charge sweeps the whole field, on the farm only: here, the whole place, a window at a time.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define F(type, at) ((type)((at) | 1))

typedef struct { u32 location, index, camera[2]; u16 *layer[3]; u8 _1c[0x29 - 0x1C], dirty, _2a[2]; u32 *codes; u8 _30[0x94 - 0x30]; u8 *game; } Map;
typedef struct { u32 *plot; u16 tx, ty, px, py; } Found;
typedef struct Scene { const struct { u32 _0[5]; u32 (*location)(struct Scene *); } *v; Map *map; } Scene;
typedef struct { u8 px, py, kind; } Spot;
typedef struct { u16 location, first, count; u8 gw, gh; const u8 *grid; } Piece;
typedef struct { u8 active, window; u16 wx, wy; u8 drawn[(1024 + 7) / 8]; } State;   // active: piece + 1; window: put in
                                                 // the field; drawn: a bit a spot, shown in the place

#include "patches_data.h"

enum { FIELD = 0x9DC, COLS = 43, ROWS = 25, PLOTS = COLS * ROWS };
#define STORE(g, i) ((g)[FIELD + 4 * (i) + 3])
#define rand_ F(u32 (*)(void), 0x080D11E4)
#define hits_of F(u32 (*)(const u32 *), 0x0800A014)
#define plot_picture F(const u16 *(*)(const u32 *, const u32 *, const u32 *), 0x0800AF5C)
#define map_info F(const u8 *(*)(u32), 0x080A4698)
typedef int (*PlotFn)(Scene *, const u16 *, Found *);
typedef u32 (*FarmFn)(Scene *);
typedef void (*MapFn)(Map *);
typedef void (*LoadFn)(Map *, u32, u32, u32);
typedef void (*DayFn)(u8 *, u32, const void *);
typedef u32 (*SweepFn)(Scene *, u32, void *);
#define effect F(void (*)(void *, int, int, u32), 0x080AB68C)

static u32 *field(u8 *g) { return (u32 *)(g + FIELD); }
static const Piece *piece_of(u32 location) {
    for (u32 i = 0; i < PIECES; i++) if (piece_at[i].location == location) return &piece_at[i];
    return 0;
}
static int size_of(u32 kind) { return kind >= 0x1B ? 2 : 1; }
static u32 family(u32 kind) { return kind >= 0x23 ? 0x23 : kind >= 0x1F ? 0x1F : kind >= 0x1B ? 0x1B : kind; }
static u32 kind_index(u32 kind) { return kind <= 0x17 ? kind - 0x15 : kind == 0x1B ? 3 : kind == 0x1F ? 4 : 5; }

// the save's bit for spot n (1: cleared)
static void ready(u8 *g) {
    if (STORE(g, STORE_AT) == MAGIC_A && STORE(g, STORE_AT + 1) == MAGIC_B) return;
    for (u32 i = 0; i < (SPOTS + 7) / 8; i++) STORE(g, BITS_AT + i) = 0;
    STORE(g, STORE_AT) = MAGIC_A; STORE(g, STORE_AT + 1) = MAGIC_B;
}
static int cleared(u8 *g, u32 n) { return STORE(g, BITS_AT + n / 8) >> (n & 7) & 1; }
static void set_cleared(u8 *g, u32 n, int on) {
    u8 *b = &STORE(g, BITS_AT + n / 8);
    *b = on ? *b | 1 << (n & 7) : *b & ~(1 << (n & 7));
}

// a debris plot's word (as the game's own put: the hits it takes in bits 17-19)
static u32 debris(u32 kind) {
    u32 v = kind << 2 | 8 << 8;
    return (v & ~(7u << 17)) | hits_of(&v) << 17;
}
static void put_low(u32 *p, u32 v) { *p = (*p & 0xFF000000u) | (v & 0xFFFFFF); }

// --- the window: which of the place's plots are in the field
static int in_window(const State *st, const Spot *s) {
    u32 n = size_of(s->kind);
    return s->px >= st->wx && s->py >= st->wy && s->px + n <= st->wx + COLS && s->py + n <= st->wy + ROWS;
}
// what the tools did in the window, into the save
static void note(u8 *g, const Piece *pc, State *st) {
    if (!st->window) return;
    for (u32 i = 0; i < pc->count; i++) {
        const Spot *s = &spot_at[pc->first + i];
        if (!in_window(st, s) || cleared(g, pc->first + i)) continue;
        u32 v = field(g)[(s->py - st->wy) * COLS + s->px - st->wx];
        if ((v >> 8 & 15) != 8 || family(v >> 2 & 63) != s->kind) set_cleared(g, pc->first + i, 1);
    }
}
static void fill(u8 *g, const Piece *pc, State *st, u32 wx, u32 wy) {
    st->wx = wx; st->wy = wy; st->window = 1;
    for (u32 i = 0; i < PLOTS; i++) put_low(&field(g)[i], 0);
    for (u32 i = 0; i < pc->count; i++) {
        const Spot *s = &spot_at[pc->first + i];
        if (!in_window(st, s) || cleared(g, pc->first + i)) continue;
        u32 n = size_of(s->kind);
        for (u32 q = 0; q < n * n; q++)
            put_low(&field(g)[(s->py - wy + q / n) * COLS + s->px - wx + q % n], debris(s->kind + (n > 1 ? q : 0)));
    }
}
static u32 clamp(int v, int most) { return v < 0 ? 0 : v > most ? most : v; }
static void window_on(u8 *g, const Piece *pc, State *st, u32 px, u32 py) {
    note(g, pc, st);
    fill(g, pc, st, clamp((int)px - COLS / 2, pc->gw > COLS ? pc->gw - COLS : 0), clamp((int)py - ROWS / 2, pc->gh > ROWS ? pc->gh - ROWS : 0));
}

// the farm's own plots out of the field and back
static void keep_farm(u8 *g) {
    for (u32 i = 0; i < PLOTS; i++) { u32 v = field(g)[i]; for (u32 b = 0; b < 3; b++) BACKUP[3 * i + b] = v >> 8 * b; }
}
static void farm_back(u8 *g) {
    for (u32 i = 0; i < PLOTS; i++) put_low(&field(g)[i], BACKUP[3 * i] | BACKUP[3 * i + 1] << 8 | BACKUP[3 * i + 2] << 16);
}
static void leave(u8 *g) {
    State *st = STATE;
    if (!st->active) return;
    note(g, &piece_at[st->active - 1], st);
    farm_back(g); st->active = 0; st->window = 0;
}

// --- drawing: each spot as it is (in the window: as the field has it; else as the save does), the place's own copy of
// the debris tiles on layer 1, its cells solid but for weeds. The game's own drawing of plots does nothing in these
// places (it draws some by the farm's places); instead each frame, the spots the tools changed are drawn again.
static u16 ours(u16 w) {
    if ((w & 0x3FF) == 0x3FF) return 0x3FF;
    return ((w & 0x3FF) - FOMT_FIRST + TILE0) | (w & 0xC00) | ((w >> 12) + PAL_SHIFT) << 12;
}
static int present(u8 *g, const State *st, const Piece *pc, u32 i) {
    const Spot *s = &spot_at[pc->first + i];
    if (!st->window || !in_window(st, s)) return !cleared(g, pc->first + i);
    u32 v = field(g)[(s->py - st->wy) * COLS + s->px - st->wx];
    return (v >> 8 & 15) == 8 && family(v >> 2 & 63) == s->kind;
}
static void draw_spot(Map *m, const Piece *pc, u32 i, int on) {
    const Spot *s = &spot_at[pc->first + i]; State *st = STATE;
    u32 w = *(const u16 *)(map_info(m->index) + 0x20), n = size_of(s->kind);
    for (u32 q = 0; q < n * n; q++) {
        u32 v = debris(s->kind + (n > 1 ? q : 0));
        const u16 *pic = plot_picture(&v, 0, 0);
        u32 x = 2 * (s->px + q % n), y = 2 * (s->py + q / n);
        for (u32 r = 0; r < 2; r++)
            for (u32 c = 0; c < 2; c++) {
                u32 at = (y + r) * w + x + c;
                m->layer[1][at] = on ? ours(pic[2 + 2 * r + c]) : 0x3FF;
                if (on) m->codes[at] |= 1; else m->codes[at] &= ~1u;
            }
    }
    u8 *b = &st->drawn[(pc->first + i) / 8];
    *b = on ? *b | 1 << ((pc->first + i) & 7) : *b & ~(1 << ((pc->first + i) & 7));
    m->dirty = 1;
}
static void draw_all(Map *m, const Piece *pc) {
    for (u32 i = 0; i < pc->count; i++) draw_spot(m, pc, i, present(m->game, STATE, pc, i));
}
static void draw_changed(Map *m, const Piece *pc) {
    State *st = STATE;
    for (u32 i = 0; i < pc->count; i++) {
        int on = present(m->game, st, pc, i);
        if (on != (st->drawn[(pc->first + i) / 8] >> ((pc->first + i) & 7) & 1)) draw_spot(m, pc, i, on);
    }
}

// --- the hooks
__attribute__((naked, used)) static void original_draw(Map *m, u32 x, u32 y, const u32 *p, const u16 *pic) {
    __asm__("push {r4, r5, r6, r7, lr}\nmov r7, r10\nmov r6, r9\nmov r5, r8\npush {r5, r6, r7}\nsub sp, #12\n.hword 0x1c07\nstr r1, [sp]\n"
            "ldr r4, =0x080AA6E1\nbx r4\n.pool");
}
// 080AA6D0, the game's drawing of a plot
void patches_draw(Map *m, u32 x, u32 y, const u32 *p, const u16 *pic) {
    const Piece *pc = piece_of(m->location);
    if (pc) return;
    original_draw(m, x, y, p, pic);
}

// 0801C0F8, the plot a tool is used on: in a valley place, a spot's plot in the window (put where it is used)
int patches_plot(Scene *sc, const u16 *pos, Found *out) {
    u32 at = pos[0] & 0x3FF; const Piece *pc = piece_of(at); State *st = STATE;
    if (!pc) return ((PlotFn)OLD_PLOT)(sc, pos, out);
    if (!st->active || &piece_at[st->active - 1] != pc) return 0;
    const u8 *b = (const u8 *)pos;
    int x = (short)((pos[1] & 0x3FF) << 6 | b[1] >> 2) / 8, y = (short)((pos[2] & 0x3FF) << 6 | b[3] >> 2) / 8;
    if (x < 0 || y < 0) return 0;
    u32 px = x / 2, py = y / 2;
    if (px >= pc->gw || py >= pc->gh) return 0;
    u32 n = pc->grid[py * pc->gw + px];
    if (!n) return 0;
    u8 *g = *(u8 **)((u8 *)sc + 0x1038);
    const Spot *s = &spot_at[pc->first + n - 1];
    if (cleared(g, pc->first + n - 1)) return 0;
    if (!st->window || !in_window(st, s) || px < st->wx + 1 || py < st->wy + 1 || px + 2 > st->wx + COLS || py + 2 > st->wy + ROWS)
        window_on(g, pc, st, px, py);
    if (!in_window(st, s)) return 0;
    out->plot = &field(g)[(py - st->wy) * COLS + px - st->wx];
    out->tx = 2 * px; out->ty = 2 * py; out->px = px - st->wx; out->py = py - st->wy;
    return 1;
}

// the tools' "is this the farm?" (when they draw what they did): a valley place with spots is
u32 patches_farm(Scene *sc) {
    if (piece_of(sc->v->location(sc))) return 2;
    return ((FarmFn)OLD_FARM)(sc);
}

// a map is loaded: the farm's plots back first, unless it is the same place
void patches_load(Map *m, u32 a, u32 b, u32 c) {
    State *st = STATE; const Piece *pc = piece_of(m->location);
    if (st->active && (!pc || &piece_at[st->active - 1] != pc)) leave(m->game);
    ((LoadFn)OLD_LOAD)(m, a, b, c);
}
// its overlays: in a valley place with spots, the farm's plots kept and the place's debris drawn
void patches_overlay(Map *m) {
    ((MapFn)OLD_OVERLAY)(m);
    const Piece *pc = piece_of(m->location);
    if (!pc) return;
    u8 *g = m->game; State *st = STATE;
    ready(g);
    if (st->active && &piece_at[st->active - 1] != pc) leave(g);
    if (!st->active) { keep_farm(g); st->active = pc - piece_at + 1; st->window = 0; fill(g, pc, st, 0, 0); }
    else note(g, pc, st);                        // drawn again after a tool's sweep: what it cleared first
    draw_all(m, pc);
}

// each frame: the spots the tools changed drawn again; out of the places with spots, the farm's plots back
void patches_frame(Map *m) {
    u8 *g = m->game; State *st = STATE;
    if (g && st->active) {
        const Piece *pc = piece_of(m->location);
        if (pc == &piece_at[st->active - 1]) draw_changed(m, pc); else leave(g);
    }
    ((MapFn)OLD_FRAME)(m);
}

// the hammer's and the axe's effects, put where the field's plot is on the farm (tile 34 + 2 x, 22 + 2 y): in the window's place
void patches_effect(void *a, int x, int y, u32 kind) {
    State *st = STATE;
    if (st->active && st->window) { x += 16 * st->wx - 8 * 34; y += 16 * st->wy - 8 * 22; }
    effect(a, x, y, kind);
}

// the blessed hammer's and axe's full charge (in: the location; on the farm, 2, the whole field): here the whole place
static u32 sweep(Scene *sc, u32 at, void *data, u32 old) {
    const Piece *pc = piece_of(at); State *st = STATE;
    if (!pc || !st->active || &piece_at[st->active - 1] != pc) return ((SweepFn)old)(sc, at, data);
    u8 *g = *(u8 **)((u8 *)sc + 0x1038);
    u32 xs = pc->gw > COLS ? pc->gw - COLS : 0, ys = pc->gh > ROWS ? pc->gh - ROWS : 0, r = 0;
    for (u32 j = 0; j < 2; j++)
        for (u32 i = 0; i < 2; i++) {
            if ((i && !xs) || (j && !ys)) continue;
            note(g, pc, st); fill(g, pc, st, i ? xs : 0, j ? ys : 0);
            r |= ((SweepFn)old)(sc, 2, data);
        }
    return r;
}
u32 patches_hammer_sweep(Scene *sc, u32 at, void *data) { return sweep(sc, at, data, OLD_HAMMER_SWEEP); }
u32 patches_axe_sweep(Scene *sc, u32 at, void *data) { return sweep(sc, at, data, OLD_AXE_SWEEP); }

// the night: the farm's plots back, then some cleared spots grow back
void patches_day(u8 *farm, u32 weather, const void *date) {
    u8 *g = farm - 0x14;
    leave(g); ready(g);
    for (u32 n = 0; n < SPOTS; n++)
        if (cleared(g, n) && (rand_() >> 8) % regrow[kind_index(spot_at[n].kind)] == 0) set_cleared(g, n, 0);
    ((DayFn)OLD_DAY)(farm, weather, date);
}
