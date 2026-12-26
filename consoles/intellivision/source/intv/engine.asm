; engine.asm : shows the scenes. Every picture: the interrupt writes what the last step got ready, then the main program counts the next step
mx = $2F0
my = $2F8
ma = $300
ready = $308	; 1: a step waits for the interrupt
cardp = $309
cellp = $30A
step = $30B
evp = $30C
rs = $30D
ck = $30E
ch = $30F
tick = $310
mpos = $311	; place in the music, in pictures
mnp = $312
mcnt = $313
trk = $314
shows = $315
scn = $316
tsec = $317
worst = $318
frm = $319
t1 = $31A
t2 = $31B
t3 = $31C
t4 = $31D
nmob = $31E
last = $31F
spk = $320	; 3 sparks: x y vx vy life
sprp = $330	; 6 springs: place, speed
stack = $33D
; bytes
fpsl = $110	; 4 times: average low, high, lowest
	org $5000
	dw lo(zero),hi(zero),lo(zero),hi(zero),lo(main0),hi(main0),lo(zero),hi(zero),lo(ones),hi(ones),lo(name0),hi(name0)
	dw $3C0
zero:	dw 0,0
ones:	dw 1,1,1,1,1
name0:	dw 126,80,85,82,77,65,82,75,0
main0:	dis
	nop
	mvii #stack,sp
	mvii #$102,r4
	clrr r0
	mvii #$EE,r1
@1:	mvo@ r0,r4
	decr r1
	bneq @1
	mvii #$2F0,r4
	mvii #$4C,r1
@2:	mvo@ r0,r4
	decr r1
	bneq @2
	mvii #isr,r0
	mvo r0,$100
	swap r0
	mvo r0,$101
	mvii #$38,r0
	mvo r0,$1F8
	clrr r0
	mvo r0,shows
	eis
	j main
; ---- the end of every picture
isr:	pshr r5
	mvi shows,r0
	tstr r0
	beq @1
	mvo r0,$20
@1:	mvo r0,$21		; two colours for each sign
	clrr r0
	mvo r0,$2C
	mvo r0,$30
	mvo r0,$31
	mvo r0,$32
	mvi ready,r0
	tstr r0
	beq @9
	mvii #mx,r4
	clrr r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi@ r4,r0
	mvo@ r0,r5
	mvi cardp,r3
	tstr r3
	beq @5
	jsr r5,cards
@5:	mvi cellp,r4
	tstr r4
	beq @8
	jsr r5,cells
@8:	clrr r0
	mvo r0,cardp
	mvo r0,cellp
	mvo r0,ready
@9:	mvi tick,r0
	incr r0
	mvo r0,tick
; music
	mvi mpos,r1
	tstr r1
	beq @m9
	cmpi #3000,r1
	bge @m8
	movr r1,r2
	slr r2
	addi #mlev,r2
	mvi@ r2,r2		; four loudnesses
	incr r1
	mvo r1,mpos
	mvi mcnt,r0
	decr r0
	bpl @m3
	mvi mnp,r4
	mvi@ r4,r0
	mvo r0,$1F0
	swap r0
	mvo r0,$1F4
	mvi@ r4,r0
	mvo r0,$1F1
	swap r0
	mvo r0,$1F5
	mvi@ r4,r0
	mvo r0,$1F2
	swap r0
	mvo r0,$1F6
	mvo r4,mnp
	mvii #4,r0
@m3:	mvo r0,mcnt
	movr r2,r0
	swap r0
	andi #15,r0
	mvo r0,$1FC		; B
	movr r2,r3
	swap r2
	slr r2,2
	slr r2,2
	andi #15,r2
	mvo r2,$1FB		; A
	movr r3,r2
	slr r2,2
	slr r2,2
	andi #15,r2		; C
	andi #15,r3		; noise, on the third voice too: the louder of the two counts
	mvii #$38,r0
	tstr r3
	beq @m5
	mvii #$18,r0
	cmpr r3,r2
	bge @m5
	movr r3,r2
@m5:	mvi scn,r1
	cmpi #2,r1
	bneq @m6
	xori #4,r0		; here the third voice is drum or microphone, never a tone of the music
	mvi mpos,r1
	subi #1500,r1
	bmi @m6
	cmpi #629,r1
	bge @m6
	addi #mfart,r1
	mvi@ r1,r1
	tstr r1
	beq @m6
	mvo r1,$1F2		; what the microphone says
	swap r1
	movr r1,r3
	andi #15,r1
	mvo r1,$1F6
	slr r3,2
	slr r3,2
	andi #15,r3
	movr r3,r2
	mvii #$38,r0
@m6:	mvo r2,$1FD
	mvo r0,$1F8
	mvii #9,r0
	mvo r0,$1F9
	pulr pc
@m8:	clrr r0
	mvo r0,$1FB
	mvo r0,$1FC
	mvo r0,$1FD
@m9:	pulr pc
; r3: list of places and pictures of signs
cards:	pshr r5
@0:	mvi@ r3,r5
	tstr r5
	beq @9
	incr r3
	mvi@ r3,r2
	incr r3
@1:	mvi@ r3,r4
	incr r3
	card
	decr r2
	bneq @1
	b @0
@9:	pulr pc
; r4: list of places and values
cells:	pshr r5
@0:	mvi@ r4,r5
	tstr r5
	beq @9
	mvi@ r4,r1
@1:	mvi@ r4,r0
	mvo@ r0,r5
	decr r1
	bneq @1
	b @0
@9:	pulr pc
; ---- one step of what is counted
logic:	pshr r5
	mvii #sprp,r3
	mvii #6,r2
	mvo r2,t1
	mvi sprp+10,r5		; the spring beside it
@1:	mvi@ r3,r0		; place
	incr r3
	mvi@ r3,r1		; speed
	movr r1,r2
	sar r2,2
	sar r2,2
	subr r2,r1
	movr r0,r2
	sar r2,2
	sar r2,2
	sar r2,2
	subr r2,r1
	movr r0,r2
	subr r5,r2
	cmpi #128,r2
	bge @2
	cmpi #-127,r2
	blt @2
	tstr r2
	bmi @3
	addi #24,r1
	b @2
@3:	subi #24,r1
@2:	movr r0,r5
	jsr r4,rnd		; (keeps r0 r1 r3 r5)
	andi #15,r2
	addr r2,r1
	subi #8,r1
	mvo@ r1,r3
	decr r3
	addr r1,r0
	mvo@ r0,r3
	incr r3
	incr r3
	mvi ck,r2
	sllc r2
	adcr r2
	addr r0,r2
	mvo r2,ck
	mvi ch,r2
	sllc r2
	adcr r2
	xorr r1,r2
	mvo r2,ch
	mvi t1,r2
	decr r2
	mvo r2,t1
	bneq @1
; sparks
	mvii #spk,r3
	mvii #3,r0
	mvo r0,t1
@5:	movr r3,r4
	addi #4,r4
	mvi@ r4,r0
	tstr r0
	bneq @6
	mvi step,r1		; born, one after the other
	andi #31,r1
	bneq @7
	jsr r4,rnd
	movr r2,r0
	andi #$7F,r0
	addi #16,r0
	swap r0
	movr r3,r4
	mvo@ r0,r4
	jsr r4,rnd
	movr r2,r0
	andi #$3F,r0
	addi #30,r0
	swap r0
	movr r3,r4
	incr r4
	mvo@ r0,r4
	jsr r4,rnd
	movr r3,r4
	addi #2,r4
	movr r2,r0
	andi #$FF,r0
	subi #128,r0
	mvo@ r0,r4
	mvii #-90,r0
	mvo@ r0,r4
	mvii #90,r0
	mvo@ r0,r4
	b @7
@6:	decr r0
	decr r4
	mvo@ r0,r4
	subi #2,r4
	mvi@ r4,r1
	addi #3,r1
	decr r4
	mvo@ r1,r4
	movr r3,r4
	incr r4
	mvi@ r4,r2
	addr r1,r2
	decr r4
	mvo@ r2,r4
	mvi@ r4,r1
	mvi@ r3,r2
	addr r1,r2
	mvo@ r2,r3
	mvi ck,r0
	addr r2,r0
	mvo r0,ck
@7:	addi #5,r3
	mvi t1,r0
	decr r0
	mvo r0,t1
	bneq @5
; the first spark is seen
	mvi spk+4,r0
	tstr r0
	beq @8
	mvi spk,r0
	swap r0
	andi #$FF,r0
	beq @8
	cmpi #167,r0
	bge @8
	addi #$200,r0
	mvo r0,mx+7
	mvi spk+1,r0
	swap r0
	andi #$7F,r0
	addi #$100,r0
	mvo r0,my+7
	mvii #$81F,r0		; card 3, white
	mvo r0,ma+7
	pulr pc
