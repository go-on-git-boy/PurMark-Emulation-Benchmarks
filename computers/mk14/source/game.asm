; SC/MP (MK14 with picture card) Benchmark. PolyForm Noncommercial 1.0.0
; a small interpreter in the control ROM (0000-01FF) and in memory, the game itself is byte code for it
; memory: 0200 letters, 0300 picture 64 x 32, 0400-07FF and 0F00-0FFF program and tables, 0B00 the next picture, 0880 places of the interpreter
 equ FF 18
 equ FR 16
 equ FC 23
 equ FB 10
 equ TF 19
 equ TR 17
 equ TC 24
 equ TB 10
 equ EX 0x9C37C372
 equ BUF 0xB
 equ D2 56
; places, all counted from 0880 (P2)
 equ A 0
 equ X 1
 equ Y 2
 equ W 3
 equ H 4
 equ T 5
 equ I 6
 equ J 7
 equ K 8
 equ L 9
 equ M 10
 equ N 11
 equ V 12
 equ C 13
 equ PX 14
 equ PY 15
 equ DX 16
 equ DY 17
 equ ANG 18
 equ S 19
 equ C0 20
 equ C1 21
 equ C2 22
 equ C3 23
 equ POS 24
 equ RL 32
 equ RH 33
 equ ML 34
 equ MH 35
 equ PL 36
 equ PH 37
 equ T0 38
 equ CNT 39
 equ D 40
 equ E2 41
 equ HC 42
 equ YC 43
 equ X2 44
 equ W2 45
 equ WC 46
 equ MK 47
 equ PAT 48
 equ RXL 49
 equ RXH 50
 equ RYL 51
 equ RYH 52
 equ EXX 53
 equ EXY 54
 equ HI 55
 org 0
 nop
boot: ldi hi(ready) / xpah 1 / ldi lo(ready) / xpal 1 / ld 0(1) / xri 0x5A / jnz boot
 ldi 8 / xpah 2 / ldi 0x80 / xpal 2
 ldi hi(main) / xpah 1 / ldi lo(main) / xpal 1
loop: ld @1(1) / st T0(2) / jp long
; short order: 1ooonnnn, ooo = one of eight, nnnn = place or number
 ani 15 / xae / ld T0(2) / sr / ani 0x38 / ori 0x40 / jmp go
long: ld @1(1) / xae / ccl / ld T0(2) / add T0(2)
go: xpal 3 / ldi 0 / xpah 3 / xppc 3
 jmp loop
op_GO: ld @1(1) / xpah 1 / lde / xpal 1 / xppc 3
 org 0x41
op_LDA: ld e(2) / st A(2) / xppc 3
op_BOX: jmp do_BOX
op_STA: ld A(2) / st e(2) / xppc 3
op_SCENE: jmp do_SCENE
op_ADD: ccl / ld A(2) / add e(2) / st A(2) / xppc 3
op_SUB: scl / ld A(2) / cad e(2) / st A(2) / xppc 3
op_LDI: lde / st A(2) / xppc 3
op_BEEP: jmp h_beep
op_WAIT: jmp h_wait
op_ADI: ccl / ld A(2) / ade / st A(2) / xppc 3
 org 0x71
 jmp op_SHR
op_PUT: jmp h_put
op_RECT: jmp h_rect
op_TAB: jmp h_tab
op_DEC: dld e(2) / xppc 3
do_SCENE: lde / st T(2)      ; the place behind this order is where SHOW goes back to
 ldi 0 / xpal 1 / st ML(2) / xpal 1 / ldi 0 / xpah 1 / st MH(2) / xpah 1 / xppc 3
do_BOX: lde / st X(2) / ld @1(1) / st Y(2) / ld @1(1) / st W(2) / ld @1(1) / st H(2) / xppc 3
op_ANI: ld A(2) / ane / st A(2) / xppc 3
op_INC: ild e(2) / xppc 3
op_SHR: lde / jz shx / ccl / adi 0xff / xae / ld A(2) / sr / st A(2) / jmp op_SHR
shx: xppc 3
op_JZ: ld A(2) / jnz jno
op_JMP: ld @e(1)
jno: xppc 3
op_JNZ: ld A(2) / jnz op_JMP / xppc 3
op_JP: ld A(2) / jp op_JMP / xppc 3
op_CALL: ld @1(1) / xpah 1 / st RH(2) / lde / xpal 1 / st RL(2) / xppc 3
op_RET: ld RH(2) / xpah 1 / ld RL(2) / xpal 1 / xppc 3
h_beep: jmp do_BEEP
h_wait: jmp do_WAIT
h_put: jmp do_PUT
h_tab: jmp do_TAB
h_rect: jmp do_RECT
op_SHOW: ldi lo(do_SHOW-1) / jmp nat
op_SPR: ldi lo(do_SPR-1) / jmp nat
op_RAY: far do_RAY
op_MUL: ldi lo(do_MUL-1) / jmp nat
op_SIN: ldi lo(do_SIN-1) / jmp nat
op_HEX: ldi lo(do_HEX-1)
nat: xpal 3 / ldi 4 / xpah 3 / xppc 3
do_BEEP: ldi 0 / st CNT(2)
be1: ild CNT(2) / ani 1 / cas / lde / dly 0 / ld CNT(2) / jnz be1 / xppc 3
do_WAIT: ldi 0xff / dly 0xff / lde / ccl / adi 0xff / xae / lde / jnz do_WAIT / xppc 3
do_TAB: ccl / ld A(2) / ade / xpal 3 / ldi 7 / xpah 3 / ld 0(3) / st A(2) / jmp rex
do_PUT: lde / xpal 3 / ldi 2 / xpah 3 / ld A(2) / st 0(3) / jmp rex
; a box: X Y W H, E = pattern of 8 points
do_RECT: lde / st PAT(2)
 ld X(2) / jp re1
 ccl / add W(2) / st W2(2) / ldi 0 / st X2(2) / jmp re4
re1: st X2(2) / ld W(2) / st W2(2)
 ccl / ld X2(2) / add W2(2) / ccl / adi 0xbf / jp re3
 jmp re4
re3: scl / ldi 64 / cad X2(2) / st W2(2)
re4: ld W2(2) / jz rex / jp re5
rex: far loop
re5: ld H(2) / st HC(2) / ld Y(2) / st YC(2)
row: ld YC(2) / ani 0xe0 / jnz ren
 ld PAT(2) / xae / ld YC(2) / ani 1 / jz re6
 lde / rr / xae
re6: ldi 7 / xpah 3 / ld X2(2) / ani 7 / ori lo(masks) / xpal 3 / ld 0(3) / st MK(2)
 ld X2(2) / sr / sr / sr / st T0(2) / ld YC(2) / rr / rr / rr / rr / rr / or T0(2) / xpal 3
 ldi BUF / xpah 3 / ld W2(2) / st WC(2)
px: ld MK(2) / jp one
 ld WC(2) / ccl / adi 0xf8 / jp whole
 jmp one
whole: st WC(2) / lde / st @1(3) / ld WC(2) / jnz px
 jmp ren
one: ld 0(3) / xre / and MK(2) / xor 0(3) / st 0(3)
 ld MK(2) / sr / jnz re7
 ld @1(3) / ldi 0x80
re7: st MK(2) / dld WC(2) / jnz px
ren: ild YC(2) / dld HC(2) / jnz row
 jmp rex
; middle of the road (M) and half of its width (K) in line I
ROAD: LDI 17 / SUB I / TAB bend / STA N / LDA C / MUL N / ADI 32 / STA M
 LDA I / ADI 3 / STA K
 LDA I / ADI 14 / STA Y
 RET


 org 0x400
 nop
; A (with sign) times a place (0 to 255), the upper byte
do_MUL: ld e(2) / xae / ld A(2) / st T0(2) / ldi 0 / st HI(2) / ldi 8 / st CNT(2)
mu1: ccl / ld A(2) / ani 1 / jz mu2
 ld HI(2) / ade / jmp mu3
mu2: ld HI(2)
mu3: rrl / st HI(2) / ld A(2) / rrl / st A(2) / dld CNT(2) / jnz mu1
 ld T0(2) / jp mu4
 scl / ld HI(2) / cae / jmp mu5
