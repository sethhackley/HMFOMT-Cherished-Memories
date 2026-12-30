// The valley's yellow patches: FoMT's farm debris on them, cleared with FoMT's own tools (data: mod/ds/patches.py).
//
// The tools work on the farm's field (the plot one is used on: 0801C0F8), so while the farmer is in a valley place with
// spots a 43 x 25 window of its plots is in the field: the farm's own (their low 3 bytes; the top byte is the mod's
// STORE) wait in IWRAM and go back before another map is loaded, when a map's frame finds another place, and before the
// night. The window is put where a tool is used. The game's own drawing of plots does nothing there (some of it draws
// by the farm's places, some only on the farm): each frame the spots that changed are drawn again, in the place's own
// copy of the debris tiles, and a cell with debris on it is solid. Cleared spots are kept in the save, and so are the weeds,
// stones and branches the farmer puts down on the place's yellow plots (as on the farm's field; up to DROPS of them).
// The hammer's and the axe's breaking effects are put by the field's place on the farm: moved to the window's place. The
// blessed tools' full charge sweeps the whole field, on the farm only: here, the whole place, a window at a time.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define F(type, at) ((type)((at) | 1))

typedef struct { u32 location, index, camera[2]; u16 *layer[3]; u8 _1c[0x29 - 0x1C], dirty, _2a[2]; u32 *codes; u8 _30[0x94 - 0x30]; u8 *game; } Map;
typedef struct { u32 *plot; u16 tx, ty, px, py; } Found;
typedef struct Scene { const struct { u32 _0[5]; u32 (*location)(struct Scene *); } *v; Map *map; } Scene;
typedef struct { u8 px, py, kind; } Spot;
typedef struct { u16 location, first, count; u8 gw, gh; const u8 *grid, *open; } Piece;
typedef struct { u8 active, window, scan, put_x, put_y, spare[3]; u16 wx, wy; u8 drawn[(1024 + 7) / 8]; u8 shown[64][3]; } State;   // DROPS of them at most
// active: piece + 1; window: put in the field; drawn: a bit a spot, shown in the place; shown: the things put down, as drawn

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

// the save's bit for spot n (1: cleared); the things put down (3 bytes: piece + 1 | kind - 0x14 << 4, plot x, plot y)
#define DROP(g, k, b) STORE(g, DROP_AT + 2 + 3 * (k) + (b))
static void ready(u8 *g) {
    if (STORE(g, STORE_AT) != MAGIC_A || STORE(g, STORE_AT + 1) != MAGIC_B) {
        for (u32 i = 0; i < (SPOTS + 7) / 8; i++) STORE(g, BITS_AT + i) = 0;
        STORE(g, STORE_AT) = MAGIC_A; STORE(g, STORE_AT + 1) = MAGIC_B;
    }
    if (STORE(g, DROP_AT) != DROP_A || STORE(g, DROP_AT + 1) != DROP_B) {
        for (u32 i = 0; i < 3 * DROPS; i++) STORE(g, DROP_AT + 2 + i) = 0;
        STORE(g, DROP_AT) = DROP_A; STORE(g, DROP_AT + 1) = DROP_B;
    }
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
static int is_debris(u32 v) { return (v >> 8 & 15) == 8; }
static int small(u32 v) { return is_debris(v) && (v >> 2 & 63) >= 0x15 && (v >> 2 & 63) <= 0x17; }
static int is_open(const Piece *pc, u32 px, u32 py) { u32 n = py * pc->gw + px; return pc->open[n / 8] >> (n & 7) & 1; }
// the thing put down on a plot (its number), or -1
static int drop_at(u8 *g, const Piece *pc, u32 px, u32 py) {
    u32 me = pc - piece_at + 1;
    for (u32 k = 0; k < DROPS; k++)
        if ((DROP(g, k, 0) & 15) == me && DROP(g, k, 1) == px && DROP(g, k, 2) == py) return k;
    return -1;
}
// whether the farmer is putting something down (Weeds, Stones, Branches): the game asks for the plot twice, at 0801D8A2
// while it is in her hands (may it go there?), then at 0801D7CE with her hands already empty (put it there); the tools
// ask from elsewhere, so they find nothing on a bare yellow plot (a hoe there would till soil no one sees)
static int putting(u8 *g, u32 from) {
    const u8 *h = g + 0x1BD8 + 0x54;
    if (from == 0x0801D8A7) return h[0] == 1 && h[2] >= HELD_FIRST && h[2] <= HELD_LAST;
    return from == 0x0801D7D3;
}

// --- the window: which of the place's plots are in the field
static int in_window(const State *st, const Spot *s) {
    u32 n = size_of(s->kind);
    return s->px >= st->wx && s->py >= st->wy && s->px + n <= st->wx + COLS && s->py + n <= st->wy + ROWS;
}
// what the tools and the farmer did in the window, into the save: the spots (cleared, or there again), the things put down
static int spot_here(const Piece *pc, u32 px, u32 py, u32 v) {   // v on that plot is its spot's own (a 1-plot spot)
    u32 at = pc->grid[py * pc->gw + px];
    if (!at) return 0;
    const Spot *s = &spot_at[pc->first + at - 1];
    return size_of(s->kind) == 1 && is_debris(v) && family(v >> 2 & 63) == s->kind;
}
// something small put down on a yellow plot of the window (not a spot's own): kept (in a free drop)
static void put_down(u8 *g, const Piece *pc, State *st, u32 me, u32 px, u32 py) {
    if (px < st->wx || py < st->wy || px >= st->wx + COLS || py >= st->wy + ROWS || px >= pc->gw || py >= pc->gh) return;
    u32 v = field(g)[(py - st->wy) * COLS + px - st->wx];
    if (!small(v) || !is_open(pc, px, py) || spot_here(pc, px, py, v) || drop_at(g, pc, px, py) >= 0) return;
    for (u32 k = 0; k < DROPS; k++)
        if (!DROP(g, k, 0)) { DROP(g, k, 0) = me | ((v >> 2 & 63) - 0x14) << 4; DROP(g, k, 1) = px; DROP(g, k, 2) = py; return; }
}
static void sync(u8 *g, const Piece *pc, State *st, int all) {
    if (!st->window) return;
    for (u32 i = 0; i < pc->count; i++) {
        const Spot *s = &spot_at[pc->first + i];
        if (!in_window(st, s)) continue;
        u32 v = field(g)[(s->py - st->wy) * COLS + s->px - st->wx];
        set_cleared(g, pc->first + i, !(is_debris(v) && family(v >> 2 & 63) == s->kind));
    }
    u32 me = pc - piece_at + 1;
    for (u32 k = 0; k < DROPS; k++) {                  // those taken away, or now a spot's own
        if ((DROP(g, k, 0) & 15) != me) continue;
        u32 px = DROP(g, k, 1), py = DROP(g, k, 2);
        if (px < st->wx || py < st->wy || px >= st->wx + COLS || py >= st->wy + ROWS) continue;
        u32 v = field(g)[(py - st->wy) * COLS + px - st->wx];
        if (!small(v) || spot_here(pc, px, py, v)) DROP(g, k, 0) = 0;
        else DROP(g, k, 0) = me | ((v >> 2 & 63) - 0x14) << 4;
    }
    // those put down: the whole window looked through (1075 plots) only at the rare times all is gathered (leaving, the window
    // moved, a tool's sweep); each frame it halved the game's speed (Seth found the valley slow, 2026-12-23), and so did it for
    // the moments after something was put down: then only the plot it is put on (patches_plot's), for a while (st->scan)
    if (all) {
        for (u32 y = 0; y < ROWS && st->wy + y < pc->gh; y++)
            for (u32 x = 0; x < COLS && st->wx + x < pc->gw; x++) put_down(g, pc, st, me, st->wx + x, st->wy + y);
    } else if (st->scan) put_down(g, pc, st, me, st->put_x, st->put_y);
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
    u32 me = pc - piece_at + 1;
    for (u32 k = 0; k < DROPS; k++) {
        if ((DROP(g, k, 0) & 15) != me) continue;
        u32 px = DROP(g, k, 1), py = DROP(g, k, 2);
        if (px < wx || py < wy || px >= wx + COLS || py >= wy + ROWS) continue;
        put_low(&field(g)[(py - wy) * COLS + px - wx], debris(0x14 + (DROP(g, k, 0) >> 4)));
    }
}
static u32 clamp(int v, int most) { return v < 0 ? 0 : v > most ? most : v; }
static void window_on(u8 *g, const Piece *pc, State *st, u32 px, u32 py) {
    sync(g, pc, st, 1);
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
    sync(g, &piece_at[st->active - 1], st, 1);
    farm_back(g); st->active = 0; st->window = 0;
}

// --- drawing: each spot as it is (in the window: as the field has it; else as the save does), the place's own copy of
// the debris tiles on layer 1, its cells solid but for weeds. The game's own drawing of plots does nothing in these
// places (it draws some by the farm's places); instead each frame, the spots the tools changed are drawn again.
static u16 ours(u16 w) {
    if ((w & 0x3FF) == 0x3FF) return 0x3FF;
    return ((w & 0x3FF) - FOMT_FIRST + TILE0) | (w & 0xC00) | ((w >> 12) + PAL_SHIFT) << 12;
}
static int present(u8 *g, const Piece *pc, u32 i) { return !cleared(g, pc->first + i); }
// a plot's debris on layer 1 (kind 0: none), its cells solid
static void draw_plot(Map *m, u32 px, u32 py, u32 kind) {
    u32 w = *(const u16 *)(map_info(m->index) + 0x20), v = debris(kind);
    const u16 *pic = kind ? plot_picture(&v, 0, 0) : 0;
    for (u32 r = 0; r < 2; r++)
        for (u32 c = 0; c < 2; c++) {
            u32 at = (2 * py + r) * w + 2 * px + c;
            m->layer[1][at] = kind ? ours(pic[2 + 2 * r + c]) : 0x3FF;
            if (kind) m->codes[at] |= 1; else m->codes[at] &= ~1u;
        }
    m->dirty = 1;
}
static void draw_spot(Map *m, const Piece *pc, u32 i, int on) {
    const Spot *s = &spot_at[pc->first + i]; State *st = STATE;
    u32 n = size_of(s->kind);
    for (u32 q = 0; q < n * n; q++) draw_plot(m, s->px + q % n, s->py + q / n, on ? s->kind + (n > 1 ? q : 0) : 0);
    u8 *b = &st->drawn[(pc->first + i) / 8];
    *b = on ? *b | 1 << ((pc->first + i) & 7) : *b & ~(1 << ((pc->first + i) & 7));
}
// the things put down, drawn again where they changed (a spot's plot under one taken away: the spot again, if it is there)
static void draw_drops(Map *m, const Piece *pc) {
    State *st = STATE; u8 *g = m->game; u32 me = pc - piece_at + 1;
    for (u32 k = 0; k < DROPS; k++) {
        u8 now[3] = {DROP(g, k, 0), DROP(g, k, 1), DROP(g, k, 2)};
        if ((now[0] & 15) != me) now[0] = now[1] = now[2] = 0;
        u8 *was = st->shown[k];
        if (was[0] == now[0] && was[1] == now[1] && was[2] == now[2]) continue;
        if (was[0]) {
            draw_plot(m, was[1], was[2], 0);
            u32 n = pc->grid[was[2] * pc->gw + was[1]];
            if (n && (st->drawn[(pc->first + n - 1) / 8] >> ((pc->first + n - 1) & 7) & 1)) draw_spot(m, pc, n - 1, 1);
        }
        if (now[0]) draw_plot(m, now[1], now[2], 0x14 + (now[0] >> 4));
        was[0] = now[0]; was[1] = now[1]; was[2] = now[2];
    }
}
static void draw_all(Map *m, const Piece *pc) {
    State *st = STATE;
    for (u32 i = 0; i < pc->count; i++) draw_spot(m, pc, i, present(m->game, pc, i));
    for (u32 k = 0; k < DROPS; k++) st->shown[k][0] = st->shown[k][1] = st->shown[k][2] = 0;
    draw_drops(m, pc);
}
static void draw_changed(Map *m, const Piece *pc) {
    State *st = STATE;
    sync(m->game, pc, st, 0);
    if (st->scan) st->scan--;
    for (u32 i = 0; i < pc->count; i++) {
        int on = present(m->game, pc, i);
        if (on != (st->drawn[(pc->first + i) / 8] >> ((pc->first + i) & 7) & 1)) draw_spot(m, pc, i, on);
    }
    draw_drops(m, pc);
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
    u32 from = (u32)__builtin_return_address(0);
    u32 at = pos[0] & 0x3FF; const Piece *pc = piece_of(at); State *st = STATE;
    if (!pc) return ((PlotFn)OLD_PLOT)(sc, pos, out);
    if (!st->active || &piece_at[st->active - 1] != pc) return 0;
    const u8 *b = (const u8 *)pos;
    int x = (short)((pos[1] & 0x3FF) << 6 | b[1] >> 2) / 8, y = (short)((pos[2] & 0x3FF) << 6 | b[3] >> 2) / 8;
    if (x < 0 || y < 0) return 0;
    u32 px = x / 2, py = y / 2;
    if (px >= pc->gw || py >= pc->gh) return 0;
    u32 n = pc->grid[py * pc->gw + px];
    if (!n && !is_open(pc, px, py)) return 0;
    u8 *g = *(u8 **)((u8 *)sc + 0x1038);
    const Spot *s = n ? &spot_at[pc->first + n - 1] : 0;
    // something there (in the window: as the field has it), or the farmer putting something down on a yellow plot
    int there = st->window && px >= st->wx && py >= st->wy && px < st->wx + COLS && py < st->wy + ROWS
        ? is_debris(field(g)[(py - st->wy) * COLS + px - st->wx])
        : (s && !cleared(g, pc->first + n - 1)) || drop_at(g, pc, px, py) >= 0;
    int put = putting(g, from);
    if (put) { st->scan = 120; st->put_x = px; st->put_y = py; }   // what she puts down lands there in a moment (sync)
    if (!there && !put) return 0;
    if (s && !there) s = 0;                          // putting down on a cleared spot's plot: just that plot
    if (!st->window || (s && !in_window(st, s)) || px < st->wx + 1 || py < st->wy + 1 || px + 2 > st->wx + COLS || py + 2 > st->wy + ROWS)
        window_on(g, pc, st, px, py);
    if (s ? !in_window(st, s) : (px < st->wx || py < st->wy || px >= st->wx + COLS || py >= st->wy + ROWS)) return 0;
    out->plot = &field(g)[(py - st->wy) * COLS + px - st->wx];
    out->tx = 2 * px; out->ty = 2 * py; out->px = px - st->wx; out->py = py - st->wy;
    return 1;
}

// 08025294, whether the farmer, running into something solid, jumps over it (dir: the way; r: where they stand, x0, y0, x1, y1):
// the game's own only on the farm's field, whatever is in the way, if there is room behind it. The same on the valley's yellow
// plots (Seth, 2026-12-30), but only over what lies on them: not a hedge, a fence or the river
typedef struct { short x0, y0, x1, y1; } Rect;
#define blocked F(int (*)(const void *, const Rect *), 0x080AC070)      // (1: something solid in it)
static int lies_on(u8 *g, const Piece *pc, u32 px, u32 py) {
    const State *st = STATE;
    if (px >= pc->gw || py >= pc->gh) return 0;
    if (st->window && px >= st->wx && py >= st->wy && px < st->wx + COLS && py < st->wy + ROWS)
        return is_debris(field(g)[(py - st->wy) * COLS + px - st->wx]);
    u32 n = pc->grid[py * pc->gw + px];
    return (n && !cleared(g, pc->first + n - 1)) || drop_at(g, pc, px, py) >= 0;
}
int patches_jump(const u8 *f, const void *map, int dir, const Rect *r) {
    u32 at = *(const u16 *)(f + 4) & 0x3FF; const Piece *pc = 0; Rect to = {r->x0, r->y0, r->x1, r->y1};   // (by its parts: no memcpy here)
    if (at != 2 && (!(pc = piece_of(at)) || !STATE->active || &piece_at[STATE->active - 1] != pc)) return 0;
    if (at == 2 && !(r->x1 > 271 && r->x0 < 961 && r->y1 > 175 && r->y0 < 577)) return 0;      // (the field's sides, as the game's)
    int n = 16 + (dir < 2 ? r->y1 - r->y0 : r->x1 - r->x0);
    if (dir == 1 || dir == 2) n = -n;
    if (dir < 2) to.y0 += n, to.y1 += n; else to.x0 += n, to.x1 += n;
    if (blocked(map, &to)) return 0;
    if (!pc) return 1;
    u8 *g = *(u8 **)(*(u8 *const *)f + 0x1038);
    int any = 0, x0 = r->x0 < to.x0 ? r->x0 : to.x0, x1 = r->x1 > to.x1 ? r->x1 : to.x1, y0 = r->y0 < to.y0 ? r->y0 : to.y0, y1 = r->y1 > to.y1 ? r->y1 : to.y1;
    for (int y = y0 >> 3; y < (y1 + 7) >> 3; y++)
        for (int x = x0 >> 3; x < (x1 + 7) >> 3; x++) {
            Rect cell = {8 * x, 8 * y, 8 * x + 8, 8 * y + 8};
            if (!blocked(map, &cell)) continue;
            if (!lies_on(g, pc, x / 2, y / 2)) return 0;
            any = 1;
        }
    return any;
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
    else sync(g, pc, st, 1);                        // drawn again after a tool's sweep: what it cleared first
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
            sync(g, pc, st, 1); fill(g, pc, st, i ? xs : 0, j ? ys : 0);
            r |= ((SweepFn)old)(sc, 2, data);
        }
    return r;
}
u32 patches_hammer_sweep(Scene *sc, u32 at, void *data) { return sweep(sc, at, data, OLD_HAMMER_SWEEP); }
u32 patches_axe_sweep(Scene *sc, u32 at, void *data) { return sweep(sc, at, data, OLD_AXE_SWEEP); }

// the night: the farm's plots back, then some cleared spots grow back (not under something put down)
static int covered(u8 *g, u32 n) {
    const Piece *pc = piece_at;
    while (pc + 1 < piece_at + PIECES && n >= pc[1].first) pc++;
    const Spot *s = &spot_at[n]; u32 k = size_of(s->kind);
    for (u32 q = 0; q < k * k; q++) if (drop_at(g, pc, s->px + q % k, s->py + q / k) >= 0) return 1;
    return 0;
}
void patches_day(u8 *farm, u32 weather, const void *date) {
    u8 *g = farm - 0x14;
    leave(g); ready(g);
    for (u32 n = 0; n < SPOTS; n++)
        if (cleared(g, n) && !covered(g, n) && (rand_() >> 8) % regrow[kind_index(spot_at[n].kind)] == 0) set_cleared(g, n, 0);
    ((DayFn)OLD_DAY)(farm, weather, date);
}
