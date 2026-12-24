| start.s : the head of the cartridge and the interrupt at the end of every picture
	.text
	.globl _start
_start:	.long 0xFFFE00,begin
	.rept 26
	.long stop_
	.endr
	.long stop_,stop_,vint,stop_
	.rept 32
	.long stop_
	.endr
	| the head: the console and the programs that play it read the first words to know what kind of game it is
	.ascii "SEGA MEGA DRIVE "
	.ascii "FREE    2026.DEC"
	.ascii "SEGA CD BENCHMARK                               "
	.ascii "SEGA CD BENCHMARK                               "
	.ascii "GM 00000000-01"
	.word 0
	.ascii "JC              "
	.long 0,0x7FFFF,0xFF0000,0xFFFFFF
	.ascii "            "
	.ascii "            "
	.ascii "                                        "
	.ascii "U               "
begin:	move.w #0x2700,%sr
	move.b 0xA10001,%d0
	andi.b #15,%d0
	beq.s 1f
	move.l 0x100,0xA14000	| later consoles want the first word of the head here before they show anything
1:	lea _bss,%a0
	lea _bss_end,%a1
2:	clr.l (%a0)+
	cmp.l %a1,%a0
	bcs.s 2b
	jsr main
stop_:	bra.s stop_
vint:	addq.w #1,tick
	.if DEBUG
	move.l 0xA12020,0xFFF000
	move.l 0xA12024,0xFFF004
	move.l 0xA12028,0xFFF008
	move.w 0xA12002,0xFFF00C
	move.l 2(%sp),0xFFF010
	.endif
	tst.w cd_on
	beq.s 1f
	move.b #1,0xA12000	| the clock of the CD unit's processor
1:	rte
	.globl fast
fast:	| to, from, blocks of 32 bytes
	move.l 4(%sp),%a0
	move.l 8(%sp),%a1
	move.w 14(%sp),%d0
	movem.l %d2-%d7/%a2-%a3,-(%sp)
	subq.w #1,%d0
1:	movem.l (%a1)+,%d1-%d7/%a2
	movem.l %d1-%d7/%a2,(%a0)
	lea 32(%a0),%a0
	dbra %d0,1b
	movem.l (%sp)+,%d2-%d7/%a2-%a3
	rts
	.section .data2,"a"
	.globl DATA_,SUB_,SUB_end,Z80_,Z80_end
	.balign 4
DATA_:	.incbin "build/data.bin"
	.balign 4
SUB_:	.incbin "build/sub.bin"
	.balign 32
SUB_end:
Z80_:	.incbin "build/z80.bin"
Z80_end: .balign 4
