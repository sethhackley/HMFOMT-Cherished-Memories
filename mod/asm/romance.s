@ The girl's romance (mod/romance.py). Each bachelor uses the love record of the bachelorette he would otherwise marry
@ (Rick: Karen, Kai: Popuri, Cliff: Ann, Gray: Mary, Doctor: Elli), so saves and rival events keep working.
    .syntax unified
    .cpu arm7tdmi
    .thumb
    .equ GENDER, 0x21B3 - 0x1CD4      @ from the people's records to the byte with script flag 568
    .equ ENGINE_GAME, 0x350

@ Z set if the owner of the people's records r0 is a girl. Uses r3.
    .macro girl
    ldr r3, =GENDER
    ldrb r3, [r0, r3]
    lsrs r3, r3, #6
    cmp r3, #1
    .endm

@ func_080A0878(people, who): love record of a character, 0 if there is none
    .global love_hook
    .thumb_func
love_hook:
    push {r4, lr}
    girl
    bne 9f
    mov r4, lr
    ldr r3, =0x08041EC0 + 1           @ script command "how much does X love me"
    cmp r4, r3
    beq 1f
    ldr r3, =0x08041F16 + 1           @ add love, set love, the hearts shown while someone talks
    cmp r4, r3
    beq 2f
    ldr r3, =0x08041F6A + 1
    cmp r4, r3
    beq 2f
    ldr r3, =0x080127CC + 1
    cmp r4, r3
    bne 9f                            @ everything else is about the record itself
2:  adr r3, ladies                    @ they are only friends
    bl swap
    movs r4, #0
    cmp r2, #0
    beq 1f
    movs r1, #0
    b 9f
1:  adr r3, men                       @ a lady's love, when asked for, is that of her partner: rivals compare it
    bl swap
9:  pop {r4}
    pop {r3}
    mov lr, r3
    push {lr}
    adds r2, r0, #0
    ldr r3, =0x080A0880 + 1
    subs r0, r1, #3
    cmp r0, #28
    bx r3

@ r1 = character, r3 = pairs. If listed: r1 = the other one, r2 = 1; else r2 = 0
    .thumb_func
swap:
    push {r4, lr}
1:  ldrb r2, [r3]
    cmp r2, #0
    beq 3f
    cmp r2, r1
    beq 2f
    adds r3, #2
    b 1b
2:  ldrb r1, [r3, #1]
    movs r2, #1
3:  pop {r4}
    pop {r3}
    bx r3
    .align 2
men:    .byte 2, 19, 26, 3, 23, 25, 7, 12, 20, 21, 0, 0
ladies: .byte 19, 2, 3, 26, 25, 23, 12, 7, 21, 20, 31, 31, 0, 0

@ func_080A041C(people), func_080A0490(people): whom the farmer is engaged or married to
    .align 2
    .global engaged_hook, spouse_hook
    .thumb_func
engaged_hook:
    push {r4, r5, lr}
    adds r4, r0, #0
    bl engaged_orig
    b 1f
    .thumb_func
spouse_hook:
    push {r4, r5, lr}
    adds r4, r0, #0
    mov r5, lr
    bl spouse_orig
    ldr r3, =0x080A0B3C + 1           @ the daily love bonus and script command 0x11F want the record
    cmp r5, r3
    beq 2f
    ldr r3, =0x08042E48 + 1
    cmp r5, r3
    beq 2f
    ldr r3, =0x08042FCC + 1
    cmp r5, r3
    beq 2f
    ldr r3, =0x0803DCDA + 1           @ where the baby is: wives carry it about, a girl's stays in bed until it can crawl,
    cmp r5, r3                        @ as in More Friends; the game has that routine for the Goddess's child (31)
    bne 1f
    adds r1, r0, #0
    adds r0, r4, #0
    girl
    bne 3f
    movs r1, #31
    b 3f
1:  adds r1, r0, #0
    adds r0, r4, #0
    girl
    bne 3f
    ldr r3, =ladies
    bl swap
3:  adds r0, r1, #0
2:  pop {r4, r5}
    pop {r1}
    bx r1
    .thumb_func
engaged_orig:
    push {r4, lr}
    ldr r3, =0x080A0426 + 1
    b 1f
    .thumb_func
spouse_orig:
    push {r4, lr}
    ldr r3, =0x080A049A + 1
1:  adds r4, r0, #0
    adds r0, #0x98
    mov lr, r3
    ldr r3, =0x0809E49C + 1
    bx r3
    .pool

@ Script flags 600 and up (mod/romance.py): bits that the game's own flags leave free
    .global get_flag_hook, set_flag_hook
    .thumb_func
get_flag_hook:
    ldr r3, =600
    cmp r1, r3
    bhs 1f
    push {r4, r5, lr}
    mov r5, r8
    push {r5}
    sub sp, #12
    ldr r3, =0x08045914 + 1
    bx r3
1:  subs r1, r3
    ldr r3, =ENGINE_GAME
    ldr r0, [r0, r3]
    ldr r3, =EXTRA_FLAGS
    lsls r1, r1, #2
    adds r3, r1                       @ {u16 byte, u8 shift, u8 mask}
    ldrb r1, [r3, #3]
    cmp r1, #0
    bne 2f
    ldrb r0, [r3, #2]                 @ mask 0: a constant, the shift (ZERO, TRUE)
    bx lr
2:  ldrh r1, [r3]
    ldrb r0, [r0, r1]
    ldrb r1, [r3, #2]
    lsrs r0, r1
    ldrb r1, [r3, #3]
    ands r0, r1
    bx lr
    .thumb_func
set_flag_hook:
    ldr r3, =600
    cmp r1, r3
    bhs 1f
    push {r4-r7, lr}
    mov r7, r9
    mov r6, r8
    push {r6, r7}
    ldr r3, =0x08049004 + 1
    bx r3
1:  push {r4, r5, lr}
    ldr r4, =KAPPA_WEDDING            @ the Kappa's wedding (1: going on): what the engine does for the Goddess's (flag 371,
    cmp r4, r1                        @ 080456C8) - its number at GameData + 0x2158, by which the church gets the layout whose
    bne 3f                            @ sprite colours are shared (0801B8FC), else its seven Harvest Sprites run out of them
    ldr r4, =ENGINE_GAME
    ldr r4, [r0, r4]
    ldr r5, =0x2158
    adds r4, r5
    ldr r5, =0xFFFF
    cmp r2, #1
    bne 4f
    ldr r5, =371
4:  strh r5, [r4]
3:  subs r1, r3
    ldr r3, =ENGINE_GAME
    ldr r0, [r0, r3]
    ldr r3, =EXTRA_FLAGS
    lsls r1, r1, #2
    adds r3, r1
    ldrh r1, [r3]
    adds r0, r1
    ldrb r4, [r3, #2]
    ldrb r5, [r3, #3]
    ands r2, r5
    lsls r2, r4
    lsls r5, r4
    ldrb r1, [r0]
    bics r1, r5
    orrs r1, r2
    strb r1, [r0]
    pop {r4, r5}
    pop {r0}
    bx r0
    .pool
