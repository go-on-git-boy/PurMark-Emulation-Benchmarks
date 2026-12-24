@ start.s : own work. First the head of a cartridge; the place of the maker's picture stays empty, because that is copyrighted
	.section .head,"ax"
	.arm
	.global _start
_start:	b	begin
	.space	156
	.ascii	"GBABENCHMARK"	@ name
	.ascii	"ZZBE"		@ code
	.ascii	"ZZ"
	.byte	0x96,0,0
	.space	7
	.byte	1		@ version
	.byte	0		@ check of the head, put in by build.sh
	.space	2
begin:	mov	r0,#0x12	@ stack for interrupts
	msr	cpsr_c,r0
	ldr	sp,=0x03007fa0
	mov	r0,#0x1f
	msr	cpsr_c,r0
	ldr	sp,=0x03007f00
	ldr	r0,=0x04000204	@ fast ROM
	ldr	r1,=0x4317
	strh	r1,[r0]
	ldr	r0,=_iw_from
	ldr	r1,=_iw
	ldr	r2,=_iw_end
1:	cmp	r1,r2
	ldrlo	r3,[r0],#4
	strlo	r3,[r1],#4
	blo	1b
	ldr	r1,=_bss
	ldr	r2,=_bss_end
	mov	r3,#0
2:	cmp	r1,r2
	strlo	r3,[r1],#4
	blo	2b
	ldr	r1,=_ebss
	ldr	r2,=_ebss_end
3:	cmp	r1,r2
	strlo	r3,[r1],#4
	blo	3b
	ldr	r0,=main
	bx	r0
	.section .iwram,"ax"
	.global irq
irq:	mov	r3,#0x04000000		@ only the start of the pause between two pictures
	add	r3,r3,#0x200
	mov	r0,#1
	strh	r0,[r3,#2]
	ldr	r3,=0x03007ff8
	ldrh	r1,[r3]
	orr	r1,r1,r0
	strh	r1,[r3]
	ldr	r3,=tick
	ldr	r1,[r3]
	add	r1,r1,#1
	str	r1,[r3]
	ldr	r3,=play
	bx	r3
