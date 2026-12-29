# start.S : the beginning of the program, and a small place for each call to the console's system: the system puts its own address over it
	.set noreorder
	.section .start,"ax"
	.globl _start,AppMain
_start:	jr $31			# nothing to prepare
	nop
AppMain: j begin
	nop
	.space 0x40
begin:	la $sp,stack_top
	jal main
	nop
1:	b 1b
	nop
	.macro call name
	.globl \name
\name:	jr $31
	nop
	.endm
	call lcd_get_frame
	call lcd_set_frame
	call GetTickCount
	call udelay
	call waveout_open
	call waveout_can_write
	call waveout_write
	call fsys_fopen
	call fsys_fread
	call fsys_fwrite
	call fsys_fclose
