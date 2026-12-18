/* The "boy or girl" page of a new game, shown before the naming pages, and the farmer on the "Is this OK?" page after
 * them (summary_hook, jumped to from 0x08005174). The page runs on the game's own screen object and
 * uses its background, font and farmer sprites. gender_hook (bottom) is jumped to from 0x08004CB4, see build.py. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed short s16;
#define FN(ret, addr, ...) ((ret (*)(__VA_ARGS__))(addr | 1))
#define screen_new    FN(void, 0x080084DC, void *, const u16 *)
#define screen_free   FN(void, 0x080086BC, void *, int)
#define screen_blank  FN(void, 0x08008724, void *)
#define screen_frame  FN(void, 0x080087C8, void *)            /* waits for VBlank and updates the registers */
#define screen_input  FN(void, 0x080088B8, void *)
#define screen_keys   FN(u16, 0x080088D4, void *)             /* newly pressed or repeating */
#define copy          FN(void, 0x08008E64, const void *, void *, u32)
#define play_sound    FN(void, 0x08008DB8, int)
#define tiles_clear   FN(void, 0x0804E7A0, u32, void *, int)
#define tiles_print   FN(void, 0x0804E8F0, u32, void *, int, int, const char *)
#define draw_window   FN(void, 0x08051320, void *, int, int, int, int, int, int)

#define PATTERN       (*(const void **)0x080F9F70)            /* the yellow background */
#define PATTERN_SIZE  (*(u32 *)0x080F9F74)
#define PATTERN_PAL   (*(const void **)0x080F9F78)
#define BG_PAL        ((volatile u16 *)0x05000000)
#define OBJ_PAL       ((volatile u16 *)0x05000200)
#define BG_TILES      ((u32 *)0x06000000)
#define OBJ_TILES     ((u32 *)0x06010000)
#define TEXT_MAP      ((volatile u16 *)0x0600C000)
#define PATTERN_MAP   ((void *)0x0600F800)
#define OAM           ((volatile u16 *)0x07000000)

#define CHOICE        (*(volatile u32 *)0x03000CE4)           /* 1 = girl; map_hook puts it in the new game's flags */
#define CLOCK         (*(volatile u32 *)0x03000CE8)           /* walking time on the "Is this OK?" page */
#define STAND 402
#define WALK 454
#define ORANGE 0x027F
#define FILL 5                                                /* a colour the font does not use */
enum { A = 1, START = 8, RIGHT = 16, LEFT = 32 };

/* Sprite pack: see add_girl in build.py */
struct pack { const u16 *anims, *frames, *oam; const u32 *tiles; const u16 *pals, *steps; };

static void open_pack(struct pack *p, const u8 *at)
{
    static const u8 size[7] = {4, 16, 8, 32, 32, 8, 4};
    const void *part[7];
    for (int i = 0; i < 7; i++) {
        part[i] = at + 4;
        at += 4 + *(const u16 *)at * size[i];
    }
    p->anims = part[0]; p->frames = part[1]; p->oam = part[2]; p->tiles = part[3]; p->pals = part[4]; p->steps = part[6];
}

/* Half a step per pixel = double size; 31 is mirrored. The game resets these every frame. */
static void set_scaling(void)
{
    for (int m = 30; m < 32; m++) {
        OAM[m * 16 + 3] = m & 1 ? -128 : 128; OAM[m * 16 + 7] = 0; OAM[m * 16 + 11] = 0; OAM[m * 16 + 15] = 128;
    }
}

/* Draws one farmer at double size, feet a little below y. Slots 0-3 pick its sprites, tiles and palette;
 * the naming pages' own sprites (the hand) come first, so there only slot 3, the last, is free. */
