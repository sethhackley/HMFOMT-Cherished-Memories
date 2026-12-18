// More Friends' special bachelors for the girl: Won (29), the Gourmet and the Kappa (mod/special.py). Part of husband.c.
//
// None of the three has a love record in this game, and the Gourmet and the Kappa are no characters either: their records
// are kept in IWRAM nothing else uses and saved in STORE (the top bytes of the field's plots); the two are made as the
// puppy is, under the numbers SPECIAL_GOURMET and SPECIAL_KAPPA.
#define SSTORE(g, i) ((g)[0x9DC + 4 * (i) + 3])
#define NOW_GAME (*(u8 *volatile *)0x03000CE0)

typedef struct { u8 _0[8]; u8 friendship, b9, b10, _b[9]; u16 love; u8 b22, b23; } Record;      // 24 bytes; love: 0x0809E498
#define RECS ((Record *)SPECIAL_RECORDS)
#define SHADOW ((u8 *)SPECIAL_RECORDS + 3 * sizeof(Record))       // what STORE held when last looked at: SPECIAL_RECORD bytes each
#define LAST_DAY (SHADOW[3 * SPECIAL_RECORD])
#define PLAN_KEY (SHADOW[3 * SPECIAL_RECORD + 1])                   // replan()
#define PLAN_NEW (SHADOW[3 * SPECIAL_RECORD + 2])

static void wedding_day(u8 *g, const Date *today);
static const u8 people_numbers[3] = { 29, SPECIAL_GOURMET, SPECIAL_KAPPA };
static int slot(u32 who) { for (int k = 0; k < 3; k++) if (people_numbers[k] == who) return k; return -1; }
static void fields(Record *r, u8 *v, int put) {
    u8 *f[SPECIAL_RECORD] = { (u8 *)&r->love, (u8 *)&r->love + 1, &r->friendship, &r->b9, &r->b10, &r->b22, &r->b23 };
    for (int j = 0; j < SPECIAL_RECORD; j++) if (put) *f[j] = v[j]; else v[j] = *f[j];
}
// Every frame (basement.c's frame_hook) and before each look at a record: a save just loaded is read, changes are kept
static void prepare(u8 *g) {
    static const char magic[4] = "SPCL";
    int ours = 1;
    for (int j = 0; j < 4; j++) ours &= SSTORE(g, SPECIAL_MAGIC_AT + j) == magic[j];
    if (!ours) {                                   // first time in this save: flags and records from nothing
        for (int i = SPECIAL_FIRST; i < SPECIAL_MAGIC_AT; i++) SSTORE(g, i) = 0;
        for (int j = 0; j < 4; j++) SSTORE(g, SPECIAL_MAGIC_AT + j) = magic[j];
    }
}
static void replan(u8 *g);
void special_sync(u8 *g) {
    if (!g) return;
    prepare(g);
    for (int k = 0; k < 3; k++) {
        u8 now[SPECIAL_RECORD], *was = SHADOW + SPECIAL_RECORD * k, stored[SPECIAL_RECORD], loaded = 0;
        for (int j = 0; j < SPECIAL_RECORD; j++) { stored[j] = SSTORE(g, SPECIAL_RECORD_AT + SPECIAL_RECORD * k + j); loaded |= stored[j] != was[j]; }
        if (loaded) { fields(&RECS[k], stored, 1); for (int j = 0; j < SPECIAL_RECORD; j++) was[j] = stored[j]; continue; }
        fields(&RECS[k], now, 0);
        for (int j = 0; j < SPECIAL_RECORD; j++) if (now[j] != was[j]) SSTORE(g, SPECIAL_RECORD_AT + SPECIAL_RECORD * k + j) = was[j] = now[j];
    }
    Date d; read_date(&d, g + 0x10);
    wedding_day(g, &d);
    u8 day = d.season * 32 + d.day;
    if (day != LAST_DAY) {                         // a new day: talked to, given a present today: not yet (0x080A1550 for the others)
        for (int k = 1; k < 3; k++) { u8 n = RECS[k].b9 & 31; RECS[k].b9 = n < 31 ? n + 1 : n; }
        LAST_DAY = day;
        if (PLAN_KEY) PLAN_KEY = 1;              // and where they are today (a date set by hand: the morning's is already right)
    }
    replan(g);
}
static void *special_record(const u8 *people, u32 who) {
    u8 *g = (u8 *)people - 0x1CD4; int k = slot(who);
    if (k < 0 || !girl(g)) return 0;
    special_sync(g);
    return &RECS[k];
}

