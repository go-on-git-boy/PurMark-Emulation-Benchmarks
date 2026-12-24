/* start.S : what the i960 looks for at address 0, the interrupt of the screen (own work) */
	.text
	.globl _start
	.globl _open_eyes
_start:	.word sat
	.word prcb
	.word 0
	.word begin
	.word 0
	.word 0
	.word 0
	.word -1
	.align 6
sat:	.space 136
	.word sat
	.word 0x304000fb
	.space 8
	.word procs
	.word 0x304000fb
	.word 0,0,0,0
	.align 6
procs:	.space 48
	.align 6
prcb:	.word 0
	.word 0x0C
	.word 0,0,0
	.word 0x23B000 /* table of interrupts, in RAM */
	.word 0x23C000 /* their stack */
	.word 0
	.word 0x1FF
	.word 0x27F
	.word 0
	.space 132
	.align 4
begin:	lda _from,g0
	lda _data,g1
	lda _to,g2
1:	cmpobe g1,g2,2f
	ld (g0),g3
	st g3,(g1)
	addo 4,g0,g0
	addo 4,g1,g1
	b 1b
2:	lda _end,g2
	mov 0,g3
3:	cmpobe g1,g2,4f
	st g3,(g1)
	addo 4,g1,g1
	b 3b
4:	lda 0x23B000,g1
	lda 1028(g1),g2
	lda vblank,g3
	mov 0,g4
	st g4,(g1)
5:	addo 4,g1,g1
	st g4,(g1)
	lda 0x23B020,g5
	cmpobl g1,g5,5b
6:	addo 4,g1,g1
	st g3,(g1)
	cmpobl g1,g2,6b
	lda 0x23E000,fp
	lda 64(fp),sp
	mov 0,g14
	callx _board_main
7:	b 7b
/* interrupts on: which number each line has, then the processor's own rank to 0 */
_open_eyes: lda 0xff000004,g0
	lda lines,g1
	synmov g0,g1
	lda 0x001f0000,r4
	mov 0,r5
	modpc r4,r4,r5
	ret
	.align 4
lines:	.word 0x52627282
	.align 4
vblank:	lda 80(sp),sp
	stq g0,-80(sp)
	stq g4,-64(sp)
	stq g8,-48(sp)
	stt g12,-32(sp)
	mov 0,g14
	callx _beat
	ldq -80(sp),g0
	ldq -64(sp),g4
	ldq -48(sp),g8
	ldt -32(sp),g12
	ret
