; game.s : PurMark for the Watara Supervision (65C02, 160 by 160 points, four shades).
; The console puts every picture together itself in memory: it copies the backdrop, sets the figures and draws the
; lines, makes the check number from the finished picture and has it copied to the display. build.py makes the lists
; (and consts.inc, tables.inc). Everything at C000 to FFFF is in the last 16 KB; the rest is paged to 8000 (MAGNUM).
.setcpu "65C02"
.include "consts.inc"

BUF   = $0200          ; 160 lines of 40 bytes
REC   = $1B00          ; the list of one picture
RECLEN= $0400
PMRK  = $1F80          ; "PMRK",1, how far, check, pictures a second x10, lowest: what a test reads

LINKX = $2021
LINKD = $2022
BANKR = $2026

.zeropage
tick:   .res 2         ; refreshes since the start
ready:  .res 1
due:    .res 2         ; show the picture at this refresh
shown:  .res 2         ; when it was shown
sndn:   .res 1         ; refreshes to the next piece of sound
sndi:   .res 2         ; which piece
p:      .res 2         ; the list
s:      .res 2         ; where from
q:      .res 2         ; where to
m:      .res 2         ; mask
d:      .res 2         ; ink
cols:   .res 1
rows:   .res 1
stride: .res 1
typ:    .res 1
bandn:  .res 1
ent:    .res 2
ck:     .res 4
acc:    .res 1
pic:    .res 2         ; number of the picture in the whole show
sc:     .res 1
i:      .res 2         ; picture within the scene
np:     .res 2
start:  .res 2         ; refresh at which this scene begins
first:  .res 2
last:   .res 2
win:    .res 2         ; when the last fifteen began
winn:   .res 1
worst:  .res 2
x0:     .res 1
y0:     .res 1
major:  .res 1
minor:  .res 1
err:    .res 1
flags:  .res 1
color:  .res 1
cnt:    .res 2
tmp:    .res 9
dg:     .res 1
every:  .res 1
skip:   .res 1
curb:   .res 1
maprow: .res 24
cb:     .res 4
msk:    .res 2
tn:     .res 1
qr:     .res 16
t:      .res 4
quot:   .res 2

.code
reset:  sei
        cld
        ldx #$ff
        txs
        lda #9
        sta BANKR
        stz LINKD
        stz LINKX
        ; clear memory
        stz $00
        stz $01
        ldy #2
        ldx #0
        lda #0
@z:     sta $00,y
        iny
        bne @z
@zp:    sta $0100,x
        inx
        bne @zp
        lda #2
        sta $01
        lda #0
        tay
@ram:   sta ($00),y
        iny
        bne @ram
        inc $01
        ldx $01
        cpx #$20
        bne @ram
        stz $01
        lda #160
        sta $2000
        sta $2001
        stz $2002
        stz $2003
        ldx #3
@pm:    lda pmrk,x
        sta PMRK,x
        dex
        bpl @pm
        lda #1
        sta PMRK+4
        sta sndn
        lda #9
        sta BANKR
        jsr game
done:   bra done
pmrk:   .byte "PMRK"

; ------------------------------------------------------------ once a refresh: show the picture, carry the sound on
nmi:    pha
        phx
        phy
        inc tick
        bne @a
        inc tick+1
@a:     lda ready
        beq @snd
        lda tick
        cmp due
        lda tick+1
        sbc due+1
        bmi @snd
        jsr blit
        lda tick
        sta shown
        lda tick+1
        sta shown+1
        stz ready
@snd:   dec sndn
        bne @out
        lda #SNDEVERY
        sta sndn
        jsr sound
@out:   ply
        plx
        pla
irq:    rti

; 160 lines, 40 bytes apart in memory, 48 in the display's: the console's own copying does it
blit:   ldx #0
@l:     lda rowl,x
        sta $2008
        lda rowh,x
        sta $2009
        lda vrowl,x
        sta $200a
        lda vrowh,x
        sta $200b
        lda #3
        sta $200c
        lda #$80
        sta $200d
        inx
        cpx #160
        bne @l
        rts

; the recording, four bits a sample, 3906 a second, read by the sound hardware from the first 128 KB
sound:  lda sndi+1
        bne @end
        ldx sndi
        cpx #SNDN
        bcs @end
        lda sndlo,x
        sta $2018
        lda sndhi,x
        sta $2019
        lda #SNDSIZE
        sta $201a
        lda sndctl,x
        sta $201b
        lda #$80
        sta $201c
        inc sndi
        rts