@8:	clrr r0
	mvo r0,mx+7
	pulr pc
rnd:	mvi rs,r2
	slr r2
	mvo r2,t2
	mvi rs,r2
	andi #1,r2
	beq @1
	mvi t2,r2
	xori #$B400,r2
	mvo r2,rs
	jr r4
@1:	mvi t2,r2
	mvo r2,rs
	jr r4
; ---- the scene's own list of what happens
events:	pshr r5
	mvi evp,r4
	mvi@ r4,r1
	movr r1,r0
	andi #$3FF,r0
	cmp step,r0
	bneq @9
	movr r1,r0
	andi #$400,r0
	beq @1
	mvi@ r4,r0
	mvo r0,cardp
@1:	movr r1,r0
	andi #$800,r0
	beq @2
	mvi@ r4,r0
	mvo r0,cellp
@2:	andi #$1000,r1
	beq @3
	mvi@ r4,r2
	mvo r4,evp
	movr r2,r4
	jsr r5,fill
	pulr pc
@3:	mvo r4,evp
@9:	pulr pc
fill:	pshr r5
	mvii #mx,r5
	mvi nmob,r1
@5:	mvi@ r4,r0
	mvo@ r0,r5
	decr r1
	bneq @5
	mvii #my,r5
	mvi nmob,r1
@6:	mvi@ r4,r0
	mvo@ r0,r5
	decr r1
	bneq @6
	mvii #ma,r5
	mvi nmob,r1
@7:	mvi@ r4,r0
	mvo@ r0,r5
	decr r1
	bneq @7
	pulr pc
; ---- figures that walk: a place for every fourth step, between them a straight line
walk:	pshr r5
	mvi trk,r4
	tstr r4
	beq @9
@1:	mvi@ r4,r1		; number
	tstr r1
	bmi @9
	mvo r1,t1
	mvi@ r4,r2		; places
	mvi step,r0
	slr r0,2
	addr r0,r2
	mvi@ r2,r0
	incr r2
	mvi@ r2,r3
	mvo r0,t2
	mvo r3,t3
	tstr r0
	beq @8
	tstr r3
	beq @8
	swap r0
	andi #$FF,r0
	swap r3
	andi #$FF,r3
	jsr r5,mid
	add@ r4,r0
	mvii #mx,r2
	add t1,r2
	mvo@ r0,r2
	mvi t2,r0
	andi #$FF,r0
	mvi t3,r3
	andi #$FF,r3
	jsr r5,mid
	add@ r4,r0
	mvii #my,r2
	add t1,r2
	mvo@ r0,r2
	mvi@ r4,r0
	mvii #ma,r2
	add t1,r2
	mvo@ r0,r2
	b @1
@8:	addi #3,r4
	mvii #mx,r2
	add t1,r2
	clrr r0
	mvo@ r0,r2
	b @1
@9:	pulr pc
; r0 + (r3-r0)*(step and 3)/4 -> r0
mid:	subr r0,r3
	sll r0,2
	mvi step,r1
	andi #3,r1
	beq @2
@1:	addr r3,r0
	decr r1
	bneq @1
@2:	slr r0,2
	jr r5
; ---- wait until the interrupt has shown the step
sync:	mvi ready,r0
	tstr r0
	bneq sync
	jr r5
; ---- begin scene r1
begin:	pshr r5
	mvo r1,scn
	clrr r0
	mvo r0,shows
	mvo r0,trk
	mvi tick,r1
@0:	cmp tick,r1
	beq @0
	mvii #mx,r4
	clrr r0
	mvii #24,r1
@1:	mvo@ r0,r4
	decr r1
	bneq @1
	mvi scn,r1
	addi #scs,r1
	mvi@ r1,r4
	mvi@ r4,r0
	mvo r0,t4
	mvi@ r4,r3
	mvi@ r4,r0
	mvo r0,evp
	mvi@ r4,r0
	mvo r0,nmob
	mvi@ r4,r0
	mvo r0,trk
	dis
	jsr r5,cards		; the screen is off: there is time
	mvi t4,r4
	jsr r5,cells
	eis
	clrr r0
	mvo r0,step
	jsr r5,events
	jsr r5,walk
	mvii #1,r0
	mvo r0,ready
	jsr r5,sync
	pulr pc
; ---- the four scenes
scene:	pshr r5
	mvi tick,r0
	mvo r0,frm
	jsr r5,begin
	mvi scn,r0
	addi #$1D35,r0
	mvo r0,rs
