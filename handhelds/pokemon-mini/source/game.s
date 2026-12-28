; game.s : PurMark for the Pokemon mini (Epson S1C88). build.py gives the places of the data.
; For every picture: copy the background into the picture memory, set the figures, draw the lines, add up every byte.
; The display chip then sends the picture memory to the screen (36 times a second), and the program goes on.
FB = $1000
; variables, in the page that the register N shows
fc = $1400      ; pictures the display chip has sent
mark = $1401
nlo = $1402
nhi = $1403
late = $1404
c0 = $1405
c1 = $1406
c2 = $1407
c3 = $1408
part = $1409    ; 0..3 the scene, 255 the title
left = $140A    ; pictures left in this part (2 bytes)
frames = $140C
done = $140D
low = $140E
lows = $1410    ; 4 bytes
rp = $1414      ; where the picture list goes on (2 bytes), its bank
rb = $1416
bank = $1417     ; the figure to be set: its data (bank, then place), place on the screen, where to
src = $1418      ; enter the row of columns, rounds, pages, width of one page of data
dst = $141A
entry = $141C
rounds = $141D
rows = $141E
stride = $141F
lv = $142A      ; line: colour, ends
lx0 = $142B
ly0 = $142C
lx1 = $142D
ly1 = $142E
major = $142F
minor = $1430
err = $1431
count = $1432
flags = $1433   ; bit 0 the longer side is across, bit 1 to the left, bit 2 upwards
par = $1434
mask = $1435
tmp = $1436     ; 2 bytes
pos = $1438     ; the place of a figure on the result page
snd = $1439     ; 5 bytes
gfl = $1440     ; game speed, tenths of pictures a second, 4 times 2 bytes
tot = $1448     ; frames of this scene (2 bytes)
tots = $144A    ; of each scene, 4 times 2 bytes

    org $2100
    db 'M','N'
    jmp start
    org $2108
    jmp irq
    org $21A4
    ds 8                                ; the BIOS-checked word is left out
    org $21AC
    db 'P','M','R','K'
    org $21B0
    db 'P','U','R','M','A','R','K',' ','V','3',0,0

    org $2200
irq: push hl
    mov hl,#fc
    inc [hl]
    mov hl,#$2027
    mov [hl],#$80
    pop hl
    reti

start:
    mov f,#$C0
    mov sp,#$2000
    xor a,a
    mov i,a
    mov xi,a
    mov yi,a
    mov hl,#$1100
    mov b,#0
    mov hl,#$1400
@clr: mov [hl],#0
    inc hl
    jdbnz @clr
    mov hl,#FB
    mov b,#0
@c1: mov [hl],#0
    inc hl
    mov [hl],#0
    inc hl
    mov [hl],#0
    inc hl
    jdbnz @c1
    mov n,#$20
    mov {$85},#0
    mov {$86},#0
    mov {$19},#$20     ; the fast clock drives the sound timer
    mov {$1D},#0
    mov {$1C},#8
    mov {$71},#0
    mov {$81},#$09     ; 36 pictures a second
    mov {$80},#$08     ; the display chip only copies the picture memory
    mov {$20},#$C0
    mov {$23},#$80     ; an interrupt when a picture has been copied
    mov {$27},#$FF
    mov {$48},#$86
    mov n,#$14
    mov a,#255
    mov [part],a
    mov hl,#FIRST
    mov [left],hl
    mov a,#36
    mov [low],a
    mov f,#0
    call wait

; ---------------------------------------------------------------- one picture
next:
    mov a,[nlo]
    mov l,a
    mov a,[nhi]
    mov h,a
    mov x,hl
    add hl,hl
    add hl,x
    add hl,#TABLE
    mov y,hl
    mov a,#TABLEB
    mov yi,a
    mov hl,[y]
    add y,#2
    mov a,[y]
    mov yi,a
    mov y,hl           ; the list: sound, background, figures and lines
    mov [rb],a
    mov hl,#snd
    mov b,#5
@s: mov a,[y]
    mov [hl],a
    inc y
    inc hl
    jdbnz @s
    mov hl,[y]         ; the background: 2 bytes and the bank
    add y,#2
    mov a,[y]
    inc y
    mov [rp],y
    mov yi,a
    mov y,hl
    call back
oploop:
    mov a,[rb]
    mov yi,a
    mov y,[rp]
    mov a,[y]
    inc y
    cmp a,#$FF
    jz drawn
    cmp a,#$FE
    jz aline
    mov [bank],a
    mov ba,[y]         ; the other 8 bytes
    mov [src],ba
    add y,#2
    mov ba,[y]
    mov [dst],ba
    add y,#2
    mov ba,[y]
    mov [entry],ba
    add y,#2
    mov ba,[y]
    mov [rows],ba
    add y,#2
    mov [rp],y
    call blit
    jmp oploop
