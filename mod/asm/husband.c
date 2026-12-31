// The girl's husband lives on her farm, as in More Friends of Mineral Town (data: mod/husband.py).
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef struct { u8 year, season, day, weekday; } Date;      // seasons, weekdays: from 0; days: from 1

#define F(type, at) ((type)((at) | 1))
#define STR_(x) #x
#define STR(x) STR_(x)
#define read_date F(void (*)(Date *, const u8 *), 0x0803D52C)
#define is_festival F(u8 (*)(u32, u32), 0x0803D644)
#define spouse_of F(u32 (*)(const u8 *), 0x080A0490)         // romance.s: gives a girl the bachelor
#define record_of F(void *(*)(const u8 *, u32), 0x080A01F8)
#define love_of F(u32 (*)(void *), GET_LOVE)
#define rival_events F(u32 (*)(void *), 0x0809E4AC)
#define new_ F(void *(*)(u32), BUILTIN_NEW)

typedef struct {
    u8 who, partner;            // partner: the bachelorette whose love record he uses
    u8 home_at, home_shift;     // "stays at home today": GameData + 0x216B + home_at, 2 bits
    u8 free_weekday;            // 255: none
    u8 first;                   // number of his first More Friends routine in the table
    // More Friends' routines:
    u8 moon, festival, home, storm, off_rain, off_sun, rain, sun;   // married; moon: Moon Festival (Fall 13)
    u8 date, moon_single;       // Spring 14 with a farmer he loves; Moon Festival, single. 0: none
    u16 stand, sleep;           // animations
} Man;
typedef struct { u8 who, home; } Wife;
#include "husband_data.h"     // men[], original_select[], original_update[], original_create[]; special_days[]
static void *special_record(const u8 *people, u32 who);         // special.c
static void *special_make(u8 *scene, u32 place);

extern void *original_record(const u8 *, u32);

static int girl(const u8 *g) { return g[0x21B3] >> 6 == 1; }
static int at_home_today(const Man *m, const u8 *g) {
    if (m->home_at == 255) return 0;              // Won: no such days
    const u8 *p = g + 0x216B + m->home_at;
    return ((p[0] | p[1] << 8) >> m->home_shift & 3) == 1;
}

// The day of the Clinic scene (flag set, days not counted yet) the couple comes home together at 17:00,
// and the spouse stays there; from the next day on, the usual routines
static int good_news(const u8 *g) {
    u32 flags = g[0x2167] | g[0x2168] << 8 | g[0x2169] << 16;       // 195-199, 2 bits each
    return (flags >> 7 & 0x2AA) && !g[0x2144] && !(g[0x1CD4 + 3] & 2);
}

static u32 select(int i, const u8 *g) {
    const Man *m = &men[i];
    const u8 *people = g + 0x1CD4;
    u32 normal = 0, spouse, n = 0, weather = *(const u32 *)(g + 8);
    Date d;
    if (!girl(g)) return original_select[i](g);
    spouse = spouse_of(people);
    read_date(&d, g + 0x10);
    if (spouse == m->who) {
        if (is_festival(d.season, d.day)) n = d.season == 2 && d.day == 13 ? m->moon : m->festival;
        else if (good_news(g)) n = m->storm;                              // at home all day
        else if (m->who == 2 && d.season == 1 && d.day == 6) n = 8;       // Rick, the day before the Chicken Festival
        else if (at_home_today(m, g)) n = m->home;
        else if (weather == 3 || weather == 4) n = m->storm;
        else if (d.weekday == m->free_weekday) n = weather ? m->off_rain : m->off_sun;
        else n = weather ? m->rain : m->sun;
        return m->first + n;
    }
    normal = original_select[i](g);
    if (normal && !spouse) {
        void *record = record_of(people, m->partner);
        if (rival_events(record) < 5) {
            if (d.season == 2 && d.day == 13) n = m->moon_single;
            else if (d.season == 0 && d.day == 14 && love_of(record) > 9999) n = m->date;
            if (n) return m->first + n;
        }
    }
    return normal;
}

// The boy's wives: the same rule, with a routine in the main room (husband.py)
static u32 wife(int i, const u8 *g) {
    if (!girl(g) && spouse_of(g + 0x1CD4) == wives[i].who && good_news(g)) return wives[i].home;
    return wife_select[i](g);
}

// --- his sprite: asleep while he is in bed
#define ENT_GAME(e) (*(const u8 **)((u8 *)(e) + 0x34))
#define in_bed F(u8 (*)(void *), 0x08035AE0)
#define set_stand F(void (*)(void *, u32), 0x08035908)
#define cliff_stand F(void (*)(void *), 0x08036768)
#define attach F(void *(*)(void *, void *, int, int, int, int, int, int), 0x080324BC)

static int married(int i, void *e) {
    const u8 *g = ENT_GAME(e);
    return girl(g) && spouse_of(g + 0x1CD4) == men[i].who;
}
static int asleep(int i, void *e) {
    return married(i, e) && *(u16 *)((u8 *)e + 4) == 0x1D && (in_bed(e) || at_home_today(&men[i], ENT_GAME(e)));
}
static void update(int i, void *e, int minutes) {
    original_update[i](e, minutes);                 // moves him, so look where he is only now
    if (minutes < 1 || !girl(ENT_GAME(e))) return;
    if (asleep(i, e)) set_stand(e, men[i].sleep);
    else if (men[i].who == 23) cliff_stand(e);      // his clothes depend on his job
    else set_stand(e, men[i].stand);
}
static void *create(int i, void *e) {
    if (!married(i, e)) return original_create[i](e);
    if (asleep(i, e)) set_stand(e, men[i].sleep);
    return attach(new_(0x8C), e, 5, 27, 1, men[i].who == 7 ? 2 : 0, 0, 0);
}

// Where a person is, for the scripts (08012134, theirs alone). A husband on his way over the farm (husband.py's cross_farm, Seth,
// 2026-12-30) counts as on the road past it: his talk has nothing for the farm, where More Friends never has him, but for the
// bachelors' visit on Spring 14
u32 where_is(u8 **scene, u32 who) {
    void *all = *(void **)(scene[1] + 0xA8); void *e = (*(void *(***)(void *, u32))all)[0x40 / 4](all, who);
    u32 at = e ? *(u16 *)((u8 *)e + 4) : 564;
    if (at == 2) for (u32 i = 0; i < sizeof men / sizeof *men; i++) if (men[i].who == who && married(i, e)) return 7;
    return at;
}

#define MAN(i) \
    u32 select_##i(const u8 *g) { return select(i, g); } \
    void update_##i(void *e, int minutes) { update(i, e, minutes); } \
    void *create_##i(void *e) { return create(i, e); }
#define WIFE(i) u32 wife_##i(const u8 *g) { return wife(i, g); }
WIFE(0) WIFE(1) WIFE(2) WIFE(3) WIFE(4)
MAN(0) MAN(1) MAN(2) MAN(3) MAN(4) MAN(5)

// The Harvest Goddess. She had no days and no talk of her own; married to the boy she gets both (goddess.py). Her asleep: hooks.s
#define set_walk F(void (*)(void *, u32), 0x08035940)
static u32 goddess_select(const u8 *g) { return !girl(g) && spouse_of(g + 0x1CD4) == 31; }
static const struct { u32 (*select)(const u8 *); u32 count; const u32 *days; } goddess_routines = { goddess_select, 2, goddess_days };
static void goddess_pose(void *e) {
    int asleep = in_bed(e);
    set_stand(e, asleep ? ASLEEP : 1641); set_walk(e, asleep ? ASLEEP : 1645);
}
static void goddess_update(void *e, int minutes) {
    F(void (*)(void *, int), 0x08034F00)(e, minutes);
    if (minutes > 0 && goddess_select(ENT_GAME(e))) goddess_pose(e);
}
static void *goddess_create(void *e) {
    int home = goddess_select(ENT_GAME(e));
    if (home) goddess_pose(e);
    return attach(new_(0x8C), e, home ? 5 : 4, 27, 1, 0, 0, 0);          // 5 as for the wives
}
static const void *const goddess_vtable[18] = {                          // 080E69D8 with the two above
    0, 0, (void *)0x080DC9CD, (void *)0x0803240D, (void *)0x0801FDC1, (void *)0x08034E8D, (void *)0x08034EB5, (void *)0x0801FE49, (void *)0x0801FF79,
    (void *)0x08034EA1, (void *)0x0801FF6D, (void *)0x0803242D, goddess_create, (void *)0x08034EE1, (void *)0x08034EF9, goddess_update, 0, 0 };
