// The rock piles by the valley's waterfall (Seth, 2026-12-29; mod/ds/rocks.py), broken with the Legendary Sword: HMDS's scripts 644 and 643.
// Part of mine.c. Which are gone is kept in the save's tail (Mine's rocks, a bit a pile). Two moments of the scene FoMT's scripts
// have nothing for are drawn here, over the picture as it stands: the farmer's eyes in a band across the screen, and the pile
// bursting. Each holds the game for as long as it lasts (its music goes on), with objects, tiles and colours nobody on the
// screen uses, and puts all of them back.
extern const u32 rocks_band[], rocks_faces[], rocks_burst[];             // tiles: 4 objects of 64 x 32; the boy's and the girl's three
extern const u16 rocks_pals[4][16];                                      // (64, 32 and 16 wide, 32 high); the burst's, two of 64 x 64, two of 32 x 32
typedef struct { u16 location, x, y, w; int bx, by; } Pile;              // its place, its cells (6 x 6), the place's width, where it bursts
static const Pile piles[2] = { PILES };
#define REG(a) (*(volatile u16 *)(0x04000000 + (a)))
#define OAM_ ((volatile u16 *)0x07000000)
#define OBJ_VRAM ((volatile u32 *)0x06010000)
#define OBJ_PAL_ ((volatile u16 *)0x05000200)

static void rocks_clear(u8 *map, u32 p) {                                // its cells: nothing on layer 1, open ground
    const Pile *a = &piles[p]; u16 *layer = *(u16 **)(map + 0x14); u32 *codes = *(u32 **)(map + 0x2C); static const u16 press[2] = { ROCK_SCRIPTS };
    for (u32 y = 0; y < 6; y++) for (u32 x = 0; x < 6; x++) {
        u32 at = (a->y + y) * a->w + a->x + x; layer[at] = 0x3FF;
        if (codes[at] >> 17 == press[p]) codes[at] = 0;
    }
    map[0x29] = 1;                                                       // (the picture made again)
}
__attribute__((used)) void rocks_overlay(u8 *map) {                      // a map put up
    F(void (*)(u8 *), OLD_OVERLAY)(map); const u8 *g = *(u8 **)(map + 0x94);
    if (g) for (u32 p = 0; p < 2; p++) if (*(u32 *)map == piles[p].location && M(g)->rocks >> p & 1) rocks_clear(map, p);
}

// --- what is borrowed from the picture
enum { BLOCKS = 7, SPRITES = 12 };
typedef struct { u16 oam[512], pal[2][16], control; u8 rows[2], blocks; u16 tile[BLOCKS], size[BLOCKS]; u32 used[32]; u32 *kept; } Stage;
static void vblank(void) { while (REG(6) >= 160) ; while (REG(6) < 160) ; }
static int objects(int shape, int size) { static const u8 n[3][4] = { { 1, 4, 16, 64 }, { 2, 4, 8, 32 }, { 2, 4, 8, 32 } }; return shape < 3 ? n[shape][size] : 0; }
static Stage *stage_open(const u16 *sizes, u32 n) {                      // n blocks of tiles, two rows of colours. 0: no room, no picture
    Stage *s = new_(sizeof(Stage)); u32 rows = 0, all = 0; if (!s) return 0;
    for (int i = 0; i < 32; i++) s->used[i] = 0;
    vblank(); s->control = REG(0);
    for (int i = 0; i < 512; i++) s->oam[i] = OAM_[i];
    for (int i = 0; i < 128; i++) {
        const u16 *o = &s->oam[4 * i]; if ((o[0] & 0x300) == 0x200) continue;
        u32 t = o[2] & 0x3FF, k = objects(o[0] >> 14, o[1] >> 14); rows |= 1 << (o[2] >> 12);
        for (; k-- && t < 1024; t++) s->used[t >> 5] |= 1u << (t & 31);
    }
    int r = 0; for (int i = 15; i >= 0 && r < 2; i--) if (!(rows >> i & 1)) s->rows[r++] = i;
    s->blocks = 0; u32 t = 0;
    for (u32 b = 0; b < n; b++) {
        u32 len = 0;
        for (; t < 1024 && len < sizes[b]; t++) len = s->used[t >> 5] >> (t & 31) & 1 ? 0 : len + 1;
        if (len < sizes[b]) break;
        s->tile[b] = t - len; s->size[b] = len; all += len; s->blocks++;
    }
    s->kept = r == 2 && s->blocks == n ? new_(32 * all) : 0;
    if (!s->kept) { delete_(s); return 0; }
    u32 *to = s->kept;
    for (u32 b = 0; b < n; b++) for (int i = 0; i < 8 * s->size[b]; i++) *to++ = OBJ_VRAM[8 * s->tile[b] + i];
    for (int j = 0; j < 2; j++) for (int i = 0; i < 16; i++) s->pal[j][i] = OBJ_PAL_[16 * s->rows[j] + i];
    return s;
}
static void stage_sprites(const Stage *s, const u16 (*o)[3], int n) {    // n objects in front of the picture's own (in the blank)
    for (int i = 0; i < 128; i++) for (int k = 0; k < 3; k++) OAM_[4 * i + k] = i < n ? o[i][k] : s->oam[4 * (i - n) + k];
}
static void stage_close(Stage *s) {
    vblank(); stage_sprites(s, 0, 0); REG(0) = s->control; REG(0x50) = 0; REG(0x54) = 0;
    for (int j = 0; j < 2; j++) for (int i = 0; i < 16; i++) OBJ_PAL_[16 * s->rows[j] + i] = s->pal[j][i];
    const u32 *from = s->kept;
    for (u32 b = 0; b < s->blocks; b++) for (int i = 0; i < 8 * s->size[b]; i++) OBJ_VRAM[8 * s->tile[b] + i] = *from++;
    delete_(s->kept); delete_(s);
}
static void stage_colours(const Stage *s, int j, const u16 *pal) { for (int i = 0; i < 16; i++) OBJ_PAL_[16 * s->rows[j] + i] = pal[i]; }
static void stage_tiles(const Stage *s, u32 b, const u32 *from) { for (int i = 0; i < 8 * s->size[b]; i++) OBJ_VRAM[8 * s->tile[b] + i] = from[i]; }

// --- the farmer's eyes (HMDS's natives C0-C8, by its frames): the screen darkens, a line shoots across and opens into a band of
// streaks, the eyes slide in, stay, and are gone; mirrored for one who faces right
enum { TOP = 64, WHITE = ROCKS_WHITE, FACE_AT = 64 };
static void band_tiles(const Stage *s, int half) {                       // the band open by half rows to each side of its middle
    for (u32 i = 0; i < 4 * 32; i++) for (int l = 0; l < 8; l++) {
        int row = 8 * (i / 8 % 4) + l; OBJ_VRAM[8 * (s->tile[i / 32] + i % 32) + l] = row >= 16 - half && row < 16 + half ? rocks_band[8 * i + l] : 0;
    }
}
static void line_tiles(const Stage *s, int from, int to) {               // a white line, two rows high, over these columns of tiles
    for (u32 i = 0; i < 4 * 32; i++) for (int l = 0; l < 8; l++) {
        int c = 8 * (i / 32) + i % 8, row = 8 * (i / 8 % 4) + l; OBJ_VRAM[8 * (s->tile[i / 32] + i % 32) + l] = (row == 15 || row == 16) && c >= from && c < to ? WHITE * 0x11111111u : 0;
    }
}
static int put(u16 (*o)[3], int n, int x, int w, int shape, int size, u32 tile, u32 row, int mirror) {
    if (mirror) x = 240 - x - w;
    if (x <= -w || x >= 240) return n;
    o[n][0] = TOP | shape << 14; o[n][1] = (x & 511) | size << 14 | mirror << 12; o[n][2] = tile | row << 12; return n + 1;
}
static void eyes(const u8 *g, int mirror) {
    static const u16 sizes[7] = { 32, 32, 32, 32, 32, 16, 8 }; Stage *s = stage_open(sizes, 7); if (!s) return;
    int girl = g[0x21B3] >> 6 == 1; const u32 *face = rocks_faces + girl * 8 * 56; u16 o[SPRITES][3];
    vblank(); stage_colours(s, 0, rocks_pals[0]); stage_colours(s, 1, rocks_pals[1 + girl]);
    stage_tiles(s, 4, face); stage_tiles(s, 5, face + 8 * 32); stage_tiles(s, 6, face + 8 * 48);
    line_tiles(s, 0, 0);
    // the frames: 0 darker, 8 the line, 17 it opens, 22 the eyes come, 34 they stay, 77 they go, 85 it closes, 89 the line goes, 99 lighter
    enum { LINE = 8, OPEN = 17, COME = 22, STAY = 34, GO = 77, SHUT = 85, LEAVE = 89, LIGHT = 99, END = 107 };
    static const u8 opening[4] = { 5, 9, 13, 16 }, closing[4] = { 12, 8, 4, 1 };
    for (int f = 0, roll_ = 0; f < END; f++) {
        int from = 0, to = 240, half = 0, n = 0;
        if (f < LINE || f >= LIGHT) to = 0;
        else if (f < OPEN) { to = 32 * (f - LINE + 1); half = 1; }
        else if (f < SHUT) half = opening[f - OPEN < 4 ? f - OPEN : 3];
        else if (f < LEAVE) half = closing[f - SHUT];
        else { from = 32 * (f - LEAVE + 1); half = 1; }
        if (to > 240) to = 240;
        if (from >= 240) from = to = 0;
        int streaks = f >= OPEN && f < LEAVE - 1;
        if (f >= COME && f < SHUT - 2) {
            int x = f < STAY ? FACE_AT - 16 * (STAY - 1 - f) : f < GO ? FACE_AT : FACE_AT + 32 * (f - GO + 1);
            n = put(o, n, x, 64, 1, 3, s->tile[4], s->rows[1], mirror); n = put(o, n, x + 64, 32, 0, 2, s->tile[5], s->rows[1], mirror);
            n = put(o, n, x + 96, 16, 2, 2, s->tile[6], s->rows[1], mirror);
        }
        roll_ = streaks ? (roll_ + 12) & 255 : 0;
        if (to) for (int i = 0; i < 5; i++) n = put(o, n, 64 * i - (roll_ & 63), 64, 1, 3, s->tile[(i + (roll_ >> 6)) & 3], s->rows[0], mirror);
        vblank(); stage_sprites(s, o, n);
        int dark = f < LINE ? f + 1 : f >= LIGHT ? END - 1 - f : 8;
        REG(0x50) = 0xFF; REG(0x54) = dark; REG(0x48) = 0x1F; REG(0x4A) = 0x3F;
        int a = mirror ? 240 - to : from, b = mirror ? 240 - from : to;
        REG(0x40) = a << 8 | b; REG(0x44) = (TOP + 16 - half) << 8 | (TOP + 16 + half);
        REG(0) = to ? (s->control & 0x1FFF) | 0x2000 : s->control & 0x1FFF;
        if (to && !streaks) line_tiles(s, from / 8, to / 8); else if (streaks && (f < OPEN + 4 || f >= SHUT)) band_tiles(s, half);
    }
    stage_close(s);
}

