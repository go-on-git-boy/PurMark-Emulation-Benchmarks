; crt.s : the beginning
	.module crt
	.include "defs.inc"
	.globl _main,_play,_wipe,_wipeall,_sums,_setpal,_hotb
	.area _HEADER (ABS)
	.org 0x4000
	di
	ld sp,#0xbfd0
	ld a,#1
	out (8),a
	xor a
	out (0x20),a
	out (0x21),a
	out (0x12),a
	out (0x13),a
	out (0x14),a
	out (0x60),a
	ld hl,#0xb200
	ld de,#0xb201
	ld bc,#0xdcf
	ld (hl),#0
	ldir
	ld hl,#_hotb
	ld de,#0xb200
	ld bc,#HOTLEN
	ldir
	ld a,#0x10
	ld (0xba00),a
	ld hl,#0x4000
	ld (0xba06),hl
	ld a,#0xb6
	ld i,a
	im 2
	jp _main
_play	= 0xb200
_wipe	= 0xb203
_sums	= 0xb206
_setpal	= 0xb209
_wipeall	= 0xb20c
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