// 2 bits each in STORE from SPECIAL_FIRST (special.py's FLAGS)
static u32 sflag(const u8 *g, u32 k) { prepare((u8 *)g); return SSTORE(g, SPECIAL_FIRST + k / 4) >> (2 * (k % 4)) & 3; }
static const u8 engaged_flags[3] = { FLAG_ENGAGED }, married_flags[3] = { FLAG_MARRIED };

// Showing an item (the feather) to someone in front of her: the game takes people 1 to 42 only (0802FAF0); the two here as well
__attribute__((naked)) void feather_person_hook(void) {
    asm(".syntax unified\n adds r3, r0, #0\n cmp r3, #" STR(SPECIAL_GOURMET) "\n beq 1f\n cmp r3, #" STR(SPECIAL_KAPPA) "\n beq 1f\n"
        " subs r0, r3, #1\n cmp r0, #41\n bls 1f\n ldr r0, =0x0802FB3D\n bx r0\n"
        "1: ldr r0, =0x0802FAF9\n bx r0\n .pool\n .syntax divided");
}

// The wedding: a week after the proposal, not on a day More Friends keeps free of them (1051). Script flags 51 and 52
// (the wedding's season and day) come from the bachelorettes' records (0804677A): for the three, from here
static int festival_day(u32 season, u32 day) {
    static const u8 days[] = { 1, 14, 18, 22, 32 + 1, 32 + 7, 32 + 20, 32 + 24, 64 + 3, 64 + 9, 64 + 13, 64 + 18, 64 + 21, 64 + 30, 96 + 14, 96 + 30 };
    for (u32 i = 0; i < sizeof days; i++) if (days[i] == season * 32 + day) return 1;
    return 0;
}
static int engaged_special(const u8 *g) {
    for (int k = 0; k < 3; k++) if (sflag(g, engaged_flags[k]) == 2 && sflag(g, married_flags[k]) == 0) return 1;
    return 0;
}
static int married_special(const u8 *g) {
    for (int k = 0; k < 3; k++) if (sflag(g, married_flags[k]) == 2) return 1;
    return 0;
}
static void wedding_day(u8 *g, const Date *today) {
    u8 *at = &SSTORE(g, SPECIAL_WEDDING_AT);
    // set once, when she is engaged, and kept: the anniversary and the baby's time count from it (More Friends 1051); during
    // the wedding she is for a moment neither engaged nor married
    if (*at || !engaged_special(g)) return;
    u32 season = today->season, day = today->day + 7;
    for (;;) {
        if (day > 30) { day -= 30; season = (season + 1) & 3; }
        if (!festival_day(season, day)) break;
        day++;
    }
    SSTORE(g, SPECIAL_WEDDING_AT) = season + 1; SSTORE(g, SPECIAL_WEDDING_AT + 1) = day;
}
int special_flag(const u8 *engine, u32 flag) {
    const u8 *g = *(const u8 **)(engine + 0x350);
    if (!girl(g) || !(engaged_special(g) || married_special(g)) || !SSTORE(g, SPECIAL_WEDDING_AT)) return -1;
    return flag == 51 ? SSTORE(g, SPECIAL_WEDDING_AT) - 1 : SSTORE(g, SPECIAL_WEDDING_AT + 1);
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global special_flag_hook\nspecial_flag_hook:\n"
        " cmp r1, #51\n beq 1f\n cmp r1, #52\n beq 1f\n2: ldr r3, =" STR(OLD_FLAG) "\n bx r3\n"
        "1: push {r0, r1, r2, lr}\n bl special_flag\n adds r3, r0, #1\n bne 3f\n pop {r0, r1, r2}\n pop {r3}\n mov lr, r3\n b 2b\n"
        "3: add sp, #12\n pop {r1}\n bx r1\n.ltorg\n");

// --- hooks in the engine. The love record (080A0878), before romance.s
void *special_love(const u8 *people, u32 who) { return special_record(people, who); }
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global special_love_hook\nspecial_love_hook:\n"
        " cmp r1, #29\n beq 1f\n cmp r1, #" STR(SPECIAL_GOURMET) "\n beq 1f\n cmp r1, #" STR(SPECIAL_KAPPA) "\n beq 1f\n"
        " ldr r3, =" STR(OLD_LOVE) "\n bx r3\n"
        "1: ldr r3, =special_love\n bx r3\n.ltorg\n");
// The record of friendship (080A06B0, 1-42): the Gourmet's and the Kappa's
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global special_person_hook\nspecial_person_hook:\n"
        " cmp r1, #" STR(SPECIAL_GOURMET) "\n beq 1f\n cmp r1, #" STR(SPECIAL_KAPPA) "\n beq 1f\n"
        " push {lr}\n adds r2, r0, #0\n subs r0, r1, #1\n cmp r0, #41\n ldr r3, =0x080A06B8 + 1\n bx r3\n"
        "1: ldr r3, =special_love\n bx r3\n.ltorg\n");