mu4: ld HI(2)
mu5: st A(2) / jmp mback
; a place as two letters at the letter place POS+1
do_HEX: ld e(2) / xae / lde / sr / sr / sr / sr / st D(2) / ldi 2 / st CNT(2)
he1: ldi 2 / xpah 3 / ild POS(2) / xpal 3 / ccl / ld D(2) / adi 0xf6 / jp he2
 adi 0x3a / jmp he3
he2: adi 0
he3: st 0(3) / lde / ani 15 / st D(2) / dld CNT(2) / jnz he1
mback: far loop
; sine, 128 steps a turn, -63 to 63
do_SIN: ld @-1(1) / ld A(2) / ani 0x3f / st T0(2) / ani 0x20 / jz si1
 scl / ldi 64 / cad T0(2) / st T0(2)
si1: ld T0(2) / ori lo(sine) / xpal 3 / ldi 7 / xpah 3 / ld A(2) / ani 0x40 / jz si2
 scl / ldi 0 / cad 0(3) / jmp si3
si2: ld 0(3)
si3: st A(2) / jmp shx2
; the finished picture to the screen, the check number, an empty page for the next one; T counts down
do_SHOW: ld @-1(1) / ldi 0 / xpal 1 / st PL(2) / ldi BUF / xpah 1 / st PH(2)
 ldi 0 / xpal 3 / ldi 3 / xpah 3 / ldi 0 / st CNT(2)
sh1: ld 0(1) / xae / ldi 0 / st @1(1) / lde / st @1(3)
 ccl / add C0(2) / st C0(2) / add C1(2) / st C1(2) / add C2(2) / st C2(2) / add C3(2) / st C3(2)
 dld CNT(2) / jnz sh1
 dld T(2) / jz sh2
 ld ML(2) / xpal 1 / ld MH(2) / xpah 1 / jmp shx2
sh2: ld PL(2) / xpal 1 / ld PH(2) / xpah 1
shx2: far loop
; a small picture, 8 points wide, at X Y: number of lines, lines
do_SPR: lde / xpal 1 / st PL(2) / ldi 7 / xpah 1 / st PH(2)
 ld @1(1) / st HC(2) / ld Y(2) / st YC(2)
sp1: ld X(2) / ani 7 / st CNT(2) / ldi 0 / st E2(2) / ld @1(1) / st D(2)
sp2: ld CNT(2) / jz sp3
 dld CNT(2) / ccl / ld D(2) / rrl / st D(2) / ld E2(2) / rrl / st E2(2) / jmp sp2
hop: jmp sh2
sp3: ld YC(2) / ani 0xe0 / jnz sp5
 ld YC(2) / rr / rr / rr / rr / rr / st T0(2)
 ldi BUF / xpah 3 / ld X(2) / sr / sr / sr / st CNT(2)
 ani 0x18 / jnz sp4
 ld CNT(2) / or T0(2) / xpal 3 / ld 0(3) / or D(2) / st 0(3)
sp4: ild CNT(2) / ani 0x18 / jnz sp5
 ld CNT(2) / ani 7 / or T0(2) / xpal 3 / ld 0(3) / or E2(2) / st 0(3)
sp5: ild YC(2) / dld HC(2) / jnz sp1
 jmp hop
; how far is the wall: from PX PY (a square = 2) in steps of DX DY (64 = an eighth of a square), number of steps in A
do_RAY: ldi 0 / st A(2) / st RXL(2) / st RYL(2) / ld PX(2) / st RXH(2) / ld PY(2) / st RYH(2) / ldi 7 / xpah 3
 ld DX(2) / ani 0x80 / jz ra1
 ldi 0xff
ra1: st EXX(2) / ld DY(2) / ani 0x80 / jz ra2
 ldi 0xff
ra2: st EXY(2)
ra3: ild A(2) / ccl / ld RXL(2) / add DX(2) / st RXL(2) / ld RXH(2) / add EXX(2) / st RXH(2)
 sr / ani 7 / ori lo(masks) / xpal 3 / ld 0(3) / xae
 ccl / ld RYL(2) / add DY(2) / st RYL(2) / ld RYH(2) / add EXY(2) / st RYH(2)
 sr / ani 7 / ori lo(maze) / xpal 3 / ld 0(3) / ane / jz ra3
 far loop