static void draw_farmer(const struct pack *p, int slot, int x, int y, int anim, int time)
{
    const u16 *a = p->anims + anim * 2, *s = p->steps + a[1] * 2;
    if (a[0] > 1) {
        int total = 0;
        for (int i = 0; i < a[0]; i++) total += s[i * 2 + 1];
        while (time >= total) time -= total;
        while (time >= s[1]) { time -= s[1]; s += 2; }
    }
    const u16 *f = p->frames + s[0] * 8;            /* objects, first, tiles, first, palettes, first */
    copy(p->tiles + f[3] * 8, OBJ_TILES + slot * 320 * 8, f[2] * 32);
    copy(p->pals + f[5] * 16, (void *)(OBJ_PAL + slot * 4 * 16 + 16), f[4] * 32);
    for (int i = 0; i < 20; i++) {
        volatile u16 *o = OAM + (slot * 32 + i) * 4;
        if (i >= f[0]) { o[0] = 0x200; continue; }
        const u16 *q = p->oam + (f[1] + i) * 4;
        int dy = q[0] & 0xFF, dx = q[1] & 0x1FF, flip = q[1] >> 12 & 1;
        if (dy > 127) dy -= 256;
        if (dx > 255) dx -= 512;
        o[0] = (q[0] & 0xF000) | 0x300 | ((y + dy * 2) & 0xFF);
        o[1] = (q[1] & 0xC000) | (30 + flip) << 9 | ((x + dx * 2) & 0x1FF);
        o[2] = ((q[2] + slot * 320) & 0x3FF) | ((q[2] >> 12) + slot * 4 + 1) << 12;
    }
}

/* Prints text as tiles `at`.. and again with an orange background behind it, then returns its width. */
static int make_label(int at, const char *text)
{
    int w = 0;
    while (text[w]) w++;
    u32 *t = BG_TILES + at * 8;
    tiles_clear(w | 2 << 16, t, 0);
    tiles_print(w | 2 << 16, t, 0, 0, text);
    for (int i = 0; i < w * 2 * 8; i++) {
        u32 v = t[i];
        for (int k = 0; k < 32; k += 4)
            if (!(v >> k & 15)) v |= FILL << k;
        t[w * 2 * 8 + i] = v;
    }
    return w;
}

static void put_label(int at, int w, int x, int y, int lit)
{
    for (int i = 0; i < w * 2; i++)
        TEXT_MAP[(y + i / w) * 32 + x + i % w] = at + i + (lit ? w * 2 : 0);
}

static int page(int girl)
{
    static const u16 repeat[2] = {30, 1};
    struct pack farmer[2];
    void *screen[4];
    open_pack(&farmer[0], (const u8 *)0x0858BA28);
    open_pack(&farmer[1], (const u8 *)GIRL_PACK);
    screen_new(screen, repeat);
    screen_blank(screen);
    volatile u16 *reg = (volatile u16 *)((u8 *)screen[0] + 0x34);   /* copy of the display registers */

    for (int i = 0; i < 128; i++) OAM[i * 4] = 0x200;
    copy(PATTERN, (void *)0x06004B00, PATTERN_SIZE);
    copy(PATTERN_PAL, (void *)0x05000000, 32);
    BG_PAL[FILL] = ORANGE;
    for (int i = 0; i < 8; i++) BG_TILES[i] = 0;
    int ask = 1, w_ask = make_label(ask, "Are you a boy or a girl?");
    int boy = ask + w_ask * 4, w_boy = make_label(boy, "Boy");
    int lass = boy + w_boy * 4, w_lass = make_label(lass, "Girl");
    for (int i = 0; i < 32 * 32; i++) TEXT_MAP[i] = 0;
    draw_window(PATTERN_MAP, 0, 0, 30, 20, 0x258, 0);
    put_label(ask, w_ask, 3, 2, 0);

    reg[0] = 0x1640 | 0x80;                                        /* BG1, BG2 and sprites, as on the naming pages */
    reg[0x0A / 2] = 0x1841; reg[0x0C / 2] = 0x1F01;
    reg[0x50 / 2] = 0xBF;                                          /* fade to white */

    int fade = 16, leaving = 0, time = 0;
    do {
        reg[0x54 / 2] = fade; reg[0x4C / 2] = (fade >> 1) * 0x11;
        screen_frame(screen);
        set_scaling();
        for (int i = 0; i < 2; i++)
            draw_farmer(&farmer[i], i, i ? 168 : 68, 96, i == girl ? WALK : STAND, i == girl ? time : 0);
        put_label(boy, w_boy, 7, 15, !girl);
        put_label(lass, w_lass, 19, 15, girl);
        reg[0] &= ~0x80;
        screen_input(screen);
        time++;
        if (time == 4800) time = 0;
        if (leaving) { fade++; continue; }
        if (fade) { fade--; continue; }
        int keys = screen_keys(screen);
        if (keys & (LEFT | RIGHT)) {
            int to = keys & RIGHT ? 1 : 0;
            if (to != girl) { girl = to; time = 0; play_sound(0xCB); }
        } else if (keys & (A | START)) {
            play_sound(0x6A); leaving = 1;
        }
    } while (fade <= 16);
    for (int i = 0; i < 128; i++) OAM[i * 4] = 0x200;
    screen_free(screen, 2);
    return girl;
}

