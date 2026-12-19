@ New outdoor places of the DS build (mod/ds/places.py). Each hook sits in front of the one already there
@ (basement.c's), and hands every other location on to it untouched.
    .syntax unified
    .thumb
    .global location_hook, terrain_hook, music_hook

@ Which map a location (r5) shows; r4 is the season (3: winter). Entered from 0803A908 with r0 free.
    .thumb_func
location_hook:
    ldr r0, =FIRST_PLACE
    subs r0, r5, r0
    cmp r0, #PLACES
    bhs 1f
    lsls r0, r0, #1
    adds r0, #FIRST_MAP
    cmp r4, #3
    bne 2f
    adds r0, #1                     @ each place has two maps: spring to fall, then winter
2:  ldr r1, =0x0803AB29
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

@ For each place, the game's own location it is like (music)
like:
    .include "places_like.inc"
    .align 2