// Whom she is engaged or married to (080A041C, 080A0490, through romance.s): one of the three, by More Friends' flags.
// Where the engine wants a record with the answer (romance.s), or the baby's place, the bachelorettes' rules stay.
u32 special_spouse(const u8 *people, u32 caller, int married) {
    static const u32 own[4] = { 0x080A0B3C + 1, 0x08042E48 + 1, 0x08042FCC + 1, 0x0803DCDA + 1 };
    const u8 *g = people - 0x1CD4;
    if (!girl(g)) return 0;
    if (married) for (int i = 0; i < 4; i++) if (caller == own[i]) return 0;
    for (int k = 0; k < 3; k++)
        if (sflag(g, married_flags[k]) == 2 ? married : !married && sflag(g, engaged_flags[k]) == 2) return people_numbers[k];
    return 0;
}
#define WRAP(name, old, married) __asm__(".syntax unified\n.thumb\n.thumb_func\n.global " #name "\n" #name ":\n" \
        " push {r0, r1, r2, lr}\n mov r1, lr\n movs r2, #" #married "\n bl special_spouse\n cmp r0, #0\n beq 1f\n" \
        " add sp, #12\n pop {r1}\n bx r1\n" \
        "1: pop {r0, r1, r2}\n pop {r3}\n mov lr, r3\n ldr r3, =" STR(old) "\n bx r3\n.ltorg\n");
WRAP(special_spouse_hook, OLD_SPOUSE, 1)
WRAP(special_engaged_hook, OLD_ENGAGED, 0)

// --- the Blue Feather at the Kappa's lake (0802FBDA: not at the Goddess's spring). More Friends (0802FE1A): these
// stretches of the shore, facing the water, start his proposal
static int kappa_shore(const u8 *pos, u32 facing) {
    u32 w = *(const u32 *)pos;
    int x = (int)(w << 6) >> 16, y = (short)((pos[3] >> 2) | (*(const u16 *)(pos + 4) & 0x3FF) << 6);
    if (facing == 2) x += 16; else if (facing == 3) x -= 16; else if (facing == 1) y += 16; else y -= 16;     // where she stands
    static const struct { short x0, x1, y0, y1; u8 faces; } shore[5] = {
        { 288, 336, 352, 392, 1 << 0 | 1 << 3 }, { 239, 423, 476, 562, 1 << 1 | 1 << 3 }, { 424, 533, 476, 562, 1 << 1 | 1 << 2 },
        { 380, 423, 440, 475, 1 << 0 | 1 << 2 }, { 424, 478, 440, 475, 1 << 0 | 1 << 3 } };
    for (int i = 0; i < 5; i++)
        if (x >= shore[i].x0 && x <= shore[i].x1 && y >= shore[i].y0 && y <= shore[i].y1) return shore[i].faces >> facing & 1;
    return 0;
}
int feather_at_lake(const u8 *pos, u32 facing) {
    const u8 *g = NOW_GAME;
    return g && girl(g) && kappa_shore(pos, facing);
}
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global feather_hook\nfeather_hook:\n"
        " cmp r0, #2\n bne 1f\n ldr r3, =0x0802FBE8 + 1\n bx r3\n"
        "1: mov r0, sp\n mov r1, sl\n adds r1, #0x20\n ldrb r1, [r1]\n bl feather_at_lake\n cmp r0, #0\n bne 2f\n"
        " ldr r3, =0x08031F0E + 1\n bx r3\n"
        "2: mov r1, sl\n ldr r0, [r1]\n ldr r2, [r0]\n movs r3, #160\n lsls r3, r3, #1\n adds r2, r2, r3\n add r1, sp, #100\n"
        " ldr r3, =" STR(KAPPA_PROPOSAL) "\n movs r4, #0\n str r3, [sp, #100]\n str r4, [r1, #4]\n ldr r3, =0x0802FBFE + 1\n bx r3\n.ltorg\n");

// --- the Gourmet and the Kappa as characters: More Friends' days (husband.py), the Goddess's class
static int good_news(const u8 *g);
static u32 gourmet_select(const u8 *g) {
    if (!girl(g)) return 0;
    if (spouse_of(g + 0x1CD4) != SPECIAL_GOURMET) return 1;               // single: the Inn, 18:00-20:00
    Date d; read_date(&d, g + 0x10);
    // "I won't be able to stay home all the time" (More Friends): away three days a season, not on a festival
    if ((d.day == 8 || d.day == 18 || d.day == 28) && !is_festival(d.season, d.day) && !good_news(g)) return 1;
    return 2;
}
static u32 kappa_select(const u8 *g) { return girl(g) && spouse_of(g + 0x1CD4) == SPECIAL_KAPPA ? 2 : 0; }
static const struct { u32 (*select)(const u8 *); u32 count; const u32 *days; }
    gourmet_routines = { gourmet_select, 3, special_days }, kappa_routines = { kappa_select, 3, special_days };

