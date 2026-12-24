; zstart.s : where the sound processor begins
	.module zstart
	.globl _main,_each
	.area _HEADER (ABS)
	.org 0
	di
	ld sp,#0xD7F0
	jp _main
	.org 0x38
	jp _each
	.area _CODE
	.area _DATA
	.area _INITIALIZED
	.area _INITIALIZER
