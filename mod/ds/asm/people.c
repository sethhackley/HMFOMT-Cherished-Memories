// Lumina, Romana and Sebastian, Daryl and Leia (mod/ds/people.py): more people, their pictures and their names. DS build only.
// The first DS_HOSTS have places DS_FIRST on; the others (guests) share a host's place: people.py's GUESTS.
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
static u32 ds_weekday(const u8 *g) {                                     // from Sunday (husband.c's Date): Lumina's Saturdays
    u8 d[4]; F(void (*)(u8 *, const u8 *), 0x0803D52C)(d, g + 0x10); return d[3];
}

#include "people_data.h"
#include "people_routines.h"
#define KING_K (DS_PEOPLE - 1)                                           // the Harvest King: people.py's last
#define ROCK_K (DS_PEOPLE - 2)                                           // Rock: the one before him (people.py's BORROWED)
#define LUMINA_K 0                                                       // Lumina: people.py's first
#define NAMI_K (DS_PEOPLE - 4)                                           // Nami: Rock's scenes', before Ruby (people.py)
#define CARTER_K (DS_PEOPLE - 6)                                         // Carter and Flora, before Nami
#define FLORA_K (DS_PEOPLE - 5)
#define KEIRA_K (CARTER_K - 1)                                           // Keira (keira.py), before them
#define MUFFY_K (DS_HOSTS + 2)                                           // the residents added after Rock (people.py's RESIDENTS):
#define GRIFFIN_K (MUFFY_K + 1)                                          // after the first two guests, before Nami

typedef struct { u8 b[24]; } Record;
#define RECS ((Record *)DS_RECORDS)

// --- their pictures: animations DS_ANIM on, frames DS_FRAME on (in front of hooks.s's anim_data_hook, frame_data_hook)
// each frame its objects (ds_parts from ds_part_at[k], 4 halfwords each) and its tiles (ds_tiles from ds_tile_at[k])
void ds_anim(u32 *out, u32 k) { out[0] = (u32)&ds_steps[2 * ds_step_at[k]]; *(u16 *)(out + 1) = ds_step_count[k]; }
void ds_frame(u32 *out, u32 sprite, u32 k) {
    int swing = k >= DS_FRAMES - SWING_FRAMES;                             // the farmer with the Legendary Sword (sword_swing.py): the
    if (swing) {                                                           // colours of FoMT's charged swing, in the clothes worn
        ((void (*)(u32 *, u32, u32))(OLD_FRAME))(out, sprite, 567);
        u8 *farmer = *(u8 *const *)0x02002EC8;                             // the blade's: FoMT paints the tool's picture's over the second row right
        if ((u32)farmer >> 24 == 2) *(u16 *)(farmer + 0x7C) = *(const u16 *)(*(const u32 *)0x0800DB5C + 12 * SWORD + 4);  // after this (0802B872) if told here, as a real swing tells it at each
    }                                                                      // picture; in a scene nobody does, and the blade was black (Seth, 2026-12-29)
    out[0] = (u32)&ds_parts[4 * ds_part_at[k]]; *(u16 *)(out + 1) = ds_part_at[k + 1] - ds_part_at[k];
    out[2] = (u32)&ds_tiles[ds_tile_at[k]]; *(u16 *)(out + 3) = 4 * (ds_tile_at[k + 1] - ds_tile_at[k]);
    if (!swing) { out[4] = (u32)ds_pals[ds_owner[k]]; *(u16 *)(out + 5) = 32; }
    out[6] = 0; *(u16 *)(out + 7) = 0;
}
// FoMT's animation k of the pack of people while the Legendary Sword is in the farmer's hand: the sickle held back (358-369) or
// swung (394-397) is HMDS's sword (sword_swing.py: 12 and 4, the boy's then the girl's), given in out. 0: it is not
__attribute__((used)) int ds_swing(u32 *out, const u32 *sprite, u32 k) {
    const u8 *g = *(const u8 *const *)0x03000CE0; u32 n = k < 370 ? k - 358 : k - 394 + 12;
    if (k >= 398 || (k >= 370 && k < 394) || sprite[1] != 0x0858BA2C || (u32)g >> 24 != 2 || g[0x1C34] != SWORD) return 0;
    ds_anim(out, DS_ANIMS - SWINGS + n + (g[0x21B3] >> 6 == 1 ? SWINGS / 2 : 0)); return 1;
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_anim_hook\nds_anim_hook:\n"
        " ldr r3, =" STR(DS_ANIM) " + " STR(DS_ANIMS) "\n cmp r2, r3\n bhs 1f\n ldr r3, =" STR(DS_ANIM) "\n subs r3, r2, r3\n bcc 1f\n"
        " push {r0, lr}\n adds r1, r3, #0\n bl ds_anim\n pop {r0}\n pop {r3}\n bx r3\n"
        "1: ldr r3, =358\n cmp r2, r3\n blo 2f\n adds r3, #40\n cmp r2, r3\n bhs 2f\n"
        " push {r0, r1, r2, lr}\n bl ds_swing\n cmp r0, #0\n pop {r0, r1, r2}\n beq 3f\n pop {r3}\n bx r3\n"
        "3: pop {r3}\n mov lr, r3\n2: ldr r3, =" STR(OLD_ANIM) "\n bx r3\n.ltorg\n"
        ".thumb_func\n.global ds_frame_hook\nds_frame_hook:\n"
        " ldr r3, =" STR(DS_FRAME) " + " STR(DS_FRAMES) "\n cmp r2, r3\n bhs 1f\n ldr r3, =" STR(DS_FRAME) "\n subs r3, r2, r3\n bcc 1f\n"
        " push {r0, lr}\n adds r2, r3, #0\n bl ds_frame\n pop {r0}\n pop {r3}\n bx r3\n"
        "1: ldr r3, =" STR(OLD_FRAME) "\n bx r3\n.ltorg\n");

// --- their names: 0809FE3C gives the name of 0-42; DS_NAME on are theirs
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_name_hook\nds_name_hook:\n"
        " cmp r1, #" STR(DS_NAME) "\n blo 1f\n cmp r1, #" STR(DS_NAME) " + " STR(DS_PEOPLE) "\n bhs 1f\n"
        " subs r1, #" STR(DS_NAME) "\n lsls r1, r1, #2\n ldr r0, =ds_names\n ldr r0, [r0, r1]\n bx lr\n"
        "1: push {lr}\n movs r2, #0\n cmp r1, #42\n bhi 2f\n movs r2, #1\n"
        "2: ldr r3, =0x0809FE47\n bx r3\n.ltorg\n");

// --- made as the puppy is (husband.c's puppy_make, places 94-96): FoMT's townsperson class
static int which(void *e) {                                               // +0x30: the record (person_init's): each one's own
    u32 r = *(u32 *)((u8 *)e + 0x30) - DS_RECORDS;                        // (his talk and standing animation change: scenes
    return r < 24 * DS_PEOPLE && r % 24 == 0 ? (int)(r / 24) : -1;        // give him theirs, and in bed he is another picture)
}
// what is kept in IWRAM besides the records: the scene, each one's person, where the farmer was, frames since, who is to
// be put where the clock says at their next update (a person just put in their place: it was not updated while out)
// be put where the clock says at their next update (a person just put in their place: it was not updated while out), and
// whether a scene's end holds them where it left them till the farmer goes to another place (lumina.AGAIN)
// lent: the game's own people whose places Rock, Nami and Ruby have while the farmer is in the valley (people.py's BORROWED)
// idle: frames since the game last updated each (ds_update), minute: the clock's minute when ds_guests last looked
// held_at: the place whose scene held them when the map's scene ended (the rucksack, the start menu); stood, faced: where each of
// them was there (held_back)
typedef struct { u8 *scene; void *person[DS_PEOPLE]; u32 where, frames, pending, hold; void *lent[DS_PEOPLE];
                 u16 idle[DS_PEOPLE]; u32 minute; u16 manual, tick; u32 kept;
                 u32 held_at; u32 stood[DS_PEOPLE][3]; u8 faced[DS_PEOPLE]; u32 song; } State;   // tick: ds_map_frame's; kept: rounds()
