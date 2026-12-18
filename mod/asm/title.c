/* The title screen (Seth's wish): the girl runs in behind the boy and does what he does, and "Cherished Memories"
 * grows into place under the sign. Built by mod/title.py. The scene is the object made at 0x08000914. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed short s16;
#define FN(ret, addr, ...) ((ret (*)(__VA_ARGS__))(addr | 1))
#define copy        FN(void, 0x08008E64, const void *, void *, u32)
#define sprite_new  FN(void, 0x0805E824, void *, const void *, int, int)
#define sprite_step FN(int, 0x0805E8F0, void *)
#define draw_shadow FN(void, 0x080035C0, void *, int, int, int)
#define draw_parts  FN(void, 0x0805E99C, void *, const void *, int, const void *)
#define OBJ_TILES   ((u8 *)0x06010000)
#define OBJ_PAL     ((volatile u16 *)0x05000200)

typedef struct { u32 vtable; const u16 *anims, *frames, *oam; const u8 *tiles, *pals; const void *affine; const u16 *steps; } Pack;
typedef struct { const Pack *pack; const u16 *steps; u32 count; u16 step, time, speed; u8 fresh; u32 result; int x, y; } Sprite;
typedef struct { Sprite s; int x; u16 frame, buffer; } Girl;         /* behind the scene object, made longer for it */
typedef struct { s16 x, y, pal, tile, order; u32 _c; u8 flip, matrix; u32 scaled; u8 _18; } Params;

#define BOY(scene)   ((Sprite *)(scene + 0x6AA0))
#define GIRL(scene)  ((Girl *)(scene + 0x6D34))
#define STATE(scene) (*(s16 *)(scene + 0x6D32))                      /* 4 he runs, 5 looks around, 6 whistles, 10 the words grow, 12 all there */
#define PALETTE 9                                                    /* the only one the title screen leaves free */
#define WORDS 474                                                    /* tiles: a second copy of the logo that is never drawn */
enum { RUN = 352, SPEED = 0xB000, BOY_FROM = 255 << 16, BEHIND = 24 << 16, HER_PLACE = 120 << 16, WORDS_Y = 94 };

#include "title_data.h"                                              /* gold[], words[], words_parts[] */

__attribute__((naked)) static void setup(u8 *scene) {                /* 0x080019D8 and 0x080024E0 begin alike */
    asm("push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, r9\n mov r5, r8\n ldr r3, =0x080019E1\n bx r3\n .pool");
}
__attribute__((naked)) static void draw(u8 *scene) {
    asm("push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, r9\n mov r5, r8\n ldr r3, =0x080024E9\n bx r3\n .pool");
}

void title_setup(u8 *scene) {
    const Pack *pack = (const Pack *)GIRL_SPRITE; Girl *g = GIRL(scene);
    setup(scene);
    sprite_new(&g->s, pack, RUN, 0x100);
    g->x = BOY_FROM + BEHIND; g->frame = 0xFFFF; g->buffer = 0;
    BOY(scene)->x = BOY_FROM;
    copy(pack->pals + pack->frames[g->s.steps[0] * 8 + 5] * 32, (void *)(OBJ_PAL + PALETTE * 16), 32);
    copy(words, OBJ_TILES + WORDS * 32, sizeof words);
    /* The words have 256 colours; theirs are the first of each palette, which sprites of 16 colours never show */
    for (u32 i = 0; i < sizeof gold / 2; i++) OBJ_PAL[(i + 1) * 16] = gold[i];
}

void title_draw(u8 *scene) {
    Girl *g = GIRL(scene); const Sprite *boy = BOY(scene); int state = STATE(scene);
    u8 *screen = *(u8 **)scene + 0x8C;
    Params p;
    p.pal = p.order = 0; p.tile = WORDS; p._c = 0; p.flip = p.matrix = 0; p.scaled = 0; p._18 = 1;
    if (state >= 10) {                                               /* first, so that they are in front of the sign's posts */
        for (int i = 0; i < 4; i++) ((u16 *)(screen + 4))[3 + i * 4] = ((u16 *)(scene + 0x6C64))[i];  /* matrix 0, as draw() does */
        p.x = 120; p.y = WORDS_Y; p.scaled = *(s16 *)(scene + 0x6C64) != 0x100;
        draw_parts(screen, words_parts, 5, &p);
        g->x = HER_PLACE;                                            /* the intro may have been skipped */
    }
    draw(scene);
    if (state >= 4 && g->x > HER_PLACE) g->x -= SPEED;
    if (g->x > HER_PLACE) {
        sprite_step(&g->s);
    } else {                                                         /* her pack has his steps in the same places */
        const Pack *pack = g->s.pack;
        g->x = HER_PLACE; g->s = *boy; g->s.pack = pack;
        g->s.steps = pack->steps + (boy->steps - boy->pack->steps);
    }
    const Pack *pack = g->s.pack; int frame = g->s.steps[g->s.step * 2];
    const u16 *f = pack->frames + frame * 8;                         /* parts, first, tiles, first, palettes, first */
    if (frame != g->frame) {                                         /* two places in turn: the old one is still on screen */
        g->frame = frame; g->buffer ^= 1;
        copy(pack->tiles + f[3] * 32, OBJ_TILES + (640 + g->buffer * 32) * 32, f[2] * 32);
    }
    p.x = g->x >> 16; p.y = boy->y >> 16; p.pal = PALETTE; p.tile = 640 + g->buffer * 32; p.scaled = 0;
    draw_parts(screen, pack->oam + f[1] * 4, f[0], &p);
    draw_shadow(scene, p.x, p.y, 1);
}
