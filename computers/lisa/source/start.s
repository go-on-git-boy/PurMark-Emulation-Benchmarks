| start.s : the first 512 bytes are sector 0 of the disk. The computer's start program puts it to 20000 and jumps to it; it fetches the rest of the game behind itself with the start program's own floppy routine
	.globl _start,tick,where
	.equ where,0x110
	.section .start,"ax"
_start:	bra.s boot
	.word 0			| pack.py: number of sectors to read
boot:	move.w #0x2700,%sr
	lea 0x1F000,%sp
	lea 0x20200,%a6		| where to
	move.w _start+2(%pc),%d7
	moveq #0,%d6		| sector
	moveq #0,%d5		| track
	moveq #12,%d4		| sectors in this track
next:	subq.w #1,%d7
	bcs.s run
	addq.w #1,%d6
	cmp.w %d4,%d6
	bcs.s 1f
	moveq #0,%d6
	addq.w #1,%d5
	moveq #15,%d0		| sixteen tracks have twelve sectors, the next sixteen eleven, and so on
	and.w %d5,%d0
	bne.s 1f
	subq.w #1,%d4
1:	moveq #0,%d1		| drive, side, sector, track
	move.b 0x1B3,%d1
	and.w #1,%d1
	ror.l #1,%d1
	move.w %d6,%d0
	lsl.w #8,%d0
	move.b %d5,%d0
	move.w %d0,%d1
	movem.l %d1-%d7/%a6,-(%sp)
	lea 0xFCC001,%a0
	lea 0x1F800,%a1		| the tag, not needed
	move.l %a6,%a2
	lea 0xFCDD81,%a3
	moveq #0,%d0
	move.l #0xC0000,%d2
	jsr 0xFE0094
	movem.l (%sp)+,%d1-%d7/%a6
	bcs.s fail
	lea 512(%a6),%a6
	bra.s next
fail:	sub.l %a2,%a2
	lea text(%pc),%a3
	jmp 0xFE0084
text:	.asciz "DISK READ ERROR"
	.even
run:	jmp begin
	.org 512
begin:	move.w #0x2700,%sr
	lea stack_end,%sp
	lea _bss_start,%a0
	lea _bss_end,%a1
1:	clr.l (%a0)+
	cmp.l %a1,%a0
	jcs 1b
	move.b #0x7f,0xFCDD9D	| no interrupts from the keyboard's chip
	move.b #0x7f,0xFCD971	| nor from the hard disk's
	lea irq(%pc),%a0
	move.l %a0,0x64
	lea none(%pc),%a0
	move.l %a0,0x68
	tst.w 0xFCE01A		| the screen's interrupt on
	move.w #0x2000,%sr
	jbsr pc_main
1:	jra 1b
irq:	movem.l %d0-%d1/%a0-%a1,-(%sp)
	tst.w 0xFCE018		| off and on again: takes this one back
	tst.w 0xFCE01A
	addq.w #1,tick
	jbsr music
	movem.l (%sp)+,%d0-%d1/%a0-%a1
none:	rte
	.section .stack,"aw",@nobits
	.even
	.space 4096
stack_end:
