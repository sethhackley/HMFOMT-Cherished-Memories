// The hot spring in the grove (mod/ds/bath.py): whether it is there, its door, and the tree Flora and the farmer walk behind
static int bath(const u8 *g) { return g && ((int (*)(const u8 *))BATH_BUILT)(g); }
static void bath_do(const u8 *engine, const u8 *g, u32 what) {           // the scripts': 1 the door open, 2 shut; 3 the tree in front of who is behind it, 4 as it was
    u8 *world = *(u8 *const *)(engine + 0x354), *scene = world ? *(u8 **)(*(u8 **)(world + 4) + 0xA8) : 0;      // (as rocks_do)
    if (!scene) return;
    u8 *map = *(u8 **)(scene + 4); if (*(u32 *)map != GROVE || *(u8 **)(map + 0x94) != g) return;
    u16 *under = *(u16 **)(map + 0x14), *over = *(u16 **)(map + 0x18);
    if (what - 1 < 2 && bath(g))                                         // FoMT's stamp of 4 x 4: 16 tiles, shut, and 16 open
        for (u32 y = 0; y < 4; y++) for (u32 x = 0; x < 4; x++) under[BATH_DOOR + y * GROVE_W + x] = BATH_TILES + (what == 1 ? 16 : 0) + 4 * y + x;
    if (what - 3 < 2 && !bath(g))                                        // its lowest leaves: drawn under people, who walk before them only
        for (u32 y = 0; y < TREE_H; y++) for (u32 x = 0; x < TREE_W; x++) { u32 at = TREE_AT + y * GROVE_W + x; over[at] = what == 3 ? under[at] : 0x3FF; }
    map[0x29] = 1;                                                       // (the picture made again)
}