// --- the pile bursts (HMDS's effects 10 and 7 of its item/break.bin, two pictures each)
static void burst(const u8 *map, u32 p) {
    static const u16 sizes[4] = { 64, 64, 16, 16 }; static const signed char bits[7][4] = { BURST };        // when, which (0 the whole, 1 a part), where
    Stage *s = stage_open(sizes, 4); if (!s) return;
    static const u8 lasts[2][2] = { { 8, 14 }, { 6, 12 } }; static const signed char at[2][2] = { BURST_AT };
    int cx = *(const short *)(map + 10), cy = *(const short *)(map + 14); const u32 *t = rocks_burst; u16 o[SPRITES][3];
    vblank(); stage_colours(s, 0, rocks_pals[3]);
    for (u32 b = 0; b < 4; b++) { stage_tiles(s, b, t); t += 8 * sizes[b]; }
    for (int f = 0; f < BURST_END; f++) {
        int n = 0;
        for (int i = 6; i >= 0; i--) {
            const signed char *e = bits[i]; int k = e[1], age = f - e[0]; if (age < 0 || age >= lasts[k][1]) continue;
            int x = piles[p].bx + e[2] + at[k][0] - cx, y = piles[p].by + e[3] + at[k][1] - cy, side = k ? 32 : 64; if (x <= -side || x >= 240 || y <= -side || y >= 160) continue;
            o[n][0] = y & 255; o[n][1] = (x & 511) | (k ? 2 : 3) << 14; o[n++][2] = s->tile[2 * k + (age >= lasts[k][0])] | s->rows[0] << 12;
        }
        vblank(); stage_sprites(s, o, n);
    }
    stage_close(s);
}

static int sword_held(const u8 *g) { return g[0x1C35] && g[0x1C34] == 82; }
static void rocks_do(const u8 *engine, u8 *g, u32 what) {                // the scripts': 1 the eyes, 2 mirrored, 4 + p pile p is gone, 6 + p it bursts, 8 the place's own music
    u8 *world = *(u8 *const *)(engine + 0x354), *scene = world ? *(u8 **)(*(u8 **)(world + 4) + 0xA8) : 0;      // (as 08012114, an entity's
    if (!scene) return;                                                  // facing, finds it)
    u8 *map = *(u8 **)(scene + 4);
    if (what - 1 < 2) { eyes(g, what - 1); return; }
    if (what == 8) F(void (*)(u8 *), 0x0801DB58)(scene);                   // (as FoMT does on coming in)
    if (what - 4 >= 4) return;
    u32 p = what & 1; if (*(u32 *)map != piles[p].location || *(u8 **)(map + 0x94) != g) return;
    if (what < 6) { M(g)->rocks |= 1 << p; rocks_clear(map, p); } else burst(map, p);
}