@end:   stz $201c
        rts

; ------------------------------------------------------------ paging: A = bank of 16 KB
bank:   pha
        lsr a
        sta LINKX
        pla
        and #1
        beq @e
        lda #$20
@e:     ora #9
        sta BANKR
        rts

; ------------------------------------------------------------ one picture: compose it in memory
; pic = which. The list: how many bands, for each (lines, bank, address), then the figures and lines, then $FF
fetch:  clc                    ; t = 3 x pic
        lda pic
        asl a
        sta t
        lda pic+1
        rol a
        sta t+1
        clc
        lda t
        adc pic
        sta t
        lda t+1
        adc pic+1
        sta t+1
        clc
        lda t
        adc #<pictab
        sta s
        lda t+1
        adc #>pictab
        sta s+1
        ldy #1
        lda (s),y
        sta p
        iny
        lda (s),y
        sta p+1
        lda (s)
        jsr bank
        ; the length, then the list itself, into memory
        lda (p)
        sta cnt
        ldy #1
        lda (p),y
        sta cnt+1
        clc
        lda p
        adc #2
        sta s
        lda p+1
        adc #0
        sta s+1
        stz q
        lda #>REC
        sta q+1
        ldx cnt+1
        ldy #0
        cpx #0
        beq @rest
@pg:    lda (s),y
        sta (q),y
        iny
        bne @pg
        inc s+1
        inc q+1
        dex
        bne @pg
@rest:  cpy cnt
        beq @done
        lda (s),y
        sta (q),y
        iny
        bra @rest
@done:  stz p
        lda #>REC
        sta p+1
        rts

next:   lda (p)                ; A = next byte of the list
        inc p
        bne @r
        inc p+1
@r:     rts

compose:
        jsr fetch
        jsr next
        sta bandn
        stz q
        lda #>BUF
        sta q+1
@band:  jsr next               ; rows of pieces, where the screen starts (bytes), the map, which pieces to set anew
        sta rows
        jsr next
        sta skip
        jsr next
        sta stride
        jsr next
        sta m
        jsr next
        sta m+1
        jsr copyrows
        dec bandn
        bne @band
@item:  jsr next
        cmp #$ff
        beq @end
        sta typ
        bit #$80
        beq @fig
        and #3
        tax
        lda shade,x
        sta color
        jsr line
        bra @item
@fig:   jsr figure
        bra @item
@end:   rts

; rows of pieces of 16 by 8 points. A map line has 12; the screen takes 10 whole ones, or 11 with a part at each
; side. Only the pieces where the last picture differs from the backdrop are set anew: two bytes a row say which.
; qr: where each of a piece's eight lines goes, set back by 4 bytes a line, so that one index serves all
copyrows:
@row:   jsr next
        sta msk
        jsr next
        sta msk+1
        ora msk
        bne @some
        jmp @next
@some:  lda stride
        jsr bank
        ldy #23
@map:   lda (m),y
        sta maprow,y
        dey
        bpl @map
        lda #$ff
        sta curb
        sec
        lda q
        sbc skip
        sta qr
        lda q+1
        sbc #0
        sta qr+1
        ldx #0
@qr:    clc
        lda qr,x
        adc #36
        sta qr+2,x
        lda qr+1,x
        adc #0
        sta qr+3,x
        inx
        inx
        cpx #14
        bne @qr
        stz t                  ; map column
@col:   lsr msk+1
        ror msk
        bcc @no
        lda t
        asl a
        asl a
        cmp skip               ; does it begin left of the screen?
        bcc @part
        sec
        sbc skip
        cmp #37                ; or end right of it?
        bcs @part
        jsr whole
        bra @no
@part:  jsr part
@no:    inc t
        lda msk
        ora msk+1
        bne @col
@next:  clc                    ; eight lines down, a map line on
        lda q
        adc #<320
        sta q
        lda q+1
        adc #>320
        sta q+1
        clc
        lda m
        adc #24
        sta m
        bcc @n
        inc m+1
@n:     dec rows
        beq @r
        jmp @row
@r:     rts