// in bed at home (special.c's special_pose, husband.c's goddess_pose): the King, and Lumina as the boy's wife (Seth,
// 2026-12-23: she was not seen in bed: her bed picture, people.lumina_bed, was only in lumina_wife.py's scenes)
#define spouse_ F(u32 (*)(const u8 *), 0x080A0490)
static int ds_lumina_home(const u8 *g);
static int ds_rock_home(const u8 *g);
static int ds_muffy_home(const u8 *g);
static int ds_griffin_home(const u8 *g);
static int ds_carter_home(const u8 *g);
static int ds_flora_home(const u8 *g);
static int ds_keira_home(const u8 *g);
static int keira_up(const u8 *g);
static void leia_pose(void *e);
static int ds_leia_home(const u8 *g);
static void bed_pose(void *e, int k) {
    const u8 *g = *(const u8 **)((u8 *)e + 0x34);
    if (k == KEIRA_K && !keira_up(g)) { set_stand(e, DS_KEIRA_BED); set_walk(e, DS_KEIRA_BED); return; }   // asleep day and night, till she marries
    u32 bed = k == KING_K ? DS_KING_BED : k == LUMINA_K && ds_lumina_home(g) ? DS_LUMINA_BED : k == ROCK_K && ds_rock_home(g) ? DS_ROCK_BED
        : k == MUFFY_K && ds_muffy_home(g) ? DS_MUFFY_BED : k == GRIFFIN_K && ds_griffin_home(g) ? DS_GRIFFIN_BED
        : k == CARTER_K && ds_carter_home(g) ? DS_CARTER_BED : k == FLORA_K && ds_flora_home(g) ? DS_FLORA_BED
        : k == KEIRA_K && ds_keira_home(g) ? DS_KEIRA_ASLEEP : 0;                      // (not Leia: she sleeps in the pond)
    if (!bed) return;
    int asleep = F(u8 (*)(void *), 0x08035AE0)(e);
    set_stand(e, asleep ? bed : DS_ANIM + 8 * k); set_walk(e, asleep ? bed : DS_ANIM + 8 * k + 4);
}
static void *ds_create(void *e) {
    int k = which(e);
    set_stand(e, DS_ANIM + 8 * k); set_walk(e, DS_ANIM + 8 * k + 4);
    // made with no picture (+0x22: 0; set_stand changes it only from the old standing one): till their day first moved
    // them only their shadow showed (Seth, 2026-12-23: Lumina at the start of a day in the house), so standing at once
    if (!*(u16 *)((u8 *)e + 0x22)) F(void (*)(void *, u32), 0x080321B0)(e, DS_ANIM + 8 * k);
    bed_pose(e, k);
    if (k == DS_LEIA_K) leia_pose(e);                                   // (in the water from the first: her whole self till she was drawn)
    return attach(new_(0x8C), e, 4, 27, k == KEIRA_K && !keira_up(*(const u8 **)((u8 *)e + 0x34)) ? 3 : 1, 0, 0, 0);     // as the townspeople (special.c); 3: no shadow, in her bed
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
#define rand_ F(u32 (*)(void), 0x080D11E4)
#define ST ((State *)((DS_RECORDS + 27 * DS_PEOPLE + 3) & ~3))        // after the records and their shadow
static void ds_update(void *e, int minutes) {
    int k = which(e);
    if (k >= 0 && k < DS_PEOPLE && !ST->manual) ST->idle[k] = 0;        // the game sees to them (ds_guests' own calls aside)
    int fresh = k >= 0 && k < DS_PEOPLE && (ST->pending >> k & 1);      // just put in its place (ds_guests)
    if (fresh) { ST->pending &= ~(1u << k); minutes = 3; }
    else if (ST->hold && k >= 0 && k < DS_PEOPLE) minutes = 0;          // where a scene left them, while the farmer is there
    if (minutes > 0 && minutes < 3 && k >= 0 && k < DS_PEOPLE) {
        const u8 *g = *(const u8 **)((u8 *)e + 0x34); u32 r = ds_routines[k].select(g);
        const Day *day = ds_routines[k].days[r];
        if (day) {
            u32 t = clock_now(e), i = 0, now_at = *((u8 *)e + 0x3D);
            while (i + 1 < day->n && day->entries[i + 1].time <= t) i++;
            // not while still on a walk (+0x3E: the path's next point): one the farmer stood in the way of goes on
            // when FoMT lets them past her, as its own people do, instead of being put where the clock says (Seth, 2026-12-19)
            const Path *on = now_at < day->n ? day->entries[now_at].path : 0;
            // (only into the entry after it: further on, the clock has jumped, as after a scene or a festival, and the walk
            // is long over: Lumina's to the spring stood still at 8:00 when the clock was 11:00, 2026-12-23)
            int walking = on && on->points && *((u8 *)e + 0x3E) < on->n && *((u8 *)e + 0x3C) == r && i == now_at + 1;
            // nor when a walk was over a little before its time: the game's step (08035380) has them in the next entry then and
            // calls this, and the clock's was still the walk's: they jumped back a minute's way, short of where they were going,
            // and walked it again (Seth, 2026-12-30: Flora and Lumina at the spring; everyone's walks): 5, as an entry over a join
            // may have a minute to spare, and a few follow each other
            int early = now_at == i + 1 && now_at < day->n && day->entries[now_at].time <= t + 5;
            if (!walking && !(early && *((u8 *)e + 0x3C) == r) && (now_at != i || *((u8 *)e + 0x3C) != r)) minutes = 3;
        }
    }
    F(void (*)(void *, int), 0x08034F00)(e, minutes);
    if (minutes > 0) bed_pose(e, k);
    if (fresh && k == DS_LEIA_K) leia_pose(e);                          // (before her picture is made)
    // set_stand leaves the picture itself while a map is being made: one put in bed then lay there standing, unseen
    if (fresh && *(u16 *)((u8 *)e + 0x22) == DS_ANIM + 8 * k && *(u16 *)((u8 *)e + 0x44) != DS_ANIM + 8 * k)
        F(void (*)(void *, u32), 0x080321B0)(e, *(u16 *)((u8 *)e + 0x44));
    // and seen to as the game sees to everyone in the list when the map changes (0801FDC0: its picture made anew, if it
    // is where the farmer is), which it missed
    if (fresh) F(void (*)(void *), 0x0801FDC0)(e);
}
// Carter and Flora wander about the dig site as in HMDS (Seth, 2026-12-29): FoMT's other kind of path (where's 0x1000: round and
// round its points, a wait at each: people.py's CARTER_SITE), frame by frame, so it goes on though the clock stands still there.
// How long a wait is, is left to chance (+0x40 counts it up): the two are never long in step
// (only while the farmer is there, LOCATION_NOW: else it would change the game's other chances all day)
#define ROUNDS 0x1000
// Leia in her bath leans on its edge (Seth, 2026-12-30), out of it she is on her tail: by where she is, each frame, as her
// scenes move her while the clock stands still. No shadow (+0x88 of the picture) while in the water, in the sea too
// (and in the farm's pond, the boy's wife: leia_married.py)
static void leia_pose(void *e) {
    u32 at = *(u16 *)((u8 *)e + 4) & 0x3FF; int x = *(int *)((u8 *)e + 8) >> 16, y = *(int *)((u8 *)e + 12) >> 16;
    int in = (at == DS_LEIA_ROOM && x == DS_LEIA_X) || (at == DS_FARM && x == DS_POND_X && y == DS_POND_Y);
    // and in the sea off the beach she swims, on her tail again from the surf up (Seth, 2026-12-31: seen coming at 20:00 and going at 2:00)
    int sea = at == DS_BEACH && y >= DS_LEIA_SURF; const u32 own = DS_ANIM + 8 * DS_LEIA_K;
    u32 stand = in ? DS_LEIA_TUB : sea ? DS_LEIA_SWIM : own; u8 *picture = *(u8 **)((u8 *)e + 0x10); const u16 *now = (const u16 *)((u8 *)e + 0x22);
    int ashore = at == DS_BEACH && !sea && y > DS_LEIA_SPOT && *(u16 *)((u8 *)e + 0x44) == DS_LEIA_SWIM;   // just out of the water, walking on
    if (*(u16 *)((u8 *)e + 0x44) != stand) { set_stand(e, stand); set_walk(e, stand == own ? stand + 4 : stand); }
    // (never her whole self over the water, whatever left that picture: Seth saw it once, coming back down, 2026-12-31)
    if ((in || sea) && (u32)(*now - own) < 8) F(void (*)(void *, u32), 0x080321B0)(e, stand);
    if (ashore) F(void (*)(void *, u32), 0x080321B0)(e, own + 4);       // (set_stand has her standing: she slid up the sand)
    if (picture) picture[0x88] = *now == DS_LEIA_TUB || *now == DS_LEIA_SWIM ? 3 : 1;
}
// (when drawn: the game steps nobody of itself in a scene)
static void ds_draw(void *e, void *to) {
    if (which(e) == DS_LEIA_K) leia_pose(e);
    F(void (*)(void *, void *), 0x0801FE49)(e, to);
}
static void ds_step(void *e) {
    int k = which(e); u16 *wait = (u16 *)((u8 *)e + 0x40);
    if ((k == CARTER_K || k == FLORA_K) && *wait == 1 && (*(const volatile u16 *)0x020027FC & 0x3FF) == DS_DIG_SITE && (*(u16 *)((u8 *)e + 4) & 0x3FF) == DS_DIG_SITE) *wait = 2 + rand_() % DS_DIG_CHANCE;
    F(void (*)(void *), 0x08034EB5)(e);
}
static const void *const ds_vtable[18] = {                               // 080E69D8 with the create and update here
    0, 0, (void *)0x080DC9CD, (void *)0x0803240D, (void *)0x0801FDC1, (void *)0x08034E8D, ds_step, ds_draw, (void *)0x0801FF79,
    (void *)0x08034EA1, (void *)0x0801FF6D, (void *)0x0803242D, ds_create, (void *)0x08034EE1, (void *)0x08034EF9, ds_update, 0, 0 };
// --- their friendship: FoMT's own records (+8 friendship, +9 the day's talk and present and days not talked to, +10 met),
// kept in STORE from DS_STORE ("DSPL", 3 bytes each of the hosts, the day last seen to; then "D2" and the first two
// guests' 3 bytes each, so a save from before the guests keeps its own where they were; then "K" and the later guests'
// (the Harvest King's), the same way); the game's save keeps STORE.
// STORE from DS_TAIL on: the save's tail (savetail.py), the bytes past FoMT's game object
#define STORE(g, i) (*((i) >= DS_TAIL ? &(g)[DS_TAIL_AT + (i) - DS_TAIL] : &(g)[0x9DC + 4 * (i) + 3]))
typedef struct { u8 year, season, day, weekday; } Date;                  // seasons from 0, days from 1 (husband.c)
#define read_date F(void (*)(Date *, const u8 *), 0x0803D52C)
#define night F(void (*)(void *, u32), 0x0809E3E8)                         // FoMT's night for a person's record
enum { FIELDS = 3, AT = 8, LAST = DS_STORE + 4 + FIELDS * DS_HOSTS, DS_STORE2 = LAST + 2, DS_STORE3 = DS_STORE2 + 2 + FIELDS * 2 };
#define SHADOW ((u8 *)DS_RECORDS + sizeof(Record) * DS_PEOPLE)          // what STORE held when last looked at
// Rock's 3 (Seth, 2026-12-23) after the King's own in his STORE (DS_KING_STORE + 14: zero till then, king_love's), the King's
// where they were before Rock and the scenes' Nami and Ruby came between them in people.py's list; Nami's and Ruby's none
// (-1: only in Rock's scene, never talked to as friends)
static int at_(int k, int j) {
    if (k == ROCK_K) return DS_KING_STORE + 14 + j;
    if (k == MUFFY_K || k == GRIFFIN_K) return DS_RESIDENTS + 2 + FIELDS * (k - MUFFY_K) + j;   // people.py's RESIDENTS_STORE
    if (k == CARTER_K || k == FLORA_K) return DS_RESIDENTS + 17 + FIELDS * (k - CARTER_K) + j;   // (past R_WED's two; zeros in every save)
    if (k == KEIRA_K) return DS_RESIDENTS + 23 + j;                       // (then K_LOVE's 3)
    if (k == KING_K) return DS_STORE3 + 1 + j;
    if (k >= DS_HOSTS + 2) return -1;
    return k < DS_HOSTS ? DS_STORE + 4 + FIELDS * k + j : DS_STORE2 + 2 + FIELDS * (k - DS_HOSTS) + j;
}
// The Harvest King as the girl's husband (Seth, 2026-12-22). In STORE from DS_KING_STORE: "KM"; his love record's +20 to
// +23 (love, and the two bytes of bits the engine keeps there) at +2, +3, +10, +11; at +4 bit 0 "chosen": she has said yes
// to him; at +5, +6 the wedding's season + 1 and day; at +7 on 2 bits each, his own copy of More Friends' Kappa flags
// (ours DS_KAPPA_FLAG on, ALIASES of them: engaged, married, the year's lines, the family's scenes). Once she has chosen him,
// scripts reading or setting those flags get his, so every "is she married?" in her scripts counts him, and the Kappa's
// scenes (wrapped: people.py) play as his; special.c reads the Kappa's own in STORE and never takes him for the Kappa.
enum { LOVE = 20, K_FLAGS = DS_KING_STORE + 4, K_DATE = DS_KING_STORE + 5, K_BITS = DS_KING_STORE + 7, ALIASES = 11,
       L_EVENTS = DS_KING_STORE + 12, L_SCENE = DS_KING_STORE + 13 };     // L_SCENE: lumina.SCENE_FLAG                                 // a boy's: how many of Lumina's heart events he has seen
#define KSHADOW ((u8 *)ST + sizeof(State))
#define NOW_GAME (*(u8 *volatile *)0x03000CE0)
#define LOCATION_NOW (*(const volatile u16 *)0x020027FC)                // the farmer's location (found by two dumps, 2026-12-24)
static const u8 kept_at[4] = { 2, 3, 10, 11 };
static int girl(const u8 *g) { return g[0x21B3] >> 6 == 1; }
// the same STORE for Lumina as the boy's to marry (Seth, 2026-12-23): a girl's save marks it "KM" for the King, a boy's "LM"
// for her (a save is one or the other, and each may marry only that one of the two)
static int sk(const u8 *g) { return girl(g) ? KING_K : LUMINA_K; }
static int king_ready(const u8 *g) { return STORE(g, DS_KING_STORE) == (girl(g) ? 'K' : 'L') && STORE(g, DS_KING_STORE + 1) == 'M'; }
static int chosen(const u8 *g) { return g && girl(g) && king_ready(g) && (STORE(g, K_FLAGS) & 1); }
static u32 kbits(const u8 *g, u32 i) { return STORE(g, K_BITS + i / 4) >> (2 * (i % 4)) & 3; }
static void set_kbits(u8 *g, u32 i, u32 v) { u8 *b = &STORE(g, K_BITS + i / 4); *b = (*b & ~(3 << 2 * (i % 4))) | (v & 3) << 2 * (i % 4); }
static int lchosen(const u8 *g) { return g && !girl(g) && king_ready(g) && (STORE(g, K_FLAGS) & 1); }   // Lumina: said yes to him
// Rock as the girl's husband (Seth, 2026-12-24): she has chosen him instead of the King (K_FLAGS bit 1). The same store and the
// same copy of More Friends' Kappa's flags (a girl marries one of the two): his scenes are the Kappa's too (people.py)
static int rchosen(const u8 *g) { return chosen(g) && (STORE(g, K_FLAGS) & 2); }
// Muffy as the boy's wife, Griffin as the girl's husband (Seth, 2026-12-26: phase 3): K_FLAGS bit 2, with bit 0 as the others'
static int res_chosen(const u8 *g) { return g && king_ready(g) && (STORE(g, K_FLAGS) & 5) == 5; }
// and Flora as the boy's wife, Carter as the girl's husband (Seth, 2026-12-30: dig_married.py): bit 3, with bit 0
static int dig_chosen(const u8 *g) { return g && king_ready(g) && (STORE(g, K_FLAGS) & 9) == 9; }
// and Keira as the boy's wife (Seth, 2026-12-30: keira_married.py): bit 4, with bit 0
static int keira_chosen(const u8 *g) { return g && !girl(g) && king_ready(g) && (STORE(g, K_FLAGS) & 17) == 17; }
// out of her bed: promised to him, outside the valley (her wedding day), or married
static int keira_up(const u8 *g) { return keira_chosen(g) && ((LOCATION_NOW & 0x3FF) < DS_FIRST_PLACE || ds_keira_home(g)); }
// and Leia as the boy's wife (Seth, 2026-12-30: leia_married.py): bit 5, with bit 0
static int leia_chosen(const u8 *g) { return g && !girl(g) && king_ready(g) && (STORE(g, K_FLAGS) & 33) == 33; }
static int husband(const u8 *g) { return res_chosen(g) ? GRIFFIN_K : dig_chosen(g) ? CARTER_K : rchosen(g) ? ROCK_K : KING_K; }
static int wife(const u8 *g) { return res_chosen(g) ? MUFFY_K : dig_chosen(g) ? FLORA_K : keira_chosen(g) ? KEIRA_K : leia_chosen(g) ? DS_LEIA_K : LUMINA_K; }
static int ds_carter_home(const u8 *g) { return girl(g) && dig_chosen(g) && kbits(g, 1) == 2; }
static int ds_king_home(const u8 *g) { return chosen(g) && husband(g) == KING_K && kbits(g, 1) == 2; }
static int ds_griffin_home(const u8 *g) { return girl(g) && res_chosen(g) && kbits(g, 1) == 2; }
static int ds_rock_home(const u8 *g) { return rchosen(g) && kbits(g, 1) == 2; }
// his and Lumina's scenes seen (STORE DS_ROCK_STORE + 2, bits 3-5): 5 once they are married (rock.py's wedding)
static u32 rival(const u8 *g) { return g ? STORE(g, DS_ROCK_STORE + 2) >> 3 & 7 : 0; }
static int ds_rock_lumina(const u8 *g) { return rival(g) == 5; }
// the wedding a week after he says yes, not on a festival (as special.c's for More Friends' three)
static int festival_day(u32 season, u32 day) {
    static const u8 days[] = { 1, 14, 18, 22, 32 + 1, 32 + 7, 32 + 20, 32 + 24, 64 + 3, 64 + 9, 64 + 13, 64 + 18, 64 + 21, 64 + 30, 96 + 14, 96 + 30 };
    for (u32 i = 0; i < sizeof days; i++) if (days[i] == season * 32 + day) return 1;
    return 0;
}
// their wedding (rock.py): the morning of the Saturday a week after their last scene (that was a Saturday's, after the
// morning), not on a festival, while neither farmer has won one of them
#define engaged_ F(u32 (*)(const u8 *), 0x080A041C)
static int wedding_due(const u8 *g) {
    if (!g || rival(g) != 4 || rchosen(g) || (lchosen(g) && wife(g) == LUMINA_K) || engaged_(g + 0x1CD4)) return 0;   // (nor the
    Date d;                                                              // farmer engaged: the farmer's own wedding may be that day)
    read_date(&d, g + 0x10);
    return d.weekday == 6 && !festival_day(d.season, d.day);
}
// Rock's love for the girl (his record's +20, +21) in STORE DS_ROCK_STORE, +1; +2 his heart events she has seen (bits 0-2) and
// his and Lumina's (bits 3-5: rock.py). STORE 1072-1074: nothing wrote there before (special.py's "SPCL" ends at 1071)
#define RSHADOW (KSHADOW + 4)
static void rock_love(u8 *g) {
    u8 *rec = RECS[ROCK_K].b + LOVE, loaded = 0;
    for (int j = 0; j < 2; j++) loaded |= STORE(g, DS_ROCK_STORE + j) != RSHADOW[j];
    for (int j = 0; j < 2; j++)
        if (loaded) rec[j] = RSHADOW[j] = STORE(g, DS_ROCK_STORE + j);
        else if (rec[j] != RSHADOW[j]) STORE(g, DS_ROCK_STORE + j) = RSHADOW[j] = rec[j];
}
// Muffy's love for the boy, or Griffin's for the girl (Seth, 2026-12-25: bar.py), the one of them a save may court: that
// one's record's +20, +21 in RESIDENTS +8, +9 (the save's tail: savetail.py); +10 that one's heart events seen (bits 0-2)
// and their two's scenes (bits 3-5, for either farmer)
// +11, +12: the day (today() + 1, 14 bits) after a scene of which someone stays behind a counter, gone out and in again (Seth,
// 2026-12-26): the bar's (bit 15 clear: Muffy for the boy, Griffin for the girl), the inn's (bit 14: Ruby)
// +13, +14: the courted one's record's +22, +23 (the engine's bits: engaged, married, as the King's store's +10, +11 for the
// others); +15, +16: ds_dig_tent's day (saves of 2026-12-26 to 28 may hold the day of the wedding there). Married to the farmer they are home for
// good, neither at the bar in the evening (Seth: Muffy 2026-12-26, Griffin 2026-12-28)
enum { R_LOVE = DS_RESIDENTS + 2 + 2 * FIELDS, R_SCENES = R_LOVE + 2, R_BAR = R_SCENES + 1, R_BITS = R_BAR + 2, R_WED = R_BITS + 2 };
_Static_assert(R_WED + 2 == DS_RESIDENTS + 17 && R_WED + 2 + 2 * FIELDS <= DS_RESIDENTS_END, "the residents' bytes");
static u32 today(const u8 *g);
enum { STAY_BAR, STAY_INN };
static int ds_stays(const u8 *g, u32 where) {
    u32 v = STORE(g, R_BAR) | STORE(g, R_BAR + 1) << 8;
    return (v & 0x3FFF) == ((today(g) + 1) & 0x3FFF) && (where == STAY_INN ? v >> 14 & 1 : !(v >> 15));
}
static void stay(u8 *g, u32 where) {
    u32 v = STORE(g, R_BAR) | STORE(g, R_BAR + 1) << 8, t = (today(g) + 1) & 0x3FFF;
    if ((v & 0x3FFF) != t) v = t | 0x8000;
    v = where == STAY_INN ? v | 0x4000 : v & 0x7FFF;
    STORE(g, R_BAR) = v; STORE(g, R_BAR + 1) = v >> 8;
}
static int ds_muffy_bar(const u8 *g) { return !girl(g) && ds_stays(g, STAY_BAR); }
static int ds_griffin_bar(const u8 *g) { return girl(g) && ds_stays(g, STAY_BAR); }
static int ds_ruby_inn(const u8 *g) { return ds_stays(g, STAY_INN); }
// Flora and Carter after her black event (the boy's), Carter after his yellow (the girl's): gone home to the tent, there for the rest of that day
// (today() + 1, in R_WED's two)
#define DIG_SCENE(g) (STORE(g, DS_RESIDENTS + 31) & 7)                    // G_SCENES's, below
static int dig_today(const u8 *g) { return (STORE(g, R_WED) | STORE(g, R_WED + 1) << 8) == ((today(g) + 1) & 0xFFFF); }
static int ds_dig_tent(const u8 *g, int carter) { return (carter || !girl(g)) && DIG_SCENE(g) == (girl(g) ? 4 : 1) && dig_today(g); }
// the hot spring where Flora and the farmer dug (bath.py): from the day after her blue event, the boy's third (its day in the same two)
__attribute__((used)) int ds_bath_built(const u8 *g) { return !girl(g) && (DIG_SCENE(g) > 3 || (DIG_SCENE(g) == 3 && !dig_today(g))); }
#define VSHADOW (RSHADOW + 2)
_Static_assert(DS_RECORDS + 27 * DS_PEOPLE + 4 + sizeof(State) + 25 <= 0x03004FE0, "IWRAM: the records, State and shadows");
_Static_assert(DS_PEOPLE <= 32, "pending: a bit each");
static int courted(const u8 *g) { return girl(g) ? GRIFFIN_K : MUFFY_K; }
static int res_at(int j) { return j < 2 ? R_LOVE + j : R_BITS + j - 2; }
static void res_love(u8 *g) {
    u8 *rec = RECS[courted(g)].b + LOVE, loaded = 0;
    for (int j = 0; j < 4; j++) loaded |= STORE(g, res_at(j)) != VSHADOW[j];
    for (int j = 0; j < 4; j++)
        if (loaded) rec[j] = VSHADOW[j] = STORE(g, res_at(j));
        else if (rec[j] != VSHADOW[j]) STORE(g, res_at(j)) = VSHADOW[j] = rec[j];
}
// Keira's love for the boy, as those (Seth, 2026-12-29: keira.py), and her heart events: bits 0-3 how far they are, 4-7 the gem
// (her record's +22, +23, the engine's bits of the engaged and married, in two more, past Carter's and Flora's)
enum { P_LOVE = DS_RESIDENTS + 26, P_EVENTS = P_LOVE + 2, P_BITS = DS_RESIDENTS + 34 };
_Static_assert(P_LOVE == DS_RESIDENTS + 23 + FIELDS && P_EVENTS < DS_RESIDENTS_END, "Keira's bytes");
// Flora's love for the boy, or Carter's for the girl (Seth, 2026-12-29: dig_events.py), as Muffy's or Griffin's: the one a save
// may court; +2 that one's heart events seen (bits 0-2) and their two's scenes (bits 3-5); +3, +4 kept for the engine's bits
// of the engaged and married (as Muffy's R_BITS)
enum { G_LOVE = P_EVENTS + 1, G_SCENES = G_LOVE + 2 };
_Static_assert(G_SCENES == DS_RESIDENTS + 31 && G_SCENES + 3 == P_BITS && P_BITS + 2 <= DS_RESIDENTS_END, "Carter's and Flora's bytes, and Keira's two");
static int keira_at(int j) { return j < 2 ? P_LOVE + j : P_BITS + j - 2; }
#define PSHADOW (VSHADOW + 4)
static void keira_love(u8 *g) {
    u8 *rec = RECS[KEIRA_K].b + LOVE, loaded = 0;
    for (int j = 0; j < 4; j++) loaded |= STORE(g, keira_at(j)) != PSHADOW[j];
    for (int j = 0; j < 4; j++)
        if (loaded) rec[j] = PSHADOW[j] = STORE(g, keira_at(j));
        else if (rec[j] != PSHADOW[j]) STORE(g, keira_at(j)) = PSHADOW[j] = rec[j];
}
// Leia's love for the boy (Seth, 2026-12-30: leia.py), the same way; +2 her heart events seen; +3, +4 kept for the engine's bits
enum { A_LOVE = P_BITS + 2, A_EVENTS = A_LOVE + 2, A_BITS = A_EVENTS + 1 };
_Static_assert(A_BITS + 2 <= DS_RESIDENTS_END, "Leia's bytes");
#define ASHADOW (PSHADOW + 9)                                            // after GSHADOW's 4 and WHOSE
static int leia_at(int j) { return j < 2 ? A_LOVE + j : A_BITS + j - 2; }
static void leia_love(u8 *g) {
    u8 *rec = RECS[DS_LEIA_K].b + LOVE, loaded = 0;
    for (int j = 0; j < 4; j++) loaded |= STORE(g, leia_at(j)) != ASHADOW[j];
    for (int j = 0; j < 4; j++)
        if (loaded) rec[j] = ASHADOW[j] = STORE(g, leia_at(j));
        else if (rec[j] != ASHADOW[j]) STORE(g, leia_at(j)) = ASHADOW[j] = rec[j];
}
static int ds_leia_sea(const u8 *g) { return !girl(g) && (STORE(g, A_EVENTS) & 7) >= 4; }   // gone home: not in her bath any more
// FoMT's sea gives its Message in a Bottle once in a game (080A4288: how many were caught, 0: it may be): again while Leia's
// yellow heart event waits for one, as HMDS's
__attribute__((used)) u32 ds_bottle(void) {
    u8 *g = NOW_GAME;
    if (!girl(g) && (STORE(g, A_EVENTS) & 7) == 3 && (STORE(g, A_LOVE) | STORE(g, A_LOVE + 1) << 8) >= 40000) return 0;
    return *(const u32 *)(g + 0x2C80 + 8 * 3);
}
#define GSHADOW (PSHADOW + 4)
static int dig_at(int j) { return j < 2 ? G_LOVE + j : G_SCENES + 1 + j - 2; }
static void dig_love(u8 *g) {
    u8 *rec = RECS[girl(g) ? CARTER_K : FLORA_K].b + LOVE, loaded = 0;
    for (int j = 0; j < 4; j++) loaded |= STORE(g, dig_at(j)) != GSHADOW[j];
    for (int j = 0; j < 4; j++)
        if (loaded) rec[j] = GSHADOW[j] = STORE(g, dig_at(j));
        else if (rec[j] != GSHADOW[j]) STORE(g, dig_at(j)) = GSHADOW[j] = rec[j];
}
// Whose the loves kept are: some of the STORE's are one for the two farmers (Flora's or Carter's, Muffy's or Griffin's, Lumina's or
// the King's). The other farmer's save loaded over this one (the diary's Load), with the very same number in it, was taken for the
// same game, and the love of the one never courted there, 0, was put in it (Seth, 2026-12-30: Flora's blue event did not come
// after Carter's game). Another farmer: all of them are read again
#define WHOSE (GSHADOW + 4)
static void whose_loves(u8 *g) {
    u8 who = 0xA0 | (girl(g) ? 1 : 0);
    if (*WHOSE == who) return;
    *WHOSE = who;
    KSHADOW[0] = ~STORE(g, DS_KING_STORE + kept_at[0]); RSHADOW[0] = ~STORE(g, DS_ROCK_STORE); VSHADOW[0] = ~STORE(g, R_LOVE);
    PSHADOW[0] = ~STORE(g, P_LOVE); GSHADOW[0] = ~STORE(g, G_LOVE); ASHADOW[0] = ~STORE(g, A_LOVE);
}
static u32 res_events(const u8 *g) { return g ? STORE(g, R_SCENES) & 7 : 0; }
static u32 res_rival(const u8 *g) { return g ? STORE(g, R_SCENES) >> 3 & 7 : 0; }
// their own wedding (bar_married.py): a Saturday morning after their fourth scene, as Rock's and Lumina's; theirs first
static int res_wedding_due(const u8 *g) {
    if (!g || res_rival(g) != 4 || res_chosen(g) || wedding_due(g) || engaged_(g + 0x1CD4)) return 0;
    Date d; read_date(&d, g + 0x10);
    return d.weekday == 6 && !festival_day(d.season, d.day);
}
// Carter's and Flora's (dig_married.py), the same way; the others' first
static int dig_wedding_due(const u8 *g) {
    if (!g || (STORE(g, G_SCENES) >> 3 & 7) != 4 || dig_chosen(g) || wedding_due(g) || res_wedding_due(g) || engaged_(g + 0x1CD4)) return 0;
    Date d; read_date(&d, g + 0x10);
    return d.weekday == 6 && !festival_day(d.season, d.day);
}
// married to the farmer, home all day (people.py's work_day is the other): Carter's Tuesdays, Flora's every other day, festivals, and a day of
// theirs (the wedding, an anniversary, the baby's news: day_off, in R_WED's two)
static void day_off(u8 *g) { u32 t = today(g) + 1; STORE(g, R_WED) = t; STORE(g, R_WED + 1) = t >> 8; }
static int ds_off(const u8 *g) {
    Date d; read_date(&d, g + 0x10);
    return (d.weekday == 2) == girl(g) || festival_day(d.season, d.day) || (d.season == 3 && d.day == 24) || dig_today(g);
}
static void king_love(u8 *g) {
    if (!king_ready(g)) {
        for (int i = DS_KING_STORE + 2; i < 1000; i++) STORE(g, i) = 0;
        STORE(g, DS_KING_STORE) = girl(g) ? 'K' : 'L'; STORE(g, DS_KING_STORE + 1) = 'M';
    }
    whose_loves(g);
    u8 *rec = RECS[sk(g)].b + LOVE, loaded = 0;
    for (int j = 0; j < 4; j++) loaded |= STORE(g, DS_KING_STORE + kept_at[j]) != KSHADOW[j];
    for (int j = 0; j < 4; j++)
        if (loaded) rec[j] = KSHADOW[j] = STORE(g, DS_KING_STORE + kept_at[j]);
        else if (rec[j] != KSHADOW[j]) STORE(g, DS_KING_STORE + kept_at[j]) = KSHADOW[j] = rec[j];
    rock_love(g); res_love(g); keira_love(g); dig_love(g); leia_love(g);
    if (chosen(g) && kbits(g, 0) == 2 && kbits(g, 1) == 0 && !STORE(g, K_DATE)) {
        Date d; read_date(&d, g + 0x10);
        u32 season = d.season, day = d.day + 7;
        for (;;) {
            if (day > 30) { day -= 30; season = (season + 1) & 3; }
            if (!festival_day(season, day)) break;
            day++;
        }
        STORE(g, K_DATE) = season + 1; STORE(g, K_DATE + 1) = day;
    }
}
// script flags (the engine's getter 0804590C and setter 08048FFC, in front of special.c's and romance.s's): DS_CHOSEN_FLAG,
// the aliases, and the wedding's date (flags 51 and 52) while she is engaged or married to him
int ds_get_flag(const u8 *engine, u32 flag) {
    const u8 *g = *(const u8 **)(engine + 0x350);
    if (flag == DS_CHOSEN_FLAG) return chosen(g);
    if (flag == DS_LUMINA_FLAG) return lchosen(g) && wife(g) == LUMINA_K;
    if (flag == DS_WIFE_FLAG) return lchosen(g);                         // Lumina or Muffy: the Goddess's scenes theirs
    if (flag == DS_RES_CHOSEN_FLAG) return res_chosen(g);
    if (flag == DS_RES_WEDDING_FLAG) return res_wedding_due(g);
    if (flag == DS_DIG_CHOSEN_FLAG) return dig_chosen(g);
    if (flag == DS_DIG_WEDDING_FLAG) return dig_wedding_due(g);
    if (flag == DS_KEIRA_CHOSEN_FLAG) return keira_chosen(g);
    if (flag == DS_LEIA_CHOSEN_FLAG) return leia_chosen(g);
    if (flag == DS_DIG_VISIT_FLAG) return g && !girl(g) && dig_chosen(g) && !ds_off(g);   // Flora's Tuesdays (dig_married.visit)
    if (flag == DS_EVENTS_FLAG) return g && !girl(g) && king_ready(g) ? STORE(g, L_EVENTS) : 0;
    if (flag == DS_VISIT_FLAG) return (g && !girl(g) && king_ready(g) && STORE(g, L_EVENTS) == 1) || wedding_due(g) || res_wedding_due(g) || dig_wedding_due(g);   // lumina.py's morning visit
    if (flag == DS_WEDDING_FLAG) return wedding_due(g);                  // (and rock.py's wedding, in the same wrap)
    if (flag == DS_ROCK_CHOSEN_FLAG) return rchosen(g);
    if (flag == DS_AGAIN_FLAG) return ST->hold;                          // which scene's end: wedding_guests.py's 3 to 5
    if (flag == DS_SCENE_FLAG) return g && king_ready(g) ? STORE(g, L_SCENE) : 0;
    if (flag == DS_ROCK_EVENTS_FLAG) return g ? STORE(g, DS_ROCK_STORE + 2) & 7 : 0;
    if (flag == DS_ROCK_RIVAL_FLAG) return rival(g);
    if (flag == DS_RES_EVENTS_FLAG) return res_events(g);
    if (flag == DS_KEIRA_EVENTS_FLAG) return g ? STORE(g, P_EVENTS) & 15 : 0;
    if (flag == DS_KEIRA_GEM_FLAG) return g ? STORE(g, P_EVENTS) >> 4 : 0;
    if (flag == DS_RES_RIVAL_FLAG) return res_rival(g);
    if (flag == DS_LEIA_EVENTS_FLAG) return g ? STORE(g, A_EVENTS) & 7 : 0;
    if (flag == DS_LEIA_HUMAN_FLAG) return g ? STORE(g, A_EVENTS) >> 3 & 1 : 0;
    if (flag == DS_DIG_EVENTS_FLAG) return g ? STORE(g, G_SCENES) & 7 : 0;
    if (flag == DS_DIG_RIVAL_FLAG) return g ? STORE(g, G_SCENES) >> 3 & 7 : 0;
    if (flag == DS_BED_FLAG) {                                           // where the bed is in the farmhouse's three sizes
        static const u16 bed[] = { 216, 336, 400, 400 };
        return g ? bed[F(u32 (*)(const u8 *), 0x0800BF14)(g + 500) & 3] : 0;
    }
    if (flag == DS_RES_DATE_FLAG) return g && !girl(g) && res_events(g) == 3;   // bar.py's Muffy's date: the boy out of the farmhouse
    if (!chosen(g)) return -1;
    if (flag >= DS_KAPPA_FLAG && flag < DS_KAPPA_FLAG + ALIASES) return kbits(g, flag - DS_KAPPA_FLAG);
    if ((flag == 51 || flag == 52) && (kbits(g, 0) == 2 || kbits(g, 1) == 2) && STORE(g, K_DATE))
        return flag == 51 ? STORE(g, K_DATE) - 1 : STORE(g, K_DATE + 1);
    return -1;
}
enum { CARTER = 22 };                                                    // his place (rock.PRIEST)
int ds_set_flag(const u8 *engine, u32 flag, u32 value) {
    u8 *g = *(u8 *const *)(engine + 0x350);
    if (!g) return 0;
    if (flag == DS_CHOSEN_FLAG || flag == DS_LUMINA_FLAG) {
        if (girl(g) != (flag == DS_CHOSEN_FLAG)) return 1;               // the King is the girl's, Lumina the boy's
        king_love(g); STORE(g, K_FLAGS) = (STORE(g, K_FLAGS) & ~1) | (value & 1); return 1;
    }
    if (flag == DS_RES_CHOSEN_FLAG) { king_love(g); STORE(g, K_FLAGS) = (STORE(g, K_FLAGS) & ~63) | (value & 1 ? 5 : 0); return 1; }
    if (flag == DS_DIG_CHOSEN_FLAG) { king_love(g); STORE(g, K_FLAGS) = (STORE(g, K_FLAGS) & ~63) | (value & 1 ? 9 : 0); return 1; }
    if (flag == DS_LEIA_CHOSEN_FLAG) { if (!girl(g)) { king_love(g); STORE(g, K_FLAGS) = (STORE(g, K_FLAGS) & ~63) | (value & 1 ? 33 : 0); } return 1; }
    if (flag == DS_KEIRA_CHOSEN_FLAG) { if (!girl(g)) { king_love(g); STORE(g, K_FLAGS) = (STORE(g, K_FLAGS) & ~63) | (value & 1 ? 17 : 0); } return 1; }
    if (flag == DS_EVENTS_FLAG) { if (!girl(g)) { king_love(g); STORE(g, L_EVENTS) = value; } return 1; }
    if (flag == DS_ROCK_CHOSEN_FLAG) {                                   // (after DS_CHOSEN_FLAG: the girl's only)
        if (girl(g)) { king_love(g); STORE(g, K_FLAGS) = (STORE(g, K_FLAGS) & ~2) | (value & 1) << 1; if (value & 1) { ds_sync(g); stay(g, STAY_INN); } }   // told Ruby
        return 1;
    }
    if (flag == DS_SCENE_FLAG) { king_love(g); STORE(g, L_SCENE) = value; return 1; }
    if (flag == DS_ROCK_EVENTS_FLAG) { u8 *b = &STORE(g, DS_ROCK_STORE + 2); *b = (*b & ~7) | (value & 7); if (value == 2) { ds_sync(g); stay(g, STAY_INN); } return 1; }   // his purple: Ruby is back
    if (flag == DS_ROCK_RIVAL_FLAG) { u8 *b = &STORE(g, DS_ROCK_STORE + 2); *b = (*b & ~(7 << 3)) | (value & 7) << 3; return 1; }
    if (flag == DS_LEIA_EVENTS_FLAG) { ds_sync(g); STORE(g, A_EVENTS) = (STORE(g, A_EVENTS) & ~7) | (value & 7); return 1; }
    if (flag == DS_LEIA_HUMAN_FLAG) { ds_sync(g); STORE(g, A_EVENTS) = (STORE(g, A_EVENTS) & ~8) | (value & 1) << 3; return 1; }
    if (flag == DS_KEIRA_EVENTS_FLAG || flag == DS_KEIRA_GEM_FLAG) {
        ds_sync(g); int up = flag == DS_KEIRA_GEM_FLAG ? 4 : 0; u8 *b = &STORE(g, P_EVENTS);
        *b = (*b & ~(15 << up)) | (value & 15) << up; return 1;
    }
    if (flag == DS_RES_EVENTS_FLAG) {
        ds_sync(g); u8 *b = &STORE(g, R_SCENES); *b = (*b & ~7) | (value & 7);
        if (value == 1 || (girl(g) && value >= 3)) stay(g, STAY_BAR);    // Griffin's blue and yellow: "back to the bar"
        if (value == 3 && girl(g)) stay(g, STAY_INN);                    // his blue: Ruby cooked for them
        return 1;
    }
    if (flag == DS_DIG_EVENTS_FLAG || flag == DS_DIG_RIVAL_FLAG) {
        ds_sync(g); int up = flag == DS_DIG_RIVAL_FLAG ? 3 : 0; u8 *b = &STORE(g, G_SCENES);
        *b = (*b & ~(7 << up)) | (value & 7) << up;
        if (!up && (value == (girl(g) ? 4 : 1) || (!girl(g) && value == 3))) { u32 t = today(g) + 1; STORE(g, R_WED) = t; STORE(g, R_WED + 1) = t >> 8; }   // ds_dig_tent, ds_bath_built
        if (!up && value == (girl(g) ? 3 : 2)) stay(g, STAY_INN);        // Carter's blue, Flora's purple: Ruby is at the inn
        return 1;
    }
    if (flag == DS_RES_RIVAL_FLAG) { ds_sync(g); u8 *b = &STORE(g, R_SCENES); *b = (*b & ~(7 << 3)) | (value & 7) << 3; return 1; }
    if (flag == DS_AGAIN_FLAG) {                                         // a scene's end (lumina.AGAIN): 1, held till the farmer leaves;
        if (value == 2) { ST->hold = 0; ST->pending = (1u << DS_PEOPLE) - 1; }   // 2 (lumina.BY_CLOCK), each put where the clock
        else {                                                           // says now (after FoMT's jump to 17:00, its own people are,
            State *s = ST; s->hold = value; s->held_at = ~0u;                                // ours walked on from where the scene had them: lumina_wife.clinic)
            // a scene that began with a way in (rock.py's at the pond, come from the beach): that was no leaving of the
            // farmer's, and those it set to be put by the clock stay where the scene has them (Rock was put back on his
            // walk to the pond when the scene ended, 2026-12-23), their pictures made anew as the update would
            u8 *m = s->scene ? *(u8 **)(s->scene + 4) : 0;
            if (m) s->where = *(u32 *)m;
            for (int k = 0; k < DS_PEOPLE; k++)
                if (s->pending >> k & 1 && s->person[k]) F(void (*)(void *), 0x0801FDC0)(s->person[k]);
            s->pending = 0;
            // and stopped: a scene's walks (Proc008, Proc00A) leave the actor's speed (+0x18, +0x1C) set, which the game's
            // update by the clock would put right, but held, nothing did, and the frame's movement went on with it after
            // the scene (Muffy glided off the bar's left side after her black event, Seth, 2026-12-25)
            for (int k = 0; k < DS_PEOPLE; k++)
                if (s->person[k]) { ((int *)s->person[k])[0x18 / 4] = 0; ((int *)s->person[k])[0x1C / 4] = 0; }
            int *carter = value >= 3 && s->scene ? ((int **)(s->scene + 8))[CARTER] : 0;   // (his morning's walk: off to the left)
            if (carter) carter[0x18 / 4] = carter[0x1C / 4] = 0;
        }
        return 1;
    }
    // a day of theirs at home (the boy's wives': the Goddess's 371-380; the girl's husbands': below; his child's fall)
    if (value && dig_chosen(g) && (girl(g) ? flag == DS_FALL_FLAG : flag >= 371 && flag <= 380)) day_off(g);
    if (!chosen(g) || flag < DS_KAPPA_FLAG || flag >= DS_KAPPA_FLAG + ALIASES) return 0;
    set_kbits(g, flag - DS_KAPPA_FLAG, value);
    if (value && flag != DS_KAPPA_FLAG && dig_chosen(g)) day_off(g);
    // his wedding: the church's layout with shared sprite colours, as romance.s does for the Kappa's (GameData + 0x2158)
    if (flag == DS_KAPPA_FLAG + 1) *(u16 *)(g + 0x2158) = value == 1 ? 371 : 0xFFFF;
    return 1;
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_get_flag_hook\nds_get_flag_hook:\n"
        " push {r0, r1, r2, lr}\n bl ds_get_flag\n adds r3, r0, #1\n bne 1f\n"
        " pop {r0, r1, r2}\n pop {r3}\n mov lr, r3\n ldr r3, =" STR(OLD_GET) "\n bx r3\n"
        "1: add sp, #12\n pop {r1}\n bx r1\n.ltorg\n"
        ".thumb_func\n.global ds_set_flag_hook\nds_set_flag_hook:\n"
        " push {r0, r1, r2, lr}\n bl ds_set_flag\n cmp r0, #0\n bne 1f\n"
        " pop {r0, r1, r2}\n pop {r3}\n mov lr, r3\n ldr r3, =" STR(OLD_SET) "\n bx r3\n"
        "1: add sp, #12\n pop {r1}\n bx r1\n.ltorg\n");
// Whom she is engaged or married to (080A041C, 080A0490, in front of special.c's): him, as his place (DS_KING_PLACE, which
// holds him outside the valley once she has chosen him). Callers wanting a bachelorette's record or the baby's place keep
// the bachelorettes' rules (special.c's list)
u32 ds_spouse(const u8 *people, u32 caller, int married) {
    static const u32 own[4] = { 0x080A0B3C + 1, 0x08042E48 + 1, 0x08042FCC + 1, 0x0803DCDA + 1 };
    const u8 *g = people - 0x1CD4;
    if (lchosen(g)) {                    // the boy and Lumina: the Goddess's number (31, her scenes lumina_wife.py's), by the
        u32 status = RECS[wife(g)].b[22] & 7;   // status the proposal and wedding gave her record (ds_love_wife's), not the
        if (married && caller != own[3]) for (int i = 0; i < 3; i++) if (caller == own[i]) return 0;   // Goddess's
        return status > (married ? 5u : 4u) ? 31 : 0;
    }
    if (!chosen(g)) return 0;
    if (married) for (int i = 0; i < 4; i++) if (caller == own[i]) return 0;
    return (kbits(g, 1) == 2 ? married : !married && kbits(g, 0) == 2) ? DS_KING_PLACE : 0;
}
#define WRAP(name, old, married) __asm__(".syntax unified\n.thumb\n.thumb_func\n.global " #name "\n" #name ":\n" \
        " push {r0, r1, r2, lr}\n mov r1, lr\n movs r2, #" #married "\n bl ds_spouse\n cmp r0, #0\n beq 1f\n" \
        " add sp, #12\n pop {r1}\n bx r1\n" \
        "1: pop {r0, r1, r2}\n pop {r3}\n mov lr, r3\n ldr r3, =" STR(old) "\n bx r3\n.ltorg\n");