void *goddess_make(u8 *scene) {
    u8 *game = *(u8 **)(scene + 0x1038); u32 *e = new_(0x48);
    F(void (*)(void *, void *, void *, void *, const void *, u32, u32, u32), 0x08034CEC)(e, scene, game + GODDESS_RECORD, game, &goddess_routines, 1641, 1645, GODDESS_SCRIPT);
    e[5] = (u32)goddess_vtable;
    return e;
}
__attribute__((naked)) void goddess_case(void) { asm("mov r0, r6\n bl goddess_make\n ldr r3, =0x0801B463\n bx r3\n .pool"); }

// 080A01F8(people, who): the record of a lady. The ladies' routine choosers ask, to visit someone who loves them on
// Winter 14: not a girl.
void *lady_record(const u8 *people, u32 who, u32 caller) {
    static const u32 choosers[5] = { 0x0803DBCA, 0x0803E122, 0x0803E39A, 0x0803E5B0, 0x0803E886 };
    int i;
    if (girl(people - 0x1CD4)) {
        for (i = 0; i < 5; i++) if ((caller & ~1u) == choosers[i]) return 0;
        if (who == 29 || who == SPECIAL_GOURMET || who == SPECIAL_KAPPA) return special_record(people, who);
    }
    return original_record(people, who);
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global record_hook\nrecord_hook:\n mov r2, lr\n ldr r3, =lady_record\n bx r3\n.ltorg\n"
        ".thumb_func\n.global original_record\noriginal_record:\n push {lr}\n adds r2, r0, #0\n subs r0, r1, #3\n cmp r0, #28\n ldr r3, =0x080A0200 + 1\n bx r3\n.ltorg\n");

// Status screen: the spouse's head (4 tiles and 16 colours) and love record
extern const u8 HEADS[];
void *spouse_page(u32 who, const u8 **picture, const u8 *people) {
    // HEADS: the five husbands, the farmer, Won, the Gourmet, the Kappa
    static const u8 order[] = { 2, 26, 23, 7, 20, 255, 29, SPECIAL_GOURMET, SPECIAL_KAPPA };
    for (u32 i = 0; i < sizeof order; i++) if (order[i] == who) {
        picture[2] = HEADS + 0xA0 * i; picture[3] = HEADS + 0xA0 * i + 0x80;
        return i < 5 ? record_of(people, men[i].partner) : special_record(people, who);
    }
    return 0;
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global page_hook\npage_hook:\n mov r1, r10\n ldr r2, [r4]\n adds r2, r2, r7\n bl spouse_page\n"
        " cmp r0, #0\n beq 1f\n str r0, [sp, #0x1d8]\n"
        " ldr r1, [sp, #0x1d4]\n cmp r1, #" STR(SPECIAL_GOURMET) "\n bne 3f\n movs r1, #30\n b 4f\n"     // their names: 30, 32 (0x0809FE3C)
        "3: cmp r1, #" STR(SPECIAL_KAPPA) "\n bne 5f\n movs r1, #32\n4: str r1, [sp, #0x1d4]\n5: ldr r3, =0x08061758 + 1\n bx r3\n"
        "1: ldr r0, [sp, #0x1d4]\n subs r0, #3\n cmp r0, #28\n bhi 2f\n ldr r3, =0x0806164C + 1\n bx r3\n2: ldr r3, =0x08061754 + 1\n bx r3\n.ltorg\n");
// The same screen: the farmer's own head (the last one in HEADS)
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global farmer_head_hook\nfarmer_head_hook:\n ldr r7, [sp, #0x1c4]\n ldr r1, =0x58C\n ldr r1, [r7, r1]\n"
        " ldr r3, =0x21B3\n ldrb r1, [r1, r3]\n lsrs r1, r1, #6\n cmp r1, #1\n bne 1f\n ldr r0, =HEADS + 5 * 0xA0\n"
        "1: str r0, [r5, #8]\n adds r0, #0x80\n str r0, [r5, #12]\n ldr r3, =0x08061304 + 1\n bx r3\n.ltorg\n");