__attribute__((used)) void gender_page(void)
{
    CHOICE = page(CHOICE == 1);
}

/* Every frame of the "Is this OK?" page: the chosen farmer walks in the empty part of the box */
__attribute__((used)) void summary_frame(void *screen)
{
    struct pack farmer;
    screen_frame(screen);
    open_pack(&farmer, (const u8 *)(CHOICE == 1 ? GIRL_PACK : 0x0858BA28));
    set_scaling();
    CLOCK = CLOCK < 47 ? CLOCK + 1 : 0;                            /* one walking cycle */
    draw_farmer(&farmer, 3, 200, 150, WALK, CLOCK);
}

/* The opening flashback has just unpacked its pictures (20 maps in front of maps_end). For a girl, use her version
 * of the tiles and of the 10 people layers, and fill in the words that depend on the farmer. See flashback.py. */
__attribute__((used)) void flashback_loaded(u8 *maps_end)
{
    const u8 *game = *(const u8 *volatile *)0x03000CE0;            /* kept by map_hook */
    int girl = (u32)game >> 24 == 2 && game[0x21B3] >> 6 == 1;
    copy((const u8 *)FLASH_WORDS + girl * FLASH_WORDS_SIZE, (void *)FLASH_WORDS_RAM, FLASH_WORDS_SIZE);
    if (!girl) return;
    copy((const void *)FLASH_TILES, (void *)0x06000000, FLASH_TILES_SIZE);
    for (int i = 0; i < 10; i++)
        copy((const u8 *)FLASH_MAPS + i * 0x500, maps_end - 20 * 0x500 + (i * 2 + 1) * 0x500, 0x500);
}

/* Replaces the first 10 bytes of the naming loop: name_entry(r6, "Your ", r10) */
__asm__(".syntax unified\n.thumb\n.global gender_hook\n.thumb_func\ngender_hook:\n"
        "bl gender_page\nadds r0, r6, #0\nldr r1, =0x080E8934\nmov r2, r10\nldr r3, =0x08007079\n"
        "bl 1f\nldr r3, =0x08004CBF\n1: bx r3\n.pool\n"
        ".global flashback_hook\n.thumb_func\nflashback_hook:\n"     /* the end of func_0805FBB8 */
        "adds r0, r6, #0\nbl flashback_loaded\nadd sp, #4\npop {r4, r5, r6}\npop {r0}\nbx r0\n"
        ".global summary_hook\n.thumb_func\nsummary_hook:\n"
        "adds r0, r6, #0\nbl summary_frame\nadds r0, r6, #0\nldr r3, =0x0800517D\nbx r3\n.pool\n.syntax divided\n");
