| rom.s : an own start program for the emulator Mu (Palm m515). It is no Palm OS: it only takes one program from the emulator and
| starts it, and knows just the few calls that the benchmark makes. All made new.
	.equ REG,0xFFFFF000
	.org 0
	.long 0x00080000, 0x10000000+start
start:	move.w #0x2700,%sr
	lea REG,%a5
	move.w #0x8000,0x100(%a5)	| ROM at 0x10000000
	move.w #0x000B,0x110(%a5)
	move.w #0xFFC0,0x102(%a5)	| picture chip at 0x1FF80000
	move.w #0x0003,0x112(%a5)
	move.w #0x0000,0x106(%a5)	| memory at 0
	move.w #0x0040,0x10A(%a5)
	move.w #0x0203,0x116(%a5)
	move.w #0x8000,0xC02(%a5)
	move.w #0x8018,0xC04(%a5)
	move.b #0x83,0x42B(%a5)		| clock for the picture chip
	move.w #0x2480,0x200(%a5)
	move.w #0,0xB0A(%a5)		| no watchdog
	lea 0x80000,%sp
	movem.l kept,%d5-%d7		| a program from the time before? The emulator keeps the memory in a file
	lea 0x400,%a0			| clear memory
	move.w #0x7FFF,%d0
1:	clr.l (%a0)+
	dbra %d0,1b
	move.l #0x10000000+trap,0xBC
	move.l #0x10000000+irq,0x118	| level 6
	move.l #0x40000,heap
	cmp.l #0x50426D6B,%d5
	bne 1f
	movem.l %d5-%d7,kept
	move.l %d6,prog
	move.l %d7,heap
1:	bsr screen
	move.b #0x40,0x300(%a5)
	move.w #0,0x602(%a5)		| timer 1: 32768 / 328 = 100 times a second
	move.w #328,0x604(%a5)
	move.w #0x0019,0x600(%a5)
	move.l #0x00FFFFFD,0x304(%a5)
	move.w #0x2000,%sr
wait:	cmp.l #0x50426D6B,kept
	bne 1f
	cmp.l #850,ticks		| the emulator skips the first 8 seconds
	bhs 2f
1:	tst.w go
	beq wait
2:	clr.l kept
	clr.w go
	move.l prog,%a0
	lea 0x7F000,%sp
	move.l #0x50426D6B,kept
	jsr (%a0)
3:	stop #0x2000
	bra 3b

screen:	lea 0x1FF80000,%a0
	lea regs(%pc),%a1
1:	move.w (%a1)+,%d0
	bmi 2f
	move.w (%a1)+,%d1
	move.b %d1,(%a0,%d0.w)
	bra 1b
2:	lea 0x1FFA0000,%a0
	move.w #0x1FFF,%d0
3:	clr.l (%a0)+
	dbra %d0,3b
	rts
| place 0 of the colours is light, 1 is dark
regs:	.word 0xA0,0, 0x10,0x40, 0x70,0, 0x71,0, 0x74,0, 0x75,0, 0x76,0, 0x78,5, 0x79,0
	.word 0x08,0xE0, 0x09,0xF0, 0x0A,0xE0, 0x0B,0, 0x08,0x20, 0x09,0x18, 0x0A,0x10, 0x0B,1
	.word 0xA8,0x30, 0xAC,0x30, -1

irq:	addq.l #1,ticks
	tst.w 0xFFFFF60A
	clr.w 0xFFFFF60A
	tst.w quiet
	beq 1f
	subq.w #1,quiet
	bne 1f
	clr.w 0xFFFFF500
1:	rte

| the number of the call stands behind the trap, what goes with it lies on the stack
trap:	movem.l %d3-%d5/%a2-%a4,-(%sp)
	move.l 26(%sp),%a0
	move.w (%a0)+,%d0
	move.l %a0,26(%sp)
	lea 30(%sp),%a2			| what goes with it
	lea table(%pc),%a1