aline:
    mov hl,#lv
    mov b,#5
@l: mov a,[y]
    mov [hl],a
    inc y
    inc hl
    jdbnz @l
    mov [rp],y
    call line
    jmp oploop
drawn:
    call sum
    call wait
    call sound
    ; the part of the show and its speed
    mov hl,[left]
    dec hl
    mov [left],hl
    cmp hl,#0
    jnz @n
    call endpart
@n: mov hl,#nlo
    inc [hl]
    jnz @m
    mov hl,#nhi
    inc [hl]
@m: mov a,[nlo]
    cmp a,#SHOWN_L
    jnz next
    mov a,[nhi]
    cmp a,#SHOWN_H
    jnz next
    jmp results

; waits until the display chip has sent the picture, and counts the time in its pictures
wait:
    mov a,[fc]         ; a copy that has already gone out took a half made picture: it does not count
    mov [tmp],a
@h: halt
    mov a,[fc]
    mov b,a
    mov a,[tmp]
    cmp a,b
    jz @h
@go: mov a,b
    mov b,[mark]
    mov [mark],a
    sub a,b            ; 1, or more when a picture was late
    mov b,a
    mov a,[frames]
    add a,b
    mov [frames],a
    mov hl,[tot]
    mov a,b
    mov b,#0
    add hl,ba
    mov [tot],hl
    mov a,[done]
    inc a
    mov [done],a
    mov a,[frames]
    cmp a,#36
    jc @r
    sub a,#36
    mov [frames],a
    mov a,[done]
    mov b,a
    xor a,a
    mov [done],a
    mov a,[low]
    cmp a,b
    jc @r
    mov a,b
    mov [low],a
@r: ret

; a part has ended: keep its speed, start the next
endpart:
    mov a,[part]
    cmp a,#255
    jz @new
    mov l,a
    mov h,#0
    add hl,#lows
    mov a,[low]
    mov [hl],a
    mov a,[part]      ; the time of the scene, for the speed at the end
    add a,a
    mov l,a
    mov h,#0
    add hl,#tots
    mov a,[tot]
    mov [hl],a
    inc hl
    mov a,[tot+1]
    mov [hl],a
@new: mov a,[part]
    inc a
    mov [part],a
    mov a,#36
    mov [low],a
    xor a,a
    mov [frames],a
    mov [done],a
    mov hl,#0
    mov [tot],hl
    mov a,#SLOT_L
    mov [left],a
    mov a,#SLOT_H
    mov [left+1],a
    ret
speed:  ; pictures a second in tenths, 378 * 360 / frames: 136080 / tmp, by taking tmp away from 136080 = $021390
    mov x,#0
    mov a,#$02
    mov [major],a      ; the top byte
    mov hl,#$1390
@t: mov ba,[tmp]
    sub hl,ba
    jnc @u
    mov a,[major]
    or a,a
    jz @e
    dec a
    mov [major],a
@u: inc x
    jmp @t
@e: mov a,[part]
    add a,a
    mov l,a
    mov h,#0
    add hl,#gfl
    mov ba,x
    mov [hl],b
    inc hl
    mov [hl],a
    ret

sound:
    mov a,[snd+4]
    mov n,#$20
    mov {$71},#0
    mov n,#$14
    or a,a
    jz @q
    mov a,[snd]
    mov b,[snd+1]
    mov hl,[snd+2]
    mov n,#$20
    mov {$4A},a
    mov {$4B},b
    mov {$4C},l
    mov {$4D},h
    mov n,#$14
    mov a,[snd+4]
    mov n,#$20
    mov {$71},a
    mov n,#$14
@q: ret

; ---------------------------------------------------------------- the background: 768 bytes from [Y]
back:
    mov x,#FB
    mov b,#96
@b: mov [x],[y]
    inc x
    inc y
    mov [x],[y]
    inc x
    inc y
    mov [x],[y]
    inc x
    inc y
    mov [x],[y]
    inc x
    inc y
    mov [x],[y]
    inc x
    inc y
    mov [x],[y]
    inc x
    inc y
    mov [x],[y]
    inc x
    inc y
    mov [x],[y]
    inc x
    inc y
    jdbnz @b
    ret

; ---------------------------------------------------------------- the picture into the check number: its two halves take turns
sum:
    mov x,#FB
    tst [nlo],#1
    jz @h
    add x,#384
@h: xor a,a
    mov b,#48
