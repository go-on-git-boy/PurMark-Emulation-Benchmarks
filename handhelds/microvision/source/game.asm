; PurMark for the Milton Bradley Microvision, the cartridge with the Intel 8021: 1024 bytes of program, 64 bytes of memory, 100000 instruction cycles a second.
; The display of 16 x 16 points forgets everything, so the program sends row after row to it all the time; between two showings of a picture the next one is drawn.
; Memory: 8..15 way back from calls, 24 T, 25 SC, 26..29 check number, 32..63 the picture (for each row the right eight points, then the left eight)
T     = 24          ; step in the scene, 128 steps each (10.49 seconds); the title has 49
SC    = 25          ; 0 title, 1 FLIGHT, 2 RACE, 3 CROWD, 4 BATTLE, 5 result
CK    = 26
PIC   = 32
start:  mov r0,#63
        clr a
clr1:   mov @r0,a
        djnz r0,clr1
        strt t
        mov r0,#T
        mov @r0,#79         ; 128 - 49
        mov a,#l_title
        call dlist
main:   mov r0,#SC          ; a picture is drawn only in the steps in which it can change: the display is dark while it is
        mov a,@r0
        add a,#every
        movp a,@a
        mov r0,#T
        anl a,@r0
        jnz mn0
        mov r0,#SC
        mov a,@r0
        add a,#table
        call go
mn0:
        mov r1,#PIC         ; the check number is made of every point of every picture
        mov r7,#32
mn1:    mov a,@r1
        mov r0,#CK          ; through all four bytes of the check number
        mov r3,#4
mn2:    add a,@r0
        rl a
        mov @r0,a
        inc r0
        djnz r3,mn2
        inc r1
        djnz r7,mn1
        call note
        call show
        mov r0,#T
        inc @r0
        mov a,@r0
        add a,#-128
        jnz main
        mov @r0,a
        inc r0              ; next scene
        inc @r0
        jmp main
go:     jmpp @a
every:  db 0,3,1,1,3,0
table:  db jti, jfl, jra, jcr, jba, jre
jti:    jmp title
jfl:    jmp flight
jra:    jmp race
jcr:    jmp crowd
jba:    jmp battle
jre:    jmp result
gett:   mov r0,#T           ; the step in the scene (r0 stays on it)
        mov a,@r0
        ret
; ---- the picture to the display, row after row, until the timer runs over (12.2 times a second); r2 is the step of the tone
show:   mov r7,#PIC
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
        jmp show
sh2:    clr a               ; no row while the next picture is drawn
        call out8
        clr a
        call out8
        mov a,#3
        outl p1,a
        mov a,#2
        outl p1,a
        ret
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
