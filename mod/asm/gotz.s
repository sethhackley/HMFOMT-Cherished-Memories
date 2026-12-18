@ Beach house as a normal project in Gotz's shop.
@ Shop item 2 (first House Extension) becomes the Beach House and the first extension moves to the
@ new item 20, which shares the name picture of item 3: the shop only has room for 20 names and
@ both extensions have the same one. Construction type 14 is free (4 bits, the game uses 1-13).
    .syntax unified
    .cpu arm7tdmi
    .thumb
    .text
    .equ YEAR, 3
    .equ GOLD, 100000
    .equ LUMBER, 500
    .equ TYPE, 14
    .equ ITEM, 2
    .equ CELLAR, 21                 @ 21-24: the basement's levels (basement.py), one after the other: construction type 15, his routine in the farmhouse

call_r3:
    bx r3

@ Shop list: after the Vacation House. r7 = shop screen
    .thumb_func
    .global list_hook
list_hook:
    ldr r0, [r7, #8]                @ GameData
    ldr r3, =CAN_BUILD
    bl call_r3
    cmp r0, #0
    beq 1f
    movs r3, r0                     @ the next level's item
    bl add_item
1:  ldr r0, [r7, #8]
    ldrb r1, [r0, #0x10]            @ year; grows with the year in its packed form too
    cmp r1, #YEAR
    blo .Llist_done
    ldrb r1, [r0]
    lsls r1, r1, #29                @ bit 2: beach house owned
    bmi .Llist_done
    ldr r3, =IS_HOUSE_BIG
    bl call_r3
    cmp r0, #0
    beq .Llist_done
    movs r3, #ITEM
    bl add_item
.Llist_done:
    ldr r0, [r7, #8]                @ replaced instructions
    movs r3, #250
    lsls r3, r3, #1
    adds r0, r0, r3
    ldr r1, =0x08083DF4|1
    bx r1
add_item:                           @ r3 = item
    movs r1, #0xa9
    lsls r1, r1, #2
    adds r1, r1, r7
    ldr r0, [r1]
    cmp r0, #0x27
    bhi 1f
    lsls r2, r0, #2
    adds r2, r2, r1
    str r3, [r2, #4]
    adds r0, #1
    str r0, [r1]
1:  bx lr

@ The 20 name pictures, drawn when the shop opens. r6 = shop screen, sl = item, its name at sp+16.
@ Once the house is at its largest, the extensions' picture is that of the basement's next level.
    .thumb_func
    .global draw_name_hook
draw_name_hook:
    mov r0, sl
    cmp r0, #3
    bne 1f
    ldr r0, [r6, #8]
    ldr r3, =CAN_BUILD
    bl call_r3
    cmp r0, #0
    beq 1f
    movs r1, #20
    muls r0, r1
    ldr r1, =project_table
    ldr r0, [r1, r0]
    str r0, [sp, #16]
1:  mov r7, sl                      @ replaced instructions
    lsls r5, r7, #3
    add r5, sl
    lsls r4, r5, #5
    ldr r1, =0x08084274|1
    bx r1

@ Name picture of item r3
    .thumb_func
    .global name_hook
name_hook:
    cmp r3, #20
    blo 1f
    movs r3, #3
1:  lsls r1, r3, #3
    adds r1, r1, r3
    lsls r1, r1, #18
    ldr r0, [r7, #0x1c]
    ldr r2, =0x08083FFC|1
    bx r2

@ "Build / Don't build" instead of "Upgrade / Don't upgrade", as for the Vacation House (item 7)
    .thumb_func
    .global verb_hook
verb_hook:
    lsls r7, r7, #2
    adds r0, r0, r7
    ldr r0, [r0]
    cmp r0, #CELLAR
    bhs 2f
    cmp r0, #ITEM
    bne 1f
2:  movs r0, #7
1:  push {r0}
    ldr r3, =NO_UPGRADE
    cmp r0, #7
    bne 1f
    ldr r3, =NO_BUILD
1:  bl ask_menu
    cmp r0, #0
    pop {r0}
    bne 1f
    ldr r1, =0x080851C0|1
    cmp r0, #7
    bx r1
1:  ldr r1, =0x080851FA|1
    bx r1

@ --- Lumber or stones (stone.c). r6 = shop screen
    .equ NO_BUILD, 0x080FFAD4
    .equ NO_UPGRADE, 0x080FFAE8
chosen_lumber:                      @ -> r0 GameData, r1 lumber the project takes
    ldr r0, [r6, #16]
    lsls r0, r0, #2
    adds r0, r0, r6
    movs r1, #170
    lsls r1, r1, #2
    ldr r0, [r0, r1]
    movs r1, #20
    muls r0, r1
    ldr r1, =project_table
    adds r0, r0, r1
    ldr r1, [r0, #8]
    ldr r0, [r6, #8]
    bx lr
ask_menu:                           @ r4 = menu, r3 = the last choice -> 0: the game's own menu is right
    push {r3, lr}
    bl chosen_lumber
    pop {r3}
    movs r2, r4
    ldr r7, =PAY_MENU
    bl call_r7
    pop {r3}
    bx r3
call_r7:
    bx r7

    .macro question name, copy, project, yes, no
    .thumb_func
    .global \name
\name:                              @ r1 = GameData, \project: the project's copy
    movs r0, r1
    \copy r1, \project
    ldr r1, [r1, #8]
    ldr r3, =PAY_QUESTION
    bl call_r3
    movs r1, r0
    beq 1f
    ldr r2, =\yes|1
    bx r2
1:  ldr r1, =s_nothing
    ldr r2, =\no|1
    bx r2
    .endm
    question question_a, mov, sl, 0x0808497E, 0x0808495E
    question question_b, movs, r4, 0x08084EB6, 0x08084E90

    .thumb_func
    .global menu_b_hook
menu_b_hook:
    ldr r3, =NO_UPGRADE
    bl ask_menu
    cmp r0, #0
    bne 1f
    ldr r1, =0x080FFAE0             @ replaced instructions
    ldr r2, =NO_UPGRADE
    movs r0, #0
    str r0, [sp, #0]
    str r0, [sp, #4]
    ldr r3, =0x08085354|1
    bx r3
1:  ldr r1, =0x08085360|1
    bx r1

    .macro answer name, register, yes, no
    .thumb_func
    .global \name
\name:                              @ r0 = choice, 0: none yet
    push {r0}
    bl chosen_lumber
    pop {r2}
    ldr r3, =PAY_ANSWER
    bl call_r3
    mov \register, r0
    ldr r1, =\yes|1
    cmp r0, #1
    beq 1f
    ldr r1, =\no|1
    cmp r0, #2
    beq 1f
    ldr r1, =0x080854C8|1
1:  bx r1
    .endm
    answer answer_a_hook, sl, 0x08085238, 0x08085310
    answer answer_b_hook, r8, 0x0808539A, 0x08085434

    .macro pays name, next
    .thumb_func
    .global \name
\name:                              @ r0 = GameData, r4 = the project's copy
    ldr r1, [r4, #8]
    ldr r3, =PAY
    bl call_r3
    ldr r1, =\next|1
    bx r1
    .endm
    pays pay_a_hook, 0x08085284
    pays pay_b_hook, 0x080853E4
    .pool

@ Nightly: did Gotz spend the day at the building site? r0 = Gotz
    .thumb_func
    .global site_hook
site_hook:
    push {r4, lr}
    sub sp, #8
    adds r4, r0, #0
    mov r0, sp
    adds r1, r4, #0
    ldr r3, =GET_LOCATION
    bl call_r3
    mov r0, sp
    ldrh r0, [r0]
    lsls r0, r0, #22
    lsrs r0, r0, #22
    ldrb r1, [r4, #0x14]
    lsls r1, r1, #28
    lsrs r1, r1, #28
    cmp r1, #TYPE
    bne .Lsite_vanilla
    cmp r0, #1
    beq .Lsite_yes
    ldr r1, =0x0809EC76|1
    bx r1
.Lsite_yes:
    ldr r1, =0x0809EC80|1
    bx r1
.Lsite_vanilla:
    ldr r1, =0x0809EC5E|1
    bx r1

@ The jump table cases below are reached with mov pc
    .equ GAME, 0x03000CE0           @ address of GameData, see hooks.s
    .equ JOB, 0x1F78                @ Gotz's construction byte in GameData

@ Gotz's standing and walking pictures. The game swaps them for sawing and carrying lumber at its
@ own building sites; the beach is one while he builds there.
    .thumb_func
    .global tools_hook
tools_hook:
    push {r4, r5, lr}
    adds r4, r0, #0
    ldrh r0, [r4, #4]               @ location
    cmp r0, #1
    bne .Ltools_vanilla
    ldr r2, =GAME
    ldr r2, [r2]
    lsrs r0, r2, #24
    cmp r0, #2
    bne .Ltools_vanilla
    ldr r0, =JOB
    adds r2, r2, r0
    ldrb r0, [r2]
    lsls r0, r0, #28
    lsrs r0, r0, #28
    cmp r0, #TYPE
    bne .Ltools_vanilla
    ldrb r0, [r2, #1]
    lsls r0, r0, #31                @ at the site since this morning, so not on festivals
    beq .Ltools_vanilla
    ldr r1, =2527
    ldr r5, =2531
    ldr r2, =0x08036AE4|1
    bx r2
.Ltools_vanilla:
    ldr r1, =2515
    ldr r5, =2519
    ldr r2, =0x08036ABC|1
    bx r2

@ Beach map: the pile of lumber and crates is gone once work has started. r6 = season, r8 = map, [r9] = GameData
    .align 2
    .global beach_case
beach_case:
    cmp r6, #1                      @ the summer beach has no pile
    beq .Lbeach_done
    mov r2, r9
    ldr r2, [r2]                    @ GameData
    ldrb r0, [r2]
    lsls r0, r0, #29                @ bit 2: house finished
    bmi .Lbeach_clear
    ldr r0, =JOB
    adds r2, r2, r0
    ldrb r0, [r2]
    lsls r1, r0, #28
    lsrs r1, r1, #28
    cmp r1, #TYPE
    bne .Lbeach_done
    lsrs r1, r0, #7                 @ ordered today
    bne .Lbeach_done
    ldrb r1, [r2, #1]
    lsls r1, r1, #31                @ at work today
    bne .Lbeach_clear
    lsrs r0, r0, #4                 @ days left; 3 = a storm kept him from starting
    cmp r0, #3
    beq .Lbeach_done
.Lbeach_clear:
    ldr r1, =sand_patch
    cmp r6, #3
    bne 1f
    ldr r1, =snow_patch
1:  mov r0, r8
    movs r2, #16
    movs r3, #44
    push {r6}
    ldr r6, =0x080A5BD8|1
    bl call_r6
    pop {r6}
.Lbeach_done:
    ldr r0, =0x080A6954|1
    bx r0
call_r6:
    bx r6

    .align 2
    .global finish_case
finish_case:                        @ construction complete. r6 = GameData
    adds r0, r6, #0
    ldr r3, =0x08010F3C|1           @ grant the beach house
    bl call_r3
    ldr r1, =0x08011318|1
    bx r1

    .align 2
finish_cellar:
    adds r0, r6, #0
    ldr r3, =FINISH
    bl call_r3
    ldr r1, =0x08011318|1
    bx r1

    .align 2
    .global work_case
work_case:                          @ Gotz's schedule 15: working on the beach
    movs r0, #15
    ldr r1, =0x0803EDC4|1
    bx r1
    .pool

    .align 2
    .global project_table, confirm_table, describe_table, finish_table, work_table, gotz_table
project_table:                      @ filled by build.py from the vanilla table
    .space 25 * 20
    .global beach_item
beach_item:
    .word s_name, GOLD, LUMBER, TYPE, s_desc
    .global cellar_item
cellar_item:
    .include "cellar_items.inc"     @ written by basement.py
confirm_table:  .space 11 * 4
                .rept 9
                .word 0x080854C8
                .endr
                .rept 5
                .word 0x080848DC
                .endr
describe_table: .space 20 * 4
                .rept 5
                .word 0x080841C8
                .endr
finish_table:   .space 14 * 4
                .word finish_case, finish_cellar
work_table:     .space 14 * 4
                .word work_case, 0
gotz_table:     .space 15 * 4
                .word sched

sched:  .word 1, step
step:   .word 0, place
place:  .word path
        .hword 2, 176, 540, 0x1001
@ {coordinate, 2, frames to wait, n}: n 0-3 walks along x and then faces n, 4-7 along y, then n-4.
@ Only up and down: the carrying pictures for left and right are the front view again.
path:   .hword 452, 2, 300, 7
        .hword 540, 2, 300, 7

@ 8x8 tiles at 16,44: {w, h}, ground, two object layers, collision values, collision map
sand_patch: .byte 8, 8, 0, 0
            .word sand, empty, empty, free, freemap
snow_patch: .byte 8, 8, 0, 0
            .word snow, empty, empty, free, freemap
sand:   .rept 8
        .hword 0x1059
        .endr
        .hword 0x105a, 0x1058, 0x105a, 0x1058, 0x105a, 0x1058, 0x105a, 0x105a
        .hword 0x1059, 0x1058, 0x1059, 0x1058, 0x1059, 0x1058, 0x1059, 0x105a
        .hword 0x1059, 0x1058, 0x1059, 0x1058, 0x1059, 0x1058, 0x1059, 0x1058
        .rept 2
        .hword 0x1059, 0x1058, 0x1059, 0x1058, 0x1059, 0x1058, 0x1059, 0x1058
        .hword 0x105a, 0x1058, 0x105a, 0x1058, 0x105a, 0x1058, 0x105a, 0x1058
        .endr
snow:   .hword 0x11b2, 0x11b1, 0x11b2, 0x11b1, 0x11b2, 0x11b1, 0x114c, 0x114d
        .hword 0x1194, 0x1195, 0x1194, 0x1195, 0x1194, 0x1195, 0x10b8, 0x10b9
        .hword 0x11b1, 0x11b2, 0x11b1, 0x11b2, 0x11b1, 0x11b2, 0x10c6, 0x10c7
        .hword 0x1195, 0x1194, 0x1195, 0x1194, 0x1195, 0x1194, 0x10d4, 0x10d5
        .hword 0x1195, 0x1194, 0x1195, 0x1194, 0x1195, 0x1194, 0x1903, 0x1904
        .hword 0x11b2, 0x11b1, 0x11b2, 0x11b1, 0x11b2, 0x11b1, 0x10b8, 0x10b9
        .hword 0x1195, 0x1194, 0x1195, 0x1194, 0x1195, 0x1194, 0x10c6, 0x10c7
        .hword 0x11b2, 0x11b1, 0x11b2, 0x11b1, 0x11b2, 0x11b1, 0x10d4, 0x10d5
empty:  .rept 64
        .hword 0x03ff
        .endr
free:   .word 0
freemap: .space 64
s_nothing: .asciz "You don't have enough \r\nLumber or Fine Stone.\x05"
s_name: .asciz "Beach House"
s_desc: .asciz "House on Mineral Beach\r\nGold    100,000G\r\nLumber  500 pieces"
    .include "cellar_names.inc"
