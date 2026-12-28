; gpu.s: the graphics processor's program, after the one of version 2: the same triangle filler (shaded, with a depth buffer), now with matrices in 4.12,
; a color for each corner of each triangle, and see-through pieces (added to the picture, or every other pixel). It takes a list of jobs from main memory:
;  1 mesh: corners, triangles, address of corners (x y z 0, 16 bit), address of triangles (8 bytes), 16 longs:
;          9 matrix values (4.12), 3 place, projection (points of one step at depth 1, x 8192), how (bit 0: both sides, byte 1: see-through), nearer by, color instead
;  2 things given by their places in the world (lines, rounds, diamonds, flames, instances of a mesh), ended by 0     3 the eye
;  6 go on at another address          4 screen: address of the picture that is drawn        5 blitter: n, then n times register offset and value       0 end
; Added pieces must have the blitter's depth stepping off (GOURZ): its one adder cannot do both, which gives black or noise.
.org 0xF03000
X_LIST = 0xF03FF8
X_DONE = 0xF03FFC
VBUF = 0xF03DA0           ; up to 74 corners, two longs each. The code has to end below (jrisc.py's X_END)
SV = 0xF03DF0             ; the corners and triangles of a round or a line (9 corners at most, so these lie behind them)
SF = 0xF03E40
bl = r14
ix = r15
lp = r31
lr = r30
main:
 movei #0xF02200,bl
 movei #0xF0211C,r0
 moveq #1,r1
 store r1,(r0)            ; divide with 16 bits behind the point
wait:
 movei #X_LIST,r0
w1:
 load (r0),lp
 cmpq #0,lp
 jr eq,w1
 nop
next:
 load (lp),r0
 addqt #4,lp
 cmpq #2,r0
 movei #prim,r1
 jump eq,(r1)
 cmpq #3,r0
 movei #camera,r1
 jump eq,(r1)
 cmpq #1,r0
 movei #mesh,r1
 jump eq,(r1)
 cmpq #5,r0
 movei #regs,r1
 jump eq,(r1)
 cmpq #6,r0
 movei #goto,r1
 jump eq,(r1)
 cmpq #4,r0
 movei #finish,r1
 jump ne,(r1)
 nop
 load (lp),r0             ; job 4
 addqt #4,lp
 movei #SCREEN,r1
 store r0,(r1)
 movei #next,r1
 jump (r1)
 nop
finish:
 load (bl+0x38),r2        ; the last blit has to be over
 shrq #1,r2
 jr cc,finish
 nop
 movei #X_LIST,r0
 moveq #0,r1
 store r1,(r0)
 movei #X_DONE,r0
 load (r0),r1
 addqt #1,r1
 store r1,(r0)
 movei #wait,r1
 jump (r1)
 nop
goto:                     ; job 6
 load (lp),lp
 movei #next,r1
 jump (r1)
 nop
.align
SCREEN:
 .long 0
.align
MATRIX:
 .long 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
.align
CAM:
 .long 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
.align
SHARED:
 .long 0,0,0,0,0,0,0,0,0
.align
IDENT:
 .long 4096,0,0,0,4096,0,0,0,4096,0,0,0,0,0,0,0
; ------------------------------------------------------------- job 5
regs:
 load (lp),r5
 addqt #4,lp
rnext:
 load (lp),r3
 addqt #4,lp
 load (lp),r4
 addqt #4,lp
 add bl,r3
rw:
 load (bl+0x38),r2
 shrq #1,r2
 jr cc,rw
 nop
 store r4,(r3)
 subq #1,r5
 movei #rnext,r1
 jump ne,(r1)
 nop
 movei #next,r1
 jump (r1)
 nop


; ------------------------------------------------------------- job 3: the eye. matrix (9), place (3), projection, twice the zoom
camera:
 movei #CAM,r1
 moveq #15,r2
camc:
 load (lp),r3
 addqt #4,lp
 subq #1,r2
 store r3,(r1)
 jr ne,camc
 addqt #4,r1
 movei #next,r1
 jump (r1)
 nop
; ------------------------------------------------------------- job 2: things given by their places in the world, one after another; 0 ends.
; first long: kind << 28 | (nearer by + 512) << 16 | how.   1 line  2 round  3 diamond  4 flame  5 matrix for the things that follow  6 a thing  7 a thing with a matrix of its own
prim:
 load (lp),r15
 addqt #4,lp
 moveq #0,r0
 cmp r0,r15
 movei #next,r1
 jump eq,(r1)
 nop
 movei #prim,r1
 moveta r1,r16            ; where the mesh goes on afterwards
 move r15,r21
 shrq #28,r21
 cmpq #5,r21
 movei #p_shared,r1
 jump eq,(r1)
 nop
; how to draw it: into the plain matrix and into the things' own one
 movei #512,r2
 move r15,r1
 shlq #4,r1
 shrq #20,r1
 sub r2,r1                ; nearer by
 move r15,r3
 shlq #16,r3
 shrq #16,r3              ; how
 movei #CAM+48,r2
 load (r2),r4             ; projection
 movei #IDENT+48,r5
 movei #MATRIX+48,r6
 store r4,(r5)
 store r4,(r6)
 addqt #4,r5
 addqt #4,r6
 store r3,(r5)
 store r3,(r6)
 addqt #4,r5
 addqt #4,r6
 store r1,(r5)
 store r1,(r6)
 load (lp),r16
 addqt #4,lp
 load (lp),r17
 addqt #4,lp
 load (lp),r18
 addqt #4,lp
 movei #seen,r1
 move pc,lr
 addqt #6,lr
 jump (r1)
 nop
 cmpq #6,r21
 movei #p_thing,r1
 jump pl,(r1)             ; 6 and 7
 nop
 movei #SV,r13
 cmpq #1,r21
 movei #p_line,r1
 jump eq,(r1)
 load (lp),r2             ; round, diamond, flame: w << 16 | h
 addqt #4,lp
 load (lp),r3             ; colors, or the two triangles
 addqt #4,lp
 move r2,r4
 shrq #16,r4              ; w
 move r2,r5
 shlq #16,r5
 shrq #16,r5              ; h
 movei #220,r6
 cmpq #2,r21
 movei #p_small,r1
 jump ne,(r1)
 nop
 load (lp),r7             ; a round may lie further away
 addqt #4,lp
 cmp r6,r24
 movei #prim,r1
 jump mi,(r1)
 add r7,r24
 cmpq #0,r4
 jump eq,(r1)
 nop
 movei #CAM+56,r7
 load (r7),r7
 movei #p_emit,r1
 moveq #9,r8
 jump (r1)
 nop
p_small:
 cmp r6,r24
 movei #prim,r1
 jump mi,(r1)
 nop
 movei #CAM+56,r1
 load (r1),r7
 movei #52,r1
 add r1,r7
 cmpq #4,r21
 movei #p_emit,r1
 jump eq,(r1)
 moveq #4,r8
 movei #CAM+52,r9         ; a diamond is never smaller than a line
 load (r9),r9
 move r24,r10
 div r9,r10
 shrq #16,r10
 addqt #1,r10
 cmp r10,r4
 jr pl,dm1
 nop
 move r10,r4
dm1:
 cmp r10,r5
 jr pl,dm2
 nop
 move r10,r5
dm2:
 movei #CAM+56,r1
 load (r1),r7
 addqt #32,r7
 addqt #4,r7
; corners round a middle: r7 the table (x << 16 | y in 64ths of w and h), r8 how many
p_emit:
 movei #pem,r1
pem:
 load (r7),r9
 addqt #4,r7
 move r9,r10
 sharq #16,r10
 imult r4,r10
 sharq #6,r10
 add r22,r10
 imult r5,r9
 sharq #6,r9
 add r23,r9
 shlq #16,r10
 shlq #16,r9
 shrq #16,r9
 or r9,r10
 store r10,(r13)
 addqt #4,r13
 move r24,r10
 shlq #16,r10
 store r10,(r13)
 subq #1,r8
 jump ne,(r1)
 addqt #4,r13
 cmpq #2,r21
 movei #p_fan,r1
 jump eq,(r1)
 cmpq #3,r21
 movei #quadc,r1
 move r3,r4
 jump eq,(r1)
 move r3,r5
 moveta r3,r5             ; flame: its two triangles stand ready in main memory
 moveq #2,r1
 moveta r1,r4
 moveq #4,r20
p_draw:
 movei #SV,r12
 movei #IDENT,ix
 movei #xform,r1
 jump (r1)
 nop
; eight triangles (0, i, i+1). r3 mid << 16 | rim
p_fan:
 movei #SF,r13
 move r3,r4
 shrq #16,r4              ; mid
 move r3,r5
 shlq #24,r5
 shrq #24,r5              ; rim brightness
 move r4,r6
 shlq #24,r6
 shrq #24,r6              ; mid brightness
 move r4,r7
 shrq #8,r7
 shlq #24,r7
 move r5,r8
 shlq #16,r8
 or r8,r7
 shlq #8,r5
 or r5,r7                 ; second long, the same for all
 movei #0x00010200,r8
 or r6,r8
 movei #0x00010100,r9
 moveq #7,r10
 movei #rfan,r1
rfan:
 store r8,(r13)
 addqt #4,r13
 store r7,(r13)
 addqt #4,r13
 subq #1,r10
 jump ne,(r1)
 add r9,r8
 movei #0x00080100,r8
 or r6,r8
 store r8,(r13)
 addqt #4,r13
 store r7,(r13)
 movei #SF,r1
 moveta r1,r5
 moveq #8,r1
 moveta r1,r4
 movei #p_draw,r1
 jump (r1)
 moveq #9,r20
; 1 line: from, to (world), half widths ra << 16 | rb, colors c0 << 16 | c1
p_line:
 moveta r22,r18
 moveta r23,r19
 moveta r24,r20
 load (lp),r16
 addqt #4,lp
 load (lp),r17
 addqt #4,lp
 load (lp),r18
 addqt #4,lp
 movei #seen,r1
 move pc,lr
 addqt #6,lr
 jump (r1)
 nop
 load (lp),r2             ; widths
 addqt #4,lp
 load (lp),r3             ; colors
 addqt #4,lp
 movefa r18,r16
 movefa r19,r17
 movefa r20,r18           ; first end r16..r18, second r22..r24
 movei #prim,r1
 movei #250,r4
 cmp r4,r18
 jump mi,(r1)
 cmp r4,r24
 jump mi,(r1)
 move r22,r8
 sub r16,r8               ; dx
 move r23,r9
 sub r17,r9               ; dy
 move r8,r5
 abs r5
 move r9,r6
 abs r6
 move r5,r7
 cmp r6,r5                ; |dx| - |dy|
 jr mi,ln1
 nop
 shrq #1,r6               ; long side + half the short one
 jr t,ln2
 add r6,r7
ln1:
 shrq #1,r7
 add r6,r7
ln2:
 cmpq #0,r7
 jump eq,(r1)
 move r9,r4
 abs r4
 div r7,r4                ; the quotient has 16 bits behind the point
 shrq #8,r4               ; |nx| = |dy| * 256 / length
 move r8,r5
 abs r5
 div r7,r5
 shrq #8,r5
 btst #31,r9
 jr ne,ln3                ; dy < 0: nx is positive
 nop
 neg r4
ln3:
 btst #31,r8
 jr eq,ln4
 nop
 neg r5                   ; ny has the sign of dx
ln4:
 movei #CAM+52,r1
 load (r1),r1
 move r2,r10
 shrq #16,r10             ; ra
 move r18,r11
 div r1,r11
 shrq #16,r11
 addqt #1,r11
 cmp r11,r10
 jr pl,ln5
 nop
 move r11,r10
ln5:
 shlq #16,r2
 shrq #16,r2              ; rb
 move r24,r11
 div r1,r11
 shrq #16,r11
 addqt #1,r11
 cmp r11,r2
 jr pl,ln6
 nop
 move r11,r2
ln6:
 move r4,r6
 move r5,r7
 imult r10,r4
 sharq #8,r4              ; px
 imult r10,r5
 sharq #8,r5              ; py
 imult r2,r6
 sharq #8,r6              ; qx
 imult r2,r7
 sharq #8,r7              ; qy
 movei #SV+8,r13          ; the second end: corners 1 and 3
 move r22,r10
 move r23,r11
 move r24,r12
 movei #ends,r1
 move pc,lr
 addqt #6,lr
 jump (r1)
 nop
 movei #SV,r13            ; the first end: corners 0 and 2
 move r16,r10
 move r17,r11
 move r18,r12
 move r4,r6
 move r5,r7
 move pc,lr
 addqt #6,lr
 jump (r1)
 nop
 move r3,r4
 shrq #16,r4              ; c0
 move r3,r5
 shlq #16,r5
 shrq #16,r5              ; c1
; two triangles over corners 0 1 2 and 2 1 3; r4 the color of 0 and 2, r5 of 1 and 3
quadc:
 movei #SF,r13
 move r4,r6
 shlq #24,r6
 shrq #24,r6              ; brightness 0
 move r5,r7
 shlq #24,r7
 shrq #24,r7              ; brightness 1
 move r4,r8
 shrq #8,r8
 shlq #24,r8              ; color of the whole triangle
 movei #0x00010200,r9
 or r6,r9
 store r9,(r13)
 addqt #4,r13
 move r7,r9
 shlq #16,r9
 or r8,r9
 move r6,r10
 shlq #8,r10
 or r10,r9
 store r9,(r13)
 addqt #4,r13
 movei #0x02010300,r9
 or r6,r9
 store r9,(r13)
 addqt #4,r13
 move r7,r9
 shlq #16,r9
 or r8,r9
 move r7,r10
 shlq #8,r10
 or r10,r9
 store r9,(r13)
 movei #SF,r1
 moveta r1,r5
 moveq #2,r1
 moveta r1,r4
 movei #p_draw,r1
 jump (r1)
 moveq #4,r20
; middle (r10 r11 r12) plus and minus (r6 r7), to r13 and 16 further on
ends:
 move r10,r8
 add r6,r8
 move r11,r9
 add r7,r9
 shlq #16,r8
 shlq #16,r9
 shrq #16,r9
 or r9,r8
 store r8,(r13)
 addqt #4,r13
 move r12,r9
 shlq #16,r9
 store r9,(r13)
 addqt #12,r13
 sub r6,r10
 sub r7,r11
 shlq #16,r10
 shlq #16,r11
 shrq #16,r11
 or r11,r10
 store r10,(r13)
 addqt #4,r13
 jump (lr)
 store r9,(r13)
; 5: the eye's matrix times this one, kept for the things that follow
p_shared:
 movei #SHARED,r13
 movei #mm,r1
 move pc,lr
 addqt #6,lr
 jump (r1)
 nop
 movei #prim,r1
 jump (r1)
 nop
; 6 a thing: place, corners, triangles, corners << 16 | triangles.  7: the same, then a matrix of its own
p_thing:
 moveta r22,r18
 moveta r23,r19
 moveta r24,r20
 load (lp),r1
 addqt #4,lp
 moveta r1,r21            ; corners
 load (lp),r1
 addqt #4,lp
 moveta r1,r5             ; triangles
 load (lp),r1
 addqt #4,lp
 moveta r1,r22
 cmpq #7,r21
 movei #p_six,r1
 jump ne,(r1)
 nop
 movei #MATRIX,r13
 movei #mm,r1
 move pc,lr
 addqt #6,lr
 jump (r1)
 nop
 movei #p_go,r1
 jump (r1)
 nop
p_six:
 movei #prim,r1
 movei #250,r2            ; behind the eye
 cmp r2,r24
 jump mi,(r1)
 nop
 movei #CAM+52,r2         ; |x| < z * 160 / zoom + 200, |y| < z * 120 / zoom + 240
 load (r2),r2
 shrq #1,r2
 movei #160,r3
 move r24,r4
 mult r3,r4
 div r2,r4
 shrq #16,r4
 movei #200,r3
 add r3,r4
 move r22,r5
 abs r5
 cmp r5,r4
 jump mi,(r1)
 nop
 movei #120,r3
 move r24,r4
 mult r3,r4
 div r2,r4
 shrq #16,r4
 movei #240,r3
 add r3,r4
 move r23,r5
 abs r5
 cmp r5,r4
 jump mi,(r1)
 nop
 movei #SHARED,r2
 movei #MATRIX,r13
 moveq #9,r3
shc:
 load (r2),r4
 addqt #4,r2
 subq #1,r3
 store r4,(r13)
 jr ne,shc
 addqt #4,r13
p_go:
 movei #MATRIX+36,r13
 movefa r18,r1
 store r1,(r13)
 addqt #4,r13
 movefa r19,r1
 store r1,(r13)
 addqt #4,r13
 movefa r20,r1
 store r1,(r13)
 movefa r21,r12
 movefa r22,r20
 move r20,r1
 shlq #16,r1
 shrq #16,r1
 moveta r1,r4
 shrq #16,r20
 movei #MATRIX,ix
 movei #xform,r1
 jump (r1)
 nop
; CAM matrix times the matrix at lp (9 longs), to r13
mm:
 movei #loadm,r1
 move pc,r28
 addqt #6,r28
 jump (r1)
 nop
 moveq #3,r19             ; columns
 move lp,r2
mmc:
 load (r2),r16
 addqt #12,r2
 load (r2),r17
 addqt #12,r2
 load (r2),r18
 subq #20,r2
 imultn r4,r16
 imacn r5,r17
 imacn r6,r18
 resmac r22
 imultn r7,r16
 imacn r8,r17
 imacn r9,r18
 resmac r23
 imultn r10,r16
 imacn r11,r17
 imacn r12,r18
 resmac r24
 sharq #12,r22
 sharq #12,r23
 sharq #12,r24
 store r22,(r13)
 addqt #12,r13
 store r23,(r13)
 addqt #12,r13
 store r24,(r13)
 subq #20,r13
 subq #1,r19
 movei #mmc,r1
 jump ne,(r1)
 nop
 movei #36,r1
 jump (lr)
 add r1,lp
; the eye's matrix into r4 to r12; r1 is left at its place
loadm:
 movei #CAM,r1
 load (r1),r4
 addqt #4,r1
 load (r1),r5
 addqt #4,r1
 load (r1),r6
 addqt #4,r1
 load (r1),r7
 addqt #4,r1
 load (r1),r8
 addqt #4,r1
 load (r1),r9
 addqt #4,r1
 load (r1),r10
 addqt #4,r1
 load (r1),r11
 addqt #4,r1
 load (r1),r12
 jump (r28)
 addqt #4,r1
; a place in the world (r16 r17 r18) as the eye sees it (r22 r23 r24). Changes r1 to r12
seen:
 movei #loadm,r1
 move pc,r28
 addqt #6,r28
 jump (r1)
 nop
 load (r1),r2
 addqt #4,r1
 sub r2,r16
 load (r1),r2
 addqt #4,r1
 sub r2,r17
 load (r1),r2
 sub r2,r18
 imultn r4,r16
 imacn r5,r17
 imacn r6,r18
 resmac r22
 imultn r7,r16
 imacn r8,r17
 imacn r9,r18
 resmac r23
 imultn r10,r16
 imacn r11,r17
 imacn r12,r18
 resmac r24
 sharq #12,r22
 sharq #12,r23
 jump (lr)
 sharq #12,r24

; ------------------------------------------------------------- job 1
mesh:
 load (lp),r20            ; corners
 addqt #4,lp
 load (lp),r1             ; triangles
 addqt #4,lp
 moveta r1,r4
 load (lp),r12
 addqt #4,lp
 load (lp),r1
 addqt #4,lp
 moveta r1,r5
 movei #next,r1
 moveta r1,r16            ; where to go on after the last triangle
 movei #MATRIX,r13
 moveq #16,r21
mcopy:
 load (lp),r1
 addqt #4,lp
 subq #1,r21
 store r1,(r13)
 jr ne,mcopy
 addqt #4,r13
 movei #MATRIX,ix
xform:
 load (ix),r0
 load (ix+4),r1
 load (ix+8),r2
 load (ix+12),r3
 load (ix+16),r4
 load (ix+20),r5
 load (ix+24),r6
 load (ix+28),r7
 load (ix+32),r8
 load (ix+36),r9
 load (ix+40),r10
 load (ix+44),r11
 load (ix+48),r19         ; projection
 load (ix+52),r16
 moveta r16,r0            ; how
 move r16,r17
 shrq #8,r17
 moveta r17,r1            ; lines left out
 load (ix+56),r16
 moveta r16,r2            ; nearer by
 load (ix+60),r16
 moveta r16,r3            ; color instead
 load (ix+4),r1
 load (ix+8),r2
 movei #VBUF,r13
 movei #4194304,r21
 movei #200,r26
corner:
 load (r12),r16           ; x y
 addqt #4,r12
 load (r12),r18           ; z
 addqt #4,r12
 move r16,r17
 shrq #16,r17
 shrq #16,r18
 imultn r0,r17
 imacn r1,r16
 imacn r2,r18
 resmac r22
 imultn r3,r17
 imacn r4,r16
 imacn r5,r18
 resmac r23
 imultn r6,r17
 imacn r7,r16
 imacn r8,r18
 resmac r24
 sharq #12,r22
 sharq #12,r23
 sharq #12,r24
 add r9,r22
 add r10,r23
 add r11,r24
 moveq #0,r25
 cmp r26,r24
 far mi,behind,r29
 move r19,r27
 div r24,r27
 move r21,r25
 shrq #16,r27
 imult r27,r22
 imult r27,r23
 sharq #13,r22
 sharq #13,r23
 movei #160,r29
 add r29,r22
 movei #120,r29
 add r29,r23
 shlq #16,r22
 shlq #16,r23
 shrq #16,r23
 or r23,r22
 store r22,(r13)
 div r24,r25              ; depth: near is small, 0 is kept for "behind"
 shrq #16,r25
 shrq #1,r25
 movei #24000,r29
 sub r25,r29
 movefa r2,r25
 sub r25,r29
 shlq #16,r29
 move r29,r25
behind:
 addqt #4,r13
 store r25,(r13)
 addqt #4,r13
 subq #1,r20
 movei #corner,r29
 jump ne,(r29)
 nop

; triangles. r12 list, other half: r4 count
 movefa r5,r12
 movei #VBUF,ix
; the parts of the blitter that stay
mw:
 load (bl+0x38),r2
 shrq #1,r2
 jr cc,mw
 nop
 movei #SCREEN,r0
 load (r0),r0
 store r0,(bl)
 movei #0x00004261,r0     ; 320 wide, 16 bits, picture and depth take turns, phrase steps
 store r0,(bl+4)
 movei #0x00F00140,r0
 store r0,(bl+8)
tri:
P0 = r0
Q0 = r1
P1 = r2
Q1 = r3
P2 = r4
Q2 = r5
 load (r12),r16           ; i0 i1 i2 l0
 addqt #4,r12
 load (r12),r17           ; chroma l1 l2
 addqt #4,r12
 move r16,r18
 shrq #24,r18
 shlq #3,r18
 move r16,r19
 shlq #8,r19
 shrq #24,r19
 shlq #3,r19
 move r16,r20
 shlq #16,r20
 shrq #24,r20
 shlq #3,r20
 load (ix+r18),P0
 load (ix+r19),P1
 load (ix+r20),P2
 addqt #4,r18
 addqt #4,r19
 addqt #4,r20
 load (ix+r18),Q0
 load (ix+r19),Q1
 load (ix+r20),Q2
 movei #tnext,r29
 cmpq #0,Q0
 jump eq,(r29)
 cmpq #0,Q1
 jump eq,(r29)
 cmpq #0,Q2
 jump eq,(r29)
 nop
 shlq #24,r16
 shrq #24,r16
 or r16,Q0
 move r17,r18
 shlq #8,r18
 shrq #24,r18
 or r18,Q1
 move r17,r18
 shlq #16,r18
 shrq #24,r18
 or r18,Q2
 shrq #24,r17
 shlq #8,r17
 movefa r3,r18            ; another color for the whole piece
 cmpq #0,r18
 jr eq,cown
 nop
 move r18,r17
cown:
x0 = r6
y0 = r7
x1 = r8
y1 = r9
x2 = r10
y2 = r11
 move P0,x0
 move P0,y0
 move P1,x1
 move P1,y1
 move P2,x2
 move P2,y2
 sharq #16,x0
 shlq #16,y0
 sharq #16,x1
 sharq #16,y0
 shlq #16,y1
 sharq #16,x2
 sharq #16,y1
 shlq #16,y2
 move x0,r20              ; all on the left, all above
 sharq #16,y2
 and x1,r20
 and x2,r20
 jump mi,(r29)
 move y0,r20
 and y1,r20
 and y2,r20
 jump mi,(r29)
 nop
 movei #319,r21           ; all on the right, all below
 move r21,r20
 sub x0,r20
 move r21,r22
 sub x1,r22
 and r22,r20
 move r21,r22
 sub x2,r22
 and r22,r20
 jump mi,(r29)
 nop
 movei #239,r21
 move r21,r20
 sub y0,r20
 move r21,r22
 sub y1,r22
 and r22,r20
 move r21,r22
 sub y2,r22
 and r22,r20
 jump mi,(r29)
 move x1,r20              ; which way round
 sub x0,r20
 move y2,r21
 sub y0,r21
 move x2,r22
 sub x0,r22
 move y1,r23
 sub y0,r23
 move r20,r24
 imult r21,r24
 move r22,r25
 imult r23,r25
 sub r25,r24              ; twice the size
 jump eq,(r29)
 nop
 movei #front,r25
 jump pl,(r25)
 nop
 movefa r0,r25
 btst #0,r25
 jump eq,(r29)
 nop
 neg r24                  ; seen from behind: two corners change places
 move r20,r25
 move r22,r20
 move r25,r22
 move r21,r25
 move r23,r21
 move r25,r23
 move P1,r25
 move P2,P1
 move r25,P2
 move Q1,r25
 move Q2,Q1
 move r25,Q2
 move x1,r25
 move x2,x1
 move r25,x2
 move y1,r25
 move y2,y1
 move r25,y2
front:
; shade and depth: change per pixel to the right
 shlq #16,r17             ; colour in all four pixels
 move r17,r25
 shrq #16,r25
 or r25,r17
 moveta r17,r6
 move Q1,r25
 move Q0,r26
 shlq #16,r25
 shlq #16,r26
 sub r26,r25
 sharq #16,r25            ; i1-i0
 move Q2,r27
 shlq #16,r27
 sub r26,r27
 sharq #16,r27            ; i2-i0
 imult r21,r25
 imult r23,r27
 sub r27,r25
 abs r25
 jr cc,g1
 div r24,r25
 neg r25
g1:
 move r25,r28             ; very thin ones get one shade
 abs r28
 shrq #19,r28
 jr eq,g1a
 nop
 moveq #0,r25
g1a:
 move Q1,r26
 shrq #16,r26
 move Q0,r28
 shrq #16,r28
 sub r28,r26
 move Q2,r27
 shrq #16,r27
 sub r28,r27
 imult r21,r26
 imult r23,r27
 sub r27,r26
 abs r26
 jr cc,g2
 div r24,r26
 neg r26
g2:
 movefa r1,r28
 cmpq #3,r28
 jr ne,g3
 nop
 moveq #0,r26
g3:
 moveta r25,r7            ; shade per pixel
 moveta r26,r8            ; depth per pixel
 shlq #2,r25
 shlq #2,r26
gw:
 load (bl+0x38),r28
 shrq #1,r28
 jr cc,gw
 nop
 store r17,(bl+0x68)
 store r17,(bl+0x6C)
 shlq #8,r25
 shrq #8,r25
 store r25,(bl+0x70)
 store r26,(bl+0x74)
 movefa r1,r28
 movei #0x00C400C4,r25    ; darker by 60
 cmpq #1,r28
 jr eq,g5
 cmpq #2,r28
 jr ne,g4
 nop
 move Q0,r25              ; brighter by an eighth of the piece's own brightness (the adder leaves the color alone)
 shlq #24,r25
 shrq #27,r25
 move r25,r28
 shlq #16,r28
 or r28,r25
g5:
 store r25,(bl+0x40)
 store r25,(bl+0x44)
g4:
; order from top to bottom
 cmp y0,y1
 far pl,s1,r29
 move P0,r28
 move P1,P0
 move r28,P1
 move Q0,r28
 move Q1,Q0
 move r28,Q1
 move y0,r28
 move y1,y0
 move r28,y1
s1:
 cmp y1,y2
 far pl,s2,r29
 move P1,r28
 move P2,P1
 move r28,P2
 move Q1,r28
 move Q2,Q1
 move r28,Q2
 move y1,r28
 move y2,y1
 move r28,y2
s2:
 cmp y0,y1
 far pl,s3,r29
 move P0,r28
 move P1,P0
 move r28,P1
 move Q0,r28
 move Q1,Q0
 move r28,Q1
 move y0,r28
 move y1,y0
 move r28,y1
s3:
 movei #tnext,r29
 cmp y0,y2
 jump eq,(r29)
 nop
 move P1,r20              ; the middle corner left or right of the long side?
 sharq #16,r20
 move P0,r22
 sharq #16,r22
 sub r22,r20
 move P2,r21
 sharq #16,r21
 sub r22,r21
 move y2,r23
 sub y0,r23
 imult r23,r20
 move y1,r23
 sub y0,r23
 imult r23,r21
 sub r21,r20
 moveta r12,r9
 moveta y1,r10
 moveta y2,r11
 movei #midleft,r29
 jump mi,(r29)
 nop
; long side on the left
 moveta P1,r12
 moveta P2,r13
 move P2,P1
 move Q2,Q1
 movei #left,r29
 movei #a1,lr
 jump (r29)
 nop
a1:
 movefa r12,P1
 movei #right,r29
 movei #a2,lr
 jump (r29)
 nop
a2:
 movefa r10,r23
 movei #spans,r29
 movei #a3,lr
 jump (r29)
 nop
a3:
 movefa r12,P0
 movefa r13,P1
 movei #right,r29
 movei #a4,lr
 jump (r29)
 nop
a4:
 movefa r11,r23
 movei #spans,r29
 movei #tdone,lr
 jump (r29)
 nop
midleft:
 moveta P1,r12
 moveta Q1,r14
 moveta P2,r13
 moveta Q2,r15
 movei #left,r29
 movei #b1,lr
 jump (r29)
 nop
b1:
 movefa r13,P1
 movei #right,r29
 movei #b2,lr
 jump (r29)
 nop
b2:
 movefa r10,r23
 movei #spans,r29
 movei #b3,lr
 jump (r29)
 nop
b3:
 movefa r12,P0
 movefa r14,Q0
 movefa r13,P1
 movefa r15,Q1
 movei #left,r29
 movei #b4,lr
 jump (r29)
 nop
b4:
 movefa r11,r23
 movei #spans,r29
 movei #tdone,lr
 jump (r29)
 nop
tdone:
 movefa r9,r12
tnext:
 movefa r4,r0
 subq #1,r0
 moveta r0,r4
 movei #tri,r29
 jump ne,(r29)
 nop
 movefa r16,r29
 jump (r29)
 nop

; a side: from P0 Q0 to P1 Q1. Left gives x, shade, depth and their steps, right gives x alone
xl = r6
dxl = r8
il = r9
dil = r10
zl = r11
dzl = r12
xr = r13
dxr = r16
yy = r7                   ; stays y0 of the first call
left:
 move P0,r20
 shlq #16,r20
 move P1,r21
 shlq #16,r21
 sub r20,r21
 shrq #16,r21             ; lines
 jump eq,(lr)
 move P0,xl
 move P1,dxl
 sharq #16,xl
 sharq #16,dxl
 sub xl,dxl
 shlq #16,xl
 abs dxl
 jr cc,l1
 div r21,dxl              ; the quotient has 16 bits behind the point
 neg dxl
l1:
 move Q0,il
 move Q1,dil
 shlq #16,il
 shlq #16,dil
 shrq #16,dil
 move il,r20
 shrq #16,r20
 sub r20,dil
 abs dil
 jr cc,l2
 div r21,dil
 neg dil
l2:
 move Q0,zl
 move Q1,dzl
 shrq #16,zl
 shrq #16,dzl
 sub zl,dzl
 shlq #16,zl
 abs dzl
 jr cc,l3
 div r21,dzl
 neg dzl
l3:
 jump (lr)
 nop
right:
 move P0,r20
 shlq #16,r20
 move P1,r21
 shlq #16,r21
 sub r20,r21
 shrq #16,r21
 jump eq,(lr)
 move P0,xr
 move P1,dxr
 sharq #16,xr
 sharq #16,dxr
 sub xr,dxr
 shlq #16,xr
 abs dxr
 jr cc,r1x
 div r21,dxr
 neg dxr
r1x:
 jump (lr)
 nop

; lines from yy to r23. What is the same on every line is done once; blitter registers are reached through r14 and r15
spans:
 movei #240,r28
 cmp r28,r23
 jr mi,sbot
 nop
 move r28,r23             ; below the screen: not drawn
sbot:
 cmpq #0,yy
 jr pl,sin
 nop
 movei #stopskip,r29      ; above the screen: walk down to line 0
 jump (r29)
 nop
sin:
 move r23,r22
 sub yy,r22               ; lines to do
 movei #sdone,r29
 jump eq,(r29)
 nop
 jump mi,(r29)
 nop
 movefa r7,r24            ; per pixel
 movefa r8,r25
 movefa r1,r4             ; see-through: 1 darker, 2 brighter, 3 a quarter
 moveq #0,r0              ; lines left out
 moveq #0,r3
 subq #1,r3               ; the depth that is behind everything
 movei #0x00113078,r26
 cmpq #0,r4
 jr eq,smode
 cmpq #3,r4
 jr ne,sadd
 nop
 jr t,smode
 moveq #1,r0              ; a quarter also leaves every other line out
sadd:
 movei #0x00120058,r26    ; added to the picture: depth is tested and not written
 moveq #0,r4
 subq #1,r4
smode:
 movei #320,r27
 movei #0xF02278,ix
 movei #sline,r29
 movei #sskip,r5
sline:
 move r0,r28
 and yy,r28
 jump ne,(r5)
 move xl,r17
 sharq #16,r17
 move xr,r18
 sharq #16,r18
 cmp r27,r18
 jr mi,s4
 nop
 move r27,r18
s4:
 sub r17,r18
 jump eq,(r5)
 nop
 jump mi,(r5)
 move il,r19
 move zl,r20
 btst #0,r17              ; back to the start of the phrase
 jr eq,s5
 btst #1,r17
 sub r24,r19
 sub r25,r20
s5:
 jr eq,s6
 move yy,r2
 sub r24,r19
 sub r24,r19
 sub r25,r20
 sub r25,r20
s6:
 shlq #16,r2
 shlq #16,r17
 shrq #16,r17
 or r17,r2
sw:
 load (bl+0x38),r21
 shrq #1,r21
 jr cc,sw
 nop
 store r2,(bl+0x0C)
 cmpq #0,r4
 jr pl,solid
 nop
 move r20,r1              ; added pieces: one depth for the line
 shrq #16,r1
 move r1,r21
 shlq #16,r21
 or r21,r1
 store r1,(bl+0x58)
 movei #zdone,r21
 jump (r21)
 store r1,(bl+0x5C)
solid:
 store r19,(ix+16)        ; the leftmost pixel has the highest address
 add r24,r19
 store r19,(ix+12)
 add r24,r19
 store r19,(ix+8)
 add r24,r19
 store r19,(ix+4)
 store r20,(ix+32)
 add r25,r20
 store r20,(ix+28)
 add r25,r20
 store r20,(ix+24)
 add r25,r20
 store r20,(ix+20)
 cmpq #0,r4
 jr eq,zdone
 move yy,r1
 sh r0,r1
 btst #0,r1
 jr eq,zeven
 nop
 store r3,(ix+32)         ; every other pixel: a checkerboard
 jr t,zdone
 store r3,(ix+24)
zeven:
 store r3,(ix+28)
 store r3,(ix+20)
zdone:
 bset #16,r18
 store r18,(bl+0x3C)
 store r26,(bl+0x38)
sskip:
 add dxl,xl
 add dil,il
 add dzl,zl
 add dxr,xr
 subq #1,r22
 jump ne,(r29)
 addqt #1,yy
 movei #VBUF,ix
sdone:
 jump (lr)
 nop
; lines above the screen: one step of every side for each
stopskip:
 cmp yy,r23
 jr eq,sdone
 nop
 add dxl,xl
 add dil,il
 add dzl,zl
 add dxr,xr
 addqt #1,yy
 movei #stopskip,r29
 cmpq #0,yy
 jump ne,(r29)
 nop
 movei #sin,r29
 jump (r29)
 nop
.align
X_END:
