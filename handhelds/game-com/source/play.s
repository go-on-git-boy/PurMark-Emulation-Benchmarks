; play.s : the Game.coms program. For every picture it reads which blocks go where, has the drawing chip copy them,
; draws the strings point by point, sets the sound, makes the check number from all it sends to the chip and shows the
; picture at its time.
; The constants come from build.py.
MMU3 = $27
MMU4 = $28
LCDC = $30
DMC  = $34
DMDST = $35     ; DMX1,DMY1,DMDX,DMDY,DMX2,DMY2,DMPL,DMBR: eight in a row
DMVP = $3D
SGC  = $40
SG0L = $42
SG1L = $44
SG0TH = $46
SG1TH = $48
SG2L = $4A
SG2TH = $4C
TM0C = $50
TM0D = $51
SG0W = $60
SG1W = $70

; memory
c0 = $80
c1 = $81
c2 = $82
c3 = $83
last = $84      ; the clock at the picture before
secl = $85      ; ticks of this second (150 a second)
count = $86     ; pictures of this second
low = $87
part = $88
left = $89      ; 2: pictures left of this part
picp = $8B      ; 3: where in the table of pictures
recb = $8E      ; 3: the pictures record: bank, place
nseg = $91
waveid = $92
lx = $93        ; a line
ly = $94
lmaj = $95
lmin = $96
lflag = $97
lshade = $98
lerr = $99
lpts = $9C
ln = $9A
lowest = $A0    ; 4
segs = $100     ; the pictures blocks: 3 bytes each
MAXSEG = 90

    org $4000
    db 0,$20,$40,$20,1 ; the head of a cartridge: bank and place of the start
    db 'T','i','g','e','r','D','M','G','C' ; by this the console knows a cartridge
    db 0,0,0,'B','E','N','C','H','M','A','R','K',0,0,$A5,0,0,0
    org $4020
    cmp r2,#0 ; other messages of the console: nothing to do
    jz begin
    ret
begin:
    di
    db $2E,0 ; the first set of registers
    mov [$19],#$40
    movw [$1C],#$0400
    clr [$10]
    clr [$11]
    mov r2,#0
    mov r0,#0
    movw rr6,#$0080
@b: mov [rr6+],r0
    cmpw rr6,#$0380
    jnz @b
    mov r0,#0
    mov r3,#0
    movw rr6,#SG0W
@c: mov r0,[WAVES+rr2]
    mov [rr6+],r0
    inc r3
    cmp r3,#16
    jnz @c
    movw rr6,#SG1W
@d: mov r0,[WAVES+rr2]
    mov [rr6+],r0
    inc r3
    cmp r3,#32
    jnz @d
    mov [SGC],#0
    clr [TM0D]
    mov [TM0C],#$86 ; 150 counts a second
    clr [DMVP]
    bbs [LCDC],#6,@e
    mov [DMVP],#2
@e: mov [low],#99
    mov r0,[TM0D]
    mov [last],r0
    movw [picp],#(PICS & $FFFF)
    mov [picp+2],#(PICS >> 16)

    clr [part]
    movw [left],#TITLE
    call scene
@f: inc [part]
    mov [low],#99
    clr [count]
    clr [secl]
    movw [left],#SLOT
    call scene
    mov r3,[part]
    mov r0,[low]
    mov [lowest-1+rr2],r0
    cmp [part],#4
    jnz @f
    jmp result

; the pictures of one part, one after the other
scene:
    call picture
    movw rr6,[left]
    subw rr6,#1
    movw [left],rr6
    cmpw rr6,#0
    jnz scene
    ret

; PICS holds 3 bytes a picture: bank, place
picture:
    mov r0,[picp+2]     ; the table is read through the window at $6000
    mov r1,r0
    mov r4,[picp]
    mov r5,[picp+1]
    call window         ; rr6 = place in the window of bank r1, place rr4
    mov r0,[rr6+]
    mov [recb],r0
    mov r0,[rr6+]
    mov [recb+1],r0
    mov r0,[rr6+]
    mov [recb+2],r0
    movw rr4,[picp]
    addw rr4,#3
    movw [picp],rr4
    mov r1,[recb]
    mov r4,[recb+1]
    mov r5,[recb+2]
    call window
    mov r10,#0
    ; the sound of this picture: 10 bytes
    call sound
    ; its blocks: copy where they are, then draw them
    mov r0,[rr6+]
    mov [nseg],r0
    mov r3,#0
    mov r1,r0
    cmp r1,#0
    jz @done
