	.globl rom
rom:	.long 0x000FF000,start		| the stack and where to start
	.org 0xD2
start:	move.w #0x2700,%sr
	lea 0xFF000,%sp
	lea 0xBFE001,%a0
	move.b #3,0x200(%a0)		| memory instead of this ROM at 0
	move.b #2,(%a0)
	lea 0xDFF000,%a0
	move.w #0x7FFF,%d0
	move.w %d0,0x96(%a0)
	move.w %d0,0x9A(%a0)
	move.w %d0,0x9C(%a0)
	move.w #0x0200,0x100(%a0)
	lea 8.w,%a0			| every interrupt that nobody asked for goes straight back
	move.w #61,%d0
2:	move.l #back,(%a0)+
	dbra %d0,2b
	jbsr rom_main
1:	bra.s 1b
back:	rte