@b: add a,[x]
    inc x
    add a,[x]
    inc x
    add a,[x]
    inc x
    add a,[x]
    inc x
    add a,[x]
    inc x
    add a,[x]
    inc x
    add a,[x]
    inc x
    add a,[x]
    inc x
    rol a
    jdbnz @b
    mov hl,#c0
    add a,[hl]
    mov [hl],a
    inc hl
    add a,[hl]
    mov [hl],a
    inc hl
    add a,[hl]
    mov [hl],a
    inc hl
    add a,[hl]
    mov [hl],a
    ret

; ---------------------------------------------------------------- a figure: for every page a row of columns, mask and ink
blit:
    mov a,[bank]
    mov yi,a
page:
    mov x,[dst]
    mov y,[src]
    mov l,[entry]
    mov h,#0
    add hl,#cols
    mov b,[rounds]
    jmp hl
cols:
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    mov a,[x]
    and a,[y]
    inc y
    or a,[y]
    inc y
    mov [x],a
    inc x
    jdbnz cols
    mov a,[stride]
    mov b,#0
    mov hl,[src]
    add hl,ba
    mov [src],hl
    mov hl,[dst]
    add hl,#96
    mov [dst],hl
    dec [rows]
    jnz page
    ret

; ---------------------------------------------------------------- a line from left to right, one point for every step along its longer side
; B the bit of the point, L what is left over, H the shorter side, X the byte
line:
    mov a,[ly1]
    mov b,[ly0]
    sub a,b
    mov b,a
    mov a,#0
    jnc @dy
    mov a,b
    neg a
    mov b,a
    mov a,#4
@dy: mov [flags],a      ; 4: upwards
    mov a,b
    mov [minor],a      ; down
    mov a,[lx1]
    mov b,[lx0]
    sub a,b
    mov [major],a      ; across
    mov b,[minor]
    cmp a,b
    jc @tall
    mov a,[flags]
    or a,#1
    mov [flags],a      ; 1: the longer side is across
    jmp @set
@tall:
    mov [minor],a
    mov a,b
    mov [major],a
@set: mov a,[major]
    inc a
    mov [count],a      ; points still to set
    ; where the first point lies
    mov a,[ly0]
    shr a
    shr a
    shr a
    mov l,#96
    mul l,a
    mov a,[lx0]
    mov b,#0
    add hl,ba
    add hl,#FB
    mov x,hl
    mov a,[ly0]
    and a,#7
    mov l,a
    mov h,#0
    add hl,#bits
    mov a,[hl]
    mov b,a
    mov a,[major]
    shr a
    mov l,a            ; what is left over
    mov a,[count]
    mov h,a
    mov a,[flags]
    tst a,#1
    jz steep
    mov a,[lv]        ; the longer side across
    or a,a
    jz flatl
flatd:
    mov a,[x]
    or a,b
    mov [x],a
    dec h
    jz lend
    inc x
    mov a,l
    sub a,[minor]
    jc @s
    mov l,a
    jmp flatd
@s: add a,[major]
    mov l,a
    tst [flags],#4
    jnz @up
    mov a,b
    add a,a
    mov b,a
    jnc flatd
    mov b,#1
    add x,#96
    jmp flatd
@up: mov a,b
    shr a
    mov b,a
    jnc flatd
    mov b,#128
    sub x,#96
    jmp flatd
flatl:
    mov a,[x]
    or a,b
    xor a,b            ; a light line
    mov [x],a
    dec h
    jz lend
    inc x
    mov a,l
    sub a,[minor]
    jc @s
    mov l,a
    jmp flatl
@s: add a,[major]
    mov l,a
    tst [flags],#4
    jnz @up
    mov a,b
    add a,a
    mov b,a
    jnc flatl
    mov b,#1
    add x,#96
    jmp flatl
@up: mov a,b
    shr a
    mov b,a
    jnc flatl
    mov b,#128
    sub x,#96
    jmp flatl
steep:                 ; the longer side down or up
    mov a,[lv]
    or a,a
    jz steepl
steepd:
    mov a,[x]
    or a,b
    mov [x],a
    dec h
    jz lend
    mov a,l
    sub a,[minor]
    jc @s
    mov l,a
    jmp @v
@s: add a,[major]
    mov l,a
    inc x
@v: tst [flags],#4
    jnz @up
    mov a,b
    add a,a
    mov b,a
    jnc steepd
    mov b,#1
    add x,#96
    jmp steepd
@up: mov a,b
    shr a
    mov b,a
    jnc steepd
    mov b,#128
    sub x,#96
    jmp steepd
steepl:
    mov a,[x]
    or a,b
    xor a,b
    mov [x],a
    dec h
    jz lend
    mov a,l
    sub a,[minor]
    jc @s
    mov l,a
    jmp @v
@s: add a,[major]
    mov l,a
    inc x
@v: tst [flags],#4
    jnz @up
    mov a,b
    add a,a
    mov b,a
    jnc steepl
    mov b,#1
    add x,#96
    jmp steepl