@c: mov r0,[rr6+]
    mov [segs+rr2],r0
    inc r3
    mov r0,[rr6+]
    mov [segs+rr2],r0
    inc r3
    mov r0,[rr6+]
    mov [segs+rr2],r0
    inc r3
    dbnz r1,@c
    clr [ln]
@s: mov r3,[ln]
    mov r1,[segs+rr2]
    inc r3
    mov r4,[segs+rr2]
    inc r3
    mov r5,[segs+rr2]
    inc r3
    mov [ln],r3
    call window
    call ops
    mov r2,#0
    dec [nseg]
    jnz @s
@done:
    add [c0],r10        ; the check number grows by this picture
    add [c1],[c0]
    add [c2],[c1]
    add [c3],[c2]
    mov r10,#0
    inc [count]
    call wait
    xor [LCDC],#64      ; show what was drawn, draw into the other one
    xor [DMVP],#2
    ret

; bank r1 (8 KB each, of the cartridge), place rr4 in it: opens two banks at $6000 and gives the place in rr6
window:
    mov [MMU3],r1
    inc r1
    mov [MMU4],r1
    movw rr6,rr4
    add r6,#$60
    ret

; a list of things to draw at rr6. First byte: $80 and up: the mode of the drawing chip, then its eight values. 1: a line. 0: the end.
; Everything that goes to the chip also goes into r10, for the check number
ops:
    mov r0,[rr6+]
    cmp r0,#$80
    jc @l
    mov r1,r0
    movw rr8,[rr6+]
    movw [DMDST],rr8
    add r10,r8
    rl r10
    add r10,r9
    movw rr8,[rr6+]
    movw [DMDST+2],rr8
    add r10,r8
    rl r10
    add r10,r9
    movw rr8,[rr6+]
    movw [DMDST+4],rr8
    add r10,r8
    rl r10
    add r10,r9
    movw rr8,[rr6+]
    movw [DMDST+6],rr8
    add r10,r8
    rl r10
    add r10,r9
    mov [DMC],r1
@w: halt                ; the processor sleeps until the chip is ready
    bbs [DMC],#7,@w
    br ops
@l: cmp r0,#1
    jnz @e
    call dline
    br ops
@e: ret

; a line: a block of one shade to copy from (line, column, colours, bank), then x, y, longer way, shorter way,
; flags (1: x is the longer way, 2: x falls, 4: y falls). The chip cannot be asked what is there, so every point is a copy of one point
dline:
    movw rr8,[rr6+]
    movw [DMDST],rr8    ; where the one point comes from
    mov r0,[rr6+]
    mov [DMDST+6],r0    ; colours
    mov r0,[rr6+]
    mov [DMDST+7],r0    ; bank
    mov [DMDST+2],#0    ; one point high and wide
    mov [DMDST+3],#0
    mov r0,[rr6+]
    mov [lx],r0
    mov r0,[rr6+]
    mov [ly],r0
    mov r0,[rr6+]
    mov [lmaj],r0
    mov r1,r0
    srl r1
    mov [lerr],r1
    inc r0
    mov [lpts],r0       ; points to set
    mov r0,[rr6+]
    mov [lmin],r0
    mov r0,[rr6+]
    mov [lflag],r0
@p: mov [DMDST+4],[ly]
    mov [DMDST+5],[lx]
    add r10,[lx]
    rl r10
    add r10,[ly]
    mov [DMC],#$82
@w: halt
    bbs [DMC],#7,@w
    dec [lpts]
    jz @end
    ; one step: along the longer way, and along the shorter one when the rest runs out
    mov r0,[lerr]
    sub r0,[lmin]
    jc @side
    mov [lerr],r0
    bbc [lflag],#0,@ym
    call xstep
    br @p
@ym: call ystep
    br @p
@side:
    add r0,[lmaj]
    mov [lerr],r0
    call xstep
    call ystep
    br @p
@end:
    ret
xstep:
    bbs [lflag],#1,@m
    inc [lx]
    ret
@m: dec [lx]
    ret
ystep:
    bbs [lflag],#2,@m
    inc [ly]
    ret
@m: dec [ly]
    ret

; waits for the pictures time: 5 ticks, 30 pictures a second. Counts the pictures of every second
wait:
    mov r0,[TM0D]
    sub r0,[last]
    cmp r0,#5
    jc wait
    mov r1,[last]       ; r0 = the ticks this picture really took
    add r1,r0
    mov [last],r1
    add r0,[secl]
    jc @s               ; far over a second
    cmp r0,#150
    jc @k
@s: sub r0,#150
    mov r1,[count]
    cmp r1,[low]
    jnc @n
    mov [low],r1
@n: clr [count]
@k: mov [secl],r0
    ret

; 10 bytes at rr6: flags, tone 0 (2) and loudness, tone 1 (2) and loudness, noise (2) and loudness
sound:
    mov r0,[rr6+]
    mov r1,r0
    and r1,#1
    cmp r1,[waveid]
    jz @t
    mov [waveid],r1     ; the second voice changes what it sounds like
    mov r0,#0
    cmp [waveid],#0
    jz @a
    mov r3,#32
    br @b
@a: mov r3,#16
@b: mov r1,#16
    movw rr4,#SG1W
@c: mov r0,[WAVES+rr2]
    mov [rr4+],r0
    inc r3
    dbnz r1,@c
@t: movw rr8,[rr6+]
    movw [SG0TH],rr8
    mov r0,[rr6+]
    mov [SG0L],r0
    movw rr8,[rr6+]
    movw [SG1TH],rr8
    mov r0,[rr6+]
    mov [SG1L],r0
    movw rr8,[rr6+]
    movw [SG2TH],rr8
    mov r0,[rr6+]
    mov [SG2L],r0
    mov [SGC],#$87
    ret

; the last page stays
result:
    call wait           ; the last picture stays its time
    mov [SGC],#0
    movw [picp],#0
    call rpage
    call rpage          ; into both pictures, so that nothing changes any more
@s: br @s
rpage:
    mov r1,#(RESREC >> 16)
    movw rr4,#(RESREC & $FFFF)
    call window
    call ops
    mov r2,#0
    ; the lowest pictures a second of the four scenes: two figures each
    mov [ln],#0
@l: mov r3,[ln]
    mov r0,[lowest+rr2]
    mov [lerr],#0
@t: cmp r0,#10
    jc @u
    sub r0,#10
    inc [lerr]
    br @t
@u: mov [lmin],r0
    mov r0,[ln]
    sll r0
    mov [lmaj],r0       ; which of the figure places
    mov r0,[lerr]
    call figure
    inc [lmaj]
    mov r0,[lmin]
    call figure
    inc [ln]
    cmp [ln],#4
    jnz @l
    ; the check number: eight hex figures
    mov [ln],#0
@h: mov r3,[ln]
    srl r3
    mov r2,#0
    mov r0,[c0+rr2]
    bbs [ln],#0,@o
    swap r0
@o: and r0,#15
    mov r1,r0
    mov r0,[ln]
    add r0,#8
    mov [lmaj],r0
    mov r0,r1
    call figure
    inc [ln]
    cmp [ln],#8
    jnz @h
    ; as it should be?
    mov r1,#(SAYNO >> 16)
    movw rr4,#(SAYNO & $FFFF)
    cmp [c0],#E0
    jnz @no
    cmp [c1],#E1
    jnz @no
    cmp [c2],#E2
    jnz @no
    cmp [c3],#E3
    jnz @no
    mov r1,#(SAYYES >> 16)
    movw rr4,#(SAYYES & $FFFF)
@no:
    call window
    call ops
    mov r2,#0
    xor [LCDC],#64
    xor [DMVP],#2
    ret
; figure r0 at figure place lmaj: its list is at FIGS + (place*16 + figure)*10
figure:
    mov r9,r0
    mult rr8,#10
    mov r5,[lmaj]
    mult rr4,#160
    addw rr4,rr8
    addw rr4,#(FIGS & $FFFF)
    mov r1,#(FIGS >> 16)
    call window
    call ops
    mov r2,#0
    ret

