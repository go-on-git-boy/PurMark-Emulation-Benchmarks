| start68.s : head of the cartridge, start of the 32X, interrupts of the 68000. Linked to 0x880000, where the 32X shows the cartridge
	.text
	.globl _start
	.set LOW,0x880000
_start:	.long 0x00FFFE00,begin-LOW
	.rept 62
	.long stop_-LOW
	.endr
	| the head: the console and the programs that play it read the first words to know what kind of game it is
	.ascii "SEGA 32X        "
	.ascii "FREE    2026.DEC"
	.ascii "32X BENCHMARK                                   "
	.ascii "32X BENCHMARK                                   "
	.ascii "GM 00000000-01"
	.word 0
	.ascii "J               "
	.long 0,0x3FFFFF,0xFF0000,0xFFFFFF
	.ascii "            "
	.ascii "            "
	.ascii "                                        "
	.ascii "U               "
	| 0x200: with the 32X running every interrupt arrives here, six bytes each
	.word 0x4EF9
	.long hot
	.rept 28
	.word 0x4EF9
	.long stop_
	.endr
	.word 0x4EF9
	.long vint	| at 0x2AE: the picture is over
	.rept 33
	.word 0x4EF9
	.long stop_
	.endr
	.org 0x3C0
	| what the SH2s get: name, version, where their program lies, where it goes, length, starts, interrupt tables
	.ascii "32X BENCHMARK   "
	.long 0,SHAT,0,SHLEN,0x06000200,0x06000204,0x06000000,0x06000000
begin:	move.w #0x2700,%sr
	lea 0xC00004,%a5
	move.w #0x8004,(%a5)
	move.w #0x8104,(%a5)
	| the cartridge moves away while the 32X is switched on, so this happens in work memory
	lea swon(%pc),%a0
	lea 0xFF0000,%a1
	moveq #(swend-swon)/2,%d0
1:	move.w (%a0)+,(%a1)+
	dbra %d0,1b
	jmp 0xFF0000
swon:	move.b #1,0xA15101	| on, the SH2s held
	moveq #100,%d0
2:	dbra %d0,2b
	move.b #3,0xA15101	| let them go
	.word 0x4EF9
	.long hot
swend:	nop
hot:	move.w #0x2700,%sr
	lea 0xFFFE00,%sp
	lea 0xFF0000,%a0
	move.w #0x3F7F,%d0
3:	clr.l (%a0)+
	dbra %d0,3b
	jsr main
stop_:	bra.s stop_
vint:	movem.l %d0-%d1/%a0-%a1,-(%sp)
	addq.w #1,tick
	jsr each_picture
	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte
	.globl copyw
copyw:	| from, words: to the picture chip, 16 at a time
	move.l 4(%sp),%a0
	move.l 8(%sp),%d0
	lea 0xC00000,%a1
	lsr.l #4,%d0
	subq.w #1,%d0
4:	move.l (%a0)+,(%a1)
	move.l (%a0)+,(%a1)
	move.l (%a0)+,(%a1)
	move.l (%a0)+,(%a1)
	move.l (%a0)+,(%a1)
	move.l (%a0)+,(%a1)
	move.l (%a0)+,(%a1)
	move.l (%a0)+,(%a1)
	dbra %d0,4b
	rts