// Items 59-63 are the bachelorettes' keepsakes; for a girl, the bachelors' (husband.py: KEEPSAKES)
typedef struct { const char *name; u16 icon; const char *text; } Item;
#define ITEMS ((const Item *)0x080EFED4)
#include "keepsakes.h"         // keepsakes[]
static const Item *item(u32 id) {
    const u8 *g = *(const u8 **)0x03000CE0;
    if (id - 59 < 5 && (u32)g >> 24 == 2 && girl(g)) return &keepsakes[id - 59];
    return id <= 94 ? &ITEMS[id] : 0;
}
const char *item_name(const u8 *id) { const Item *i = item(*id); return i ? i->name : (const char *)0x080E9648; }
// The ring a scene gives (mod/rings.py) is held up as The Summer Sun, which the game never uses, with that ring's picture;
// so is Kai's Snow-cone (his menu's, 080FEBD0: no item of its own), at his stand in the valley (mod/ds/bar.py)
u32 item_icon(const u8 *id) {
    if (*id == RING_HELD) { u32 n = (*(u8 *volatile *)0x03000CE0)[RING_NOW]; return n == SNOW_CONE ? SNOW_CONE_ICON : RING_ANIM + (n < 7 ? n : 6); }
    const Item *i = item(*id); return i ? i->icon : 0x1C9; }
const char *item_text(const u8 *id) { const Item *i = item(*id); return i && i->text ? i->text : (const char *)0x080E962C; }

// The farmhouse grows to the left over the grass, and a dog lying there was frozen in its wall for good: put it
// back where a new farm's dog starts. Done the night the house is built, and every night for a dog already caught.
static void free_dog(u8 *dog, u32 level) {
    u32 at = dog[0] | dog[1] << 8 | dog[2] << 16 | dog[3] << 24, map = at & 0x3FF, x = at >> 10 & 0xFFFF;
    u32 y = at >> 26 | (dog[4] | dog[5] << 8) << 6; y &= 0xFFFF;
    if (map != 2 || !level || y >= 116 || x >= 276 || (level == 1 && x < 132)) return;
    x = 0x17E; y = 0x52; at = 2 | x << 10 | y << 26;
    dog[0] = at; dog[1] = at >> 8; dog[2] = at >> 16; dog[3] = at >> 24;
    dog[4] = y >> 6; dog[5] = (dog[5] & 0xFC) | y >> 14;
}
void upgrade_house(u8 *house) {                  // FarmHouse::UpgradeHouseLevel, GameData + 0x1F4
    u32 level = house[0] & 3;
    if (level < 2) { house[0] = (house[0] & 0xFC) | ++level; free_dog(house - 0x1F4 + 0x1C70, level); }
}
// Hannah's puppy at home, with May (Yodel Farm) or Stu (Ellen's house). He is a copy of Hannah, who wanders about her room,
// with a puppy's animations, in the unused place 99 of the list of everyone on the maps.
typedef struct { u32 at; u8 y, face, pad[2]; } Place;                    // map, x, y: 10, 16, 16 bits; facing
#define PLACE(map, x, y) { (map) | (x) << 10 | (u32)(y) << 26, (y) >> 6, 0, { 0, 0 } }
static const Place puppy_home[2] = { PLACE(41, 100, 92), PLACE(14, 152, 112) };
static int puppy_child(const u8 *game) {                                 // 1 May, 2 Stu, 0: no puppy
    const u8 *dog = game + 0x1C70;
    return dog[0x2E] >> 5 == 3 ? dog[0x2F] >> 6 : 0;
}
static void puppy_anim(void *e) {
    u32 a = *(u16 *)((u8 *)e + 0x22);                                    // Hannah's, 889 + 4 k, has just been set
    if (a - 889 > 49) return;
    u32 k = (a - 889) / 4;
    F(void (*)(void *, u32), 0x080321B0)(e, k < 11 ? 942 + 4 * k : k == 11 ? 950 : 966);      // 11, running with a toy, has no puppy drawing: he just runs
}
static int puppy_move(void *e) {
    int frames = F(int (*)(void *), 0x080377E8)(e); puppy_anim(e); return frames;
}
static void puppy_reset(void *e) {                                       // as 0x080378B8, which puts Hannah in her own place
    Place p = puppy_home[puppy_child(*(const u8 **)0x03000CE0) == 2];
    F(void (*)(void *, const Place *), 0x0803211C)(e, &p);
    if (*(u16 *)((u8 *)e + 0x22) != 942) F(void (*)(void *, u32), 0x080321B0)(e, 942);
}
static const void *const puppy_vtable[17] = {
    0, 0, (void *)0x080DCB59, (void *)0x08037471, (void *)0x08037435, (void *)0x0803745D, (void *)0x0803726D, (void *)0x0801FE49,
    (void *)0x0801FF79, (void *)0x0801FF71, (void *)0x0801FF6D, (void *)0x0803242D, (void *)0x0803788D, (void *)0x08037431,
    (void *)0x08032B41, puppy_reset, puppy_move };
// The game fills places 0 to 99 in turn and has nothing for those after 93
void *puppy_make(u8 *scene, u32 place) {
    const u8 *game = *(const u8 **)(scene + 0x1038); int c = puppy_child(game);
    if (place == SPECIAL_GOURMET || place == SPECIAL_KAPPA) return special_make(scene, place);
    if (place != 99 || !c) return 0;
    u32 *e = F(u32 *(*)(u32), 0x080005D4)(0x44 + sizeof(Place));         // where he is kept behind him: he writes it when he goes
    *(Place *)(e + 17) = puppy_home[c == 2];
    F(void (*)(void *, void *, void *), 0x08037BE0)(e, scene, e + 17);
    *(u16 *)((u8 *)e + 0x3C) = PET_SCRIPT;                               // what pressing A on him runs; Hannah's is 12
    e[5] = (u32)puppy_vtable; puppy_anim(e);
    return e;
}
// The list is only filled when a game is loaded, so the scene in which he finds his home adds him itself: Proc11C(99).
// The command (0x080168D4) puts animals back, 0 to 4
__attribute__((naked)) void return_hook(void) {
    asm("cmp r1, #99\n bne 1f\n push {lr}\n ldr r0, [r0, #4]\n add r0, #0xA8\n ldr r0, [r0]\n ldr r3, [r0]\n ldr r3, [r3, #0x38]\n"
        "bl 2f\n pop {r0}\n bx r0\n 2: bx r3\n"
        "1: push {r4-r7, lr}\n mov r7, r8\n push {r7}\n sub sp, #8\n ldr r3, =0x080168DD\n bx r3\n .pool");
}
__attribute__((naked)) void puppy_hook(void) {
    asm("mov r0, r6\n mov r1, sl\n bl puppy_make\n ldr r3, =0x0801B463\n bx r3\n .pool");
}
// Barley's visits about the dog (mod/puppies.py): the state is in bits 5-7 of byte 0x2E, the days in bits 0-5 of 0x2F
static void puppies(u8 *dog) {
    if (!F(u32 (*)(u8 *), 0x0809BB34)(dog)) { dog[0x2E] &= 0x1F; dog[0x2F] = 0; return; }   // a puppy himself
    u32 state = dog[0x2E] >> 5, days = dog[0x2F] & 63;
    if (state < 3 && (state || days) && days < 63) { dog[0x2F]++; days++; }
    // should the farmer not be home in the mornings, he finds his own way back
    if (state == 1 && days >= 10) dog[0x219C - 0x1C70] &= ~0x10;
}
void dog_day(u8 *dog) {                          // Dog::DayUpdate, GameData + 0x1C70
    F(void (*)(u8 *, u32), 0x0809B3C8)(dog, (dog[0x2D] & 0x1C) != 0);
    dog[0x2D] &= ~0x1C;
    free_dog(dog, dog[-0x1C70 + 0x1F4] & 3);
    puppies(dog);
}

#include "special.c"
