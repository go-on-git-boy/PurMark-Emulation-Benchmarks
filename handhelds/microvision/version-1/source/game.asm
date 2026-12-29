; Emulator Benchmark for the Microvision, a cartridge with the Intel 8021: 1 KB program, 64 bytes of memory, 100000 instruction cycles a second.
; The display of 16 x 16 points forgets everything, so the program sends row after row to it all the time.
T     = 14          ; step in the scene, 128 steps each (8 to 13: the way back from calls)
SC    = 15          ; scene
CK    = 16          ; check number, four bytes
HT    = 20          ; FLIGHT: height of the ground
OY    = 21          ; FLIGHT: row of the ship
W     = 20          ; RACE: half the width of the road
DV    = 21          ; RACE: how much it bends in this row, change from row to row, row of the other car
BE    = 22
OP    = 23
V1    = 22          ; BATTLE: end of the ray
V2    = 23
VX    = 24          ; BATTLE: place and direction
VY    = 25
AN    = 26
PIC   = 32          ; the picture: for each row the right eight points, then the left eight
        org 0
start:  mov r0,#63
        clr a
clr1:   mov @r0,a
        djnz r0,clr1
        strt t
        mov r0,#T
        mov @r0,#76
        mov r0,#VX
        mov @r0,#8
        inc r0
        mov @r0,#8
main:   mov r0,#SC
        mov a,@r0
        add a,#table
        call go
        call show
        mov r0,#T
        inc @r0
        mov a,@r0
        add a,#128
        jnc main
        mov @r0,a
        inc r0
        inc @r0
        call cls
        jmp main
go:     jmpp @a
table:  db jtitle
        db jfl
        db jra
        db jcr
        db jba
        db jres
jres:   jmp result
jtitle: jmp title
jfl:    jmp flight
jra:    jmp race
jcr:    jmp crowd
jba:    jmp battle
; ---- font: three columns of five points for each letter
glyph:  mov r3,a            ; a = number of the letter, r4 = column 0..3
        rl a
        add a,r3
        add a,r4
        add a,#font
        movp a,@a
        ret
font:   db $1F,$11,$1F, $00,$1F,$00, $17,$15,$1D, $15,$15,$1F, $1C,$04,$1F, $1D,$15,$17, $1F,$15,$17, $10,$10,$1F
        db $1F,$15,$1F, $1D,$15,$1F, $1F,$14,$1F, $1F,$15,$0A, $1F,$11,$11, $1F,$11,$0E, $1F,$15,$15, $1F,$14,$14
        db $1F,$10,$0F, $1F,$04,$1F, $1F,$08,$1F, $1F,$16,$0D, $1F,$04,$1B
getw:   movp a,@a
        ret
word:   db 11,14,16,12,17,18,10,19,20
; ---- the picture to the display, again and again until the timer runs over (12.2 times a second)
show:   mov r0,#T           ; first the note of this step
        mov a,@r0
        mov r2,a
        jz sh0              ; silence on the result page
        rr a
        rr a
        add a,r2
        anl a,#7
        add a,#notes
        movp a,@a
        mov r2,a
sh0:    mov r7,#PIC
        mov r4,#128
        mov r5,#0
sh1:    mov a,r4
        call out8
        mov a,r5
        call out8
        mov a,r7
        mov r0,a
        inc r0
        mov a,@r0
        call out8
        mov a,r7
        mov r0,a
        mov a,@r0
        inc r7
        inc r7
        call out8
        mov a,#3
        outl p1,a
        mov a,#2
        outl p1,a
        mov a,r6            ; the loudspeaker follows the top bit of a counter
        add a,r2
        mov r6,a
        rl a
        anl a,#1
        outl p2,a
        clr c
        mov a,r4
        rrc a
        mov r4,a
        mov a,r5
        rrc a
        mov r5,a
        jnc sh1
        jtf sh2
        jmp sh0
sh2:    clr a               ; no row while the next step is worked out
        call out8
        clr a
        call out8
        mov a,#3
        outl p1,a
        mov a,#2
        outl p1,a
        ret
