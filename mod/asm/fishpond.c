// The fish in the farm's pond (mod/fishpond.py), part of basement.c: how many small, medium and large ones, in the field's
// spare bytes. Each night a size with at least two fish may have one more; the more pairs, the likelier.
enum { FISH_MARK = 1011 };
static const u8 fish_mark[4] = { 'F', 'I', 'S', 'H' };

static void fish_ready(u8 *g) {                                 // a save from before the pond has none
    int ok = 1;
    for (int i = 0; i < 4; i++) if (STORE(g, FISH_MARK + i) != fish_mark[i]) { ok = 0; STORE(g, FISH_MARK + i) = fish_mark[i]; }
    if (!ok) for (int i = 0; i < 3; i++) STORE(g, FISH + i) = 0;
}
static void fish_night(u8 *g) {
    fish_ready(g);
    for (u32 i = 0; i < 3; i++) {
        u32 n = STORE(g, FISH + i), chance = n / 2 * FISH_CHANCE;
        if (chance > FISH_MOST) chance = FISH_MOST;
        if ((rand_() >> 8) % 100 < chance && STORE(g, FISH) + STORE(g, FISH + 1) + STORE(g, FISH + 2) < FISH_LIMIT) STORE(g, FISH + i) = n + 1;
    }
}
