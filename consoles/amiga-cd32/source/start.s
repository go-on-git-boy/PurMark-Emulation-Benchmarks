| The game begins here, wherever it was loaded: by the disc's own start program (then 8(sp) holds CD32CD32) or as a program of AmigaDOS
	.section .start,"ax"
	.globl _start
_start:	bra.w first
first:	cmp.l #0xCD32CD32,8(%sp)
	beq.s go
	move.l 4.w,%a6			| AmigaDOS: no other programs any more, the picture back to a plain one
	jsr -132(%a6)
	lea gfx(%pc),%a1
	moveq #0,%d0
	jsr -552(%a6)
	tst.l %d0
	beq.s 1f
	move.l %d0,%a6
	sub.l %a1,%a1
	jsr -222(%a6)
	jsr -270(%a6)
	jsr -270(%a6)
1:	move.l 4.w,%a6
	lea go(%pc),%a5
	jsr -30(%a6)			| goes on with all rights
	rts
gfx:	.asciz "graphics.library"
	.even
go:	move.w #0x2700,%sr
	lea 0xDFF000,%a5
	move.w #0x7FFF,%d0
	move.w %d0,0x9A(%a5)
	move.w %d0,0x9C(%a5)
	move.w %d0,0x96(%a5)
	moveq #0,%d0
	movec %d0,%vbr
	lea _start(%pc),%a0		| the mover goes to 400, everything else to 1000
	lea mover(%pc),%a1
	lea 0x400.w,%a2
	moveq #15,%d0
2:	move.l (%a1)+,(%a2)+
	dbra %d0,2b
	move.l #_image,%d1
	jmp 0x400.w
mover:	lea 0x1000.w,%a1
	lsr.l #2,%d1
3:	move.l (%a0)+,(%a1)+
	subq.l #1,%d1
	bne.s 3b
	moveq #9,%d0
	movec %d0,%cacr
	jmp there.l
	.align 4
there:	lea __bss,%a0
	move.l #__bss_n,%d0
4:	clr.l (%a0)+
	subq.l #1,%d0
	bne.s 4b
	lea stack_top,%sp
	jsr main
5:	bra.s 5b
	.text
	.globl irq_picture,irq_other,fault
fault:	move.w #0x0200,0xDFF100	| shows what went wrong, as numbers in memory at 300
	movem.l %d0-%a7,0x300.w
	move.l (%sp),0x340.w
	move.l 4(%sp),0x344.w
1:	move.w #0xF00,0xDFF180
	bra.s 1b
irq_picture:
	movem.l %d0-%d1/%a0-%a1,-(%sp)
	move.w #0x0070,0xDFF09C
	move.w #0x0070,0xDFF09C
	btst #5,0xDFF01F
	jsr picture_begins
	movem.l (%sp)+,%d0-%d1/%a0-%a1
irq_other:
	rte