notes:  db 72,86,97,109,129,145,109,97
out8:   mov r3,a
        anl a,#$F0
        outl p1,a
        orl a,#2
        outl p1,a
        mov a,r3
        swap a
        anl a,#$F0
        outl p1,a
        orl a,#2
        outl p1,a
        ret
cls:    mov r0,#PIC
        mov r3,#32
        clr a
cl1:    mov @r0,a
        inc r0
        djnz r3,cl1
        ret
; a into the check number
mix:    mov r1,#CK
        add a,@r1
        rl a
        mov @r1,a
        inc r1
        addc a,@r1
        mov @r1,a
        inc r1
        xrl a,@r1
        rl a
        mov @r1,a
        inc r1
        add a,@r1
        mov @r1,a
        ret
; ---- set the point r2 (across), r3 (down)
edge:   swap a
        anl a,#15
        mov r2,a
plot:   mov a,r3
        rl a
        add a,#PIC
        mov r0,a
        mov a,r2
        anl a,#8
        jnz pl1
        inc r0
pl1:    mov a,r2
        call bit
        orl a,@r0
        mov @r0,a
        ret
bit:    anl a,#7
        add a,#masks
        movp a,@a
        ret
masks:  db 128,64,32,16,8,4,2,1
; ---- title: the word goes by
title:  mov r5,#0
        mov r6,#0
        mov r0,#T
        mov a,@r0
        add a,#-76
        mov r2,a
        anl a,#3
        mov r4,a
        mov a,r2
        rr a
        rr a
        anl a,#63
        mov r7,a
        add a,#-9
        jc scroll
        mov a,r4
        xrl a,#3
        jz scroll
        mov a,r7
        add a,#word
        call getw
        call glyph
        rr a                ; the five points into rows 5 to 9
        rr a
        mov r3,a
        anl a,#7
        mov r6,a
        mov a,r3
        anl a,#$C0
        mov r5,a
; everything one point to the left, r6 r5 = new column from top to bottom
scroll: mov r0,#PIC
        mov r7,#16
sl1:    mov a,r5
        rlc a
        mov r5,a
        mov a,r6
        rlc a
        mov r6,a
        mov a,@r0
        rlc a
        mov @r0,a
        inc r0
        mov a,@r0
        rlc a
        mov @r0,a
        inc r0
        djnz r7,sl1
        ret
; ---- FLIGHT: hills go by, a ship, shots, something flies in the way
flight: mov r0,#T
        mov a,@r0
        jz fl1
        call over           ; take the ship away again
fl1:    mov r0,#CK+1        ; the ground goes up or down
        mov a,@r0
        mov r2,a
        mov r0,#HT
        mov a,@r0
        add a,#-2
        jnc fl3
        mov a,@r0
        add a,#-6
        jc fl2
        mov a,r2
        rrc a
        jc fl3
fl2:    mov a,@r0
        dec a
        jmp fl4
fl3:    mov a,@r0
        inc a
fl4:    mov @r0,a
        mov r7,a
        clr a
fl5:    rl a
        inc a
        djnz r7,fl5
        mov r5,a
        mov r6,#0
        mov r0,#T
        mov a,@r0
        anl a,#$0A
        jnz fl7
        mov r6,#$20         ; clouds
fl7:    call scroll
        mov r0,#T           ; the ship goes up and down
        mov a,@r0
        rr a
        anl a,#15
        mov r2,a
        add a,#-8
        jnc fl8
        mov a,r2
        xrl a,#15
        mov r2,a
fl8:    mov a,r2
        rr a
        anl a,#3
        add a,#3
        mov r0,#OY
        mov @r0,a
        mov r0,#HT
        add a,@r0
        call mix
over:   mov r0,#OY
        mov a,@r0
        rl a
        add a,#PIC+1
        mov r0,a
        mov a,@r0
        xrl a,#$40
        mov @r0,a
        inc r0
        inc r0
        mov a,@r0
        xrl a,#$7C
        mov @r0,a
        inc r0
        inc r0
        mov a,@r0
        xrl a,#$20
        mov @r0,a
        ret
