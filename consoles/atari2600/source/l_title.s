; l_title.s : the sums of the first page: only the eyes move
	.include "com.inc"
	.include "fixed.sym"
	.include "v_title.inc"
	.org $F000
	jmp init
	jmp f1
	jmp f2
	rts		; nothing to prepare
init:	jmp clr
f1:	rts
f2:	T
	W
	lda step
	lsr
	lsr
	lsr
	and #31
	tax
	lda look,x
	sta xe
	T
	W
	rts
	.include "title_x.inc"
