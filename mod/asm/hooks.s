@ Code placed in expanded ROM at HOOK_BASE (see build.py). OUTFIT_PALS and MIRROR_LOW are passed by build.py.
    .syntax unified
    .cpu arm7tdmi
    .equ FARMER_PALS, 0x08661E20
    .equ FARMER_PALS_SIZE, 0xEE0
@ GameData is on the heap: 0x02004E0C after loading a save, elsewhere in a new game. map_hook keeps its address
@ in a word of IWRAM the game never uses.
    .equ GAME, 0x03000CE0
    .equ OUTFIT_BYTE, 0x21B4          @ script flags 570 (bits 2-3) and 571 (bits 4-5)
    .equ OUTFIT_COUNT, 9
    .equ GENDER_BYTE, 0x21B3          @ script flag 568 (bits 6-7): 1 = girl
    .equ HEADS, 0x087537D0            @ sprite pack of small icons, with the farmer's head
    .equ PEOPLE, 0x0858BA28           @ sprite pack with every person; the farmer is animations 26-513
    .equ MIRROR, 0x08106BCC

    .global frame_data_hook, furniture_hook, anim_data_hook, map_hook, load_hook
    .thumb
@ Replaces func_0805E790(out, sprite, frame): farmer palettes go to the chosen outfit's copy
    .thumb_func
