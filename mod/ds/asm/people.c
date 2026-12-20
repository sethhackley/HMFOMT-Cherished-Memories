// Lumina, Romana and Sebastian (mod/ds/people.py): three more people, their pictures and their names. DS build only.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define F(type, at) ((type)((at) | 1))
#define STR_(x) #x
#define STR(x) STR_(x)
#define new_ F(void *(*)(u32), 0x080005D4)
#define plan_day F(void (*)(void *, const void *, u8 *), 0x0803D688)
#define person_init F(void (*)(void *, void *, void *, void *, const void *, u32, u32, u32), 0x08034CEC)
#define set_stand F(void (*)(void *, u32), 0x08035908)
#define set_walk F(void (*)(void *, u32), 0x08035940)
#define attach F(void *(*)(void *, void *, int, int, int, int, int, int), 0x080324BC)

// FoMT's days (husband.py's routines()): a path is where one is from a time on; no points: standing, facing (bits 10-11)
typedef struct { const void *points; u16 n; short x, y; u16 where; } Path;
typedef struct { u32 time; const Path *path; } Entry;
typedef struct { u32 n; const Entry *entries; } Day;
typedef struct { u32 (*select)(const u8 *); u32 count; const Day *const *days; } Routines;
static u32 ds_select(const u8 *g) { return *(const u32 *)(g + 8) ? 2 : 1; }      // the weather: 0 a fine day

#include "people_data.h"
#include "people_routines.h"

typedef struct { u8 b[24]; } Record;
#define RECS ((Record *)DS_RECORDS)

// --- their pictures: animations DS_ANIM on, frames DS_FRAME on (in front of hooks.s's anim_data_hook, frame_data_hook)
static const u16 ds_parts[4] __attribute__((aligned(4))) = { DS_BOX_Y, 0x8000 | DS_BOX_X, 0, 0 };   // one 32 x 32 part
void ds_anim(u32 *out, u32 k) { out[0] = (u32)&ds_steps[2 * ds_step_at[k]]; *(u16 *)(out + 1) = ds_step_count[k]; }
void ds_frame(u32 *out, u32 k) {
    out[0] = (u32)ds_parts; *(u16 *)(out + 1) = 1;
    out[2] = (u32)ds_tiles[k]; *(u16 *)(out + 3) = 512;
    out[4] = (u32)ds_pals[ds_owner[k]]; *(u16 *)(out + 5) = 32;
    out[6] = 0; *(u16 *)(out + 7) = 0;
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_anim_hook\nds_anim_hook:\n"
        " ldr r3, =" STR(DS_ANIM) "\n subs r3, r2, r3\n cmp r3, #" STR(DS_ANIMS) "\n bhs 1f\n"
        " push {r0, lr}\n adds r1, r3, #0\n bl ds_anim\n pop {r0}\n pop {r3}\n bx r3\n"
        "1: ldr r3, =" STR(OLD_ANIM) "\n bx r3\n.ltorg\n"
        ".thumb_func\n.global ds_frame_hook\nds_frame_hook:\n"
        " ldr r3, =" STR(DS_FRAME) "\n subs r3, r2, r3\n cmp r3, #" STR(DS_FRAMES) "\n bhs 1f\n"
        " push {r0, lr}\n adds r1, r3, #0\n bl ds_frame\n pop {r0}\n pop {r3}\n bx r3\n"
        "1: ldr r3, =" STR(OLD_FRAME) "\n bx r3\n.ltorg\n");

// --- their names: 0809FE3C gives the name of 0-42; DS_NAME on are theirs
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_name_hook\nds_name_hook:\n"
        " cmp r1, #" STR(DS_NAME) "\n blo 1f\n cmp r1, #" STR(DS_NAME) " + " STR(DS_PEOPLE) "\n bhs 1f\n"
        " subs r1, #" STR(DS_NAME) "\n lsls r1, r1, #2\n ldr r0, =ds_names\n ldr r0, [r0, r1]\n bx lr\n"
        "1: push {lr}\n movs r2, #0\n cmp r1, #42\n bhi 2f\n movs r2, #1\n"
        "2: ldr r3, =0x0809FE47\n bx r3\n.ltorg\n");

// --- the three, made as the puppy is (husband.c's puppy_make, places 94-96): FoMT's townsperson class
static int which(void *e) { return (*(u16 *)((u8 *)e + 0x44) - DS_ANIM) / 8; }  // +0x44: the standing animation
static void *ds_create(void *e) {
    int k = which(e);
    set_stand(e, DS_ANIM + 8 * k); set_walk(e, DS_ANIM + 8 * k + 4);
    return attach(new_(0x8C), e, 4, 27, 1, 0, 0, 0);                        // as the townspeople (special.c)
}
// The townsperson's update (08034F00) places one by the clock only when told of more than 2 minutes at once; the game's
// own people are kept up by their records each morning, these three are not: when the clock is in another of their
// day's entries than theirs (+0x3D), they are told of 3 (special.c's replan does the same)
static u32 clock_now(void *e) {
    void *obj = *(void **)e; const u8 *(*now)(void *) = (*(const u8 *(***)(void *))obj)[0x144 / 4];
    u16 v = *(const u16 *)(now(obj) + 10); int hour = (v & 31) - 6;
    return (hour < 0 ? hour + 24 : hour) * 60 + (v >> 5 & 63);
}
static void ds_sync(u8 *g);
static void ds_update(void *e, int minutes) {
    int k = which(e);
    if (minutes > 0 && minutes < 3 && k >= 0 && k < DS_PEOPLE) {
        const u8 *g = *(const u8 **)((u8 *)e + 0x34); u32 r = ds_routines[k].select(g);
        const Day *day = ds_routines[k].days[r];
        if (day) {
            u32 t = clock_now(e), i = 0, now_at = *((u8 *)e + 0x3D);
            while (i + 1 < day->n && day->entries[i + 1].time <= t) i++;
            // not while still on a walk (+0x3E: the path's next point): one the farmer stood in the way of goes on
            // when FoMT lets them past her, as its own people do, instead of being put where the clock says (Seth, 2026-12-19)
            const Path *on = now_at < day->n ? day->entries[now_at].path : 0;
            int walking = on && on->points && *((u8 *)e + 0x3E) < on->n && *((u8 *)e + 0x3C) == r;
            if (!walking && (now_at != i || *((u8 *)e + 0x3C) != r)) minutes = 3;
        }
    }
    F(void (*)(void *, int), 0x08034F00)(e, minutes);
}
static const void *const ds_vtable[18] = {                               // 080E69D8 with the create and update here
    0, 0, (void *)0x080DC9CD, (void *)0x0803240D, (void *)0x0801FDC1, (void *)0x08034E8D, (void *)0x08034EB5, (void *)0x0801FE49, (void *)0x0801FF79,
    (void *)0x08034EA1, (void *)0x0801FF6D, (void *)0x0803242D, ds_create, (void *)0x08034EE1, (void *)0x08034EF9, ds_update, 0, 0 };
// --- their friendship: FoMT's own records (+8 friendship, +9 the day's talk and present and days not talked to, +10 met),
// kept in STORE from DS_STORE ("DSPL", 3 bytes each, the day last seen to); the game's save keeps STORE.
#define STORE(g, i) ((g)[0x9DC + 4 * (i) + 3])
typedef struct { u8 year, season, day, weekday; } Date;                  // seasons from 0, days from 1 (husband.c)
#define read_date F(void (*)(Date *, const u8 *), 0x0803D52C)
#define night F(void (*)(void *, u32), 0x0809E3E8)                         // FoMT's night for a person's record
#define rand_ F(u32 (*)(void), 0x080D11E4)
enum { FIELDS = 3, AT = 8, LAST = DS_STORE + 4 + FIELDS * DS_PEOPLE };
#define SHADOW ((u8 *)DS_RECORDS + sizeof(Record) * DS_PEOPLE)          // what STORE held when last looked at
static u32 today(const u8 *g) { Date d; read_date(&d, g + 0x10); return (d.year * 120 + d.season * 30 + d.day - 1) & 0xFFFF; }
static u32 last_day(const u8 *g) { return STORE(g, LAST) | STORE(g, LAST + 1) << 8; }
static void ds_sync(u8 *g) {
    static const char magic[4] = "DSPL";
    int ours = 1;
    for (int j = 0; j < 4; j++) ours &= STORE(g, DS_STORE + j) == magic[j];
    if (!ours) {                                                         // first time in this save: from nothing
        for (int i = DS_STORE + 4; i < LAST; i++) STORE(g, i) = 0;
        u32 t = today(g); STORE(g, LAST) = t; STORE(g, LAST + 1) = t >> 8;
        for (int j = 0; j < 4; j++) STORE(g, DS_STORE + j) = magic[j];
    }
    for (int k = 0; k < DS_PEOPLE; k++) {
        u8 *was = SHADOW + FIELDS * k, *rec = RECS[k].b + AT, loaded = 0;
        for (int j = 0; j < FIELDS; j++) loaded |= STORE(g, DS_STORE + 4 + FIELDS * k + j) != was[j];
        for (int j = 0; j < FIELDS; j++)
            if (loaded) rec[j] = was[j] = STORE(g, DS_STORE + 4 + FIELDS * k + j);   // a save just loaded
            else if (rec[j] != was[j]) STORE(g, DS_STORE + 4 + FIELDS * k + j) = was[j] = rec[j];
    }
    u32 t = today(g), days = (t - last_day(g)) & 0xFFFF;
    if (days) {                                                          // nights gone by since last seen to: FoMT's night for each
        if (days >= 0x8000) days = 0;                                    // a date set back: no nights, only today's
        if (days > 120) days = 120;
        while (days--) for (int k = 0; k < DS_PEOPLE; k++) night(&RECS[k], rand_() % 100);
        STORE(g, LAST) = t; STORE(g, LAST + 1) = t >> 8;
        for (int k = 0; k < DS_PEOPLE; k++)
            for (int j = 0; j < FIELDS; j++) STORE(g, DS_STORE + 4 + FIELDS * k + j) = SHADOW[FIELDS * k + j] = RECS[k].b[AT + j];
    }
}
// Each frame of a map (basement.c's frame_hook, through the maps' vtable): what talking to them changed goes into STORE
void ds_map_frame(u8 *m) {
    u8 *g = *(u8 **)(m + 0x94);
    if (g) ds_sync(g);
    F(void (*)(void *), OLD_MAP_FRAME)(m);
}
// The birthday of a person (0809FE74, Func07E's: season | day - 1 << 2, as the date's byte 0x11): ours for places DS_FIRST on;
// for DS_FESTIVAL_ID + j, festival j's date (people.py's FESTIVALS), so Func07E(DS_FESTIVAL_ID + j) says whether it is
// today; the others go on to the game's own, its first 4 instructions done here
extern const u8 ds_birthday[DS_PEOPLE], ds_festival[DS_FESTIVALS];
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_birthday_hook\nds_birthday_hook:\n"
        " cmp r1, #" STR(DS_FESTIVAL_ID) "\n blo 2f\n cmp r1, #" STR(DS_FESTIVAL_ID) " + " STR(DS_FESTIVALS) "\n bhs 1f\n"
        " subs r1, #" STR(DS_FESTIVAL_ID) "\n ldr r0, =ds_festival\n ldrb r0, [r0, r1]\n bx lr\n"
        "2: cmp r1, #" STR(DS_FIRST) "\n blo 1f\n cmp r1, #" STR(DS_FIRST) " + " STR(DS_PEOPLE) "\n bhs 1f\n"
        " subs r1, #" STR(DS_FIRST) "\n ldr r0, =ds_birthday\n ldrb r0, [r0, r1]\n bx lr\n"
        "1: push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, r9\n mov r5, r8\n ldr r3, =0x0809FE7D\n bx r3\n.ltorg\n");

// The record of a person (080A06B0: 1-42, and special.c's two): ours for places DS_FIRST on
void *ds_friend(const u8 *people, u32 who) {
    ds_sync((u8 *)people - 0x1CD4);
    return &RECS[who - DS_FIRST];
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_friend_hook\nds_friend_hook:\n"
        " cmp r1, #" STR(DS_FIRST) "\n blo 1f\n cmp r1, #" STR(DS_FIRST) " + " STR(DS_PEOPLE) "\n bhs 1f\n"
        " ldr r3, =ds_friend\n bx r3\n"
        "1: ldr r3, =" STR(OLD_FRIEND) "\n bx r3\n.ltorg\n");

void *ds_make(u8 *scene, u32 place) {
    int k = -1;
    for (int i = 0; i < DS_PEOPLE; i++) if (ds_place[i] == place) k = i;
    if (k < 0) return 0;
    u8 *game = *(u8 **)(scene + 0x1038);
    Record *r = &RECS[k];
    ds_sync(game);
    for (int i = 0; i < 24; i++) if (i < AT || i >= AT + FIELDS) r->b[i] = 0;   // where they are comes from the clock; friendship is kept
    u32 *e = new_(0x48);
    plan_day(r, &ds_routines[k], game);
    person_init(e, scene, r, game, &ds_routines[k], DS_ANIM + 8 * k, DS_ANIM + 8 * k + 4, ds_talk[k]);
    e[5] = (u32)ds_vtable;
    return e;
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_people_hook\nds_people_hook:\n"
        " adds r0, r6, #0\n mov r1, sl\n bl ds_make\n cmp r0, #0\n beq 1f\n ldr r3, =0x0801B463\n bx r3\n"
        "1: adds r0, r6, #0\n mov r1, sl\n ldr r3, =" STR(OLD_PUPPY) "\n bx r3\n.ltorg\n");
