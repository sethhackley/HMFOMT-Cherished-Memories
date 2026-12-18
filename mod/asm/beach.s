@ Kai (and Popuri, once she has married him) living in the Seaside Cottage all year.
@ Script variable 569 = 1 once Kai has moved in: GameData+0x21B4 bits 0-1.
    .syntax unified
    .cpu arm7tdmi
    .thumb
    .text
    .equ RESIDENT, 0x21B4
    .equ EVENT_DAY, 0x21CA          @ bit 3: nobody follows a schedule
    .equ POPURI_LOVE, 0x1D6C

@ int resident_day(GameData *r0): -1 original rules, 0 no schedule, 1 festival, 2 rainy Sunday, 3 Sunday, 4 other days
    .thumb_func
resident_day:
    push {r4, r5, lr}
    sub sp, #4
    adds r4, r0, #0
    ldr r1, =RESIDENT
    ldrb r0, [r4, r1]
    lsls r0, r0, #30
    beq .Lvanilla
    ldr r1, =EVENT_DAY
    ldrb r0, [r4, r1]
    lsls r0, r0, #28
    bmi .Lnone
    mov r5, sp
    adds r1, r4, #0
    adds r1, #0x10
    mov r0, sp
    ldr r3, =0x0803D52C|1           @ date -> { ?, season, day, weekday }
    bl call_r3
    ldrb r0, [r5, #1]
    ldrb r1, [r5, #2]
    ldr r3, =0x0803D644|1           @ is this a festival?
    bl call_r3
    lsls r0, r0, #24
    bne .Lfestival
    ldrb r0, [r5, #3]
    cmp r0, #0
    bne .Lweekday
    ldr r0, [r4, #8]                @ weather, 0 = sunny
    cmp r0, #0
    bne .Lrainy_sunday
    movs r0, #3
    b .Ldone
.Lrainy_sunday:
    movs r0, #2
    b .Ldone
.Lweekday:
    movs r0, #4
    b .Ldone
.Lfestival:
    movs r0, #1
    b .Ldone
.Lnone:
    movs r0, #0
    b .Ldone
.Lvanilla:
    movs r0, #1
    rsbs r0, r0, #0
.Ldone:
    add sp, #4
    pop {r4, r5}
    pop {r1}
    bx r1

call_r3:
    bx r3

    .thumb_func
    .global kai_select
kai_select:
    push {r4, lr}
    adds r4, r0, #0
    bl resident_day
    cmp r0, #0
    blt .Lkai_vanilla
    beq .Lkai_out
    adds r0, #4                     @ 5 festival, 6 rainy Sunday, 7 Sunday, 8 working day
    b .Lkai_out
.Lkai_vanilla:
    adds r0, r4, #0
    ldr r3, =0x0803EB40|1
    bl call_r3
.Lkai_out:
    pop {r4}
    pop {r1}
    bx r1

    .thumb_func
    .global popuri_select
popuri_select:
    push {r4, lr}
    adds r4, r0, #0
    ldr r1, =POPURI_LOVE
    adds r0, r4, r1
    ldr r3, =0x0809E4AC|1         @ GetRivalEventCount
    bl call_r3
    cmp r0, #4
    bls .Lpop_vanilla               @ not married to Kai
    adds r0, r4, #0
    bl resident_day
    cmp r0, #0
    blt .Lpop_vanilla
    beq .Lpop_out
    cmp r0, #1
    beq .Lpop_home
    ldr r0, [r4, #8]
    cmp r0, #0
    bne .Lpop_rain
    movs r0, #26
    b .Lpop_out
.Lpop_rain:
    movs r0, #25
    b .Lpop_out
.Lpop_home:
    movs r0, #24
    b .Lpop_out
.Lpop_vanilla:
    adds r0, r4, #0
    ldr r3, =0x0803DA7C|1
    bl call_r3
.Lpop_out:
    pop {r4}
    pop {r1}
    bx r1
    .pool

    .align 2
@ place: path, path length, x, y, location | flags << 8
kai_house:    .word 0
              .hword 0, 168, 104, 35
popuri_house: .word 0
              .hword 0, 72, 104, 35

@ routes: {minutes since setting out, coordinate, axis (0 x, 1 y), 0}. No step may take 0 minutes: on screen
@ the walker would never finish it. The door is at 260,498; the walkway meets the sand at y 552
walk_k_out: .hword 1, 512, 1, 0, 3, 300, 0, 0, 5, 552, 1, 0, 15, 64, 0, 0, 23, 360, 1, 0, 24, 104, 0, 0, 34, 136, 1, 0, 36, 160, 0, 0, 37, 116, 1, 0
k_out: .word walk_k_out
      .hword 9, 260, 498, 1
walk_k_in: .hword 1, 136, 1, 0, 2, 104, 0, 0, 11, 360, 1, 0, 13, 64, 0, 0, 21, 552, 1, 0, 30, 300, 0, 0, 32, 512, 1, 0, 34, 260, 0, 0, 35, 498, 1, 0
k_in: .word walk_k_in
      .hword 9, 84, 116, 1
walk_k_sun_out: .hword 1, 512, 1, 0, 3, 300, 0, 0, 5, 552, 1, 0, 15, 64, 0, 0, 23, 360, 1, 0, 24, 104, 0, 0, 28, 264, 1, 0, 35, 256, 0, 0
k_sun_out: .word walk_k_sun_out
      .hword 8, 260, 498, 1
walk_k_sun_in: .hword 6, 104, 0, 0, 10, 360, 1, 0, 12, 64, 0, 0, 20, 552, 1, 0, 30, 300, 0, 0, 32, 512, 1, 0, 34, 260, 0, 0, 35, 498, 1, 0
k_sun_in: .word walk_k_sun_in
      .hword 8, 256, 264, 1
walk_p_out: .hword 1, 512, 1, 0, 3, 300, 0, 0, 5, 552, 1, 0, 15, 64, 0, 0, 23, 360, 1, 0, 24, 104, 0, 0, 30, 232, 1, 0, 36, 256, 0, 0
p_out: .word walk_p_out
      .hword 8, 260, 498, 1
walk_p_leave: .hword 1, 512, 1, 0, 3, 300, 0, 0, 5, 552, 1, 0, 15, 64, 0, 0, 23, 360, 1, 0, 26, 280, 1, 0, 29, -16, 0, 0
p_leave: .word walk_p_leave
      .hword 7, 260, 498, 1
walk_p_town_in: .hword 1, 248, 1, 0, 5, 472, 0, 0, 9, 152, 1, 0, 41, 1248, 0, 0, 42, 128, 1, 0, 43, 1272, 0, 0, 49, -16, 1, 0
p_town_in: .word walk_p_town_in
      .hword 7, 572, 227, 7
walk_p_in: .hword 3, 64, 0, 0, 6, 360, 1, 0, 14, 552, 1, 0, 24, 300, 0, 0, 26, 512, 1, 0, 28, 260, 0, 0, 29, 498, 1, 0
p_in: .word walk_p_in
      .hword 7, 0, 280, 1

    .macro at hour, minute, place
    .word (\hour - 6) * 60 + \minute, \place
    .endm
k_home: at 6, 0, kai_house
k_home_end:
k_sun:  at 6, 0, kai_house
        at 13, 34, k_sun_out
        at 14, 9, 0x080F7160
        at 16, 0, k_sun_in
        at 16, 35, kai_house
k_sun_end:
k_work: at 6, 0, kai_house
        at 8, 35, k_out
        at 9, 12, 0x080F710C
        at 11, 0, 0x080F7118
        at 11, 5, 0x080F7124
        at 13, 0, 0x080F7130
        at 13, 5, 0x080F710C
        at 17, 0, 0x080F7118
        at 17, 5, 0x080F7124
        at 19, 0, k_in
        at 19, 35, kai_house
k_work_end:
p_home: at 6, 0, popuri_house
p_home_end:
p_rain: at 6, 0, popuri_house
        at 9, 59, p_leave
        at 10, 28, 0x080F24BC
        at 11, 15, 0x080F2414
        at 19, 5, p_town_in          @ Rick takes the same path at 19:00
        at 19, 54, p_in
        at 20, 23, popuri_house
p_rain_end:
p_sun:  at 6, 0, popuri_house
        at 8, 46, p_out
        at 9, 22, 0x080F24D4
        at 10, 0, 0x080F24E0
        at 10, 20, 0x080F24BC
        at 11, 7, 0x080F2414
        at 19, 5, p_town_in          @ Rick takes the same path at 19:00
        at 19, 54, p_in
        at 20, 23, popuri_house
p_sun_end:
    .macro sched name
s_\name: .word (\name\()_end - \name) / 8, \name
    .endm
    sched k_home
    sched k_sun
    sched k_work
    sched p_home
    sched p_rain
    sched p_sun

    .global kai_table, popuri_table
kai_table:
    .rept 5
    .word 0                                              @ 0-4 copied by build.py
    .endr
    .word s_k_home, s_k_home, s_k_sun, s_k_work
popuri_table:
    .rept 24
    .word 0                                              @ 0-23 copied by build.py
    .endr
    .word s_p_home, s_p_rain, s_p_sun
