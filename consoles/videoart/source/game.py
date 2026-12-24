# game.py: the VideoArt benchmark, written in 6805 instructions. Python only fills in what repeats: W(r) hands A over to register r of the drawing chip.
from data import *
STEPS=119
def W(r): return f"""  sta PA
  lda #{r}
  sta PC
  bclr 0,PB
  bset 0,PB
"""
WI=W # in place, for the loops that have to be fast
def W(r): return f"  jsr w{r}\n"
CMD,SIZE,DX,DY,XH,XL,YH,YL=0,3,5,7,8,9,10,11
LATCH="""  sta PC
  bset 1,PB
  bclr 1,PB
""" # A: page of the cartridge
ROM="""  stx PC
  clr DA
  bclr 4,PB
  lda PA
  bset 4,PB
  asr DA
""" # A = cartridge at X. A direction register reads as 255, so asr makes 255 out of it again
def db(l,n=16): return "\n".join("  db "+",".join(str(v&255) for v in l[i:i+n]) for i in range(0,len(l),n))+"\n"
SKY,HILLC,MOUNTC=9,6,8
ROADC,GRASS=8,11
FAR,UP=100,70 # the mountains are the same line, seen from another place and higher
def layer(up): # one colour of a moving line of hills: only the points between the old and the new line are drawn
    n="ri" if up else "fa"
    first=f"""  sub HILL,x
  beq {n}n
  bcs {n}n
  sta D
  lda HILL,x
""" if up else f"""  sta D
  lda HILL,x
  sub D
  beq {n}n
  bcs {n}n
  deca
  sta D
  lda HILL,x
"""
    return f"""  jsr setc
  lda V+4
  sta NI
  lda V+5
  sta OI
  clra
{W(XH)}  clr XX
{n}l: ldx NI
  lda HILL,x
  ldx OI
{first}  add V+6
{WI(YL)}  lda D
{WI(DY)}  lda XX
{WI(XL)}  lda #{0x12 if up else 0x14}
{WI(CMD)}{n}n: inc NI
  inc OI
  lda XX
  add #4
  sta XX
  bcc {n}l
  lda NI
  sub V+4
  bmi {n}e
  lda #1
{W(XH)}  bra {n}l
{n}e: rts
"""
FLY=[ # speed, start, row, picture, how many, size, colour, 1: to the right, 2: up and down, 4: stays at its start
 (1,30,186,"cl0",2,0x81,3,0),(1,95,150,"cl0",2,0x82,3,0),(2,10,170,"foe",1,0x43,4,2),(3,70,152,"foe",1,0x43,5,2),(2,90,188,"bird0",1,0x42,0,2),
 (4,20,166,"shot",1,0x41,14,1),(4,84,166,"shot",1,0x41,14,1),(1,18,158,"ship0",3,0x43,1,6)]
RUN=[ # speed, start, lane, picture, how many, colour, colour behind it
 (3,0,0,"post",1,3,ROADC),(3,32,0,"post",1,3,ROADC),(3,64,0,"post",1,3,ROADC),(3,96,0,"post",1,3,ROADC),
 (3,20,3,"bush",1,2,GRASS),(3,84,3,"post",1,7,GRASS),(3,52,4,"bush",1,2,GRASS),(3,116,4,"post",1,7,GRASS),
 (2,40,1,"car0",2,4,ROADC),(1,90,2,"car0",2,1,ROADC),(2,104,1,"car0",2,14,ROADC)]
