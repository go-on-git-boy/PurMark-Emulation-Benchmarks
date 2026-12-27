@ start_gba.s : head of the cartridge (the maker's picture stays empty, it is copyrighted), start, and the interrupt of the pause between two pictures
	.section .head,"ax"
	.arm
	.global _start
_start:	b	begin
	.space	156
	.ascii	"PURMARK GBA ZZBEZZ"
	.byte	0x96,0,0
	.space	7
	.byte	1,0,0,0
begin:	mov	r0,#0x12
	msr	cpsr_c,r0
	ldr	sp,=0x03007fa0
	mov	r0,#0x1f
	msr	cpsr_c,r0
	ldr	sp,=0x03007f00
	ldr	r0,=0x04000204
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
	ldr	r0,=main
	bx	r0
	.section .iwram,"ax"
	.global irq
irq:	mov	r3,#0x04000000
	add	r3,r3,#0x200
	mov	r0,#1
	strh	r0,[r3,#2]
	ldr	r3,=ticks
	ldrh	r1,[r3]
	add	r1,r1,#1
	strh	r1,[r3]
	bx	lr
	.section .rodata
	.global film,music
	.balign 4
film:	.incbin "film.bin"
	.balign 4
music:	.incbin "music.bin"
	.space 1024