@up: mov a,b
    shr a
    mov b,a
    jnc steepl
    mov b,#128
    sub x,#96
    jmp steepl
lend: ret
bits: db 1,2,4,8,16,32,64,128

; ---------------------------------------------------------------- the results
results:
    mov n,#$20
    mov {$71},#0
    mov n,#$14
    xor a,a
    mov [part],a
@sp: add a,a
    mov l,a
    mov h,#0
    add hl,#tots
    mov a,[hl]
    mov [tmp],a
    inc hl
    mov a,[hl]
    mov [tmp+1],a
    call speed
    mov a,[part]
    inc a
    mov [part],a
    cmp a,#4
    jnz @sp
    call mrk
show:
    mov a,[nlo]        ; two turns of the grey
    and a,#1
    jnz @one
    mov a,#RES0B
    mov yi,a
    mov y,#RES0
    jmp @b
@one: mov a,#RES1B
    mov yi,a
    mov y,#RES1
@b: call back
    xor a,a
    mov [part],a
@sc: mov a,[part]      ; the lowest speed of each scene, two figures
    mov l,a
    mov h,#0
    add hl,#lows
    mov a,[hl]
    mov b,#0
@ten: cmp a,#10
    jc @one2
    sub a,#10
    inc b
    jmp @ten
@one2: mov [tmp],a
    mov a,b
    mov [tmp+1],a
    mov a,[part]
    add a,a
    mov [pos],a
    mov a,[tmp+1]
    call figure
    mov hl,#pos
    inc [hl]
    mov a,[tmp]
    call figure
    mov a,[part]
    inc a
    mov [part],a
    cmp a,#4
    jnz @sc
    xor a,a
    mov [part],a       ; now: which of the 4 bytes of the check number
@hx: mov a,[part]
    mov l,a
    mov h,#0
    add hl,#c0
    mov a,[hl]
    mov [tmp],a
    mov a,[part]
    add a,a
    add a,#8
    mov [pos],a
    mov a,[tmp]
    swap a
    and a,#15
    call figure
    mov hl,#pos
    inc [hl]
    mov a,[tmp]
    and a,#15
    call figure
    mov a,[part]
    inc a
    mov [part],a
    cmp a,#4
    jnz @hx
    ; right or wrong: the entries after the 16 places
    mov a,#16
    mov [pos],a
    mov a,[c0]
    cmp a,#E0
    jnz @w
    mov a,[c1]
    cmp a,#E1
    jnz @w
    mov a,[c2]
    cmp a,#E2
    jnz @w
    mov a,[c3]
    cmp a,#E3
    jz @r
@w: mov hl,#pos
    inc [hl]
    xor a,a
    call figure
    jmp @d
@r: xor a,a
    call figure
@d: call wait
    mov hl,#nlo
    inc [hl]
    jmp show

; the figure number A at place pos: 9 bytes for each in the table
figure:
    mov b,a
    mov a,[pos]
    cmp a,#16
    jc @p
    sub a,#16          ; the two words follow each other
    mov l,#9
    mul l,a
    add hl,#WORDS
    jmp @c
@p: mov l,#144
    mul l,a            ; 16 figures of 9 bytes
    mov a,b
    mov b,#0
    add hl,ba
    add hl,ba
    add hl,ba
    add hl,ba
    add hl,ba
    add hl,ba
    add hl,ba
    add hl,ba
    add hl,ba
    add hl,#FIGS
@c: mov y,hl
    mov a,#RESB
    mov yi,a
    mov a,[y]
    inc y
    mov [bank],a
    mov ba,[y]
    mov [src],ba
    add y,#2
    mov ba,[y]
    mov [dst],ba
    add y,#2
    mov ba,[y]
    mov [entry],ba
    add y,#2
    mov ba,[y]
    mov [rows],ba
    jmp blit

; a block for checking tools: PMRK, 1, then 9 (the end), the check number, pictures a second (tenths), the lowest of each scene
mrk:
    mov hl,#$1F00
    mov [hl],#'P'
    inc hl
    mov [hl],#'M'
    inc hl
    mov [hl],#'R'
    inc hl
    mov [hl],#'K'
    inc hl
    mov [hl],#1
    inc hl
    mov [hl],#9
    inc hl
    mov x,hl
    mov hl,#c0
    mov b,#4
@a: mov a,[hl]
    mov [x],a
    inc hl
    inc x
    jdbnz @a
    mov hl,#gfl
    mov b,#8
@g: mov a,[hl]
    mov [x],a
    inc hl
    inc x
    jdbnz @g
    mov hl,#lows
    mov b,#4
@l: mov a,[hl]
    mov [x],a
    inc hl
    inc x
    jdbnz @l
    ret