@1:	mvi tick,r0		; 29 pictures of black
	sub frm,r0
	cmpi #29,r0
	blt @1
	mvii #1,r0
	mvo r0,shows
	mvi tick,r0
	mvo r0,frm
	mvo r0,last
	clrr r0
	mvo r0,worst
	mvo r0,tsec
@2:	jsr r5,logic
	jsr r5,events
	jsr r5,walk
	mvii #1,r0
	mvo r0,ready
	jsr r5,sync
	mvi tsec,r0
	incr r0
	mvo r0,tsec
	cmpi #60,r0
	bneq @4
	clrr r0
	mvo r0,tsec
	mvi tick,r0
	movr r0,r1
	sub last,r0
	mvo r1,last
	cmp worst,r0
	ble @4
	mvo r0,worst		; the longest 60 steps
@4:	mvi step,r0
	incr r0
	mvo r0,step
	cmpi #600,r0
	bneq @2
; 36000/t is ten times the average (600 steps in t pictures of 1/60 second: 600*60*10/t)... in two halves
	mvi scn,r3
	sll r3,2
	addi #fpsl,r3
	mvi tick,r1
	sub frm,r1
	mvii #36000,r0
	jsr r5,div		; whole pictures a second... r2, rest r0
	mvo@ r2,r3
	incr r3
	movr r0,r1		; ten times the rest
	sll r0,2
	addr r1,r0
	addr r0,r0
	mvi tick,r1
	sub frm,r1
	jsr r5,div
	mvo@ r2,r3
	incr r3
	mvi worst,r1
	mvii #3600,r0
	jsr r5,div
	mvo@ r2,r3
	pulr pc
; r0/r1 -> r2, rest r0, no signs
div:	clrr r2
@1:	cmpr r1,r0
	bnc @2
	subr r1,r0
	incr r2
	b @1
@2:	jr r5
; r0 in two figures to r3
two:	pshr r5
	mvii #10,r1
	jsr r5,div
	addi #dig,r2
	mvi@ r2,r2
	mvo@ r2,r3
	incr r3
	addi #dig,r0
	movr r0,r2
	mvi@ r2,r0
	mvo@ r0,r3
	incr r3
	pulr pc
; r0 in four signs to r3
hex4:	pshr r5
	mvii #4,r1
@1:	movr r0,r2
	swap r2
	slr r2,2
	slr r2,2
	andi #15,r2
	addi #dig,r2
	mvi@ r2,r2
	mvo@ r2,r3
	incr r3
	sll r0,2
	sll r0,2
	decr r1
	bneq @1
	pulr pc
main:	mvii #4,r1
	jsr r5,begin
	mvii #1,r0
	mvo r0,shows
	mvo r0,mpos
	mvii #mnote,r0
	mvo r0,mnp
	mvi tick,r1
	addi #240,r1
@1:	cmp tick,r1
	bgt @1
	clrr r1
@2:	mvo r1,scn
	jsr r5,scene
	mvi scn,r1
	incr r1
	cmpi #4,r1
	bneq @2
	mvii #5,r1
	jsr r5,begin
	clrr r2
@3:	mvo r2,t3
	movr r2,r1		; row 2+k of the screen
	sll r1,2
	movr r1,r3
	sll r3,2
	addr r1,r3		; 20*k
	addi #$200+48,r3
	mvi t3,r1
	sll r1,2
	addi #fpsl,r1
	mvi@ r1,r0
	incr r1
	pshr r1
	jsr r5,two
	mvi dig+16,r0
	mvo@ r0,r3
	incr r3
	pulr r1
	mvi@ r1,r2
	incr r1
	pshr r1
	addi #dig,r2
	mvi@ r2,r2
	mvo@ r2,r3
	addi #5,r3
	pulr r1
	mvi@ r1,r0
	jsr r5,two
	mvi t3,r2
	incr r2
	cmpi #4,r2
	bneq @3
	mvii #$200+206,r3
	mvi ch,r0
	jsr r5,hex4
	mvi ck,r0
	jsr r5,hex4
	mvi ch,r0
	cmpi #EXPECTH,r0
	bneq @5
	mvi ck,r0
	cmpi #EXPECTL,r0
	beq @6
@5:	mvi notl,r4
	jsr r5,cells
@6:	mvii #1,r0
	mvo r0,shows
@7:	b @7
