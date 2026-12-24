	.globl rom
rom:	.long 0x001F8000,start		| the stack and where to start
	.org 0xD2
start:	move.w #0x2700,%sr
	lea 0x1F8000,%sp
	lea 0xBFE001,%a0
	move.b #3,0x200(%a0)		| memory instead of this ROM at 0
	move.b #2,(%a0)
	lea 0xDFF000,%a0
	move.w #0x7FFF,%d0
	move.w %d0,0x96(%a0)
	move.w %d0,0x9A(%a0)
	move.w %d0,0x9C(%a0)
	move.w #0x0200,0x100(%a0)
	moveq #0,%d0
	movec %d0,%vbr
	moveq #9,%d0
	movec %d0,%cacr
	jsr rom_main
1:	bra.s 1b
