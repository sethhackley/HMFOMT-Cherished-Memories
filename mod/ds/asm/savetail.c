// The save's unused tail (Seth's wish, 2026-12-24; mod/ds/savetail.py): 2 KB more kept with the game, past FoMT's own.
// A save slot (0x3FEC bytes from 0x28 + slot * 0x3FEC) holds the game object's size (0x34F4), the object, and its byte sum
// (FoMT's 080115B0 writes them, 08011650 reads them); the rest of the slot, from +0x34FC, was never written. The game object
// is made 0x800 bytes larger (savetail.py: its three allocations), and those bytes, the game pointer + 0x34F4, go to the slot
// from +0x34FC: a header (MAGIC, a copy of the object's byte sum, the block's own byte sum), then the block. A slot without
// it (every save before this), or one saved since by a build that does not write it (the object's sum no longer matches
// the copy), loads with the block zeroed; so does a new game.
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

#define F(type, addr) ((type)((addr) | 1))
#define SIZE 0x34F4                                                      // the game object, as FoMT saves it
#define AT 0x34FC                                                        // the block's header in a slot
#define WRITE F(u8 (*)(void *, u32, const void *, u32), 0x080006A4)      // (save context, SRAM offset, from, size): 1 written and checked
#define READ F(u8 (*)(void *, void *, u32, u32), 0x080006E4)             // (save context, to, SRAM offset, size): 1 read
#define ERRORS (*(volatile u16 *)0x03000400)                             // the SRAM routines' error bits

#define STORE(g, i) ((g)[0x9DC + 4 * (i) + 3])                         // people.c's

typedef struct { u32 magic, sum, own; } Header;

u32 orig_save(u8 *o, void *ctx, u32 off);                                // the displaced starts (below), then on in FoMT's
u8 *orig_load(u8 *o, void *ctx, u32 off, u32 *err);
u8 *orig_make(u8 *o, u32 a, u32 b, u32 c, u32 d);
u8 *orig_copy(u8 *to, const u8 *from);

static u32 sum(const u8 *p, u32 n) { u32 s = 0; while (n--) s += *p++; return s; }
static void clear(u8 *o) { u32 *p = (u32 *)(o + SIZE); for (int i = 0; i < EXTRA / 4; i++) p[i] = 0; }

// 080115B0: FoMT's slot written (0: done; else its error bits, and the diary tries again, three times in all); then ours
u32 savetail_save(u8 *o, void *ctx, u32 off) {
    u32 r = orig_save(o, ctx, off);
    if (r) return r;
    Header h = { MAGIC, sum(o, SIZE), sum(o + SIZE, EXTRA) };
    if (WRITE(ctx, off + AT, &h, sizeof h) && WRITE(ctx, off + AT + sizeof h, o + SIZE, EXTRA)) return 0;
    return 0x40000 | ERRORS;                                             // not written: as FoMT's own failures, tried again
}

// 08011650: FoMT's slot read into o (*err 0: read and its sum right); then ours, if it is there and belongs to it
u8 *savetail_load(u8 *o, void *ctx, u32 off, u32 *err) {
    o = orig_load(o, ctx, off, err);
    if (!o) return o;
    clear(o);
    Header h;
    if (*err) return o;
    if (!READ(ctx, &h, off + AT, sizeof h) || h.magic != MAGIC || h.sum != sum(o, SIZE)) {
        // none (or not this save's): a save from the day the valley's new residents were kept in STORE 937-982 ("VR"
        // first) has theirs moved here (people.c's DS_RESIDENTS, the block's start), and the things put down get theirs back
        if (STORE(o, OLD_AT) == 'V' && STORE(o, OLD_AT + 1) == 'R')
            for (int i = OLD_AT; i < OLD_END; i++) { o[SIZE + i - OLD_AT] = STORE(o, i); STORE(o, i) = 0; }
        return o;
    }
    if (!READ(ctx, o + SIZE, off + AT + sizeof h, EXTRA) || sum(o + SIZE, EXTRA) != h.own) clear(o);
    return o;
}

// 08010358: a new game's object made (its fifth argument on the stack, passed on as it came)
u8 *savetail_make(u8 *o, u32 a, u32 b, u32 c, u32 d) {
    o = orig_make(o, a, b, c, d);
    if (o) clear(o);
    return o;
}

// 080D4178: a loaded game copied over the one being played, field by field (the diary in the house, whose game is there
// already; the title screen keeps the loaded one itself): ours too, or the ducks, the valley's people and all else kept here
// would stay the game's before it (Seth, 2026-12-28)
u8 *savetail_copy(u8 *to, const u8 *from) {
    u8 *r = orig_copy(to, from);
    const u32 *a = (const u32 *)(from + SIZE); u32 *b = (u32 *)(to + SIZE);
    for (int i = 0; i < EXTRA / 4; i++) b[i] = a[i];
    return r;
}

// each: the 16 bytes savetail.py replaced with a jump here (8 instructions, none of them pc-relative), then back to
// the 9th; the register used for the jump is one the original sets afresh before reading it
__asm__(".syntax unified\n.thumb\n.align 2\n"
        ".thumb_func\n.global orig_save\norig_save:\n"
        " push {r4, r5, r6, r7, lr}\n mov r7, r8\n push {r7}\n sub sp, #8\n adds r7, r0, #0\n adds r5, r1, #0\n adds r4, r2, #0\n mov r8, r4\n"
        " ldr r3, =0x080115C1\n bx r3\n.ltorg\n"
        ".thumb_func\n.global orig_load\norig_load:\n"
        " push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, sb\n mov r5, r8\n push {r5, r6, r7}\n sub sp, #0x18\n adds r7, r0, #0\n str r1, [sp, #0x14]\n"
        " ldr r1, =0x08011661\n bx r1\n.ltorg\n"
        ".thumb_func\n.global orig_make\norig_make:\n"
        " push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, sb\n mov r5, r8\n push {r5, r6, r7}\n sub sp, #0xa8\n str r0, [sp, #0x48]\n mov sl, r2\n"
        " ldr r0, =0x08010369\n bx r0\n.ltorg\n"
        ".thumb_func\n.global orig_copy\norig_copy:\n"
        " push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, sb\n mov r5, r8\n push {r5, r6, r7}\n sub sp, #8\n adds r5, r0, #0\n adds r6, r1, #0\n"
        " ldr r3, =0x080D4189\n bx r3\n.ltorg\n");