1:	move.w (%a1)+,%d1
	beq none
	move.w (%a1)+,%d2
	cmp.w %d0,%d1
	bne 1b
	lea trap(%pc),%a1
	jsr (%a1,%d2.w)
	bra 2f
none:	move.w %d0,unknown
	moveq #0,%d0
	move.l %d0,%a0
2:	movem.l (%sp)+,%d3-%d5/%a2-%a4
	rte
table:	.word 0xA011,new-trap, 0xA012,zero-trap, 0xA013,ptr-trap, 0xA07F,image-trap, 0xA078,find-trap, 0xA0A7,switch-trap
	.word 0xA08F,begin-trap, 0xA090,zero-trap, 0xA0F7,time-trap, 0xA226,draw-trap, 0xA233,sound-trap, 0xA130,zero-trap, 0xA11D,event-trap, 0xA0A9,zero-trap, 0
zero:	moveq #0,%d0
	rts
new:	move.l 2(%a2),%d0
	bra take
ptr:	move.l (%a2),%d0
take:	addq.l #7,%d0
	and.l #-4,%d0
	move.l heap,%a0
	add.l %d0,heap
	rts
| finds the resource 'code' 1 of the program and brings it to an even place
image:	move.l (%a2),%a0
	move.w 76(%a0),%d3
	lea 78(%a0),%a1
1:	cmp.l #0x636F6465,(%a1)
	bne 2f
	cmp.w #1,4(%a1)
	beq 3f
2:	lea 10(%a1),%a1
	subq.w #1,%d3
	bne 1b
	moveq #1,%d0
	rts
3:	add.l 6(%a1),%a0
	move.l %a0,prog
	move.l %a0,kept+4
	move.l heap,kept+8
	bra zero
find:	move.l 16(%a2),%a0
	clr.w (%a0)
	move.l 20(%a2),%a0
	move.l #1,(%a0)
	bra zero
switch:
	move.w #1,go
	bra zero
begin:	move.l (%a2),%a0
	move.l #info,(%a0)
	move.l 4(%a2),%a0
	clr.l (%a0)
	move.l 8(%a2),%a0
	clr.l (%a0)
	bra zero
time:	move.l ticks,%d0
	rts
event:	move.l (%a2),%a0
	clr.w (%a0)
	stop #0x2000
	bra zero
draw:	move.l (%a2),%a0
	move.w 2(%a0),%d0
	mulu 4(%a0),%d0
	lsr.w #2,%d0
	lea 16(%a0),%a0
	lea 0x1FFA0000,%a1
	subq.w #1,%d0
1:	move.l (%a0)+,(%a1)+
	dbra %d0,1b
	bra zero
| a tone: 33161216 / 16 / (n+1) / points a second
sound:	move.l 4(%a2),%a0
	cmp.b #2,(%a0)
	bne 2f
	tst.w 8(%a0)
	beq 2f
	move.l 2(%a0),%d1
	move.l #10363,%d0
	divu %d1,%d0
	and.l #0x7F,%d0
	moveq #1,%d2
	add.w %d0,%d2
	mulu %d2,%d1
	move.l #2072576,%d2
	divu %d1,%d2
	subq.w #2,%d2
	lsl.w #8,%d0
	or.w #0x0013,%d0
	move.w #0,0xFFFFF500
	move.w %d0,0xFFFFF500
	move.b %d2,0xFFFFF504
	lsr.w #1,%d2
	move.b %d2,0xFFFFF503
	move.w 6(%a0),%d0
	mulu #1,%d0
	divu #10,%d0
	move.w %d0,quiet
	bra zero
2:	clr.w 0xFFFFF500
	clr.w quiet
	bra zero
	.equ heap,0x1000
	.equ prog,0x1004
	.equ ticks,0x1008
	.equ go,0x100C
	.equ quiet,0x100E
	.equ unknown,0x1010
	.equ kept,0x1020
	.equ info,0x1100
