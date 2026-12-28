; gpu.s: the graphics processor's program. Takes a list of jobs from main memory:
;  1 mesh: address, 9 matrix values (2.14), 3 place, 3 light (2.14), brightness
;  2 blits: count, then for each 14 blitter registers from A1_BASE, count, pattern, shade, command
;  3 floor: map address, first line, last line, horizon, height, x, y (16.16), cos, sin (2.14), screen address
;  4 screen: address of the picture that is drawn       0 end
.org 0xF03000
X_LIST = 0xF03FF8
X_DONE = 0xF03FFC
VBUF = 0xF03C00           ; up to 64 corners, two longs each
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
 cmpq #1,r0
 movei #mesh,r1
 jump eq,(r1)
 cmpq #2,r0
 movei #blits,r1
 jump eq,(r1)
 cmpq #3,r0
 movei #floor,r1
 jump eq,(r1)
 cmpq #4,r0
 jr ne,finish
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
SCREEN:
 .long 0
MATRIX:
 .long 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0

; ------------------------------------------------------------- job 2
blits:
 load (lp),r5
 addqt #4,lp
bnext:
 load (lp),r1
bw:
 load (bl+0x38),r2
 shrq #1,r2
 jr cc,bw
 moveq #13,r3
 move bl,r4
bcopy:
 store r1,(r4)
 addqt #4,lp
 addqt #4,r4
 load (lp),r1
 subq #1,r3
 jr pl,bcopy
 nop
 store r1,(bl+0x3C)       ; count
 addqt #4,lp
 load (lp),r1
 store r1,(bl+0x68)
 store r1,(bl+0x6C)
 addqt #4,lp
 moveq #0,r1
 subq #1,r1
 store r1,(bl+0x58)       ; depth: as far as can be
 store r1,(bl+0x5C)
 load (lp),r1
 store r1,(bl+0x70)
 addqt #4,lp
 load (lp),r1
 addqt #4,lp
 store r1,(bl+0x38)
 subq #1,r5
 movei #bnext,r1
 jump ne,(r1)
 nop
 movei #next,r1
 jump (r1)
 nop

; ------------------------------------------------------------- job 3
floor:
fm = r0
fy = r1
fe = r2
fh = r3
fk = r4
fx = r5
fz = r6
fc = r7
fs = r8
 load (lp),fm
 addqt #4,lp
 load (lp),fy
 addqt #4,lp
 load (lp),fe
 addqt #4,lp
 load (lp),fh
 addqt #4,lp
 load (lp),fk
 addqt #4,lp
 load (lp),fx
 addqt #4,lp
 load (lp),fz
 addqt #4,lp
 load (lp),fc
 addqt #4,lp
 load (lp),fs
 addqt #4,lp
 load (lp),r9             ; screen
 addqt #4,lp
fw:
 load (bl+0x38),r28
 shrq #1,r28
 jr cc,fw
 nop
 store fm,(bl)
 movei #0x00034820,r16    ; map: 512 wide, 16 bits, step from the increment registers
 store r16,(bl+4)
 movei #0x02000200,r16
 store r16,(bl+8)
 store r9,(bl+0x24)
 movei #0x00014221,r16    ; screen: 320 wide, every second phrase, pixel by pixel
 store r16,(bl+0x28)
 movei #320,r26
 movei #0x41802841,r27
fline:
 move fy,r16
 sub fh,r16
 move fk,r17
 div r16,r17              ; distance in map squares, 4 bits behind the point
 shrq #16,r17
 move fc,r18              ; step to the right: -dy, dx
 imult r17,r18
 move fs,r19
 imult r17,r19
 move r19,r20             ; ahead: dx, dy
 move r18,r21
 sharq #10,r18
 sharq #10,r19
 neg r18
 sharq #2,r20
 sharq #2,r21
 add fx,r20
 add fz,r21
 move r18,r22             ; back by half a screen
 shlq #7,r22
 sub r22,r20
 shrq #2,r22
 move r18,r22
 shlq #5,r22
 sub r22,r20
 move r19,r22
 shlq #7,r22
 sub r22,r21
 move r19,r22
 shlq #5,r22
 sub r22,r21
; pack the 16.16 pairs as the blitter wants them: y above x
 move r21,r22
 shrq #16,r22
 shlq #16,r22
 move r20,r23
 shrq #16,r23
 or r23,r22               ; whole parts
 shlq #16,r21
 shlq #16,r20
 shrq #16,r20
 or r20,r21               ; fractions
 move r19,r24
 shrq #16,r24
 shlq #16,r24
 move r18,r23
 shrq #16,r23
 or r23,r24
 shlq #16,r19
 shlq #16,r18
 shrq #16,r18
 or r18,r19
fw2:
 load (bl+0x38),r23
 shrq #1,r23
 jr cc,fw2
 nop
 store r22,(bl+0x0C)
 store r21,(bl+0x18)
 store r24,(bl+0x1C)
 store r19,(bl+0x20)
 move fy,r23
 shlq #16,r23
 store r23,(bl+0x30)
 bset #16,r26
 store r26,(bl+0x3C)
 shrq #7,r17              ; darker far away
 neg r17
 shlq #24,r17
 shrq #8,r17
 store r17,(bl+0x70)
 store r27,(bl+0x38)
 addq #1,fy
 cmp fy,fe
 movei #fline,r23
 jump ne,(r23)
 nop
 movei #next,r1
 jump (r1)
 nop

; ------------------------------------------------------------- job 1
mesh:
 load (lp),r12            ; corners, triangles, address of corners, address of triangles
 addqt #4,lp
 movei #MATRIX,r13
 moveq #16,r20