// The status screen's family page (08061644, in front of husband.c's page_hook): married to him, his head, his love and name
extern const u8 ds_king_head[], ds_lumina_head[], ds_rock_head[], ds_muffy_head[], ds_griffin_head[], ds_carter_head[], ds_flora_head[], ds_keira_head[], ds_leia_head[];
static int partner(const u8 *g) { return girl(g) ? husband(g) : wife(g); }
u32 ds_page_title(void) { return DS_NAME + partner(NOW_GAME); }
void *ds_page(u32 who, const u8 **picture, const u8 *people) {
    u8 *g = (u8 *)people - 0x1CD4;
    if (who == 31) {                                                     // the boy's wife: Lumina (lumina_wife.py)
        if (!lchosen(g)) return 0;
        const u8 *hers = res_chosen(g) ? ds_muffy_head : dig_chosen(g) ? ds_flora_head : keira_chosen(g) ? ds_keira_head : leia_chosen(g) ? ds_leia_head : ds_lumina_head;
        picture[2] = hers; picture[3] = hers + 0x80;
        ds_sync(g); return &RECS[wife(g)];
    }
    if (!chosen(g) || kbits(g, 1) != 2) return 0;
    const u8 *head = res_chosen(g) ? ds_griffin_head : dig_chosen(g) ? ds_carter_head : rchosen(g) ? ds_rock_head : ds_king_head;
    picture[2] = head; picture[3] = head + 0x80;
    ds_sync(g);
    return &RECS[husband(g)];
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_page_hook\nds_page_hook:\n"
        " cmp r0, #31\n beq 6f\n"
        " cmp r0, #" STR(DS_KING_PLACE) "\n bne 1f\n6: mov r1, r10\n ldr r2, [r4]\n adds r2, r2, r7\n bl ds_page\n cmp r0, #0\n beq 2f\n"
        " str r0, [sp, #0x1d8]\n push {r0}\n bl ds_page_title\n adds r1, r0, #0\n pop {r0}\n str r1, [sp, #0x1d4]\n ldr r3, =0x08061758 + 1\n bx r3\n"
        "2: ldr r0, [sp, #0x1d4]\n1: ldr r3, =" STR(OLD_PAGE) "\n bx r3\n.ltorg\n");
WRAP(ds_spouse_hook, OLD_SPOUSE, 1)
WRAP(ds_engaged_hook, OLD_ENGAGED, 0)
static u32 today(const u8 *g) { Date d; read_date(&d, g + 0x10); return (d.year * 120 + d.season * 30 + d.day - 1) & 0xFFFF; }
static u32 last_day(const u8 *g) { return STORE(g, LAST) | STORE(g, LAST + 1) << 8; }
__attribute__((optimize("O2", "no-tree-loop-distribute-patterns"))) static void ds_sync(u8 *g) {
    static const char magic[4] = "DSPL";
    int ours = 1;
    for (int j = 0; j < 4; j++) ours &= STORE(g, DS_STORE + j) == magic[j];
    if (!ours) {                                                         // first time in this save: from nothing
        for (int i = DS_STORE + 4; i < LAST; i++) STORE(g, i) = 0;
        u32 t = today(g); STORE(g, LAST) = t; STORE(g, LAST + 1) = t >> 8;
        for (int j = 0; j < 4; j++) STORE(g, DS_STORE + j) = magic[j];
    }
    if (STORE(g, DS_STORE2) != 'D' || STORE(g, DS_STORE2 + 1) != '2') {   // the guests' first time in this save
        for (int k = DS_HOSTS; k < DS_HOSTS + 2; k++) for (int j = 0; j < FIELDS; j++) STORE(g, at_(k, j)) = 0;
        STORE(g, DS_STORE2) = 'D'; STORE(g, DS_STORE2 + 1) = '2';
    }
    if (STORE(g, DS_RESIDENTS) != 'V' || STORE(g, DS_RESIDENTS + 1) != 'R') {   // Muffy's and Griffin's first time in this save
        for (int i = DS_RESIDENTS + 2; i < DS_RESIDENTS_END; i++) STORE(g, i) = 0;   // (savetail.c brought a day-old save's)
        STORE(g, DS_RESIDENTS) = 'V'; STORE(g, DS_RESIDENTS + 1) = 'R';
    }
    if (STORE(g, DS_STORE3) != 'K') {                                     // the later guests' first time in this save
        for (int j = 0; j < FIELDS; j++) STORE(g, at_(KING_K, j)) = 0;
        STORE(g, DS_STORE3) = 'K';
    }
    for (int k = 0; k < DS_PEOPLE; k++) {                                // (each frame: at_ asked once each, 2026-12-29: with the
        int at = at_(k, 0); if (at < 0) continue;                        // farm's hens about a frame was now and then too long)
        u8 *was = SHADOW + FIELDS * k, *rec = RECS[k].b + AT, *kept = &STORE(g, at); int by = &STORE(g, at + 1) - kept;
        if (kept[0] != was[0] || kept[by] != was[1] || kept[2 * by] != was[2])   // a save just loaded
            for (int j = 0; j < FIELDS; j++) rec[j] = was[j] = kept[by * j];
        else if (rec[0] != was[0] || rec[1] != was[1] || rec[2] != was[2])
            for (int j = 0; j < FIELDS; j++) kept[by * j] = was[j] = rec[j];
    }
    king_love(g);
    u32 t = today(g), days = (t - last_day(g)) & 0xFFFF;
    if (days) {                                                          // nights gone by since last seen to: FoMT's night for each
        if (days >= 0x8000) days = 0;                                    // a date set back: no nights, only today's
        if (days > 120) days = 120;
        while (days--) for (int k = 0; k < DS_PEOPLE; k++) night(&RECS[k], rand_() % 100);
        for (int k = 0; k < DS_PEOPLE; k++) *(u16 *)(RECS[k].b + 0x10) = 0;   // a scene's talk given one of them (Proc08C: the record's +0x10)
                                                                         // and never had: gone by morning (More Friends' 177 does
                                                                         // it for the Kappa's number only, 168 for the Goddess's)
        STORE(g, LAST) = t; STORE(g, LAST + 1) = t >> 8;
        for (int k = 0; k < DS_PEOPLE; k++)
            for (int j = 0; j < FIELDS && at_(k, 0) >= 0; j++) STORE(g, at_(k, j)) = SHADOW[FIELDS * k + j] = RECS[k].b[AT + j];
        king_love(g);
    }
}
// A guest in its host's place: where the farmer is (the map's location) is one of the guest's, the place holds the
// guest's person, elsewhere the host's. In at once (the guest is then put where the clock says); out only some frames
// after the farmer has left, so that the game has seen to it on the new map first (as it does for anyone not there)
#define SWAP_OUT 8
// where one's day has them now is this place (not a scene's: the wedding puts the King in the church, his day at home)
static int due_here(void *e, int k, u32 where) {
    const Day *day = ds_routines[k].days[ds_routines[k].select(*(const u8 **)((u8 *)e + 0x34))];
    if (!day) return 0;
    u32 t = clock_now(e), i = 0;
    while (i + 1 < day->n && day->entries[i + 1].time <= t) i++;
    return day->entries[i].path && (day->entries[i].path->where & 0x3FF) == where;   // (above: FoMT's own marks, 0x1000)
}
// Rock (Seth, 2026-12-23) has no place of his own (all 100 are the game's or ours): anywhere in the valley he has a place of
// the game's whose person never comes there (people.py's BORROWED_PLACE: Thomas's), and it is given back when the farmer
// is out of the valley again (after SWAP_OUT frames, as a guest's), its person then put where its own day says (told of 3
// minutes, as ours: it was not seen to meanwhile) and its picture made anew
#define BORROWED 255
// rock.py's wedding on the beach (lumina.SCENE_FLAG 3): that morning Rock comes to the farmhouse in Lumina's place, as he lives there once the girl has
// married him (Seth, 2026-12-24): rock_out
static int wedding(const u8 *g) { return king_ready(g) && STORE(g, L_SCENE) >= 3 && STORE(g, L_SCENE) <= 5; }
// who is in Lumina's place outside the valley, but her: the one the farmer has chosen; on the morning of a wedding of the
// valley's own the groom at the farmhouse (L_SCENE 3: Rock, 4: Griffin, 5: Carter); -1: no one else
static int out_who(const u8 *g) {
    if (wedding(g)) return STORE(g, L_SCENE) == 5 ? CARTER_K : STORE(g, L_SCENE) == 4 ? GRIFFIN_K : ROCK_K;
    return chosen(g) ? husband(g) : res_chosen(g) ? MUFFY_K : dig_chosen(g) ? FLORA_K : keira_chosen(g) ? KEIRA_K : leia_chosen(g) ? DS_LEIA_K : -1;
}
static void borrow(u8 *scene, u32 where, int k, const u8 *g) {
    State *s = ST; void **slot = (void **)(scene + 8) + ds_place[k]; void *mine = s->person[k];
    if (!mine) return;
    int valley = where >= DS_FIRST_PLACE;
    // Rock at home with her (his day at the farm), or still in Lumina's place outside (it is given back some frames after
    // the farmer has left: not in two places at once)
    // (but he does come to the Duck Festival: duck_festival.py)
    int ducks = where == DS_BEACH && (g[0x11] & 0x7F) == (25 - 1) << 2;
    if ((k == ROCK_K && ds_rock_home(g) && !ducks) || ((void **)(scene + 8))[DS_KING_PLACE] == mine) valley = 0;
    if (valley) {
        if (*slot == mine) return;
        s->lent[k] = *slot;                                               // the game's own person, kept
        *slot = mine; s->pending |= 1u << k;
    } else if (*slot == mine && s->frames >= SWAP_OUT) {
        void *own = s->lent[k]; *slot = own; s->lent[k] = 0;
        if (own) {
            (*(void (***)(void *, int))((u8 *)own + 0x14))[15](own, 3);
            F(void (*)(void *), 0x0801FDC0)(own);
        }
    }
}
// Pastor Carter after the beach weddings (wedding_guests.py): he is the game's own, so its clock had him walk off from there;
// while the guests are held (3, 4) he is left alone too, till the farmer goes (a new map puts him where his day has him)
void ds_carter_update(void *e, int minutes) {
    // (nor by one made anew after the rucksack or the start menu: held_at, ds_make)
    if (ST->hold >= 3 && (minutes < 3 || (ST->held_at == DS_BEACH && (*(const volatile u16 *)0x020027FC & 0x3FF) == DS_BEACH)) && *(u16 *)((u8 *)e + 4) == DS_BEACH) return;   // (3: a new map's, before hold is 0)
    F(void (*)(void *, int), OLD_CARTER)(e, minutes);
}
enum { FARMHOUSE = 29 };
enum { TURNS = 4, IDLE = 240 };                                                     // frames: some game minutes unseen to
__attribute__((optimize("O2", "no-tree-loop-distribute-patterns"))) static void ds_guests(u8 *m, u8 *g) {
    State *s = ST; u8 *scene = s->scene;
    if (!scene || *(u8 **)(scene + 4) != m || *(u8 **)(scene + 0x1038) != g) return;   // not the scene they were made in
    u32 where = *(u32 *)m; int settle = 0;
    if (where != s->where) {
        s->where = where; s->frames = 0; s->held_at = ~0u;
        if (where != DS_LAB && king_ready(g) && STORE(g, L_SCENE) == 7) STORE(g, L_SCENE) = 0;   // Leia up in the lab till the farmer leaves it (leia_married.tell)
        if (s->hold) { s->hold = 0; for (int k = 0; k < DS_PEOPLE; k++) s->pending |= 1u << k; }   // the farmer has left the
    } else if (s->frames < SWAP_OUT && ++s->frames == SWAP_OUT) settle = 1;   // scene's place: each put by the clock
    for (int k = 0; k < DS_PEOPLE; k++) {
        int h = ds_host[k];
        if (h == BORROWED) borrow(scene, where, k, g);
        if (h == k || h == BORROWED) continue;
        int out = k == KING_K && where < DS_FIRST_PLACE;                   // outside the valley: her husband (the King or Rock)
        int them = out ? out_who(g) : -1;
        int in = ds_where[k][0] == where || ds_where[k][1] == where || them >= 0;
        // at his spring the place is Lumina's while her day has her there (HMDS's: she stands before it till 13:00), and his
        // in his own scene there (lumina.SCENE_FLAG 2: king.spring); 1: a scene of hers where he is a guest
        int scene_ = king_ready(g) ? STORE(g, L_SCENE) : 0;
        if (k == KING_K && scene_ == 1) in = 0;
        // Leia on the beach: in her yellow (leia.py: L_SCENE 6), and at night after it, but while Romana is there herself (New Year's)
        if (k == DS_LEIA_K && where == DS_LAB) in = scene_ == 7;           // up in the lab for her scene with Daryl (leia.py: UPSTAIRS)
        if (k == DS_LEIA_K && where == DS_BEACH)
            in = scene_ == 6 || scene_ == 8 || (ds_leia_sea(g) && s->person[k] && due_here(s->person[k], k, where) && !(s->person[h] && due_here(s->person[h], h, where)));
        if (k == DS_DARYL_K && where == DS_BEACH) in = scene_ == 8;         // and Daryl, at her wedding there (leia_married.py: ON_BEACH)
        if (k == KING_K && in && scene_ != 2 && where >= DS_FIRST_PLACE && s->person[h] && due_here(s->person[h], h, where)) in = 0;
        int who = in ? (them >= 0 ? them : k) : h;
        void **slot = (void **)(scene + 8) + ds_place[k];
        if (!s->person[who] || *slot == s->person[who] || (!in && s->frames < SWAP_OUT)) continue;
        if (ds_host[who] == BORROWED && ((void **)(scene + 8))[ds_place[who]] == s->person[who]) continue;   // not till his own is given back
        *slot = s->person[who];
        if (s->hold && s->held_at == where && (s->stood[who][0] & 0x3FF) == where) { F(void (*)(void *), 0x0801FDC0)(s->person[who]); continue; }   // held_back
        s->pending |= 1u << who;
        // (in the farmhouse too when their day has them elsewhere: Griffin stood in the kitchen, a save loaded there in the
        // evening, when he is at the bar)
        if (where < DS_FIRST_PLACE && (where == FARMHOUSE || due_here(s->person[who], who, where))) ds_update(s->person[who], 0);   // indoors the clock stands still, and with it the
    }                                                                     // update that puts one by the clock: at once (the King)
    // one swapped in that the game has still not updated some frames on: a save loaded in the valley (the game saw to the
    // place's people before they were swapped in, and does not again: Rock stayed in his room all day, unseen, 2026-12-24)
    if (settle && !s->hold)
        for (int k = 0; k < DS_PEOPLE; k++)
            if (s->pending >> k & 1 && s->person[k] && ((void **)(scene + 8))[ds_place[k]] == s->person[k]) ds_update(s->person[k], 3);
    // and after that the game still never updates one swapped in after a save was loaded (its list of whom to update by the
    // clock is made when a map is, from the places as they were: Muffy stayed in her room at 8:00, 2026-12-24, as Rock had
    // till the farmer changed places): one in their place the game has left alone a while is updated here, a minute at a
    // time as the clock goes on (the game's own update, with it, says where; one the game does update is left to it)
    u32 minute = s->person[0] ? clock_now(s->person[0]) : 0;
    for (int k = 0; k < DS_PEOPLE; k++) {
        void *p = s->person[k];
        if (!p || ((void **)(scene + 8))[ds_place[k]] != p) { s->idle[k] = 0; continue; }
        if (s->idle[k] < IDLE) { s->idle[k] += s->frames < SWAP_OUT ? 1 : TURNS; continue; }
        if (minute != s->minute && !s->hold) { s->manual = 1; ds_update(p, 1); s->manual = 0; }
    }
    s->minute = minute;
}
// Each frame of a map (basement.c's frame_hook, through the maps' vtable): what talking to them changed goes into STORE
void ds_map_frame(u8 *m) {
    u8 *g = *(u8 **)(m + 0x94);
    if (g) {
        // each every fourth frame, in turn (2026-12-29: every frame they took 7% of it, and with the farm's hens about one was now
        // and then too long: Seth); the guests every frame as the farmer comes to a place. Who asks for a record has ds_sync anyway
        State *s = ST; u32 turn = s->tick++ % TURNS;
        if (turn == 0) ds_sync(g);
        int came = *(u32 *)m != s->where || s->frames < SWAP_OUT;
        if (turn == 2 || came) ds_guests(m, g);
        // basement.c's frame_hook: the game's own, then special.c's like of ds_sync and the cellar's stands: a turn too
        if (turn != 1 && !came) { F(void (*)(void *), 0x080A64B8)(m); return; }
    }
    F(void (*)(void *), OLD_MAP_FRAME)(m);
}
// The birthday of a person (0809FE74, Func07E's: season | day - 1 << 2, as the date's byte 0x11): ours for places DS_FIRST on;
// for DS_FESTIVAL_ID + j, festival j's date (people.py's FESTIVALS), so Func07E(DS_FESTIVAL_ID + j) says whether it is
// today; the others go on to the game's own, its first 4 instructions done here
extern const u8 ds_birthday[DS_PEOPLE], ds_festival[DS_FESTIVALS];
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_birthday_hook\nds_birthday_hook:\n"
        " cmp r1, #98\n bne 9f\n push {r0, r1, lr}\n bl ds_bday98\n adds r3, r0, #1\n beq 8f\n add sp, #8\n pop {r1}\n bx r1\n"
        "8: pop {r0, r1}\n pop {r3}\n mov lr, r3\n9:"
        " cmp r1, #" STR(DS_FESTIVAL_ID) "\n blo 2f\n cmp r1, #" STR(DS_FESTIVAL_ID) " + " STR(DS_FESTIVALS) "\n bhs 1f\n"
        " subs r1, #" STR(DS_FESTIVAL_ID) "\n ldr r0, =ds_festival\n ldrb r0, [r0, r1]\n bx lr\n"
        "2: cmp r1, #" STR(DS_EXTRA) "\n blo 3f\n cmp r1, #" STR(DS_EXTRA) " + " STR(DS_PEOPLE) " - " STR(DS_HOSTS) "\n bhs 1f\n"
        " subs r1, #" STR(DS_EXTRA) " - " STR(DS_HOSTS) "\n b 4f\n"
        "3: cmp r1, #" STR(DS_FIRST) "\n blo 1f\n cmp r1, #" STR(DS_FIRST) " + " STR(DS_HOSTS) "\n bhs 1f\n"
        " subs r1, #" STR(DS_FIRST) "\n4: ldr r0, =ds_birthday\n ldrb r0, [r0, r1]\n bx lr\n"
        "1: push {r4, r5, r6, r7, lr}\n mov r7, sl\n mov r6, r9\n mov r5, r8\n ldr r3, =0x0809FE7D\n bx r3\n.ltorg\n");

// The record of a person (080A06B0: 1-42, and special.c's two): ours for places DS_FIRST on, and the guests' DS_EXTRA on
void *ds_friend(const u8 *people, u32 who) {
    ds_sync((u8 *)people - 0x1CD4);
    return &RECS[who >= DS_EXTRA ? who - DS_EXTRA + DS_HOSTS : who - DS_FIRST];
}
// The love record (080A0878): the Harvest King's for the girl, by his portrait's number (the heart by his name while he talks:
// 080127A0 looks up the love of the portrait shown, as FoMT's people's are their own numbers)
// once she has chosen him: the love and friendship records of 98 (the Kappa's, whose flags are his: her scripts ask for
// More Friends' Kappa's) and the love record of his place 94 (whom ds_spouse gives) are his
void *ds_alias(const u8 *people, u32 who) {
    u8 *g = (u8 *)people - 0x1CD4;
    if (!chosen(g)) return 0;
    ds_sync(g);
    return &RECS[husband(g)];
}
int ds_bday98(void) { const u8 *g = NOW_GAME; return chosen(g) ? ds_birthday[husband(g)] : -1; }
void *ds_love(const u8 *people, u32 who) {
    u8 *g = (u8 *)people - 0x1CD4;
    if (!girl(g)) return 0;
    ds_sync(g);
    return &RECS[KING_K];
}
// Lumina's, for the boy (Seth, 2026-12-23: he may marry her), by any of her portraits' numbers; for the girl the game's own
void *ds_love_wife(const u8 *people, u32 who) {                          // 31, the Goddess's place: Lumina's, chosen
    u8 *g = (u8 *)people - 0x1CD4;
    if (!lchosen(g)) return 0;
    ds_sync(g); return &RECS[wife(g)];
}
// Rock's, for the girl, by any of his portraits' numbers
void *ds_love_rock(const u8 *people, u32 who) {
    u8 *g = (u8 *)people - 0x1CD4;
    if (!girl(g)) return 0;
    ds_sync(g);
    return &RECS[ROCK_K];
}
// Muffy's, for the boy, and Griffin's, for the girl, by any of their portraits' numbers (Seth, 2026-12-25)
void *ds_love_res(const u8 *people, u32 who) {
    u8 *g = (u8 *)people - 0x1CD4; int k;
    if (who - DS_MUFFY_FACE < DS_MUFFY_FACES) k = MUFFY_K;
    else if (who - DS_GRIFFIN_FACE < DS_GRIFFIN_FACES) k = GRIFFIN_K;
    else if (who - DS_KEIRA_FACE < DS_KEIRA_FACES) k = KEIRA_K;
    else if (who - DS_CARTER_FACE < DS_CARTER_FACES) k = CARTER_K;
    else if (who - DS_LEIA_FACE < DS_LEIA_FACES) k = DS_LEIA_K;
    else if (who - DS_FLORA_FACE < DS_FLORA_FACES) k = FLORA_K;
    else return 0;
    if ((k == GRIFFIN_K || k == CARTER_K) != girl(g)) return 0;
    ds_sync(g);
    return &RECS[k];
}
void *ds_love_lumina(const u8 *people, u32 who) {
    u8 *g = (u8 *)people - 0x1CD4;
    if (girl(g)) return 0;
    ds_sync(g);
    return &RECS[LUMINA_K];
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_love_hook\nds_love_hook:\n"
        " cmp r1, #" STR(DS_KING_FACE) "\n beq 3f\n cmp r1, #" STR(DS_KING_PLACE) "\n beq 2f\n cmp r1, #98\n beq 2f\n"
        " cmp r1, #31\n bne 5f\n push {r0, r1, lr}\n bl ds_love_wife\n cmp r0, #0\n beq 4f\n add sp, #8\n pop {r1}\n bx r1\n"
        "5: ldr r3, =" STR(DS_ROCK_FACE) "\n subs r3, r1, r3\n cmp r3, #" STR(DS_ROCK_FACES) "\n bhs 6f\n"     // (past 255: ldr)
        " push {r0, r1, lr}\n bl ds_love_rock\n cmp r0, #0\n beq 4f\n add sp, #8\n pop {r1}\n bx r1\n"
        "6: cmp r1, #" STR(DS_LUMINA_FACE) "\n blo 7f\n cmp r1, #" STR(DS_LUMINA_FACE) " + " STR(DS_LUMINA_FACES) "\n bhs 7f\n"
        " push {r0, r1, lr}\n bl ds_love_lumina\n cmp r0, #0\n beq 4f\n add sp, #8\n pop {r1}\n bx r1\n"
        "2: push {r0, r1, lr}\n bl ds_alias\n cmp r0, #0\n beq 4f\n add sp, #8\n pop {r1}\n bx r1\n"
        "7: push {r0, r1, lr}\n bl ds_love_res\n cmp r0, #0\n beq 4f\n add sp, #8\n pop {r1}\n bx r1\n"
        "4: pop {r0, r1}\n pop {r3}\n mov lr, r3\n"
        "1: ldr r3, =" STR(OLD_LOVE) "\n bx r3\n"
        "3: ldr r3, =ds_love\n bx r3\n.ltorg\n");
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_friend_hook\nds_friend_hook:\n"
        " cmp r1, #98\n bne 5f\n push {r0, r1, lr}\n bl ds_alias\n cmp r0, #0\n beq 4f\n add sp, #8\n pop {r1}\n bx r1\n"
        "4: pop {r0, r1}\n pop {r3}\n mov lr, r3\n5:"
        " cmp r1, #" STR(DS_EXTRA) "\n blo 2f\n cmp r1, #" STR(DS_EXTRA) " + " STR(DS_PEOPLE) " - " STR(DS_HOSTS) "\n blo 3f\n b 1f\n"
        "2: cmp r1, #" STR(DS_FIRST) "\n blo 1f\n cmp r1, #" STR(DS_FIRST) " + " STR(DS_HOSTS) "\n bhs 1f\n"
        "3: ldr r3, =ds_friend\n bx r3\n"
        "1: ldr r3, =" STR(OLD_FRIEND) "\n bx r3\n.ltorg\n");

// One of the two in the dig site when the scene ended (the rucksack was opened) and no time has gone by since: FoMT keeps in the
// record where one is and how far on the path (08034DB0), and goes on from there
static int rounds(const u8 *g, int k) {
    return (k == CARTER_K || k == FLORA_K) && ST->kept == *(const u32 *)(g + 0x10) && (*(const u16 *)RECS[k].b & 0x3FF) == DS_DIG_SITE;
}
// The rucksack or the start menu opened after a scene, while those it left there are held till the farmer goes (lumina.AGAIN): the map's
// scene is made anew in the same place at the same minute, which is no leaving (Seth: "before the player leaves the area"; till
// 2026-12-31 it was taken for one, and everyone went where the clock says: Leia was gone from the lab)
static int held_back(const u8 *g) { return ST->hold && ST->kept == *(const u32 *)(g + 0x10) && ST->held_at == (*(const volatile u16 *)0x020027FC & 0x3FF); }
enum { PRIEST = 22 };                                                     // Pastor Carter's place (rock.PRIEST)
static int held_here(int k) { return (ST->stood[k][0] & 0x3FF) == ST->held_at; }
// and the scene's music plays on, as it does till the farmer goes (the game starts the place's own as the map's scene is made: Seth,
// 2026-12-31: "I paused and opened the save menu and the event music stopped"): only if it is still the song of before the menu.
// SONG: the music player's header, its state (the tracks playing; the top bit: stopped)
#define SONG ((const volatile u32 *)0x02001DC0)
__attribute__((used)) int ds_song_kept(void) {
    const u8 *g = NOW_GAME;
    return g && held_back(g) && SONG[0] == ST->song && !(SONG[1] >> 31) && (SONG[1] & 0xFFFF);
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_song_hook\nds_song_hook:\n"        // 0801DB58, its first 4 instructions done here
        " push {r0, lr}\n bl ds_song_kept\n cmp r0, #0\n pop {r0}\n pop {r3}\n beq 1f\n bx r3\n"
        "1: mov lr, r3\n push {r4, r5, lr}\n sub sp, #0xc\n adds r5, r0, #0\n mov r0, sp\n ldr r3, =0x0801DB61\n bx r3\n.ltorg\n");
