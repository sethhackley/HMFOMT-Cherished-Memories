@ New outdoor places of the DS build (mod/ds/places.py). Each hook sits in front of the one already there
@ (basement.c's), and hands every other location on to it untouched.
    .syntax unified
    .thumb
    .global location_hook, terrain_hook, music_hook, anim_timer_hook, anim_copy_hook

@ Which map a location (r5) shows; r4 is the season (3: winter). Entered from 0803A908 with r0 free.
    .thumb_func
location_hook:
    ldr r0, =FIRST_PLACE
    subs r0, r5, r0
    cmp r0, #PLACES
    bhs 1f
    lsls r0, r0, #2                 @ each place has four maps: spring, summer, fall, winter
    adds r0, r4
    adds r0, #FIRST_MAP
    ldr r1, =0x0803AB29
    bx r1
1:  ldr r0, =OLD_LOCATION
    bx r0

@ The walls and floors of a location (r9): the scene refuses them above 563 unless told. Entered from 0801A068.
    .thumb_func
terrain_hook:
    mov r1, r9
    ldr r2, =FIRST_PLACE
    subs r1, r1, r2
    cmp r1, #PLACES
    bhs 1f
    ldr r1, =0x0801A07D
    bx r1
1:  ldr r1, =OLD_TERRAIN
    bx r1

@ The music of a location (r0): a new place plays what the place it is like plays. Entered from 0801D9F8.
    .thumb_func
music_hook:
    ldr r1, =FIRST_PLACE
    subs r1, r0, r1
    cmp r1, #PLACES
    bhs 1f
    ldr r0, =like
    ldrb r0, [r0, r1]
1:  adds r2, r0, #0
    adds r1, r2, #0
    subs r1, #52
    ldr r0, =0x1FF
    ldr r3, =0x0801DA01
    bx r3
    .pool

@ Animated tiles (the valley's river, Vesta's windmills): the game's own way, for our maps. Its map scene keeps,
@ for each of a map's animations (3 at most), 4 bytes at +0x40, +0x44, +0x48: frame, "copy now", and a frame
@ counter; a per-map switch ticks them (0x080A4C20) and another queues the frame's tiles for VRAM (0x080A5200,
@ through 0x080A5AB0). Both switches end at map 63 / 65; for our maps a list in anims (entries in the game's format:
@ first tile, data {tiles, frames, the frames' tiles}, delay; then 0) is ticked and copied here, slot by slot.

@ The ticking. Entered from 0x080A4C20 with r2 = the scene, r0 free; the game's code goes on with r0 = the map.
@ The function's end pops r4 and r5, so they are free too.
    .thumb_func
anim_timer_hook:
    ldr r0, [r2, #4]
    cmp r0, #63
    bhi 1f
    ldr r1, =0x080A4C29
    bx r1
1:  bl anim_of                      @ r1 = our list or 0 (keeps r2)
    cmp r1, #0
    beq 9f
    adds r2, #0x40
2:  ldr r3, [r1]
    cmp r3, #0
    beq 9f
    ldrb r0, [r2, #2]
    adds r0, #1
    strb r0, [r2, #2]
    ldr r3, [r3, #8]
    cmp r0, r3
    blo 3f
    movs r0, #0
    strb r0, [r2, #2]
    movs r0, #1
    strb r0, [r2, #1]
3:  adds r1, #4
    adds r2, #4
    b 2b
9:  ldr r0, =0x080A4F41             @ the function's end: pop {r4, r5}, return
    bx r0

@ The copying. Entered from 0x080A5200 with r6 = the scene, sl = the VRAM queue; r0-r5, r7 free.
    .thumb_func
anim_copy_hook:
    ldr r0, [r6, #4]
    cmp r0, #65
    bhi 1f
    ldr r1, =0x080A5209
    bx r1
1:  bl anim_of
    cmp r1, #0
    beq 9f
    adds r4, r6, #0
    adds r4, #0x40                  @ r4: the slot
    adds r7, r1, #0                 @ r7: the list
2:  ldr r5, [r7]                    @ r5: the entry
    cmp r5, #0
    beq 9f
    ldrb r0, [r4, #1]
    cmp r0, #0
    beq 6f
    movs r0, #0
    strb r0, [r4, #1]
    ldr r0, [r5, #4]
    ldrh r3, [r0, #2]               @ frames
    ldrb r2, [r4, #0]
    cmp r2, r3
    blo 3f
    movs r2, #0                     @ left over from another map's animation
3:  adds r0, r2, #1
    cmp r0, r3
    blo 4f
    movs r0, #0
4:  strb r0, [r4, #0]
    adds r0, r6, #0
    adds r1, r5, #0
    mov r3, sl
    ldr r5, =0x080A5AB1             @ (state, entry, frame, queue); keeps r4-r7
    bl 8f
6:  adds r4, #4
    adds r7, #4
    b 2b
9:  ldr r0, =0x080A565D
    bx r0
8:  bx r5

@ r1 = the animation list of map r0 (0 if none); r0, r3 used
anim_of:
    ldr r3, =FIRST_MAP
    subs r0, r0, r3
    movs r1, #0
    cmp r0, #4 * PLACES
    bhs 1f
    lsls r0, r0, #2
    ldr r1, =anims
    ldr r1, [r1, r0]
1:  bx lr
    .pool

@ For each of our maps (four a place), its animation list or 0
    .align 2
anims:
    .include "places_anims.inc"

@ For each place, the game's own location it is like (music)
like:
    .include "places_like.inc"
    .align 2
