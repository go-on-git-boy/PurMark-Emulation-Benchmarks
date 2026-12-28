/* bios_neogeo.S : our own start file, in place of the console's system program. It starts the cartridge and does nothing else */
	.text
	.long 0x10F300,go
	.fill 62,4,0xC00426
	.org 0x400
	.fill 19,2,0x4E71
	.org 0x426			/* a fault, and everything else that never happens */
stay:	move.b %d0,0x300001
	bra stay
	.org 0x438			/* the end of a picture while the start file is at work */
	move.w #7,0x3C000C
	rte
	.org 0x444			/* the game has ended: never */
	bra stay
	.org 0x480
	.globl go
go:	move.w #0x2700,%sr
	move.b %d0,0x300001
	move.w #7,0x3C000C
	move.w #0,0x3C0006
	move.b %d0,0x3A001B		/* the cartridge's letters and sound program */
	move.b %d0,0x3A001F
	move.b %d0,0x3A0001		/* no shadow */
	lea 0x100000,%a0
	move.w #0x3FFF,%d1
1:	clr.l (%a0)+
	dbra %d1,1b
	move.b %d0,0x300001
	move.b #0x80,0x10FD80		/* the cartridge takes the interrupts */
	move.b #0x80,0x10FD82		/* a console for the home */
	move.b #2,0x10FDAE
	move.b %d0,0x3A0013		/* the cartridge's list of interrupts */
	jmp 0x122
