/* start.s : BK-0010: the program begins at 1000 (octal) */
	.text
	.globl _start
_start:	mov $0x200,sp
	mtps $0xe0
	mov $_edata,r0
1:	clrb (r0)+
	cmp r0,$_end
	blo 1b
	mov $0xffff,*$0xffc6	/* the timer counts down, at 3 MHz / 8192 */
	mov $0x70,*$0xffca
	jsr pc,_main_
2:	br 2b
