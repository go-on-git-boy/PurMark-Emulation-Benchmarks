| start.s : first lines of memory, start, the interrupt of the picture
	.section .start,"ax"
	.long 0xFFFF00,start
	.rept 24
	.long stopped
	.endr
	.long vblank
	.rept 5
	.long nothing
	.endr
	.rept 192
	.long nothing
	.endr
start:	move.w #0x2700,%sr
	move.w #0xF080,0x800030
	lea 0xFF0000,%a0
	move.w #0x3FBF,%d0
1:	clr.l (%a0)+
	dbra %d0,1b
	lea 0x900000,%a0
	move.w #0xBFFF,%d0
2:	clr.l (%a0)+
	dbra %d0,2b
	jsr main
stopped: bra stopped
nothing: rte
| 60 times a second: what the game has finished comes on the screen
vblank:	movem.l %d0/%a0-%a1,-(%sp)
	addq.w #1,tick
	tst.w ready
	beq 3f
	lea regs,%a0
	lea 0x800100,%a1
	.rept 9
	move.l (%a0)+,(%a1)+
	.endr
	move.w (%a0)+,0x800166
	moveq #0,%d0
	move.l %d0,0x800168
	move.l %d0,0x80016C
	move.w #0x3F,0x800170
	clr.w ready
3:	movem.l (%sp)+,%d0/%a0-%a1
	rte
	.section .rodata
	.globl assets
	.balign 4
assets:	.incbin "build/assets.bin"
	.text
| 32-bit product for a processor that only knows 16 times 16
	.globl __mulsi3
__mulsi3: move.w 4(%sp),%d0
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