; ------ the game ------
HILLS: LDI 15 / STA I / LDI 4 / STA W
hi1: LDA T / SHR 1 / ADD I / ANI 15 / TAB hills / STA H
 LDI 14 / SUB H / STA Y
 LDA I / ADD I / ADD A / STA X / RECT 0xaa
 DEC I / LDA I / JP hi1
 BOX 0,14,64,1 / RECT 0xff
 RET
SHIP: BOX 0,22,16,7 / STA X / RECT 0
 SPR s_ship1 / LDA X / ADI 8 / STA X / SPR s_ship2
 RET
RESULT: LDI 0xC6 / STA POS / HEX C3 / HEX C2 / HEX C1 / HEX C0
end: JMP end
main: WAIT 30
FLIGHT: LDI 62 / PUT 0x51
 BEEP 200
 SCENE TF
 CALL HILLS
 LDA T / ANI 0x3f / STA X
 LDI 3 / STA Y / CALL CLOUD
 LDA T / ADI 36 / ANI 0x3f / STA X
 LDI 5 / STA Y / CALL CLOUD
 ; lines across
 LDA T / ANI 3 / STA J / LDI 15 / SUB J / STA J
 BOX 0,0,64,1
fl1: LDA J / TAB liney / STA Y / RECT 0xff
 LDA J / ADI -4 / STA J / JP fl1
 ; lines that run away
 LDA T / ADD T / ADD T / ADD T / SIN / ADI 64 / SHR 3 / STA M
 LDI -4 / STA K
fl3: LDA M / ADI 24 / STA X
 LDI 15 / STA Y
 LDI 2 / STA W
fl4: LDA X / ADD K / STA X
 RECT 0xff
 INC Y / LDA Y / ADI -32 / JNZ fl4
 LDA K / ADI 2 / STA K / ADI -6 / JNZ fl3
 ; two others
 LDA T / ADD T / ADD T / SIN / STA V / ADI 90 / SHR 1 / ADI -19 / STA X
 LDA T / SHR 1 / ANI 7 / STA Y / SPR s_far
 LDA V / ADI 70 / SHR 2 / STA X / LDI 9 / STA Y / SPR s_far
 LDA M / ADI 15 / CALL SHIP
 SHOW

RACE: LDI 62 / PUT 0x61
 BEEP 160
 SCENE TR
 CALL HILLS
 LDA T / ADD T / ADD T / SIN / STA C
 LDI 17 / STA I
rc1: CALL ROAD
 BOX 0,0,64,1 / LDA I / ADI 14 / STA Y
 LDA I / TAB depth / SUB T / ANI 2 / STA J / JZ rc2
 RECT 0x55 / JMP rc3
rc2: RECT 0x11
rc3: LDA M / SUB K / STA X / LDA K / ADD K / STA W / RECT 0
 LDA J / JZ rc4
 LDA M / STA X / LDI 1 / STA W / RECT 0xff
rc4: DEC I / LDA I / JP rc1
 ; other cars
 LDI 2 / STA L
rc5: LDA L / TAB start / ADD T / ANI 31 / STA J / SHR 1 / TAB near / STA I
 CALL ROAD
 LDA L / ANI 1 / JZ rc6
 LDA K / SHR 1 / ADD M / JMP rc7
rc6: LDA K / SHR 1 / STA N / LDA M / SUB N
rc7: STA M / CALL CAR
 DEC L / LDA L / JP rc5
 LDA C / SHR 4 / ANI 3 / ADI 23 / CALL SHIP
 SHOW
 GO CROWD
 org 0xF00
CROWD: LDI 62 / PUT 0x71
 BEEP 120
 SCENE TC
 CALL HILLS
 BOX 0,30,64,2 / RECT 0xaa
 LDI 11 / STA L
cr1: LDA L / TAB start / STA X / LDA T / ADD T / ADD T / STA J
 LDA L / ANI 1 / JZ cr2
 LDA X / SUB J / JMP cr3
cr2: LDA X / ADD J
cr3: ANI 0x7f / ADI -32 / STA X
 LDI 22 / STA Y
 LDA L / ANI 4 / JZ cr4
 LDI 6 / STA Y
cr4: LDA X / ADD L / ADD X / SIN / STA J / JP cr8 / JMP cr5
cr8: SHR 3 / STA J / LDA Y / SUB J / STA Y
cr5: LDA T / ADD L / ANI 1 / JZ cr6
 SPR s_man1 / JMP cr7
cr6: SPR s_man2
cr7: DEC L / LDA L / JP cr1
 SHOW

BATTLE: LDI 62 / PUT 0x81
 BEEP 90
 LDI 3 / STA PX / STA PY / LDI 0 / STA ANG
 SCENE TB
 LDI 15 / STA L
ba1: LDA ANG / ADD L / ADD L / ADI -16 / STA J / SIN / STA DY
 LDA J / ADI 32 / SIN / STA DX / RAY / STA D2
 LDA L / ADD L / ADI 16 / SIN / STA N / ADD N / STA N / ADD N / STA N
 LDA D2 / MUL N / STA J / TAB high / STA K
 LDA L / ADD L / ADD A / STA X / LDI 4 / STA W
 LDI 16 / SUB K / STA Y / LDA K / ADD K / STA H
 LDA J / ADI -14 / JP ba2
 RECT 0xaa / JMP ba3
ba2: RECT 0x88
ba3: LDI 1 / STA H / RECT 0xff
 LDI 15 / ADD K / STA Y / RECT 0xff
 DEC L / LDA L / JP ba1
 ; forward 8 pictures, a quarter turn in 8
 LDA T / ANI 8 / JZ ba4
 LDA ANG / SIN / ADI 66 / SHR 6 / ADI -1 / ADD PY / STA PY
 LDA ANG / ADI 32 / SIN / ADI 66 / SHR 6 / ADI -1 / ADD PX / STA PX
 JMP ba5
ba4: LDA ANG / ADI 4 / STA ANG
ba5: ; the robot
 LDA T / ADD T / ADD T / ADD T / ADD T / STA J / SIN / ADI 64 / SHR 3 / STA I
 SHR 1 / ADI 19 / STA Y
 LDA J / ADI 32 / SIN / ADI 70 / SHR 1 / STA M / CALL CAR
 LDA M / SUB N / STA X / LDA Y / SUB S / SUB N / STA Y / LDA S / STA W / LDA N / STA H / RECT 0xff
 SHOW
 GO RESULT

 org 0x700
sine: db 0,3,6,9,12,15,18,21,24,27,30,32,35,38,40,42,45,47,49,51,52,54,56,57,58,59,60,61,62,62,63,63,63
s_far: db 5,24,60,255,102,66
 org 0x728
masks: db 128,64,32,16,8,4,2,1
maze: db 255,129,173,145,165,137,129,255
high: db 16,16,16,16,16,16,16,16,16,16,16,15,14,13,12,11,11,10,9,9,8,8,8,7,7,7,7,6,6,6,6,5,5,5,5,5,5,5,4,4,4,4,4,4,4,4
bend: db 0,0,2,3,6,10,14,19,24,31,38,46,55,64,74,86,97,110
depth: db 40,24,17,13,11,9,8,7,6,6,5,5,4,4,4,4,3,3
near: db 17,15,13,11,9,8,7,6,5,4,3,3,2,2,1,0
start: db 5,40,18,90,60,115,30,75,100,12,50,122
liney: db 15,15,16,16,17,17,18,19,20,21,22,24,25,27,29,31
hills: db 2,3,5,6,5,3,2,1,2,4,5,7,8,6,4,3
s_ship1: db 7,1,3,7,31,127,255,25
s_ship2: db 7,128,192,224,248,254,255,152
s_man1: db 8,56,56,16,124,146,40,68,130
s_man2: db 8,56,56,16,56,84,16,40,40

CLOUD: LDI 11 / STA W / LDI 2 / STA H / RECT 0xff
 LDA X / ADI 3 / STA X / DEC Y / LDI 5 / STA W / RECT 0xff
 RET
 org 0x7FF