mcopy:
 load (lp),r1
 addqt #4,lp
 subq #1,r20
 store r1,(r13)
 jr ne,mcopy
 addqt #4,r13
 movei #MATRIX,ix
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
 load (ix+48),r16
 load (ix+52),r17
 load (ix+56),r18
 load (ix+60),r19
 moveta r16,r0
 moveta r17,r1
 moveta r18,r2
 moveta r19,r3
 load (r12),r20           ; corners
 addqt #4,r12
 load (r12),r1            ; triangles, kept in the other half of the registers
 moveta r1,r4
 addqt #4,r12
 load (r12),r1
 addqt #4,r12
 load (r12),r2
 moveta r2,r5
 move r1,r12
 load (ix+4),r1
 load (ix+8),r2
 movei #VBUF,r13
 movei #4194304,r21
 movei #129,r26
corner:
 load (r12),r16           ; x y
 addqt #4,r12
 load (r12),r18           ; z nx
 addqt #4,r12
 load (r12),r29           ; ny nz
 addqt #4,r12
 move r16,r17
 shrq #16,r17
 move r18,r28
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
 sharq #14,r22
 sharq #14,r23
 sharq #14,r24
 add r9,r22
 add r10,r23
 add r11,r24
 movefa r0,r16            ; light
 movefa r1,r17
 movefa r2,r18
 move r29,r19
 shrq #16,r29
 imultn r16,r28
 imacn r17,r29
 imacn r18,r19
 resmac r28
 sharq #20,r28
 cmpq #0,r28
 jr pl,lit
 nop
 moveq #0,r28
lit:
 movefa r3,r29
 add r29,r28
 moveq #0,r25
 cmp r26,r24
 far mi,behind,r29
 move r24,r29             ; mist
 sharq #7,r29
 sub r29,r28
 moveq #12,r29            ; room for rounding at both ends
 cmp r29,r28
 jr pl,li1
 nop
 move r29,r28
li1:
 movei #243,r29
 cmp r28,r29
 jr pl,li2
 nop
 move r29,r28
li2:
 move r21,r25
 div r24,r25
 shrq #16,r25             ; 16 bits behind the point are not needed
 imult r25,r22
 imult r25,r23
 sharq #14,r22
 sharq #14,r23
 movei #160,r29
 add r29,r22
 movei #120,r29
 add r29,r23
 shlq #16,r22
 shlq #16,r23
 shrq #16,r23
 or r23,r22
 store r22,(r13)
 shrq #1,r25              ; depth: near is small, 0 is kept for "behind"
 movei #16400,r29
 sub r25,r29
 shlq #16,r29
 move r29,r25
 or r28,r25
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
 load (r12),r16
 addqt #4,r12
 load (r12),r17
 addqt #4,r12
 move r16,r18
 shrq #16,r18
 shlq #16,r16
 shrq #16,r16
 move r17,r19
 shrq #16,r19
 load (ix+r18),P0
 load (ix+r16),P1
 load (ix+r19),P2
 addqt #4,r18
 addqt #4,r16
 addqt #4,r19
 load (ix+r18),Q0
 load (ix+r16),Q1
 load (ix+r19),Q2
 movei #tnext,r29
 cmpq #0,Q0
 jump eq,(r29)
 cmpq #0,Q1
 jump eq,(r29)
 cmpq #0,Q2
 jump eq,(r29)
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
 jump mi,(r29)
 nop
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
 movei #next,r29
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

; lines from yy to r23
spans:
 movefa r7,r24            ; per pixel
 movefa r8,r25
 movei #0x00113078,r26
 movei #320,r27
sline:
 cmp yy,r23
 jr ne,sgo
 nop
 jump (lr)
 nop
sgo:
 movei #sskip,r29
 cmpq #0,yy
 jump mi,(r29)
 nop
 movei #240,r28
 cmp r28,yy
 jr mi,sin
 nop
 move r23,yy              ; below the screen: done
 jump (lr)
 nop
sin:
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
 jump eq,(r29)
 nop
 jump mi,(r29)
 move il,r19
 move zl,r20
 btst #0,r17              ; back to the start of the phrase
 jr eq,s5
 btst #1,r17
 sub r24,r19
 sub r25,r20
s5:
 jr eq,s6
 move r24,r21
 add r21,r21
 sub r21,r19
 move r25,r21
 add r21,r21
 sub r21,r20
s6:
sw:
 load (bl+0x38),r21
 shrq #1,r21
 jr cc,sw
 move yy,r22
 shlq #16,r22
 shlq #16,r17
 shrq #16,r17
 or r17,r22
 store r22,(bl+0x0C)
 movei #0xF02288,r21       ; the leftmost pixel has the highest address
 store r19,(r21)
 add r24,r19
 subqt #4,r21
 store r19,(r21)
 add r24,r19
 subqt #4,r21
 store r19,(r21)
 add r24,r19
 store r19,(bl+0x7C)
 addqt #24,r21
 store r20,(r21)
 add r25,r20
 subqt #4,r21
 store r20,(r21)
 add r25,r20
 subqt #4,r21
 store r20,(r21)
 add r25,r20
 subqt #4,r21
 store r20,(r21)
 bset #16,r18
 store r18,(bl+0x3C)
 store r26,(bl+0x38)
sskip:
 add dxl,xl
 add dil,il
 add dzl,zl
 add dxr,xr
 addqt #1,yy
 movei #sline,r29
 jump (r29)
 nop
.align
X_END:
