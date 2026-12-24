| rom.s : an own start ROM, only good for starting a disk in the Mini vMac emulator: counts ticks, reads through the emulator's own door
	.org 0
base:	.long 0x3F000
	.long start-base
start:	move.w #0x2700,%sr
	move.b #0x08,0x50002400		| VIA2: addresses of 24 bits
	move.b #0,0x50002000
	jmp 0x800000+(1f-base)
	.org 0x3000			| the emulator changes places below here
1:	move.b #0x37,0xF00600		| the ports of VIA1
	move.b #0x27,0xF01E00		| memory at 0 in place of this ROM
	lea 0.w,%a0
	lea nothing(%pc),%a1
	move.w #255,%d0
2:	move.l %a1,(%a0)+
	dbra %d0,2b
	lea linea(%pc),%a1
	move.l %a1,0x28.w
	lea tick(%pc),%a1
	move.l %a1,0x64.w
	clr.l 0x16A.w
	move.w #1,0x210.w
	move.w #80,0x106.w
	move.l #0x900000,0x824.w
	clr.l 0x834.w
	move.w #480,0x838.w
	move.w #640,0x83A.w
	move.b #0x7F,0xF01C00
	move.b #0x82,0xF01C00
	move.w #0x2000,%sr
3:	move.w #0x5B17,0x3E000		| is a disk waiting
	move.w #1,0x3E002
	move.w #10,0x3E004
	bsr door
	lea read(%pc),%a0		| the boot blocks, until the disk is in
	lea 0x3E000,%a1
	moveq #11,%d0
4:	move.w (%a0)+,(%a1)+
	dbra %d0,4b
	bsr door
	tst.w 0x3E006
	jne 3b
	cmp.w #0x4C4B,0x3C000
	jne 3b
	jmp 0x3C002
read:	.word 0x5B17,1,2,0
	.long 0,1024,0x3C000
	.word 0
	.word 0
door:	move.w #3,0xF0C000
	move.w #0xE000,0xF0C002
	rts
tick:	move.b #2,0xF01A00
	addq.l #1,0x16A.w
nothing: rte
linea:	movem.l %a0-%a1,-(%sp)		| only the call that reads
	move.w #0x5B17,0x3E000
	move.w #1,0x3E002
	move.w #2,0x3E004
	move.l 46(%a0),0x3E008
	move.l 36(%a0),0x3E00C
	move.l 32(%a0),0x3E010
	clr.w 0x3E014
	bsr door
	moveq #0,%d0
	move.w 0x3E006,%d0
	movem.l (%sp)+,%a0-%a1
	addq.l #2,2(%sp)
	rte
	.org 0x40000