ready: db 0x5A
 org 0x8C0
; a car, middle M, stands on line Y, size after I
CAR: LDA I / SHR 1 / ADI 2 / STA S
 LDA Y / SUB S / STA Y
 LDA M / SUB S / STA X / LDA S / ADD S / STA W / LDA S / STA H / RECT 0xff
 LDA S / SHR 1 / STA H / STA N / LDA X / ADD N / STA X / LDA S / STA W
 RECT 0
 LDA M / SUB S / STA X / LDA Y / ADD S / STA Y / LDI 1 / STA H / LDA N / STA W / RECT 0xff
 LDA M / ADD S / SUB N / STA X / RECT 0xff
 RET

 org 0x200
 db 32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32
 db 32,13,11,49,52,32,2,5,14,3,8,13,1,18,11,32
 db 32,16,12,1,25,19,32,9,20,19,5,12,6,32,32,32
 db 32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32
 db 32,32,32,19,3,5,14,5,32,32,32,6,16,19,32,32
 db 32,32,32,6,12,9,7,8,20,32,32,48+FF//10,46,48+FF%10,32,32
 db 32,32,32,18,1,3,5,32,32,32,32,48+FR//10,46,48+FR%10,32,32
 db 32,32,32,3,18,15,23,4,32,32,32,48+FC//10,46,48+FC%10,32,32
 db 32,32,32,2,1,20,20,12,5,32,32,48+FB//10,46,48+FB%10,32,32
 db 32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32
 db 32,52,50,32,19,32,1,18,5,32,49,48,48,32,37,32
 db 32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32
 db 32,3,8,5,3,11,32,32,32,32,32,32,32,32,32,32
 db 32,18,9,7,8,20,32,(48+(EX>>28&15) if (EX>>28&15)<10 else (EX>>28&15)-9),(48+(EX>>24&15) if (EX>>24&15)<10 else (EX>>24&15)-9),(48+(EX>>20&15) if (EX>>20&15)<10 else (EX>>20&15)-9),(48+(EX>>16&15) if (EX>>16&15)<10 else (EX>>16&15)-9),(48+(EX>>12&15) if (EX>>12&15)<10 else (EX>>12&15)-9),(48+(EX>>8&15) if (EX>>8&15)<10 else (EX>>8&15)-9),(48+(EX>>4&15) if (EX>>4&15)<10 else (EX>>4&15)-9),(48+(EX>>0&15) if (EX>>0&15)<10 else (EX>>0&15)-9),32
 db 32,22,5,18,19,9,15,14,32,49,32,32,32,32,32,32
 db 32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32
 org 0x300
 db 0,0,0,0,0,0,0,0
 db 0,0,0,0,0,0,0,0
 db 0,0,0,0,0,0,0,0
 db 0,0,0,0,0,0,0,0
 db 0,0,0,0,0,0,0,0
 db 0,0,0,0,0,0,48,0
 db 0,0,0,0,0,0,120,0
 db 0,0,0,0,0,1,254,0
 db 0,12,0,0,0,0,204,0
 db 0,30,0,0,0,0,132,0
 db 0,127,128,0,0,0,0,0
 db 0,51,0,0,0,0,0,0
 db 0,33,0,1,128,0,0,0
 db 0,0,0,3,192,0,0,0
 db 0,0,0,7,224,0,0,0
 db 0,0,0,31,248,0,0,0
 db 0,0,0,127,254,0,0,0
 db 0,0,0,255,255,0,0,0
 db 0,0,0,25,152,0,0,0
 db 0,0,0,0,0,0,0,0
 db 0,56,0,0,0,0,56,0
 db 0,56,0,0,0,0,56,0
 db 0,16,0,0,0,0,16,0
 db 0,124,0,0,0,0,56,0
 db 0,146,0,0,0,0,84,0
 db 0,40,0,0,0,0,16,0
 db 0,68,0,0,0,0,40,0
 db 0,130,0,0,0,0,40,0
 db 5,85,85,85,85,85,85,80
 db 10,170,170,170,170,170,170,160
 db 0,0,0,0,0,0,0,0
 db 0,0,0,0,0,0,0,0
