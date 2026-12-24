| start.s : the computer's start program puts the game to 4380000 and calls it there
	.globl _start
	.chip 68040
	.equ BASE,0x04380000
	.section .start,"ax"
_start:	move.w #0x2700,%sr
	lea stack_end,%sp
	lea _bss_start,%a0
	lea _bss_end,%a1
1:	clr.l (%a0)+
	cmp.l %a1,%a0
	jcs 1b
	movec %vbr,%a0		| own table of interrupts; the maker's program keeps the one of the key for its monitor
	lea vectors,%a1
	move.l %a1,%a2
	move.w #255,%d0
2:	move.l #none,(%a2)+
	dbra %d0,2b
	move.l 4(%a0),4(%a1)
	move.l 124(%a0),124(%a1)
	move.l 180(%a0),180(%a1)
	move.l #irq,120(%a1)
	movec %a1,%vbr
	move.l #0x80008000,%d0
	movec %d0,%cacr
	movec %cacr,%d1
	tst.l %d1
	bpl.s old
	move.l #0x0200C040,%d0	| 68040: inputs and outputs not through the cache, the rest written through
	movec %d0,%itt0
	movec %d0,%dtt0
	move.l #0x00FFC000,%d0
	movec %d0,%itt1
	movec %d0,%dtt1
	moveq #0,%d0
	movec %d0,%tc
	cinva %bc
	bra.s go
old:	.long 0xF0390800	| 68030: pmove (address),tt0
	.long tt
	move.l #0x3919,%d0
	movec %d0,%cacr
go:	jbsr pc_main
3:	bra.s 3b
irq:	movem.l %d0-%d1/%a0-%a1,-(%sp)
	jbsr clock
	movem.l (%sp)+,%d0-%d1/%a0-%a1
none:	rte
	.balign 4
tt:	.long 0x02008507
	.section .stack,"aw",@nobits
	.balign 16
vectors:	.space 1024
	.space 8192
stack_end:
