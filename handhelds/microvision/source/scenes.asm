; ---- title: the name goes by above the measured cat
title:
        call gett
        add a,#-79
        mov r2,a            ; 0..48
        add a,#-13
        jnc ti2             ; scroll "Pur" in
        mov a,r2
        add a,#-23
        jnc ti9             ; it stands
        mov a,r2
        add a,#-39
        jc ti9              ; "Mark" stands
        mov a,r2
        add a,#-10
        mov r2,a
ti2:    mov a,r2
        add a,#name
        call get1
        mov r5,a
        mov r0,#PIC
        mov r7,#5
ti3:    mov a,r5
        rlc a
        mov r5,a
        mov a,@r0
        rlc a
        mov @r0,a
        inc r0
        mov a,@r0
        rlc a
        mov @r0,a
        inc r0
        djnz r7,ti3
ti9:    ret
get1:   movp a,@a
        ret
@NAME@
; ---- FLIGHT: the chain of cats goes up and up, the eye on its string, loudspeakers that breathe
flight: call cls
        call gett
        rr a
        rr a
        anl a,#63
        mov r5,a            ; how far the chain has gone
        mov r0,#PIC+1
        mov r7,#11
fl1:    mov a,r5
        anl a,#7
        add a,#chain
        call get1
        mov @r0,a
        inc r0
        inc r0
        inc r5
        djnz r7,fl1
        call gett           ; the loudspeakers breathe
        anl a,#4
        mov r4,#$EE
        jz fl2
        mov r4,#$AA
fl2:    mov r5,#$EE
        mov r6,#PIC+24
        call three
        mov a,#l_flight
        call dlist
        call gett           ; the eye shuts now and then
        anl a,#31
        add a,#-28
        jnc fl9
        mov r0,#PIC+12      ; row 6, column 12: the pupil
        mov a,@r0
        xrl a,#$08
        mov @r0,a
fl9:    ret
pair:   mov a,r5
put2:   mov @r0,a
        inc r0
        mov @r0,a
        ret
; three rows alike in both halves from r6 on: r5, r4, r4 or $EE
three:  mov a,r6
        mov r0,a
        call pair
        inc r0
        mov a,r4
        call put2
        inc r0
        mov a,r4            ; the third row: what the second has, and $EE
        orl a,#$EE
        jmp put2
@CHAIN@
; ---- RACE: the road of tongue with teeth that come nearer, cars on cars, the finish line that walks backwards, the eye
race:   call cls
        mov r0,#PIC+10      ; row 5: the far end of the road
        mov r4,#$04         ; left edge
        mov r5,#$40         ; right edge
        mov r7,#11
ra1:    mov r1,#T
        mov a,@r1
        add a,r7
        anl a,#2
        jz ra2              ; between two teeth
        mov a,r5
        mov @r0,a
        inc r0
        mov a,r4
        mov @r0,a
        inc r0
        jmp ra3
ra2:    inc r0
        inc r0
ra3:    mov a,r7
        anl a,#1
        jnz ra4
        mov a,r4            ; outwards every second row
        rl a
        mov r4,a
        mov a,r5
        rr a
        mov r5,a
ra4:    djnz r7,ra1
        mov a,#l_finish
        call dlist
        call gett
        anl a,#8
        mov r6,#$26         ; row 2, column 6
        jz ra5
        inc r6
ra5:    mov a,#s_legs
        call blit
        mov r6,#$64         ; the far cars: row 6, column 4
        mov a,#s_far
        call blit
        call gett           ; the near ones sway
        anl a,#16
        mov r6,#$93         ; row 9, column 3
        jz ra7
        inc r6
ra7:    mov a,#s_cars
        jmp blit
; ---- CROWD: curtains, the microphone and its comedian, the audience; the laughter walks in; then all of them look
crowd:  call cls
        call gett
        rr a
        rr a
        mov r5,a            ; the folds move
        mov r0,#PIC
        mov r7,#11
cr1:    mov a,r5
        add a,r7
        anl a,#2
        mov r4,#$C0
        mov r6,#$06
        jz cr2
        mov r4,#$A0
        mov r6,#$0A
cr2:    mov r1,#T
        mov a,@r1
        add a,#-70          ; from here the laughter stands where the right curtain was
        jnc cr3
        mov r6,#0
cr3:    mov a,r6
        mov @r0,a
        inc r0
        mov a,r4
        mov @r0,a
        inc r0
        djnz r7,cr1
        call gett           ; the audience: ears, heads, shoulders
        mov r4,#$EE
        add a,#-97
        mov r5,#$AA         ; ears
        jnc cr4
        mov r4,#$BA         ; they look at you: two faces, two eyes each
        mov r5,#$82
cr4:    mov r6,#PIC+24
        mov a,@r0
        add a,#-112
        jnc cr5
        mov a,@r0           ; they laugh: up and down
        anl a,#2
        jz cr5
        mov r6,#PIC+22
cr5:    call three
        mov a,#l_crowd
        call dlist
        call gett           ; the mouth of the microphone
        anl a,#2
        jz cr7
        mov r0,#PIC+7       ; row 3: the inside of the ball
        mov a,@r0
        xrl a,#$03          ; columns 6 and 7
        mov @r0,a
cr7:    mov r0,#T
        mov a,@r0
        add a,#-70
        jnc cr9
        mov a,@r0           ; it walks: a step up, a step down
        anl a,#4
        mov r6,#$4B
        jz cr8
        mov r6,#$3B
cr8:    mov a,#s_laugh
        jmp blit
cr9:    ret
; ---- BATTLE: lamps, two screens with eyes, the giant guitar, kittens on its strings, the band
battle: call cls
        call gett
        anl a,#4
        mov r5,#$DB
        jz ba1
        mov r5,#$6D
ba1:    mov r0,#PIC
        call pair
        mov a,#l_battle
        call dlist
        call gett           ; heads bang, kittens swing
        anl a,#4
        mov a,#l_band1
        jz ba2
        mov a,#l_band2
ba2:    call dlist
        ret                 ; (the lists and pictures are in build.py)
; ---- the note of this step: each scene has a riff of 8, one every 4 steps, round and round
note:   mov r0,#SC
        mov a,@r0
        swap a
        rr a                ; 8 notes to a scene
        mov r2,a
        call gett
        rr a
        rr a
        anl a,#7
        add a,r2
        add a,#notes
        movp a,@a
        mov r2,a
        ret
@NOTES@
; ---- result: the check number in the mouth, teeth above and below. Each letter: five rows of three points in two bytes
result: call cls
        mov r0,#PIC
        mov r5,#$EE
        call pair
        mov r0,#PIC+28
        call pair
        mov r7,#0           ; which of the eight
re1:    mov a,r7
        clr c
        rrc a
        add a,#CK
        mov r0,a
        mov a,r7
        rrc a
        mov a,@r0
        jc re2
        swap a
re2:    anl a,#15
        rl a
        mov r2,a
        add a,#font
        movp a,@a
        mov r4,a
        mov a,r2
        add a,#font+1
        movp a,@a
        mov r5,a
        mov a,r7            ; row 2 or row 8
        anl a,#4
        mov r0,#PIC+4
        jz re3
        mov r0,#PIC+16
re3:    mov a,r7            ; columns 0 4 (left byte) 8 12 (right byte)
        anl a,#2
        jnz re4
        inc r0
re4:    mov r3,#5
re5:    mov a,r7
        rrc a               ; carry: the right figure of its half
        mov a,r4
        anl a,#$E0
        jnc re6
        swap a
re6:    orl a,@r0
        mov @r0,a
        inc r0
        inc r0
        mov r6,#3
re7:    clr c
        mov a,r5
        rlc a
        mov r5,a
        mov a,r4
        rlc a
        mov r4,a
        djnz r6,re7
        djnz r3,re5
        inc r7
        mov a,r7
        xrl a,#8
        jnz re1
        mov r2,a            ; silent from here on; the page stays
re9:    call show
        jmp re9
@FONT@