; ---- RACE: a road with bends, drawn from the bottom to the horizon
race:   call cls
        mov r0,#T
        mov a,@r0
        rr a
        rr a
        rr a
        anl a,#7            ; bend 0 1 2 1 0 -1 -2 -1
        add a,#bends
        call bend
        mov r0,#BE
        mov @r0,a
        mov r0,#DV
        mov @r0,#0
        mov r0,#W
        mov @r0,#112
        mov r4,#120         ; middle of the road, 16 parts a point
        mov r3,#15
        mov r0,#T
        mov a,@r0
        rr a
        anl a,#15
        mov r0,#OP
        mov @r0,a
ra1:    mov r0,#W
        mov a,@r0
        add a,r4
        call edge
        mov r0,#W
        mov a,@r0
        cpl a
        inc a
        add a,r4
        call edge
        mov r0,#T           ; dashes come nearer
        mov a,@r0
        cpl a
        add a,r3
        anl a,#2
        jnz ra2
        mov a,r4
        call edge
ra2:    mov r0,#OP          ; a car comes nearer
        mov a,@r0
        xrl a,r3
        anl a,#14
        jnz ra3
        mov r0,#W
        mov a,@r0
        rr a
        anl a,#127
        add a,r4
        call edge
        inc r2
        call plot
ra3:    mov r0,#BE
        mov a,@r0
        mov r0,#DV
        add a,@r0
        mov @r0,a
        add a,r4
        mov r4,a
        mov r0,#W
        mov a,@r0
        add a,#-10
        mov @r0,a
        mov a,r3
        dec a
        mov r3,a
        xrl a,#4
        jnz ra1
        mov a,r4
        call mix
        mov r0,#PIC+8       ; horizon
        mov @r0,#255
        inc r0
        mov @r0,#255
        mov r0,#PIC+26      ; own car
        mov r1,#cara
ra4:    mov a,r1
        call bend
        inc r1
        mov @r0,a
        inc r0
        mov a,r0
        xrl a,#PIC+32
        jnz ra4
        ret
bend:   movp a,@a
        ret
bends:  db 0,1,2,1,0,-1,-2,-1
cara:   db $C4,$43, $E4,$47, $A2,$85
; ---- CROWD: twelve people on three floors, every floor walks its own way
crowd:  mov r0,#T
        mov a,@r0
        mov r5,a
        rr a
        anl a,#1            ; two steps
        rl a
        rl a
        add a,#folk
        mov r1,a
        mov r0,#PIC
        mov r7,#3
cr1:    mov r6,#4
cr2:    mov a,r1
        call getp
        inc r1
        mov r4,a
        mov a,r5
        anl a,#7
        inc a
        mov r3,a
        mov a,r4
cr3:    rl a
        djnz r3,cr3
        mov @r0,a
        inc r0
        mov @r0,a
        inc r0
        djnz r6,cr2
        inc r0
        inc r0
        mov a,r1
        add a,#-4
        mov r1,a
        mov a,r5
        cpl a               ; the next floor goes back, and not so fast
        rr a
        mov r5,a
        djnz r7,cr1
        mov r0,#PIC+14
        mov a,@r0
        jmp mix
getp:   movp a,@a
        ret
folk:   db $44,$EC,$46,$AA, $44,$4E,$C4,$46
; ---- BATTLE: a town from inside, sixteen rays
battle: call cls
        mov r0,#VY
        mov a,@r0
        call mix
        mov r7,#0           ; column
ba1:    mov r0,#AN
        mov a,@r0
        add a,r7
        add a,#-8
        mov r2,a
        call sine
        mov r4,a            ; step across
        mov a,r2
        add a,#16
        call sine
        mov r5,a            ; step ahead
        mov r0,#VX
        mov a,@r0
        mov r1,#V1
        mov @r1,a
        inc r0
        mov a,@r0
        inc r1
        mov @r1,a
        mov r6,#1
ba2:    mov r0,#V1
        mov a,@r0
        add a,r4
        mov @r0,a
        inc r0
        mov a,@r0
        add a,r5
        mov @r0,a
        mov r0,#V1
        anl a,@r0
        anl a,#16
        jnz ba3
        inc r6
        mov a,r6
        xrl a,#10
        jnz ba2
        jmp ba9
ba3:    mov a,@r0           ; which side of the wall
        add a,#3
        anl a,#8
        mov r2,a
        mov a,r6
        add a,#high-1
        call getp2
        mov r6,a            ; half the height
        cpl a
        add a,#9
        rl a
        add a,#PIC
        mov r0,a
        mov a,r7
        anl a,#8
        jnz ba4
        inc r0
ba4:    mov a,r6
        rl a
        mov r6,a
        mov a,r7
        call bit
        mov r3,a
ba6:    mov a,r2
        jz ba7
        mov a,r6            ; the shaded side: every second point
        add a,r7
        anl a,#1
        jnz ba8
ba7:    mov a,@r0
        orl a,r3
        mov @r0,a
ba8:    inc r0
        inc r0
        djnz r6,ba6
ba9:    inc r7
        mov a,r7
        xrl a,#16
        jnz ba1
        mov r0,#T           ; walk two blocks, then turn on the crossing
        mov a,@r0
        anl a,#16
        mov r0,#AN
        jz bb1
        inc @r0
        ret
bb1:    mov a,@r0
        call sine
        mov r0,#VX
        call bb2
        mov r0,#AN
        mov a,@r0
        add a,#16
        call sine
        mov r0,#VY
bb2:    add a,#128
        rr a
        rr a
        anl a,#63
        add a,#-32
        add a,@r0
        mov @r0,a
        ret
sine:   mov r3,a            ; -8..8 of a turn of 64
        anl a,#31
        mov r1,a
        add a,#-16
        jnc si1
        mov a,r1
        cpl a
        add a,#33
        mov r1,a
si1:    mov a,r1
        add a,#sint
        movp a,@a
        mov r1,a
        mov a,r3
        rl a
        rl a
        rlc a
        mov a,r1
        jnc si2
        cpl a
        inc a
si2:    ret
getp2:  movp a,@a
        ret
sint:   db 0,1,2,2,3,4,4,5,6,6,7,7,7,8,8,8,8
high:   db 8,8,7,5,4,3,3,2,2,1
; ---- result: the check number, below it a tick if it is right
result: mov r0,#T           ; this page is drawn once and stays
        clr a
        mov @r0,a
        mov r0,#PIC+1
        mov a,@r0
        jnz re9
        mov r7,a
        mov r0,#CK
        mov r3,#4
re0:    rl a
        add a,@r0
        inc r0
        djnz r3,re0
        add a,#-WANT
        jnz re1
        mov r0,#PIC+24
        mov @r0,#$04
        inc r0
        inc r0
        mov @r0,#$48
        inc r0
        inc r0
        mov @r0,#$30
re1:    mov a,r7
        rr a
        anl a,#3
        add a,#CK
        mov r0,a
        mov a,@r0
        mov r6,a
        mov a,r7
        anl a,#1
        jnz re2
        mov a,r6
        swap a
        mov r6,a
re2:    mov a,r6
        anl a,#15
        mov r6,a
        mov r4,#0
re3:    mov a,r6
        call glyph
        mov r5,a
        mov a,r7            ; four in a row
        anl a,#3
        rl a
        rl a
        add a,r4
        mov r2,a
        mov a,r7
        anl a,#4
        jz re4
        mov a,#6
re4:    add a,#5
        mov r3,a
re5:    mov a,r3
        dec a
        mov r3,a
        mov a,r5
        rrc a
        mov r5,a
        jnc re6
        call plot
re6:    mov a,r3
        jz re7
        xrl a,#6
        jnz re5
re7:    inc r4
        mov a,r4
        xrl a,#3
        jnz re3
        inc r7
        mov a,r7
        xrl a,#8
        jnz re1
re9:    ret
