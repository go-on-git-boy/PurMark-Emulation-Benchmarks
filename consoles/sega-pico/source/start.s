| start.s : the head of the cartridge, the interrupts, and the few loops that need every cycle
	.text
	.globl _start
_start:	.long 0xFFFE00,begin
	.rept 25
	.long stop_
	.endr
	.long fifo
	.long hint_ram,hint_ram,vint,stop_	| the Pico calls level 5 for a line of the picture, the Genesis 4; level 3 is the speech chip
	.rept 32
	.long stop_
	.endr
	| the head: the console and the programs that play it read the first words to know what kind of game it is
	.ascii "SEGA PICO       "
	.ascii "FREE    2026.DEC"
	.ascii "PURMARK EMULATION BENCHMARKS                    "
	.ascii "PURMARK EMULATION BENCHMARKS                    "
	.ascii "GM 00000000-01"
	.word 0
	.ascii "J               "
	.long 0,_rom_end-1,0xFF0000,0xFFFFFF
	.ascii "            "
	.ascii "            "
	.ascii "                                        "
	.ascii "U               "
begin:	move.w #0x2700,%sr
	lea _bss,%a0
	lea _bss_end,%a1
2:	clr.l (%a0)+
	cmp.l %a1,%a0
	bcs.s 2b
	jsr main
stop_:	bra.s stop_
| the speech chip asks for more: as much as its queue takes, two bytes at a time. Written short, the first scene has almost no time to spare
fifo:	movem.l %d0-%d1/%a0-%a1,-(%sp)
	lea 0x800010,%a1
	move.w (%a1),%d0	| free places
	cmp.w #63,%d0
	bls.s 1f
	moveq #63,%d0
1:	lsr.w #1,%d0
	move.l say,%a0
	move.l say_end,%d1
	sub.l %a0,%d1
	lsr.l #1,%d1
	cmp.l #31,%d1
	bcc.s 2f
	cmp.w %d1,%d0
	bls.s 2f
	move.w %d1,%d0
2:	move.w %d0,%d1
	add.w %d1,%d1
	neg.w %d1
	jmp 3f(%pc,%d1.w)
	.rept 31
	move.w (%a0)+,(%a1)
	.endr
3:	move.l %a0,say
	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte
vint:	addq.w #1,tick
	tst.l road_
	beq.s 9f
	move.w road_+2,hint_ram+12	| the road: the first line, and what to do there
	move.w #0x4EF9,hint_ram
	move.l #hint_first,hint_ram+2
	move.w hint_lines,0xC00004
9:	rte
	| before every line of the road: from which line of its picture it comes. This program lies in the RAM and changes itself, that is the fastest
	|	move.l #0x40000010,0xC00004 ; move.w (line).w,0xC00000 ; addq.w #2,(line of this).w ; rte
hint_first: move.w #0x8A00,0xC00004
	move.l hint_what,hint_ram
	move.w #0x0010,hint_ram+4
	rte
	.globl hint_columns
	| once in a picture: from this line on every column of the plane in front has another height
hint_columns: move.l 4(%sp),hint_from
	move.w #0x4EF9,hint_ram
	move.l #hint_cols,hint_ram+2
	rts
hint_cols: move.l %a0,-(%sp)
	move.l hint_from,%a0
	move.l #0x40000010,0xC00004
	.rept 20
	move.l (%a0)+,0xC00000
	.endr
	move.l (%sp)+,%a0
	rte
	.globl hint_in
hint_in: lea hint_ram,%a0
	move.l hint_what,(%a0)+
	move.l #0x001000C0,(%a0)+
	move.l #0x000433F8,(%a0)+
	move.w %a0,-(%sp)
	move.l #0x000000C0,(%a0)+
	move.l #0x00005478,(%a0)+
	move.w (%sp)+,(%a0)+
	move.w #0x4E73,(%a0)+
	rts
	.globl copy_
	| copy_ : the picture chip fetches it itself. d0 from, d1 bytes, d2 to, d3 what kind of memory. The source may not cross a border of 128 KB, then it takes two orders
copy_:	lea 0xC00004,%a0
	move.l %d0,%d4
	and.l #0x1FFFF,%d4
	add.l %d1,%d4
	cmp.l #0x20000,%d4
	bhi.s 5f
1:	lsr.l #1,%d0		| words
	lsr.w #1,%d1
	move.w #0x9300,%d4
	move.b %d1,%d4
	move.w %d4,(%a0)
	lsr.w #8,%d1
	or.w #0x9400,%d1
	move.w %d1,(%a0)
	move.w #0x9500,%d4
	move.b %d0,%d4
	move.w %d4,(%a0)
	lsr.w #8,%d0
	or.w #0x9600,%d0
	move.w %d0,(%a0)
	swap %d0
	and.w #0x7F,%d0
	or.w #0x9700,%d0
	move.w %d0,(%a0)
	moveq #0,%d4
	move.w %d2,%d4
	lsl.l #2,%d4
	lsr.w #2,%d4		| the lower 14 bits here, the upper 2 above
	swap %d4
	or.l %d3,%d4
	move.w %d4,-(%sp)	| the last word of an order has to come from the RAM
	swap %d4
	move.w %d4,(%a0)
	move.w (%sp)+,(%a0)
	rts
5:	movem.l %d0-%d3,-(%sp)
	sub.l #0x20000,%d4	| what lies behind the border
	sub.l %d4,%d1
	move.l %d4,-(%sp)
	bsr.s 1b
	move.l (%sp)+,%d4
	movem.l (%sp)+,%d0-%d3
	sub.l %d4,%d1
	add.l %d1,%d0
	add.w %d1,%d2
	move.l %d4,%d1
	bra.s 1b
	.globl fill_,lean_
fill_:	move.l 4(%sp),%a0
	move.l 8(%sp),%d0
	move.l 12(%sp),%d1
	lsr.w #3,%d1
	subq.w #1,%d1
1:	move.l %d0,(%a0)+
	move.l %d0,(%a0)+
	move.l %d0,(%a0)+
	move.l %d0,(%a0)+
	move.l %d0,(%a0)+
	move.l %d0,(%a0)+
	move.l %d0,(%a0)+
	move.l %d0,(%a0)+
	dbra %d1,1b
	rts
lean_:	movem.l %d2-%d3,-(%sp)	| the plane behind leans to one side
	move.l 12(%sp),%a0
	move.l 16(%sp),%d0
	move.l 20(%sp),%d1
	move.l 24(%sp),%d3
	moveq #0,%d2
	subq.w #1,%d3
1:	swap %d0
	move.w %d0,%d2
	swap %d0
	move.l %d2,(%a0)+
	add.l %d1,%d0
	dbra %d3,1b
	movem.l (%sp)+,%d2-%d3
	rts
	.globl put_,wipe_buf
	| put_ : a thing in front, piece by piece. a0 picture, d0 x, d1 y, d2 first square and colours. changes d0-d4, a0, a1
put_:	move.l 8(%a0),%a1
	btst #11,%d2
	beq.s 1f
	move.l 12(%a0),%a1
1:	move.w (%a0),%d4
	subq.w #1,%d4
	add.w #128,%d1
	add.w #128,%d0
	swap %d2
	move.w %d0,%d2
	move.l free_,%a0
	cmp.l #thing_+640,%a0
	bcc.s slow
	sub.w #56,%d0		| from -72 to 384 no piece can come to the left edge
	cmp.w #456,%d0
	bhi.s slow
1:	move.w (%a1)+,%d3
	add.w %d1,%d3
	move.w %d3,(%a0)+
	move.b (%a1)+,(%a0)+
	addq.l #1,%a1
	addq.l #1,%a0
	move.l (%a1)+,%d3
	add.l %d2,%d3
	move.l %d3,(%a0)+
	dbra %d4,1b
	move.l %a0,free_
	rts
slow:	cmp.l #thing_+640,%a0
	bcc.s 9f
	move.w (%a1)+,%d3
	add.w %d1,%d3
	move.w (%a1)+,%d0
	move.w %d3,-(%sp)
	move.l (%a1)+,%d3
	add.l %d2,%d3
	cmp.w #96,%d3
	ble.s 3f
	cmp.w #448,%d3
	bge.s 3f
	move.w (%sp),(%a0)+
	move.w %d0,-(%sp)
	move.b (%sp)+,(%a0)+
	addq.l #1,%a0
	move.l %d3,(%a0)+
3:	addq.l #2,%sp
	dbra %d4,slow
9:	move.l %a0,free_
	rts
wipe_buf: moveq #0,%d0
	move.l 4(%sp),%a0	| from the end to the beginning, 96 bytes at a time (it may be 64 more than asked for in front)
	move.w 10(%sp),%d0
	movem.l %d2-%d7/%a2-%a6,-(%sp)
	moveq #0,%d1
	move.w %d0,%d1
	lsl.l #5,%d1
	add.l %d1,%a0
	moveq #0,%d1
	addq.w #2,%d0
	divu.w #3,%d0
	moveq #0,%d2
	moveq #0,%d3
	moveq #0,%d4
	moveq #0,%d5
	moveq #0,%d6
	moveq #0,%d7
	move.l %d1,%a1
	move.l %d1,%a2
	move.l %d1,%a3
	move.l %d1,%a4
	move.l %d1,%a5
	subq.w #1,%d0
1:	movem.l %d1-%d7/%a1-%a5,-(%a0)
	movem.l %d1-%d7/%a1-%a5,-(%a0)
	dbra %d0,1b
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
	| products and quotients of 32 bits, which the processor has no command for
	.globl __mulsi3,__divsi3,__udivsi3,__umodsi3,__modsi3
__mulsi3:
	move.w 4(%sp),%d0
	mulu.w 10(%sp),%d0
	move.w 6(%sp),%d1
	mulu.w 8(%sp),%d1
	add.w %d1,%d0
	swap %d0
	clr.w %d0
	move.w 6(%sp),%d1
	mulu.w 10(%sp),%d1
	add.l %d1,%d0
	rts
udiv:	| d0 / d1 : d0, rest d1
	movem.l %d2-%d4,-(%sp)
	moveq #0,%d2
	moveq #31,%d3
1:	add.l %d0,%d0
	addx.l %d2,%d2
	cmp.l %d1,%d2
	bcs.s 2f
	sub.l %d1,%d2
	addq.l #1,%d0
2:	dbra %d3,1b
	move.l %d2,%d1
	movem.l (%sp)+,%d2-%d4
	rts
__udivsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	bra.s udiv
__umodsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	bsr.w udiv
	move.l %d1,%d0
	rts
__divsi3:
	move.l 4(%sp),%d0
	bpl.s 1f
	neg.l %d0
1:	move.l 8(%sp),%d1
	bpl.s 2f
	neg.l %d1
2:	bsr.w udiv
	move.b 4(%sp),%d1
	eor.b %d1,8(%sp)
	bpl.s 3f
	neg.l %d0
3:	rts
__modsi3:
	move.l 4(%sp),%d0
	bpl.s 1f
	neg.l %d0
1:	move.l 8(%sp),%d1
	bpl.s 2f
	neg.l %d1
2:	bsr.w udiv
	move.l %d1,%d0
	tst.b 4(%sp)
	bpl.s 3f
	neg.l %d0
3:	rts
	.section .bss
	.globl hint_ram
hint_from: .space 4
	.globl hint_ram
hint_ram: .space 32
	.section .data2,"a"
	.globl blob_,speech_
	.balign 2
blob_:	.incbin "assets.bin"
	.balign 2
speech_: .incbin "speech.bin"
	.balign 2