SIZES=[(10,4),(8,3),(6,2),(5,2),(4,1),(3,1),(2,1)]
CROWDC=[14,9,10,12,3,11,13,15,9,14,10,12]
def source(expect,pages,texts):
    G=lambda n: NUM[n]
    s="\n".join(f"{k} = {v}" for k,v in pages.items())+f"""
PA = 0
PB = 1
PC = 2
DA = 4
DB = 5
DC = 6
TDR = 8
TCR = 9
RB = $40
T = $60
SC = $61
CK = $62
TK = $66
NXT = $67
LATE = $68
D = $50
NI = $51
OI = $52
XX = $53
TT = $54
OX = $71
OY = $72
G = $55
N = $56
E1 = $57
E2 = $58
V = $40
  org $80
start: rsp
  lda #$FD
  sta PB
  lda #$FF
  sta DA
  sta DB
  sta DC
  ldx #$60
clr1: clr 0,x
  incx
  cpx #$77
  bne clr1
  lda #194
  sta TDR
  clra
  sta TCR
  cli
  clra
{W(2)}  clra
{W(YH)}  lda #1
{W(1)}  clra
  jsr clear
  lda #{texts['title']&255}
  ldx #{texts['title']>>8}
  jsr print
  ldx #15
strip: stx XX
  jsr setc
  lda #128
  sta OY
  lda XX
  lsla
  lsla
  lsla
  sta OX
  jsr pos
  lda #$61
{W(SIZE)}  lda #11
{W(CMD)}  ldx XX
  decx
  bne strip
ti1: lda TK
  cmp #144
  bne ti1
scene: clr T
  lda SC
  lsla
  add SC
  tax
  jsr setups,x
  clr TK
  lda #3
  sta NXT
step: lda SC
  lsla
  add SC
  tax
  jmp steps,x ; ends at pace, the stack is short
pace: lda TK ; a step lasts three ticks of 1/36 second
  sub NXT
  bmi pace
  ldx SC
  tsta
  beq pa1
  add LATE,x
  bcc pa2
  lda #255
pa2: sta LATE,x
  lda TK
  sta NXT
pa1: lda NXT
  add #3
  sta NXT
  inc T
  lda T
  cmp #{STEPS}
  bne step
  inc SC
  lda SC
  cmp #4
  bne scene
  jmp result
tick: lda TDR
  add #194
  sta TDR
  clra
  sta TCR
  inc TK
  rti
{"".join(f'''w{r}: sta PA
  lda #{r}
  bra wr
''' for r in (0,1,2,3,5,7,8,9,10,11))}wr: sta PC
  bclr 0,PB
  bset 0,PB
  rts
rdy: clr DA ; waits until the drawing chip has finished
  lda #$10
  sta PC
rd1: bclr 0,PB
  lda PA
  bset 0,PB
  bit #4
  beq rd1
  asr DA
  rts
setc: jsr rdy ; X: colour, sent to the small colour chip in four parts
  clra
  sta PA
  bclr 2,PB
  bset 2,PB
  bset 1,PB
  bclr 2,PB
  bset 2,PB
  txa
  sta PA
  bclr 2,PB
  bset 2,PB
  lsra
  lsra
  sta PA
  bclr 2,PB
  bset 2,PB
  bclr 1,PB
  rts
clear: tax
  jsr setc
  lda #4
{W(CMD)}  jmp rdy
pos: jsr rdy ; OX, OY: the next place to draw
  lda OY
{W(YL)}  lda OX
  lsla
  lsla
{W(XL)}  lda OX
  rola
  rola
  rola
  and #3
{W(XH)}  rts
mix: add CK+3 ; A goes into the check number
  adc #0
  sta CK+3
  lsla
  rol CK+2
  rol CK+1
  rol CK
  lda CK+3
  rola
  sta CK+3
  rts
getc: lda E2 ; next letter of a text in the cartridge
{LATCH}  ldx E1
{ROM}  inc E1
  bne ge1
  inc E2
ge1: tsta
  rts
print: sta E1
  stx E2
pr1: jsr getc
  cmp #$FF
  beq pr9
  sta OY
  jsr getc
  sta OX
  jsr pos
  jsr getc
{W(SIZE)}  jsr getc
  tax
  jsr setc
pr2: jsr getc
  beq pr1
  bsr putc
  bra pr2
pr9: rts
putc: sta G
  jsr rdy
  lda G
{W(CMD)}  rts
draw: jsr rdy ; N pictures in a row, from G on
  lda G
{W(CMD)}  inc G
  dec N
  beq dr0
  bsr glue
  bra draw
glue: jsr rdy ; back over the empty column between two pictures
  lda #3
{W(CMD)}  lda #$16
{W(CMD)}  jsr rdy
  lda #2
{W(CMD)}dr0: rts
wipe: jsr rdy ; N empty fields
  lda #10
{W(CMD)}  dec N
  beq dr0
  bsr glue
  bra wipe
width: sta D ; size of the pictures to come
{W(SIZE)}  lda D
  lsra
  lsra
  lsra
  lsra
  deca
{W(DX)}  clc
  rts
times: sta TT ; TT = A, A = TT * X
  clra
tm1: add TT
  decx
  bne tm1
  rts
setups: jmp0 flight0
  jmp0 race0
  jmp0 crowd0
  jmp0 battle0
steps: jmp0 flight
  jmp0 race
  jmp0 crowd
  jmp0 battle

; ---------------- FLIGHT
flight0: lda #{SKY}
  jsr clear
  clr XX
fl1: ldx #{HILLC}
  jsr setc
  clr OY
  lda XX
  sta OX
  jsr pos
  ldx XX
  lda HILL,x
{W(DY)}  lda #$12
{W(CMD)}  ldx #{MOUNTC}
  jsr setc
  lda XX
  add #{FAR}
  tax
  lda HILL,x
  add #{UP}
  ldx XX
  sub HILL,x
{W(DY)}  lda #$12
{W(CMD)}  inc XX
  bpl fl1
  rts
rise:
{layer(1)}fall:
{layer(0)}flight: lda T
  beq fl4
  clr V+6
  lsla ; the hills: two points a step
  sta V+4
  deca
  deca
  sta V+5
  ldx #{HILLC}
  jsr rise
  ldx #{MOUNTC}
  jsr fall
  brset 0,T,fl4
  lda #{UP} ; the mountains: one point in two steps
  sta V+6
  lda T
  lsra
  add #{FAR}
  sta V+4
  deca
  sta V+5
  ldx #{MOUNTC}
  jsr rise
  ldx #{SKY}
  jsr fall
fl4: clr OI
fl5: ldx #{SKY}
  jsr setc
  lda T
  deca
  bsr place
  bcs fl6
  jsr wipe
fl6: ldx OI
  ldx FLY+6,x
  jsr setc
  lda T
  bsr place
  bcs fl7
  jsr draw
fl7: lda OX
  jsr mix
  lda OY
  jsr mix
  lda OI
  add #8
  sta OI
  cmp #{8*len(FLY)}
  bne fl5
  jmp pace
place: ldx OI ; where thing OI is at time A. Carry: not in the picture
  sta TT
  ldx FLY,x
  jsr times
  ldx OI
  add FLY+1,x
  brset 0,TT,pl0
pl0: sta D
  lda FLY+7,x
  sta NI
  lda D
  brset 0,NI,pl1
  coma
pl1: and #127
  brclr 2,NI,pl2
  lda FLY+1,x
pl2: sta OX
  clra
  brclr 1,NI,pl3
  lda TT
  lsla
  add FLY+1,x
  and #63
  tax
  lda SIN,x
  ldx OI
pl3: add FLY+2,x
  sta OY
  lda FLY+3,x
  sta G
  lda FLY+4,x
  sta N
  jsr pos
  ldx OI
  lda FLY+5,x
  bra width

; ---------------- RACE
race0: lda #{SKY}
  jsr clear
  clr OY
ra1: ldx #{GRASS}
  jsr setc
  clr OX
  jsr pos
  lda #255
{W(DX)}  lda #$10
{W(CMD)}  jsr rdy
  lda #$10
{W(CMD)}  ldx #{ROADC}
  jsr setc
  clra
  bsr middle
  ldx OY
  sub WIDE,x
  sta OX
  jsr pos
  ldx OY
  lda WIDE,x
  lsla
  lsla
  deca
{W(DX)}  lda #$10
{W(CMD)}  jsr rdy
  lda #$10
{W(CMD)}  inc OY
  lda OY
  cmp #{HOR}
  bne ra1
  rts
bend: tax ; A = page of the bend at time A
  lda #TABP+1
{LATCH}{ROM}  add #ROADP
  rts
middle: bsr bend ; A = middle of the road in row OY at time A
{LATCH}  ldx OY
{ROM}  rts
race: lda T
  jsr bend
  sta V ; page of the bend now
  lda T
  beq ra9
  deca
  jsr bend
  sta V+1 ; and before
  cmp V
  beq ra9
  ldx #{GRASS}
  clr V+2
  jsr edges
  ldx #{ROADC}
  inc V+2
  jsr edges
ra9: clr OI
ra8: ldx OI
  ldx RUN+6,x
  jsr setc
  lda T
  beq ra5
  deca
  jsr spot
  bcs ra5
  jsr wipe
ra5: ldx OI
  ldx RUN+5,x
  jsr setc
  lda T
  jsr spot
  bcs ra6
  jsr draw
ra6: lda OX
  jsr mix
  lda OY
  jsr mix
  bsr next
  bne ra8
  bra own
next: lda OI
  add #7
  sta OI
  cmp #{7*len(RUN)}
  rts
own:
  ldx #12 ; the own car
  jsr setc
  lda #49
  sta OX
  lda #3
  sta OY
  jsr pos
  lda #$C4
  jsr width
  lda #{G("car0")}
  sta G
  lda #2
  sta N
  jsr draw
  jmp pace
edges: jsr setc ; one colour of the moving edges: V+2 = 0 grass, 1 road
  jsr rdy
  lda #{HOR-1}
  sta OY
ed1: lda V+1
{LATCH}  ldx OY
  stx PC
  clr DA
  bclr 4,PB
  lda PA
  sta D
  lda V
{LATCH}  stx PC
  lda PA
  bset 4,PB
  asr DA
  cmp D
  beq ed9
  bcs ed3
  sub D ; to the right
  sta N
  lda D
  brclr 0,V+2,ed5
ed4: add WIDE,x
  bra ed6
ed3: sta E1 ; to the left
  lda D
  sub E1
  sta N
  lda E1
  brclr 0,V+2,ed4
ed5: sub WIDE,x
ed6: sta OX
  lda N
  lsla
  lsla
  deca
{WI(DX)}  txa
{WI(YL)}  lda OX
  lsla
  lsla
{WI(XL)}  lda OX
  rola
  rola
  rola
  and #3
{WI(XH)}  lda #$10
{WI(CMD)}ed9: dec OY
  bpl ed1
  rts
spot: ldx OI ; where thing OI of the road is at time A. Carry: not in the picture
  ldx RUN,x
  jsr times
  ldx OI
  add RUN+1,x
  ora #128
  tax
  lda #TABP+1
{LATCH}{ROM}  sta OY
  lsra
  lsra
  lsra
  lsra
  sta D ; how far away, 0 to 6
  lda TT
  jsr middle
  sta OX
  ldx OI
  lda RUN+2,x
  beq sp4
  ldx OY
  cmp #3
  bcs sp1
  sta E1
  lda WIDE,x
  lsra
  lsra
  add WIDE,x
  add #9
  bra sp2
sp1: sta E1
  lda WIDE,x
  lsra
  lsra
  add #1
sp2: brset 0,E1,sp3
  add OX
  sta OX
  bra sp4
sp3: nega
  add OX
  sta OX
sp4: ldx OI
  lda RUN+3,x
  sta G
  lda RUN+4,x
  sta N
  ldx D
  cmp #2
  bne sp5
  lda HALF2,x
  bra sp6
sp5: lda HALF1,x
sp6: nega
  add OX
  sta OX
  bmi sp9
  jsr pos
  ldx D
  lda SIZES,x
  jmp width
sp9: sec
  rts

; ---------------- CROWD
crowd0: clra
  jsr clear
  lda #$42
{W(SIZE)}  rts
crowd: lda T ; half of the ten rows take a step
  and #1
  sta OI
cr1: ldx OI
  lda ROWY,x
  sta OY
  clrx
  jsr setc
  ldx OI
  lda T
  lsra
  add ROWP,x
  sta D
  deca
  bsr where
  lda #21
  sta N
cr3: jsr rdy
  lda #10
{W(CMD)}  dec N
  bne cr3
  ldx OI
  ldx ROWC,x
  jsr setc
  lda D
  bsr where
  lda OX
  jsr mix
  lda E1
  jsr mix
  lda #21
  sta N
cr2: lda E1
  lsla
  and #6
  sta G
  lda T
  lsra
  add N
  and #1
  add G
  add #{G("w0a")}
  sta G
  jsr rdy
  lda G
{W(CMD)}  inc E1
  dec N
  bne cr2
  lda OI
  add #2
  sta OI
  cmp #10
  bcs cr1
  jmp pace
where: ldx #255 ; A: how far a row has walked. E1: first person, OX: its place
wh1: incx
  sub #6
  bcc wh1
  add #6
  sta OX
  stx E1
  brset 1,OI,wh2
  neg E1
  bra wh3
wh2: lda #5
  sub OX
  sta OX
wh3: jmp pos

; ---------------- BATTLE
battle0: clra
  jsr clear
  ldx #7
  jsr setc
  lda #0
ba0: sta OY
  clr OX
  jsr pos
  lda #255
{W(DX)}  lda #$10
{W(CMD)}  jsr rdy
  lda #$10
{W(CMD)}  lda OY
  inca
  cmp #104
  bne ba0
  ldx #31
ba1: clr RB,x
  decx
  bpl ba1
  rts
PX = $6D
PY = $6E
AN = $6F
SX = $70
SY = $71
QX = $72
QY = $73
IX = $74
IY = $75
MP = $76
I = $6C
battle: lda #PATHP
{LATCH}  ldx T
{ROM}  sta PX
  jsr mix
  lda #PATHP+1
{LATCH}  ldx T
{ROM}  sta PY
  lda #PATHP+2
{LATCH}  ldx T
{ROM}  sub #32
  sta AN
  clr I
ray: lda I ; 32 rays, each goes from field to field to the first wall
  lsla
  add AN
  tax
  lda #TABP
{LATCH}{ROM}  sta QX
  txa
  sub #64
  tax
  bmi ry1
  lda #255 ; to the left
  sta IX
  lda PX
  bra ry2
ry1: lda #1
  sta IX
  lda PX
  coma
ry2: and #15
  sta SX
  lda #TABP
{LATCH}{ROM}  sta QY
  txa
  add #64
  bmi ry3
  lda #16
  sta IY
  lda PY
  coma
  bra ry4
ry3: lda #$F0
  sta IY
  lda PY
ry4: and #15
  sta SY
{"".join(f'''  lda QQ
  lsra
  lsr SS
  bcc m{q}0
  add QQ
m{q}0: rora
  lsr SS
  bcc m{q}1
  add QQ
m{q}1: rora
  lsr SS
  bcc m{q}2
  add QQ
m{q}2: rora
  lsr SS
  bcc m{q}3
  add QQ
m{q}3: rora
  sta SS
'''.replace("QQ","Q"+q).replace("SS","S"+q) for q in "XY")}  lda PX
  lsra
  lsra
  lsra
  lsra
  sta MP
  lda PY
  and #$F0
  ora MP
  sta MP
dd1: lda SX
  cmp SY
  bcc dd2
  add QX
  bcc dd3
  lda #255
dd3: sta SX
  lda MP
  add IX
  sta MP
  tax
  lda MAP,x
  beq dd1
  lda SX
  sub QX
  bra dd5
dd2: lda SY
  add QY
  bcc dd4
  lda #255
dd4: sta SY
  lda MP
  add IY
  sta MP
  tax
  lda MAP,x
  beq dd1
  inc MP
  lda SY
  sub QY
  sta SY
  lda #1
  sta IY
  lda SY
  bra dd6
dd5: clr IY
dd6: sta SY ; how far
  ldx MP
  brclr 0,IY,dd7
  decx
dd7: lda MAP,x
  deca
  lsla
  ora IY
  sta IY ; which wall and which side
  lda I
  sub #16
  bpl dd8
  coma
dd8: add #HALFP
{LATCH}  ldx SY
{ROM}  sta SX ; half its height, by two
  jsr mix
NEW = SX
OLD = QX
ST = QY
LN = SY
KEEP = IX
  lda IY
  lsra
  rora
  rora
  ora NEW
  sta KEEP
  ldx I
  lda RB,x
  sta MP
  and #63
  sta OLD
  lda KEEP
  sta RB,x
  lda MP
  cmp #$3F
  bne dr0b
  lda KEEP ; the robot stood here: everything new
  eor #$C0
  sta MP
  lda #52
  sta OLD
dr0b: lda NEW
  sub OLD
  beq dr5
  bcs dr1
  lda KEEP ; it grows
  eor MP
  and #$C0
  bne dr6
  lda NEW
  sub OLD
  bsr len
  ldx IY
  ldx WALLC,x
  jsr setc
  lda OLD
  bsr upper
  lda NEW
  bsr lower
  bra dr9
dr1: nega
  bsr len
  clrx
  jsr setc
  lda NEW
  bsr upper
  ldx #7
  jsr setc
  lda OLD
  bsr lower
dr5: lda KEEP
  eor MP
  and #$C0
  beq dr9
dr6: lda NEW
  lsla
  lsla
  deca
  sta LN
  ldx IY
  ldx WALLC,x
  jsr setc
  lda NEW
  bsr lower
dr9: inc I
  lda I
  cmp #32
  beq robot
  jmp ray
robot: ldx #14
  jsr setc
  lda T
  lsla
  and #63
  tax
  lda SIN,x
  asra
  add #14
  sta I ; its first ray
  lsla
  lsla
  sta OX
  lda T
  and #63
  tax
  lda SIN,x
  asra
  asra
  add #7
  sta MP ; its size
  lsla
  lsla
  nega
  add #104
  sta OY
  jsr pos
  lda MP
{W(SIZE)}  lda #{G("robot")}
{W(CMD)}  ldx I
  lda #$3F
  sta RB,x
  sta RB+1,x
  sta RB+2,x
  sta RB+3,x
  sta RB+4,x
gun: ldx #13
  jsr setc
  lda #54
  sta OX
  clr OY
  jsr pos
  lda #$F5
{W(SIZE)}  lda #{G("gun")}
{W(CMD)}  jsr rdy
  jmp pace
len: lsla
  deca
  sta LN
  rts
upper: lsla
  add #104
  bra seg
lower: lsla
  sta ST
  lda #104
  sub ST
seg: sta ST ; four lines from ST on, LN + 1 points high
  jsr rdy
  lda ST
{WI(YL)}  lda LN
{WI(DY)}  lda I
  lsla
  lsla
  lsla
  lsla
  sta ST
{WI(XL)}  lda I
  lsra
  lsra
  lsra
  lsra
{WI(XH)}  lda #$12
{WI(CMD)}{"".join(f'''  jsr rdy
  lda ST
  add #{4*k}
{WI(XL)}  lda #{0x14 if k&1 else 0x12}
{WI(CMD)}''' for k in (1,2,3))}  rts

; ---------------- the page with the result
result: clra
  jsr clear
  lda #{texts['result']&255}
  ldx #{texts['result']>>8}
  jsr print
  lda #$42
{W(SIZE)}  clr SC
re1: ldx SC
  lda REY,x
  sta OY
  lda #66
  sta OX
  jsr pos
  ldx #14
  jsr setc
  ldx SC ; pictures a second by ten = {STEPS*360} / ({STEPS*3} + ticks too late)
  lda #{STEPS*3&255}
  add LATE,x
  sta D
  lda #1
  adc #0
  sta NI
  lda #{STEPS*360>>8}
  sta XX
  lda #{STEPS*360&255}
  sta TT
  clr G
re2: lda TT
  sub D
  sta TT
  lda XX
  sbc NI
  sta XX
  bcs re3
  inc G
  bra re2
re3: lda G
  ldx #$2F
re4: incx
  sub #100
  bcc re4
  add #100
  sta D
  txa
  jsr putc
  lda D
  ldx #$2F
re5: incx
  sub #10
  bcc re5
  add #$3A
  sta D
  txa
  jsr putc
  lda #$2E
  jsr putc
  lda D
  jsr putc
  inc SC
  lda SC
  cmp #4
  bne re1
  lda #88
  sta OY
  lda #60
  sta OX
  jsr pos
  ldx #3
  jsr setc
  clr SC
re6: ldx SC
  lda CK,x
  lsra
  lsra
  lsra
  lsra
  bsr hex
  ldx SC
  lda CK,x
  and #15
  bsr hex
  inc SC
  lda SC
  cmp #4
  bne re6
  ldx #3
re7: lda CK,x
  cmp WANT,x
  bne re8
  decx
  bpl re7
  lda #{texts['ok']&255}
  ldx #{texts['ok']>>8}
  bra re9
re8: lda #{texts['bad']&255}
  ldx #{texts['bad']>>8}
re9: jsr print
stay: bra stay
hex: add #$30
  cmp #$3A
  bcs hx1
  add #7
hx1: jmp putc
REY: db 166,148,130,112
WANT: db {",".join(str(v) for v in expect)}
WALLC: db 4,15,2,11
SIZES: {db([(p<<4|q) for p,q in SIZES]).strip()}
HALF1: {db([round(5*p/8) for p,q in SIZES]).strip()}
HALF2: {db([round(10*p/8) for p,q in SIZES]).strip()}
ROWY: {db([21*r+1 for r in range(10)]).strip()}
ROWP: {db([7*r+3 for r in range(12)]).strip()}
ROWC: {db(CROWDC).strip()}
FLY:
"""
    for a,b,c,p,n,z,k,f in FLY: s+=db([a,b,c,G(p),n,z,k,f])
    s+="RUN:\n"
    for a,b,c,p,n,k,h in RUN: s+=db([a,b,c,G(p),n,k,h])
    s+="SIN:\n"+db(SIN)+"WIDE:\n"+db(WIDE)
    s+="codeend:\n  org $E00\nHILL:\n"+db(HILL)+"MAP:\n"+db(MAP[:0xF8])+"  org $FF8\n  dw tick,start,start,start\n"
    s=s.replace("sub HILL,x\n  beq","sub HILL,x\n  beq")
    return s
