; ---- the pictures of a list: pairs of picture and place (row*16 + column), then 0
dlist:  mov r7,a
dl1:    mov a,r7
        call getb
        jz dlx
        mov r2,a
        inc r7
        mov a,r7
        call getb
        mov r6,a
        inc r7
        mov a,r2
        call blit
        jmp dl1
dlx:    ret
; ---- one picture of up to 8 points width: a = its address, r6 = row*16 + column
blit:   mov r1,a
        call getb
        mov r3,a            ; rows
        mov a,r6
        anl a,#7
        add a,#masks
        call getb
        mov r5,a            ; the part that stays in its half
        mov a,r6
        swap a
        anl a,#15
        rl a
        add a,#PIC
        mov r0,a
        mov a,r6
        anl a,#8
        jnz bl1
        inc r0              ; left half
bl1:    mov a,r6
        anl a,#7
        inc a
        mov r2,a            ; turns + 1
        inc r1
        mov a,r1
        call getb
        jmp bl3
bl2:    rr a
bl3:    djnz r2,bl2
        mov r4,a
        anl a,r5
        orl a,@r0
        mov @r0,a
        mov a,r6
        anl a,#8
        jnz bl4             ; right half: what goes over is off the screen
        mov a,r0            ; the right byte of the same row
        add a,#-1
        mov r0,a
        mov a,r5
        cpl a
        anl a,r4
        orl a,@r0
        mov @r0,a
        inc r0
bl4:    inc r0
        inc r0
        djnz r3,bl1
        ret
