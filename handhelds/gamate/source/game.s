; game.s : PurMark for the Bit Corporation Gamate (a 6502 at 2.2 MHz, 160 by 150 points in four shades, 1 KB of
; memory). build.py makes a list for every picture; it says for each row of cells of 8 by 8 points which cells have to
; be set anew. A cell with nothing in front goes from the cartridge straight to the display; the others are put
; together in memory (backdrop, figures, lines) and then copied. The check number is read back from the display's own
; memory. Only instructions of the plain 6502.
.setcpu "6502"
.include "consts.inc"

BUF0  = $0200          ; a row of 20 cells, column by column, eight lines each: the low plane
BUF1  = $02A0          ; and the high one
; the lines, at most 24, under the stack: place, point, error, points left, direction and shade, the two sides
LX    = $0100
LBIT  = $0118
LERR  = $0130
LCNT  = $0148
LFL   = $0160
LMAJ  = $0178
LMIN  = $0190
PMRK  = $0340          ; "PMRK", how far (+4), the scene that runs (+22), check (+5), pictures a second x10, lowest: for a test

LCDCON = $5001
XSCROLL= $5002
YSCROLL= $5003
XPOS   = $5004
YPOS   = $5005
VREAD  = $5006
VWRITE = $5007
AY     = $4000
BANKR  = $C000

.zeropage
tick:   .res 2         ; sixtieths of a second since the start
part:   .res 2         ; the clock comes 135.3 times a second
curbank:.res 1
sndp:   .res 2
sndbank:.res 1
sndon:  .res 1
due:    .res 2
shown:  .res 2
lp:     .res 2         ; the list of the picture
lbank:  .res 1
mp:     .res 2         ; the row of the map
mbank:  .res 1
tp:     .res 2         ; a tile
strip:  .res 1
sy:     .res 1         ; its first line
flags:  .res 1
nd:     .res 1
nc:     .res 1
idx:    .res 1
dcol:   .res 20
dtl:    .res 20
dth:    .res 20
ccol:   .res 20
ctl:    .res 20
cth:    .res 20
m:      .res 2         ; a figure: mask, the two planes, width of a column, offset of a plane
d0:     .res 2
d1:     .res 2
dest:   .res 1
ncols:  .res 1
nrows:  .res 1
stride: .res 2
off:    .res 2
fbank:  .res 1
pbit:   .res 1         ; a line
count:  .res 1
err:    .res 1
major:  .res 1
minor:  .res 1
lf:     .res 1
ck:     .res 4
acc:    .res 1
pic:    .res 2
sc:     .res 1
i:      .res 2
np:     .res 2
start:  .res 2
first:  .res 2
last:   .res 2
win:    .res 2
winn:   .res 1
worst:  .res 2
every:  .res 1
cnt:    .res 2
t:      .res 4
quot:   .res 2
gx:     .res 1         ; a letter
gy:     .res 1
gc:     .res 1
gs:     .res 1
gr:     .res 1
gw:     .res 2
gcol:   .res 1
tmp:    .res 1
bits:   .res 3
fid:    .res 2
has:    .res 1
cm0:    .res 1
cm1:    .res 1
nbit:   .res 1
on0:    .res 1
on1:    .res 1
bp:     .res 2
bbank:  .res 1
ip:     .res 2
wp:     .res 2
left:   .res 1
lix:    .res 1
lo:     .res 1
hi:     .res 1
ybias:  .res 1
drow:   .res 1
r0:     .res 1
sp_:    .res 2
ss:     .res 2

.code
        jmp reset
        jmp irq

; ------------------------------------------------------------ the clock: 29066 of 65536 of its beats make 60 a second
irq:    pha
        clc
        lda part
        adc #<29066
        sta part
        lda part+1
        adc #>29066
        sta part+1
        bcs @tick
        pla
        rti
@tick:  inc tick
        bne @a
        inc tick+1
@a:     lda sndon
        beq @out
        txa
        pha
        tya
        pha
        jsr sound
        pla
        tay
        pla
        tax
@out:   pla
        rti
sound:  lda sndbank
        sta BANKR
        ldy #0
        lda (sndp),y
        cmp #$ff
        bne @n
        inc sndbank
        lda sndbank
        sta BANKR
        lda #0
        sta sndp
        lda #$a0
        sta sndp+1
        lda (sndp),y
@n:     cmp #$fe
        beq @end
        sta ss
        tax
        beq @adv
        iny
@w:     lda (sndp),y
        sta ss+1
        iny
        lda (sndp),y
        iny
        stx ss
        ldx ss+1
        sta AY,x
        ldx ss
        dex
        bne @w
@adv:   ldy #0
        lda (sndp),y
        asl a
        sec                     ; 1 + 2 x writes
        adc sndp
        sta sndp
        bcc @r
        inc sndp+1
@r:     lda curbank
        sta BANKR
        rts
@end:   ldx #0
        stx sndon
        stx AY+8
        stx AY+9
        stx AY+10
        beq @r

reset:  sei
        cld
        ldx #$ff
        txs
        lda #0
        tax
@z:     sta $00,x
        sta $0100,x
        sta $0200,x
        sta $0300,x
        inx
        bne @z
        ldx #10
@ay:    sta AY,x
        dex
        bpl @ay
        lda #$38
        sta AY+7
        lda #0
        sta XSCROLL
        sta YSCROLL
        sta LCDCON
        ; the display's memory: all light
        ldx #0
        jsr wipe
        ldx #$80
        jsr wipe
        lda #'P'
        sta PMRK
        lda #'M'
        sta PMRK+1
        lda #'R'
        sta PMRK+2
        lda #'K'
        sta PMRK+3
        lda #1
        sta sndbank
        sta curbank
        sta BANKR
        lda #$a0
        sta sndp+1
        lda #1
        sta sndon
        cli
        jmp game
wipe:   stx XPOS
        lda #0
        sta YPOS
        ldy #32
        tax
@l:     sta VWRITE
        inx
        bne @l
        dey
        bne @l
        rts

.macro BANKA
        sta curbank
        sta BANKR
.endmacro
.macro LIST
        lda (lp),y
        iny
.endmacro

; ------------------------------------------------------------ one picture
draw:   ldx pic                 ; which list
        lda pic+1
        bne @hi
        lda picbank,x
        sta lbank
        lda piclo,x
        sta lp
        lda pichi,x
        sta lp+1
        jmp @go
@hi:    lda picbank+256,x
        sta lbank
        lda piclo+256,x
        sta lp
        lda pichi+256,x
        sta lp+1
        lda pic+1
        cmp #1
        beq @go
        lda picbank+512,x
        sta lbank
        lda piclo+512,x
        sta lp
        lda pichi+512,x
        sta lp+1
@go:    lda #$40                ; writing goes downwards
        sta LCDCON
        lda lbank
        BANKA
        ldy #0
        LIST
        sta bbank
        LIST
        sta bp
        LIST
        sta bp+1
        jsr advance
        lda #0
        sta strip
        sta sy
@strip: lda lbank
        BANKA
        ldy #0
        LIST
        sta flags
        lda #0
        sta nd
        sta nc
        lsr flags
        bcc @c
        jsr three
        ldx #0
        jsr spread
        stx nd
@c:     lsr flags
        bcc @m
        jsr three
        ldx #0
        jsr spreadc
        stx nc
@m:     lsr flags               ; set: pieces and lines follow
        ror has
        jsr advance             ; lp: the pieces, or the next row
        lda bbank               ; this row of the map
        BANKA
        lda strip
        asl a
        adc strip
        tay
        lda (bp),y
        sta mbank
        iny
        lda (bp),y
        sta mp
        iny
        lda (bp),y
        sta mp+1
        lda mbank
        BANKA
        ldx #0
        cpx nd
        beq @m2
@md:    ldy dcol,x
        lda (mp),y
        sta dtl,x
        iny
        lda (mp),y
        sta dth,x
        inx
        cpx nd
        bne @md
@m2:    ldx #0
        cpx nc
        beq @w
@mc:    ldy ccol,x
        lda (mp),y
        sta ctl,x
        iny
        lda (mp),y
        sta cth,x
        inx
        cpx nc
        bne @mc
@w:     lda nd
        beq @k
        jsr direct
@k:     lda nc
        beq @t
        jsr load
@t:     bit has
        bpl @o
        jsr things
@o:     lda nc
        beq @next
        jsr out
@next:  lda sy
        clc
        adc #8
        sta sy
        inc strip
        lda strip
        cmp #19
        beq @end
        jmp @strip
@end:   rts
; three bytes of the list: a bit for each of the 20 columns
three:  lda (lp),y
        sta bits
        iny
        lda (lp),y
        sta bits+1
        iny
        lda (lp),y
        sta bits+2
        iny
        rts
.macro SPREAD name, list
.local next, skip
name:   sty tmp
        ldy #0                 ; twice the column
next:   lsr bits+2
        ror bits+1
        ror bits
        bcc skip
        tya
        sta list,x
        inx
skip:   iny
        iny
        cpy #40
        bne next
        ldy tmp
        rts
.endmacro
        SPREAD spread, dcol
        SPREAD spreadc, ccol
advance:
        tya
        clc
        adc lp
        sta lp
        bcc @r
        inc lp+1
@r:     rts

; the tile at entry dtl/dth: tp and its bank
.macro TILE lo, hi
        lda hi,x
        sta tp+1
        lda lo,x
        tay
        and #$f0
        sta tp
        tya
        and #$0f
        tay
        lda tilebanks,y
        cmp curbank
        beq :+
        BANKA
:
.endmacro
direct: ldx #0
@l:     stx idx
        TILE dtl, dth
        lda dcol,x
        lsr a
        tax
        stx XPOS
        lda sy
        sta YPOS
        ldy #0
.repeat 8
        lda (tp),y
        sta VWRITE
        iny
.endrepeat
        txa
        ora #$80
        sta XPOS
        lda sy
        sta YPOS
.repeat 8, r
        lda (tp),y
        sta VWRITE
.if r < 7
        iny
.endif
.endrepeat
        ldx idx
        inx
        cpx nd
        beq @r
        jmp @l
@r:     rts
load:   ldx #0
@l:     stx idx
        TILE ctl, cth
        lda ccol,x
        asl a
        asl a                   ; col x 2 x 4
        tax
        ldy #0
.repeat 8, r
        lda (tp),y
        sta BUF0+r,x
        iny
.endrepeat
.repeat 8, r
        lda (tp),y
        sta BUF1+r,x
.if r < 7
        iny
.endif
.endrepeat
        ldx idx
        inx
        cpx nc
        beq @r
        jmp @l
@r:     rts
out:    ldy #0
@l:     lda ccol,y
        asl a
        asl a
        tax
        lda ccol,y
        lsr a
        sta XPOS
        sta tmp
        lda sy
        sta YPOS
.repeat 8, r
        lda BUF0+r,x
        sta VWRITE
.endrepeat
        lda tmp
        ora #$80
        sta XPOS
        lda sy
        sta YPOS
.repeat 8, r
        lda BUF1+r,x
        sta VWRITE
.endrepeat
        iny
        cpy nc
        beq @r
        jmp @l
@r:     rts

; figures and lines of this row, in order; lp stands on them and is left behind them
things: lda lbank
        cmp curbank
        beq @s
        BANKA
@s:     ldy #0
        lda (lp),y
        bmi @fig
        bne @line
        iny
        jmp advance
@line:  jmp line
@fig:   sta fbank
        iny
        lda (lp),y
        sta dest
        iny
        lda (lp),y
        tax
        and #$1f
        sta ncols
        txa
        lsr a
        lsr a
        lsr a
        lsr a
        lsr a
        clc
        adc #1
        sta nrows
        iny
        lda (lp),y
        sta m
        iny
        lda (lp),y
        sta m+1
        iny
        lda (lp),y
        sta off                 ; the lines of a column: from the mask to plane 0 and on to plane 1
        iny
        jsr advance
        lda fbank
        and #$40
        beq @masked0
        lda fbank
        and #$1f
        jmp solid
@masked0:
        lda fbank
        and #$1f
        BANKA
        clc
        lda m
        adc off
        sta d0
        lda m+1
        adc #0
        sta d0+1
        clc
        lda d0
        adc off
        sta d1
        lda d0+1
        adc #0
        sta d1+1
        lda off                 ; from column to column: three times the lines
        asl a
        sta stride
        lda #0
        rol a
        sta stride+1
        lda stride
        clc
        adc off
        sta stride
        bcc @col
        inc stride+1
@col:   ldy nrows
        dey
        tya
        clc
        adc dest
        tax
@row:   lda BUF0,x
        and (m),y
        ora (d0),y
        sta BUF0,x
        lda BUF1,x
        and (m),y
        ora (d1),y
        sta BUF1,x
        dex
        dey
        bpl @row
        dec ncols
        bne @nx
        jmp things
@nx:
.repeat 3, k
        clc
        lda m+2*k
        adc stride
        sta m+2*k
        lda m+2*k+1
        adc stride+1
        sta m+2*k+1
.endrepeat
        lda dest
        clc
        adc #8
        sta dest
        jmp @col
solid:  BANKA
        clc
        lda m
        adc off
        sta d1
        lda m+1
        adc #0
        sta d1+1
        lda off
        asl a
        sta stride
        lda #0
        rol a
        sta stride+1
@col:   ldy nrows
        dey
        tya
        clc
        adc dest
        tax
@row:   lda (m),y
        sta BUF0,x
        lda (d1),y
        sta BUF1,x
        dex
        dey
        bpl @row
        dec ncols
        bne @more
        jmp things
@more:
        clc
        lda m
        adc stride
        sta m
        lda m+1
        adc stride+1
        sta m+1
        clc
        lda d1
        adc stride
        sta d1
        lda d1+1
        adc stride+1
        sta d1+1
        lda dest
        clc
        adc #8
        sta dest
        jmp @col
; a line. It goes down only, and keeps where it is from one row of cells to the next
line:   tax
        and #$1f
        sta gc
        txa
        ldx gc
        and #$20
        beq @on
        iny
        lda (lp),y
        sta LFL,x
        iny
        lda (lp),y
        sta LX,x
        iny
        lda (lp),y
        sta LBIT,x
        iny
        lda (lp),y
        sta LMAJ,x
        lsr a
        sta LERR,x
        iny
        lda (lp),y
        sta LMIN,x
        lda LMAJ,x
        clc
        adc #1
        sta LCNT,x
@on:    iny
        jsr advance
        lda LFL,x
        sta lf
        lda LMAJ,x
        sta major
        lda LMIN,x
        sta minor
        lda LCNT,x
        bne @go
        jmp things
@go:    sta count
        lda lf                  ; its shade: which planes get the point
        and #8
        beq @s0
        lda #$ff
@s0:    sta cm0
        lda lf
        and #16
        beq @s1
        lda #$ff
@s1:    sta cm1
        lda LBIT,x
        sta pbit
        lda LERR,x
        sta err
        lda LX,x
        tax
        lda lf
        lsr a
        lda pbit
        bcs flat
        jmp steep
.macro POINT
        lda nbit
        and BUF0,x
        ora on0
        sta BUF0,x
        lda nbit
        and BUF1,x
        ora on1
        sta BUF1,x
.endmacro
.macro MASKS
        tay
        eor #$ff
        sta nbit
        tya
        and cm0
        sta on0
        tya
        and cm1
        sta on1
.endmacro
; across more than down: a step aside at every point
flat:   MASKS
@pt:    POINT
        dec count
        bne @go2
        jmp ldone
@go2:   lda lf
        and #2
        bne @left
        lsr pbit
        bne @x
        ror pbit
        txa
        clc
        adc #8
        tax
        jmp @x
@left:  asl pbit
        bne @x
        rol pbit
        txa
        sec
        sbc #8
        tax
@x:     lda pbit
        MASKS
        lda err
        sec
        sbc minor
        bcs @n
        adc major
        sta err
        inx                     ; a line down
        txa
        and #7
        beq @down
        jmp @pt
@down:  txa                     ; past the eighth: the same column in the row below
        sec
        sbc #8
        tax
        jmp ldone
@n:     sta err
        jmp @pt
; down more than across
steep:  MASKS
@pt:    POINT
        dec count
        beq ldone
        inx
        txa
        and #7
        beq @last
        lda err
        sec
        sbc minor
        bcs @n
        adc major
        sta err
        jsr aside
        jmp @pt
@n:     sta err
        jmp @pt
@last:  txa
        sec
        sbc #8
        tax
        lda err
        sec
        sbc minor
        bcs @n2
        adc major
        sta err
        jsr aside
        jmp ldone
@n2:    sta err
ldone:  txa
        ldx gc
        sta LX,x
        lda pbit
        sta LBIT,x
        lda err
        sta LERR,x
        lda count
        sta LCNT,x
        jmp things
aside:  lda lf
        and #2
        bne @left
        lsr pbit
        bne @m
        ror pbit
        txa
        clc
        adc #8
        tax
        jmp @m
@left:  asl pbit
        bne @m
        rol pbit
        txa
        sec
        sbc #8
        tax
@m:     lda pbit
        MASKS
        rts

; ------------------------------------------------------------ the check number: every eighth line of the display's
; memory, the eight taking turns; a running byte turned at every step, then into four bytes
check:  lda #0
        sta LCDCON              ; reading goes along the line
        sta acc
        lda pic
        and #7
        sta gr
@row:   ldx #0
        jsr half
        ldx #$80
        jsr half
        lda gr
        clc
        adc #8
        sta gr
        cmp #152
        bcc @row
        clc
        lda ck
        adc acc
        sta ck
        clc
        lda ck+1
        adc ck
        sta ck+1
        clc
        lda ck+2
        adc ck+1
        sta ck+2
        clc
        lda ck+3
        adc ck+2
        sta ck+3
        rts
half:   stx XPOS
        lda gr
        sta YPOS
        lda acc
.repeat 20
        asl a
        adc #0
        clc
        adc VREAD
.endrepeat
        sta acc
        rts

; ------------------------------------------------------------ the whole show
now:    lda tick
        ldx tick+1
        cmp tick
        bne now
        rts
game:   lda #0
        sta pic
        sta pic+1
        sta start
        sta start+1
        lda #$ff
        sta sc
        lda #<TPICS
        sta np
        lda #>TPICS
        sta np+1
        lda #EVERYT
        sta every
        jsr run
        lda #0
        sta sc
        lda #<TFRAMES
        sta start
        lda #>TFRAMES
        sta start+1
@scene: ldx sc
        lda spics,x
        sta np
        lda #0
        sta np+1
        lda everys,x
        sta every
        jsr run
        jsr measure
        lda sc
        clc
        adc #1
        sta PMRK+4
        clc
        lda start
        adc #<SFRAMES
        sta start
        lda start+1
        adc #>SFRAMES
        sta start+1
        inc sc
        lda sc
        cmp #4
        bne @scene
        jmp result

; np pictures, one every "every" sixtieths from "start". What is late is drawn as soon as the one before is done
run:    lda #0
        sta i
        sta i+1
        sta worst
        sta worst+1
        lda start
        sta due
        lda start+1
        sta due+1
        lda #15
        sta winn
        jsr now
        sec
        sbc due
        txa
        sbc due+1
        bmi @pic
        jsr now
        sta due
        stx due+1
@pic:   jsr now                 ; wait: until now - due is not below nothing
        sec
        sbc due
        txa
        sbc due+1
        bmi @pic
        ldx sc
        inx
        stx PMRK+22
        jsr draw
        jsr now
        sta shown
        stx shown+1
        jsr check
        lda i
        ora i+1
        bne @later
        lda shown
        sta first
        sta win
        lda shown+1
        sta first+1
        sta win+1
        jmp @cont
@later: dec winn
        bne @cont
        lda #15                 ; how long the last fifteen took: the longest counts
        sta winn
        sec
        lda shown
        sbc win
        sta t
        lda shown+1
        sbc win+1
        sta t+1
        lda shown
        sta win
        lda shown+1
        sta win+1
        lda worst
        cmp t
        lda worst+1
        sbc t+1
        bcs @cont
        lda t
        sta worst
        lda t+1
        sta worst+1
@cont:  lda shown
        sta last
        lda shown+1
        sta last+1
        clc
        lda due
        adc every
        sta due
        bcc @d
        inc due+1
@d:     jsr now                 ; late: the next one as soon as this is done, never two in the place of one
        sec
        sbc due
        txa
        sbc due+1
        bmi @d0
        jsr now
        sta due
        stx due+1
@d0:    inc pic
        bne @e
        inc pic+1
@e:     inc i
        bne @f
        inc i+1
@f:     lda i
        cmp np
        lda i+1
        sbc np+1
        bcs @end
        jmp @pic
@end:   rts

; pictures a second x10 = 600 x (pictures - 1) / sixtieths between the first and the last; lowest = 900 / longest fifteen
measure:
        sec
        lda last
        sbc first
        sta cnt
        lda last+1
        sbc first+1
        sta cnt+1
        lda sc
        asl a
        adc sc
        tax
        lda fpsd,x
        sta t
        lda fpsd+1,x
        sta t+1
        lda fpsd+2,x
        sta t+2
        jsr divide
        lda sc
        asl a
        tax
        lda quot
        sta PMRK+10,x
        lda quot+1
        sta PMRK+11,x
        lda worst
        sta cnt
        lda worst+1
        sta cnt+1
        lda #<900
        sta t
        lda #>900
        sta t+1
        lda #0
        sta t+2
        jsr divide
        ldx sc
        lda quot
        sta PMRK+18,x
        rts
divide: lda #0                  ; quot = t (3 bytes) / cnt, by taking it away
        sta quot
        sta quot+1
@l:     sec
        lda t
        sbc cnt
        tax
        lda t+1
        sbc cnt+1
        tay
        lda t+2
        sbc #0
        bcc @r
        sta t+2
        sty t+1
        stx t
        inc quot
        bne @l
        inc quot+1
        jmp @l
@r:     rts

; ------------------------------------------------------------ the result page
result: lda #9
        sta PMRK+22
        ldx #3
@c:     lda ck,x
        sta PMRK+5,x
        dex
        bpl @c
@w:     jsr now
        sec
        sbc start
        txa
        sbc start+1
        bmi @w
        lda #<RESPIC
        sta pic
        lda #>RESPIC
        sta pic+1
        jsr draw
        lda #0
        sta LCDCON
        sta sc
        lda #ROWY0
        sta gy
@row:   lda sc
        asl a
        tax
        lda PMRK+10,x           ; pictures a second x10: three digits, the point is in the backdrop
        sta t
        lda PMRK+11,x
        sta t+1
        lda #0
        sta gs
        ldx #100
        jsr digit
        ldx #FPSX
        jsr lead
        ldx #10
        jsr digit
        ldx #FPSX+6
        jsr put
        lda t
        ldx #FPSX+18
        jsr put
        ldx sc
        lda PMRK+18,x
        sta t
        lda #0
        sta t+1
        ldx #10
        jsr digit
        ldx #LOWX
        jsr lead
        lda t
        ldx #LOWX+6
        jsr put
        lda gy
        clc
        adc #ROWSTEP
        sta gy
        inc sc
        lda sc
        cmp #4
        bne @row
        lda #CHECKY             ; the check number, eight hexadecimal digits
        sta gy
        lda #CHECKX
        sta gx
        lda #0
        sta sc
@hex:   ldx sc
        lda ck,x
        pha
        lsr a
        lsr a
        lsr a
        lsr a
        jsr next
        pla
        and #15
        jsr next
        inc sc
        lda sc
        cmp #4
        bne @hex
        lda #SAYY
        sta gy
        ldx #3
@cmp:   lda ck,x
        cmp expect,x
        bne @no
        dex
        bpl @cmp
        lda #SAYX0
        sta gx
        ldx #0
@s0:    stx sc
        lda say0,x
        cmp #255
        beq @done
        jsr next
        ldx sc
        inx
        bne @s0
@no:    lda #SAYX1
        sta gx
        ldx #0
@s1:    stx sc
        lda say1,x
        cmp #255
        beq @done
        jsr next
        ldx sc
        inx
        bne @s1
@done:  lda #9
        sta PMRK+4
        jmp *
; digit: t divided by x; A = how often, t = the rest
digit:  stx cnt
        ldx #0
@l:     lda t
        sec
        sbc cnt
        tay
        lda t+1
        sbc #0
        bcc @r
        sta t+1
        sty t
        inx
        bne @l
@r:     txa
        rts
lead:   cmp #0                  ; no nought in front
        bne put
        rts
next:   jsr glyph               ; the letter A at gx, then six points on
        lda gx
        clc
        adc #6
        sta gx
        rts
put:    stx gx
; letter A at gx, gy, in the lightest shade, over what is there
glyph:  sta tmp
        asl a
        asl a
        asl a
        sec
        sbc tmp                 ; x 7
        sta gc
        lda tmp                 ; above 36 letters the table passes 256
        ldx #0
        cmp #37
        bcc @lo
        ldx #1
@lo:    stx gs
        lda #0
        sta gr
@row:   ldx gc
        lda gs
        bne @hi
        lda font,x
        jmp @got
@hi:    lda font+256,x
@got:   sta gw
        lda #0
        sta gw+1
        lda gx
        and #7
        tax
        beq @w
@sh:    lsr gw
        ror gw+1
        dex
        bne @sh
@w:     lda gx
        lsr a
        lsr a
        lsr a
        sta gcol
        lda gw
        jsr clear
        inc gcol
        lda gw+1
        jsr clear
        inc gc
        inc gr
        lda gr
        cmp #7
        bne @row
        rts
; shade 0: take the letter's points out of both planes
clear:  cmp #0
        bne @do
        rts
@do:    
        eor #$ff
        sta t+3
        lda gcol
        jsr plane
        lda gcol
        ora #$80
plane:  tax
        stx XPOS
        lda gy
        clc
        adc gr
        sta YPOS
        lda VREAD
        and t+3
        stx XPOS
        tax
        lda gy
        clc
        adc gr
        sta YPOS
        stx VWRITE
@r:     rts

.include "tables.inc"