; the piece in map column t: s = its address less 4 x t, its bank paged in; Y = 4 x t
piece:  lda t
        asl a
        tax
        lda maprow,x
        and #31
        cmp curb
        beq @same
        sta curb
        jsr bank
@same:  lda t
        asl a
        asl a
        sta t+2
        sec
        lda maprow,x
        and #$e0
        sbc t+2
        sta s
        lda maprow+1,x
        sbc #0
        sta s+1
        ldy t+2
        rts
whole:  jsr piece
.repeat 8, r
.repeat 4
        lda (s),y
        sta (qr+2*r),y
        iny
.endrepeat
.endrepeat
        rts
; a piece that reaches over the edge: only the bytes that lie on the screen, those from skip to skip+39
part:   jsr piece              ; Y = 4 x t: the place of its left byte in the backdrop's line
        sty t+3
        stz cnt                ; which of its four columns
@col:   lda cnt
        clc
        adc t+3
        sec
        sbc skip               ; its place on the screen
        cmp #40
        bcs @no
        lda cnt
        clc
        adc t+3
        tay
.repeat 8, r
        lda (s),y
        sta (qr+2*r),y
.if r < 7
        iny
        iny
        iny
        iny
.endif
.endrepeat
@no:    inc cnt
        lda cnt
        cmp #4
        bne @col
        rts

; a figure. typ: its bank, +$40 it covers all, +$20 only a part of it is on the screen
figure: lda typ
        and #$1f
        jsr bank
        lda typ
        bit #$20
        bne @part
        jsr next               ; where the figure lies: width, height, its ink, then the mask
        sta s
        jsr next
        sta s+1
        jsr next
        sta q
        jsr next
        sta q+1
        ldy #0
        lda (s),y
        sta cols
        sta stride
        iny
        lda (s),y
        sta rows
        iny
        lda (s),y
        sta d
        iny
        lda (s),y
        sta d+1
        clc
        lda s
        adc #4
        sta m
        lda s+1
        adc #0
        sta m+1
        bra @go
@part:  ldy #0
@rd:    lda (p),y              ; mask, ink, place, width, height, step: nine bytes
        sta tmp,y
        iny
        cpy #9
        bne @rd
        clc
        lda p
        adc #9
        sta p
        bcc @n
        inc p+1
@n:     lda tmp+0
        sta m
        lda tmp+1
        sta m+1
        lda tmp+2
        sta d
        lda tmp+3
        sta d+1
        lda tmp+4
        sta q
        lda tmp+5
        sta q+1
        lda tmp+6
        sta cols
        lda tmp+7
        sta rows
        lda tmp+8
        sta stride
@go:    lda #41
        sec
        sbc cols
        asl a
        tax
        lda typ
        bit #$40
        bne solidf
        lda mtab,x             ; (JMP (table,X) is wrong in one emulator, so by hand)
        sta ent
        lda mtab+1,x
        sta ent+1
        jmp (ent)
mback:  clc
        lda m
        adc stride
        sta m
        bcc @m1
        inc m+1
        clc
@m1:    lda d
        adc stride
        sta d
        bcc @m2
        inc d+1
        clc
@m2:    lda q
        adc #40
        sta q
        bcc @m3
        inc q+1
@m3:    dec rows
        beq @r
        jmp (ent)
@r:     rts
solidf: lda stab,x
        sta ent
        lda stab+1,x
        sta ent+1
        jmp (ent)
sback:  clc
        lda d
        adc stride
        sta d
        bcc @s1
        inc d+1
        clc
@s1:    lda q
        adc #40
        sta q
        bcc @s2
        inc q+1
@s2:    dec rows
        beq @r2
        jmp (ent)
@r2:    rts

; the two inner loops written out: entry k sets the columns k-1 down to 0
.macro MCOL n
.ident(.sprintf("m%d", n)):
        ldy #n
        lda (q),y
        and (m),y
        ora (d),y
        sta (q),y
.endmacro
.macro SCOL n
.ident(.sprintf("s%d", n)):
        ldy #n
        lda (d),y
        sta (q),y
.endmacro
.repeat 41, k
        MCOL 40-k
.endrepeat
m_end:  jmp mback
.repeat 41, k
        SCOL 40-k
.endrepeat
s_end:  jmp sback
; table index 2*(41-cols): 0 sets 41 columns, 80 sets one
mtab:
.repeat 41, k
        .word .ident(.sprintf("m%d", 40-k))
.endrepeat
        .word m_end
stab:
.repeat 41, k
        .word .ident(.sprintf("s%d", 40-k))
.endrepeat
        .word s_end

; a line: x, y, the longer way, the shorter way, direction (1: it runs more across, 2: to the left, 4: up)
line:   jsr next
        sta x0
        jsr next
        sta y0
        jsr next
        sta major
        jsr next
        sta minor
        jsr next
        sta flags
        lda minor
        bne @slant
        lda flags
        bit #1
        bne @slant
        jmp upright
@slant: ; s: the byte, x: the place in it, t: a line down or up (16 bits), cb: the colour at each place
        ldx #3
@cb:    lda color
        and only,x
        sta cb,x
        dex
        bpl @cb
        ldy y0
        lda x0
        lsr a
        lsr a
        clc
        adc rowl,y
        sta s
        lda rowh,y
        adc #0
        sta s+1
        lda #40
        sta t
        stz t+1
        lda flags
        bit #4
        beq @d
        lda #<-40
        sta t
        lda #>-40
        sta t+1
@d:     lda x0
        and #3
        tax
        lda major
        lsr a
        sta err
        ldy major
        iny                    ; y: points left
        lda flags
        bit #1
        beq steep
flat:   lda (s)
        and keep,x
        ora cb,x
        sta (s)
        dey
        beq ldone
        jsr stepx
        lda err
        sec
        sbc minor
        bcs @n
        adc major
        sta err
        jsr stepy
        bra flat
@n:     sta err
        bra flat
steep:  lda (s)
        and keep,x
        ora cb,x
        sta (s)
        dey
        beq ldone
        jsr stepy
        lda err
        sec
        sbc minor
        bcs @n
        adc major
        sta err
        jsr stepx
        bra steep
@n:     sta err
        bra steep
ldone:  rts
stepx:  lda flags
        bit #2
        bne @left
        inx
        cpx #4
        bcc @r
        ldx #0
        inc s
        bne @r
        inc s+1
@r:     rts
@left:  dex
        bpl @r
        ldx #3
        lda s
        bne @l
        dec s+1
@l:     dec s
        rts
stepy:  clc
        lda s
        adc t
        sta s
        lda s+1
        adc t+1
        sta s+1
        rts

; straight down (or up): one place in each line, 40 bytes apart
upright:
        lda flags
        bit #4
        beq @down
        lda y0                 ; upwards: from the other end
        sec
        sbc major
        sta y0
@down:  ldy y0
        lda x0
        lsr a
        lsr a
        clc
        adc rowl,y
        sta s
        lda rowh,y
        adc #0
        sta s+1
        lda x0
        and #3
        tax
        lda color
        and only,x
        sta acc
        lda keep,x
        sta t
        ldx major
        inx
@l:     lda (s)
        and t
        ora acc
        sta (s)
        clc
        lda s
        adc #40
        sta s
        bcc @n
        inc s+1
@n:     dex
        bne @l
        rts
shade:  .byte $00,$55,$aa,$ff
keep:   .byte $fc,$f3,$cf,$3f
only:   .byte $03,$0c,$30,$c0

; ------------------------------------------------------------ the check number: every other line of the finished
; picture (the halves take turns), a running byte turned after every 8, then into four bytes
check:  lda pic
        and #7
        tax
        lda rowl,x
        sta s
        lda rowh,x
        sta s+1
        stz acc
        ldx #20
@row:   lda acc
        ldy #0
.repeat 5
.repeat 8
        clc
        adc (s),y
        iny
.endrepeat
        cmp #$80
        rol a
.endrepeat
        sta acc
        clc
        lda s
        adc #<320
        sta s
        lda s+1
        adc #>320
        sta s+1
@a:     dex
        beq @sum
        jmp @row
@sum:   clc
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

; show what has been composed, at refresh "due", and wait until it is on the screen
present:
        lda #1
        sta ready
@w:     lda ready
        bne @w
        rts
now:    lda tick
        ldx tick+1
        cpx tick+1
        bne now
        rts

; ------------------------------------------------------------ the whole show
game:   stz pic
        stz pic+1
        stz start
        stz start+1
        lda #$ff               ; the title: no scene
        sta sc
        lda #<TPICS
        sta np
        lda #>TPICS
        sta np+1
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
        stz np+1
        jsr run
        jsr measure
        lda sc
        inc a
        sta PMRK+5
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

; np pictures, one every EVERY refreshes from "start". What is late is shown as soon as it is ready
run:    ldx sc
        bpl @sc
        lda #4
        bra @ev
@sc:    lda everys,x
@ev:    sta every
        stz i
        stz i+1
        lda start
        sta due
        lda start+1
        sta due+1
        lda #15
        sta winn
        stz worst
        stz worst+1
@pic:   jsr compose
        jsr check
        jsr present
        lda i
        ora i+1
        bne @later
        lda shown
        sta first
        sta win
        lda shown+1
        sta first+1
        sta win+1
        bra @cont
@later: dec winn
        bne @cont
        lda #15                ; how long the last fifteen took: the longest counts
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
@d:     inc pic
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

; pictures a second x10 = 600 x (pictures - 1) / refreshes between the first and the last; lowest = 900 / longest fifteen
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
        lda quot+1
        sta PMRK+10,x
        lda quot
        sta PMRK+11,x
        lda worst
        sta cnt
        lda worst+1
        sta cnt+1
        lda #<900
        sta t
        lda #>900
        sta t+1
        stz t+2
        jsr divide
        ldx sc
        lda quot
        sta PMRK+18,x
        rts
divide: stz quot               ; quot = t (3 bytes) / cnt, by taking it away
        stz quot+1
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
        bra @l
@r:     rts

; ------------------------------------------------------------ the result page
result: ldx #3
@c:     lda ck,x
        sta PMRK+6,x
        dex
        bpl @c
        lda #<RESPIC
        sta pic
        lda #>RESPIC
        sta pic+1
        jsr compose
        stz sc
@row:   ldx sc
        lda sc
        asl a
        tax
        lda PMRK+10,x          ; pictures a second x10: three digits, the point is in the backdrop
        sta t+1
        lda PMRK+11,x
        sta t
        ldx #100
        jsr digit
        ldy #0
        jsr place
        ldx #10
        jsr digit
        ldy #1
        jsr place
        lda t
        ldy #2
        jsr place
        ldx sc
        lda PMRK+18,x
        sta t
        stz t+1
        ldx #10
        jsr digit
        ldy #3
        jsr place
        lda t
        ldy #4
        jsr place
        inc sc
        lda sc
        cmp #4
        bne @row
        stz sc                 ; the check number, eight hexadecimal digits
@hex:   lda sc
        lsr a
        tax
        lda ck,x
        pha
        lda sc
        lsr a                  ; odd: the lower half
        pla
        bcs @low
        lsr a
        lsr a
        lsr a
        lsr a
@low:   and #15
        sta dg
        lda sc
        clc
        adc #20
        jsr entry
        inc sc
        lda sc
        cmp #8
        bne @hex
        ldx #3                 ; as it should be?
@cmp:   lda ck,x
        cmp expect,x
        bne @no
        dex
        bpl @cmp
        ldx #0
        bra @say
@no:    ldx #5
@say:   ldy #0
@cp:    lda say,x
        sta REC,y
        inx
        iny
        cpy #5
        bne @cp
        jsr one
        lda start
        sta due
        lda start+1
        sta due+1
        jsr present
        lda #9
        sta PMRK+5
        rts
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
; A = digit, Y = which of the five places in row sc
place:  sta dg
        sty acc
        lda sc
        asl a
        asl a
        clc
        adc sc
        adc acc
; A = place number: its entry for the digit dg (16 entries of 5 bytes to a place)
entry:  stz s+1
        sta s
.repeat 4
        asl s
        rol s+1
.endrepeat
        lda s
        ora dg
        sta s
        sta t+2                ; x5
        lda s+1
        sta t+3
        asl s
        rol s+1
        asl s
        rol s+1
        clc
        lda s
        adc t+2
        sta s
        lda s+1
        adc t+3
        sta s+1
        clc
        lda s
        adc #<digits
        sta s
        lda s+1
        adc #>digits
        sta s+1
        ldy #4
@c:     lda (s),y
        sta REC,y
        dey
        bpl @c
one:    lda REC                ; draw the one figure whose entry is at REC
        sta typ
        lda #<(REC+1)
        sta p
        lda #>(REC+1)
        sta p+1
        jmp figure

.include "tables.inc"

.segment "VECTORS"
        .word nmi, reset, irq
