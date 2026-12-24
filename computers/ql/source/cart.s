| cart.s : the beginning of the cartridge at C000: the mark, no new words for BASIC, the start, the name
base:
	.long 0x4AFB0001
	.word 0
	.word go-base
	.word 14
	.ascii "BENCHMARK V1 \n"
	.even
go:	trap #0			| supervisor mode
	move.w #0x2700,%sr
	lea packed(%pc),%a0
	lea 0x2C000,%a1
	bsr.s unlz
	jmp 0x2C000
	.include "unlz68.s"
packed:	.incbin "p.lz"
	.even