static void *make_one(u8 *scene, u8 *game, int k) {
    Record *r = &RECS[k]; int on = rounds(game, k);
    if (!on)
    for (int i = 0; i < 24; i++) if ((i < AT || i >= AT + FIELDS) && (i < LOVE || i >= LOVE + 4)) r->b[i] = 0;   // where they are
                                                                                  // comes from the clock; friendship and love are kept
    u32 *e = new_(0x48);
    // +0x12: the picture one stopped by a script has, 0xFFFF: not stopped (08034CEC). 0 had them all stopped till the game let everyone
    // go, which it does not after the rucksack from the Start menu: they stood still on the road (2026-12-29)
    if (!on) { r->b[0x12] = r->b[0x13] = 0xFF; plan_day(r, &ds_routines[k], game); }
    person_init(e, scene, r, game, &ds_routines[k], DS_ANIM + 8 * k, DS_ANIM + 8 * k + 4, ds_talk[k]);
    e[5] = (u32)ds_vtable;
    if (held_back(game) && held_here(k)) { *(u16 *)(e + 1) = ST->stood[k][0]; e[2] = ST->stood[k][1]; e[3] = ST->stood[k][2]; ((u8 *)e)[0x20] = ST->faced[k]; }
    return e;
}
// The place's host, given to the game; its guests made too and kept, made ready as the game does the host (its create)
void *ds_make(u8 *scene, u32 place) {
    int host = -1;
    for (int i = 0; i < DS_PEOPLE; i++) if (ds_place[i] == place && ds_host[i] == i) host = i;
    if (host < 0) return 0;
    u8 *game = *(u8 **)(scene + 0x1038);
    ds_sync(game);
    State *s = ST;
    if (s->scene != scene) { s->scene = scene; for (int i = 0; i < DS_PEOPLE; i++) s->person[i] = s->lent[i] = 0; }
    int held = held_back(game); s->where = held ? s->held_at : ~0u; s->frames = 0;
    if (held && s->hold >= 3 && s->held_at == DS_BEACH && place == DS_FIRST) {   // Pastor Carter after a beach wedding: his morning's walk not begun
        u8 *e = ((u8 **)(scene + 8))[PRIEST];                              // (+0x3E: his path's next point)
        if (e && (*(u16 *)(e + 4) & 0x3FF) == DS_BEACH) { e[0x3E] = 0xFF; e[0x20] = 1; F(void (*)(void *), 0x0801FDC0)(e); }   // (to the couple)
    }
    for (int i = 0; i < DS_PEOPLE; i++) {
        if (ds_host[i] == BORROWED && place == DS_FIRST) {               // Rock, Nami, Ruby, with the first of ours: their places are lent
            s->person[i] = make_one(scene, game, i); F(void (*)(void *), 0x0801FDC0)(s->person[i]);
            // a save loaded in the valley: in their places at once, before the game makes its list of whom to update (from
            // the places as they are); swapped in later (borrow) they were never updated till the farmer changed maps (Muffy
            // stood in her room at 8:00, 2026-12-24). LOCATION_NOW: the farmer's location, set before the scene is made
            void **slot = (void **)(scene + 8) + ds_place[i];
            if ((LOCATION_NOW & 0x3FF) >= DS_FIRST_PLACE && !(i == ROCK_K && ds_rock_home(game)) && *slot && *slot != s->person[i]) {
                s->lent[i] = *slot; *slot = s->person[i];
                // and put by the clock once the scene is up: where the clock stands still nothing else did it (Carter and Flora gone
                // from the dig site after the rucksack from the Start menu, which makes the scene anew: Seth, 2026-12-29)
                if (!rounds(game, i) && !(held && held_here(i))) s->pending |= 1u << i;
            }
            continue;
        }
        if (ds_place[i] != place) continue;
        s->person[i] = make_one(scene, game, i);
        if (!held && due_here(s->person[i], i, LOCATION_NOW & 0x3FF)) s->pending |= 1u << i;   // as those above (Lumina gone from her room)
        if (i != host) F(void (*)(void *), 0x0801FDC0)(s->person[i]);       // as the game does the host (0801B47A)
    }
    // a guest of the place whose day is where the farmer is: in it from the start. After the rucksack the game makes the scene
    // anew and steps the map only once it has faded in: ds_guests was late, and Leia's bath empty a moment (Seth, 2026-12-31), as Daryl's desk
    u32 where = LOCATION_NOW & 0x3FF, last = 0;
    for (int i = 0; i < DS_PEOPLE; i++) if (ds_host[i] == i && ds_place[i] > last) last = ds_place[i];
    // and the farmer's own, in Lumina's place outside the valley, once all are made (Leia's pond was empty as long)
    int who = place == last && where < DS_FIRST_PLACE ? out_who(game) : -1; void **out = (void **)(scene + 8) + ds_place[KING_K];
    if (held && who >= 0 && place != ds_place[KING_K] && s->person[who] && *out && *out != s->person[who] && held_here(who)) *out = s->person[who];
    else if (who >= 0 && place != ds_place[KING_K] && s->person[who] && *out && *out != s->person[who] && due_here(s->person[who], who, where)) {
        *out = s->person[who]; s->pending |= 1u << who; s->manual = 1; ds_update(s->person[who], 0); s->manual = 0;
    }
    for (int i = 0; i < DS_PEOPLE; i++) {
        if (ds_place[i] != place || ds_host[i] == i || ds_host[i] == BORROWED || i == KING_K) continue;
        if (held && held_here(i)) return s->person[i];                    // (its host is made ready when it comes back: ds_guests)
        if ((ds_where[i][0] != where && ds_where[i][1] != where) || !(s->pending >> i & 1)) continue;
        F(void (*)(void *), 0x0801FDC0)(s->person[host]);                // (the game makes ready the one it is given)
        s->manual = 1; ds_update(s->person[i], 0); s->manual = 0;
        return s->person[i];
    }
    return s->person[host];
}
// The scene's end (its vtable's +8; the map's scene ends for each screen of the bag or the farm, and is made anew after it):
// the game deletes who is in its places; the guests who are not, and its own people lent out, are ours to delete. (Till
// 2026-12-29 nobody did: 13 people of 88 bytes were lost each time, and the 14th screen in a sitting hung the game.)
void ds_end(u8 *scene, int how) {
    State *s = ST; void **slot = (void **)(scene + 8); u8 *g = *(u8 **)(scene + 0x1038);
    if (s->scene == scene) {
        if (g && g == NOW_GAME) ds_sync(g);                                // what changed in its last frames
        s->held_at = s->hold ? s->where : ~0u; s->song = SONG[0];
        for (int i = 0; i < DS_PEOPLE; i++) {
            u32 *e = s->person[i]; int in = e && slot[ds_place[i]] == e;
            s->stood[i][0] = in ? *(u16 *)(e + 1) : 0; if (!in) continue;
            s->stood[i][1] = e[2]; s->stood[i][2] = e[3]; s->faced[i] = ((u8 *)e)[0x20];
        }
        for (int i = 0; i < 2 * DS_PEOPLE; i++) {
            void **at = i < DS_PEOPLE ? &s->person[i] : &s->lent[i - DS_PEOPLE], *e = *at; *at = 0;
            for (int j = 0; e && j < 100; j++) if (slot[j] == e) e = 0;
            if (e) (*(void (***)(void *, int))((u8 *)e + 0x14))[2](e, 3);
        }
        s->scene = 0; s->kept = g && g == NOW_GAME ? *(u32 *)(g + 0x10) : 0;
    }
    F(void (*)(u8 *, int), OLD_SCENE_END)(scene, how);
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_people_hook\nds_people_hook:\n"
        " adds r0, r6, #0\n mov r1, sl\n bl ds_make\n cmp r0, #0\n beq 1f\n ldr r3, =0x0801B463\n bx r3\n"
        "1: adds r0, r6, #0\n mov r1, sl\n ldr r3, =" STR(OLD_PUPPY) "\n bx r3\n.ltorg\n");

// --- the Blue Feather used on his spring (Seth, 2026-12-23: a tool, used with B). The game's use of an item on what is in
// front of her (0802FBDA) starts the Goddess's scene at her spring (0x080A45A8's water kind 2) and, special.c's hook in front
// of ours, the Kappa's at his lake; his spring's water and shore (people_spring.h) start king.py's spring(feather=True)
#include "people_spring.h"
int ds_feather_spring(const u8 *pos) {
    const u8 *g = NOW_GAME;
    if (!g || (*(const u16 *)pos & 0x3FF) != DS_SPRING_LOC) return 0;   // the boy too: king.py's answer to him
    int x = ((int)(*(const u32 *)pos << 6) >> 16) / 8 - DS_SPRING_X;
    int y = (short)((pos[3] >> 2) | (*(const u16 *)(pos + 4) & 0x3FF) << 6) / 8 - DS_SPRING_Y;
    return x >= 0 && x < 32 && y >= 0 && y < DS_SPRING_ROWS && (ds_spring_cells[y] >> x & 1);
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_feather_hook\nds_feather_hook:\n"
        " cmp r0, #2\n beq 1f\n mov r0, sp\n bl ds_feather_spring\n cmp r0, #0\n bne 2f\n"
        "1: ldr r3, =" STR(OLD_FEATHER) "\n bx r3\n"          // r0 0 (not 2) or 2: on to theirs as before
        "2: mov r1, sl\n ldr r0, [r1]\n ldr r2, [r0]\n movs r3, #160\n lsls r3, r3, #1\n adds r2, r2, r3\n add r1, sp, #100\n"
        " ldr r3, =" STR(DS_SPRING_SCRIPT) "\n movs r4, #0\n str r3, [sp, #100]\n str r4, [r1, #4]\n ldr r3, =0x0802FBFE + 1\n bx r3\n.ltorg\n");

// The Blue Feather used on someone (0802FAF0: FoMT starts the script of the person in front only for its own 1-42): on
// Lumina, people.py's feather script (lumina.py); anyone else of ours, nothing (on to the water, as before)
// or, no one there, over the Blue Bar's counter (facing it: its press-A tiles, people.py's COUNTER_ROWS) on Muffy or Griffin
// or, in her room, on Keira in her bed (as wide as its press-A tiles, mine.py's BED_CELLS: she lies out of reach), once she has not married him
int ds_feather_person(u32 id, const u8 *pos, u32 facing) {
    const u8 *g = NOW_GAME; u8 *scene = ST->scene;
    if (!g || !scene) return 0;
    if ((*(const u16 *)pos & 0x3FF) == DS_KEIRA_ROOM && (id == 100 || id == ds_place[KEIRA_K])) {
        int x = ((int)(*(const u32 *)pos << 6) >> 16), y = (short)((pos[3] >> 2) | (*(const u16 *)(pos + 4) & 0x3FF) << 6);
        x = (x + (facing == 3 ? 16 : facing == 2 ? -16 : 0)) / 8; y = (y + (facing == 0 ? 16 : facing == 1 ? -16 : 0)) / 8;    // (pos: his own)
        return !ds_keira_home(g) && x >= DS_KEIRA_BED_X && x < DS_KEIRA_BED_X + 4 && y >= DS_KEIRA_BED_Y && y < DS_KEIRA_BED_Y + 7 ? DS_KEIRA_FEATHER : 0;
    }
    if (id == 100) {                                                       // no one (the game's places are 0-99)
        if ((*(const u16 *)pos & 0x3FF) != DS_BAR || facing != 1) return 0;
        int x = ((int)(*(const u32 *)pos << 6) >> 16) / 8, y = ((short)((pos[3] >> 2) | (*(const u16 *)(pos + 4) & 0x3FF) << 6) - 16) / 8;
        return x >= 1 && x <= 20 && (u32)(y - DS_COUNTER_ROW) < DS_COUNTER_ROWS ? DS_COUNTER_FEATHER : 0;
    }
    if (id != DS_FIRST + LUMINA_K && id != ds_place[ROCK_K] && id != ds_place[MUFFY_K] && id != ds_place[GRIFFIN_K] && id != ds_place[CARTER_K] && id != ds_place[FLORA_K] && id != ds_place[DS_LEIA_K]) return 0;
    void *p = ((void **)(scene + 8))[id];
    int k = p ? which(p) : -1;
    return k == LUMINA_K ? DS_LUMINA_FEATHER : k == ROCK_K ? DS_ROCK_FEATHER : k == MUFFY_K ? DS_MUFFY_FEATHER : k == GRIFFIN_K ? DS_GRIFFIN_FEATHER
        : k == CARTER_K ? DS_CARTER_FEATHER : k == FLORA_K ? DS_FLORA_FEATHER : k == DS_LEIA_K ? DS_LEIA_FEATHER : 0;     // Rock's (rock.py's feather), wherever he is
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global ds_person_hook\nds_person_hook:\n"     // in front of special.c's
        " push {r0}\n add r1, sp, #4\n ldrb r2, [r4]\n bl ds_feather_person\n cmp r0, #0\n bne 2f\n pop {r0}\n ldr r3, =" STR(OLD_PERSON) "\n bx r3\n"
        "2: add sp, #4\n adds r4, r0, #0\n mov r1, sl\n ldr r0, [r1]\n ldr r2, [r0]\n movs r3, #160\n lsls r3, r3, #1\n adds r2, r2, r3\n add r1, sp, #100\n"
        " str r4, [sp, #100]\n movs r4, #0\n str r4, [r1, #4]\n ldr r3, =0x0802FBFE + 1\n bx r3\n.ltorg\n");

// Lumina as the boy's wife (lumina_wife.py): her own entity lives at the farm (the Goddess's day there, routines_header's
// home day), and the Goddess's (the main build's husband.c, its goddess_routines' chooser, in front of it) stays away
static int ds_lumina_home(const u8 *g) { return lchosen(g) && wife(g) == LUMINA_K && spouse_(g + 0x1CD4) == 31; }
static int ds_muffy_home(const u8 *g) { return !girl(g) && res_chosen(g) && spouse_(g + 0x1CD4) == 31; }
static int ds_keira_home(const u8 *g) { return keira_chosen(g) && spouse_(g + 0x1CD4) == 31; }
static int ds_leia_home(const u8 *g) { return leia_chosen(g) && spouse_(g + 0x1CD4) == 31; }
static int ds_flora_home(const u8 *g) { return !girl(g) && dig_chosen(g) && spouse_(g + 0x1CD4) == 31; }
u32 ds_wife_select(const u8 *g) { return lchosen(g) ? 0 : F(u32 (*)(const u8 *), OLD_WIFE_SELECT)(g); }