frame_data_hook:
    ldr r3, =0xF000                   @ 0xF000 and up: the Harvest Goddess in bed (two), the Kappa (one)
    cmp r2, r3
    blo 3f
    subs r2, r3
    ldr r1, =BED_PARTS
    str r1, [r0]
    movs r3, #1
    strh r3, [r0, #4]
    ldr r1, =BED
    cmp r2, #2
    blo 4f
    ldr r1, =KAPPA_BED
    subs r2, #2
4:  str r1, [r0, #16]                 @ the colours, then the tiles
    adds r1, #32
    lsls r2, r2, #9
    adds r1, r2
    str r1, [r0, #8]
    lsls r3, r3, #9
    strh r3, [r0, #12]
    movs r3, #32
    strh r3, [r0, #20]
    movs r3, #0
    str r3, [r0, #24]
    strh r3, [r0, #28]
    bx lr
3:  push {r4, lr}
    bl pick_pack
    bl frame_data_orig                @ returns r0 = out
    ldr r1, [r0, #0x10]
    ldr r4, =OUTFIT_PALS
    ldr r2, =FARMER_PALS
    subs r2, r1, r2
    ldr r3, =FARMER_PALS_SIZE
    cmp r2, r3
    blo 2f
    ldr r4, =GIRL_OUTFITS
    ldr r2, =GIRL_PALS
    subs r2, r1, r2
    cmp r2, r3
    bhs 1f
2:
    push {r0, r1, r2}
    ldr r0, =OUTFIT_BYTE
    bl game_byte
    pop {r0, r1, r2}
    lsls r3, r3, #26
    lsrs r3, r3, #28
    beq 1f
    cmp r3, #OUTFIT_COUNT
    bhs 1f
    subs r3, #1
    ldr r1, =FARMER_PALS_SIZE
    muls r3, r1
    adds r1, r4, r3
    adds r1, r1, r2
    str r1, [r0, #0x10]
1:  pop {r4}
    pop {r1}
    bx r1

@ r1 = sprite. If the player is a girl and it reads a pack with the farmer in it, use the girl's copy of that pack.
@ Keeps r0 and r2.
    .thumb_func
pick_pack:
    push {r0, r4, r5, lr}
    adds r4, r1, #0
    ldr r3, [r4, #4]                  @ the pack's animations
    ldr r5, =GIRL_SPRITE
    ldr r0, =PEOPLE + 4
    cmp r3, r0
    beq 1f
    ldr r5, =GIRL_HEADS
    ldr r0, =HEADS + 4
    cmp r3, r0
    bne 2f
1:  ldr r0, =GENDER_BYTE
    bl game_byte
    lsrs r3, r3, #6
    cmp r3, #1
    bne 2f
    adds r4, r5, #0
2:  adds r1, r4, #0
    pop {r0, r4, r5}
    pop {r3}
    bx r3

@ r3 = byte r0 of GameData, 0 before a game has started. Uses r0-r1.
    .thumb_func
game_byte:
    movs r3, #0
    ldr r1, =GAME
    ldr r1, [r1]
    lsrs r3, r1, #24
    cmp r3, #2
    beq 1f
    movs r3, #0
    bx lr
1:  ldrb r3, [r1, r0]
    bx lr

@ func_080A6660(map) runs whenever a place is loaded
    .thumb_func
map_hook:
    movs r1, #0x94
    ldr r1, [r0, r1]
    ldr r2, =GAME
    str r1, [r2]
    push {r4, r5, r6, r7, lr}
    ldr r4, =GENDER_BYTE              @ 3 = set by the opening scene (script 867): take the choice from
    adds r4, r1, r4                   @ the boy or girl page (gender.c)
    ldrb r5, [r4]
    lsrs r6, r5, #6
    cmp r6, #3
    bne 1f
    ldr r6, [r2, #4]
    lsls r6, r6, #30
    lsrs r6, r6, #24
    lsls r5, r5, #26
    lsrs r5, r5, #26
    orrs r5, r6
    strb r5, [r4]
1:  ldrb r5, [r4]                     @ fill in the words outside the scripts that depend on the farmer
    lsrs r5, r5, #6
    ldr r4, =FARMER_WORDS
    ldr r7, =FARMER_WORDS_SIZE
    cmp r5, #1
    bne 2f
    adds r4, r4, r7
2:  ldr r6, =FARMER_WORDS_RAM
3:  subs r7, #4
    ldr r5, [r4, r7]
    str r5, [r6, r7]
    bne 3b
    mov r7, r10
    mov r6, r9
    mov r5, r8
    ldr r1, =0x080A6668 + 1
    bx r1

@ Replaces AScriptEngine::Load(engine, script): a girl gets her own version of some scripts (girl_text.py)
    .thumb_func
load_hook:
    push {r0, r1, lr}
    ldr r0, =GENDER_BYTE
    bl game_byte
    lsrs r3, r3, #6
    pop {r0, r1, r2}
    mov lr, r2
    cmp r3, #1
    bne 3f
    ldr r3, =GIRL_SCRIPTS             @ {script, her script}, ..., 0
1:  ldr r2, [r3]
    cmp r2, #0
    beq 3f
    cmp r2, r1
    beq 2f
    adds r3, #8
    b 1b
2:  ldr r1, [r3, #4]
3:  push {r4-r7, lr}
    mov r7, r8
    push {r7}
    sub sp, #20
    ldr r3, =0x0803EEF4 + 1
    bx r3

@ Replaces func_0805E760(out, sprite, animation)
    .thumb_func
anim_data_hook:
    ldr r3, =BED_ANIM                 @ twelve more than any pack has: her asleep, awake; the Kappa asleep (four directions each)
    subs r3, r2, r3
    cmp r3, #12
    bhs 1f
    lsrs r3, r3, #2
    lsls r3, r3, #2
    ldr r1, =BED_STEPS
    adds r1, r3
    str r1, [r0]
    movs r3, #1
    strh r3, [r0, #4]
    bx lr
1:  push {r4, lr}
    bl pick_pack
    adds r4, r0, #0
    adds r3, r1, #0
    ldrh r0, [r3, #0x20]
    ldr r1, =0x0805E768 + 1
    bx r1
    .thumb_func
frame_data_orig:
    push {r4-r7, lr}
    mov r7, r9
    mov r6, r8
    push {r6, r7}
    ldr r3, =0x0805E798 + 1
    bx r3
    .pool

    .align 2
BED: .incbin "goddess_bed.bin"        @ colours, then the tiles of both pictures (goddess.py)
KAPPA_BED: .incbin "kappa_bed.bin"   @ colours, then his tiles (special.py)
BED_STEPS: .hword 0xF000, 0, 0xF001, 0, 0xF002, 0
BED_PARTS: .hword 96, 0x8000 | 0x1FC, 0, 0    @ one part of 32 x 32

@ Replaces func_080A5BD8(map, furniture, x, y): also makes the wall below the mirror respond
    .thumb_func
furniture_hook:
    push {r0-r3, lr}
    bl furniture_orig
    pop {r0-r3}
    push {r4}
    ldr r4, =MIRROR
    cmp r1, r4
    pop {r4}
    bne 1f
    ldr r1, =MIRROR_LOW
    adds r3, #4
    bl furniture_orig
1:  pop {r1}
    bx r1
    .thumb_func
furniture_orig:
    push {r4-r7, lr}
    mov r7, r10
    mov r6, r9
    mov r5, r8
    push {r5, r6, r7}
    sub sp, #0x1c
    ldr r4, =0x080A5BE4 + 1
    bx r4
    .pool

@ ldr pc does not switch to Thumb on ARMv4T, so this ARM stub does
    .arm
    .align 2
    .global furniture_veneer
furniture_veneer:
    ldr r12, =furniture_hook
    orr r12, r12, #1
    bx r12
    .pool