// Where everyone is today goes into their records, each morning (0803D7E4, from 080111D4): theirs too
#define plan_day F(void (*)(void *, const void *, u8 *), 0x0803D688)
extern void schedules_original(u8 *people, u8 *game);
__asm__(".syntax unified\n.thumb\n.thumb_func\n.global schedules_original\nschedules_original:\n"
        " push {r4, r5, lr}\n adds r4, r0, #0\n adds r5, r1, #0\n adds r0, #112\n ldr r3, =0x0803D7EC + 1\n bx r3\n.ltorg\n");
// Engaged or married today (the wedding, a proposal): where they are goes by it at once, not from the next morning
static void replan(u8 *g) {
    if (!girl(g)) return;
    u8 key = 0x80 | sflag(g, married_flags[1]) | sflag(g, married_flags[2]) << 2 | sflag(g, engaged_flags[1]) << 4 | sflag(g, engaged_flags[2]) << 6;
    if (key == PLAN_KEY) return;
    if (PLAN_KEY) { plan_day(&RECS[1], &gourmet_routines, g); plan_day(&RECS[2], &kappa_routines, g); PLAN_NEW = 3; }
    PLAN_KEY = key;
}
void special_schedules(u8 *people, u8 *game) {
    schedules_original(people, game);
    if (!girl(game)) return;
    plan_day(&RECS[1], &gourmet_routines, game);
    plan_day(&RECS[2], &kappa_routines, game);
}

static const u16 poses[2][3] = { { GOURMET_STAND, GOURMET_WALK, GOURMET_ASLEEP }, { KAPPA_STAND, KAPPA_WALK, KAPPA_ASLEEP } };
static int which(void *e) { return *(u16 *)((u8 *)e + 0x42) == KAPPA_TALK; }   // +0x42 the talk script (+0x3C: today's routine)
static void special_pose(void *e) {
    const u16 *p = poses[which(e)]; int asleep = in_bed(e);
    set_stand(e, asleep ? p[2] : p[0]); set_walk(e, asleep ? p[2] : p[1]);
}
static void special_update(void *e, int minutes) {
    u8 bit = 1 << which(e);
    if (PLAN_NEW & bit) { PLAN_NEW &= ~bit; if (minutes < 3) minutes = 3; }   // replan(): over 2 minutes, he picks his routine anew
    F(void (*)(void *, int), 0x08034F00)(e, minutes);
    if (minutes > 0) special_pose(e);
}
static void *special_create(void *e) {
    const u8 *g = ENT_GAME(e);                                            // 5 as for the wives, at home; elsewhere 4 as for the
    int home = *(u16 *)((u8 *)e + 4) == 0x1D && girl(g) && spouse_of(g + 0x1CD4) == (which(e) ? SPECIAL_KAPPA : SPECIAL_GOURMET);
    special_pose(e);                                                      // townspeople (5 takes more of the sprites' 16 colour sets)
    return attach(new_(0x8C), e, home ? 5 : 4, 27, 1, 0, 0, 0);
}
static const void *const special_vtable[18] = {                          // 080E69D8 with the two above
    0, 0, (void *)0x080DC9CD, (void *)0x0803240D, (void *)0x0801FDC1, (void *)0x08034E8D, (void *)0x08034EB5, (void *)0x0801FE49, (void *)0x0801FF79,
    (void *)0x08034EA1, (void *)0x0801FF6D, (void *)0x0803242D, special_create, (void *)0x08034EE1, (void *)0x08034EF9, special_update, 0, 0 };
static void *special_make(u8 *scene, u32 place) {
    u8 *game = *(u8 **)(scene + 0x1038); int kappa = place == SPECIAL_KAPPA;
    if (!girl(game)) return 0;
    u32 *e = new_(0x48);
    plan_day(&RECS[kappa ? 2 : 1], kappa ? (const void *)&kappa_routines : (const void *)&gourmet_routines, game);   // not saved: anew
    F(void (*)(void *, void *, void *, void *, const void *, u32, u32, u32), 0x08034CEC)(e, scene, &RECS[kappa ? 2 : 1], game,
        kappa ? (const void *)&kappa_routines : (const void *)&gourmet_routines, poses[kappa][0], poses[kappa][1], kappa ? KAPPA_TALK : GOURMET_TALK);
    e[5] = (u32)special_vtable;
    return e;
}
