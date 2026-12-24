/* sums.s : times, divided by and exclusive or, which this processor or this compiler does not have; two words on the stack, the answer in r0 */
	.text
	.globl ___mulhi3, ___divhi3, ___modhi3, ___udivhi3, ___umodhi3, ___xorhi3
___xorhi3: mov 2(sp),r0
	mov r1,-(sp)
	mov 6(sp),r1
	bic r0,r1
	bic 6(sp),r0
	bis r1,r0
	mov (sp)+,r1
	rts pc
___mulhi3: mov r1,-(sp)
	mov r2,-(sp)
	mov 6(sp),r1
	mov 8(sp),r2
	bpl 1f
	neg r1
	neg r2
1:	clr r0
2:	asr r2
	bcc 3f
	add r1,r0
3:	asl r1
	tst r2
	bne 2b
	mov (sp)+,r2
	mov (sp)+,r1
	rts pc
/* r0 = r1 / r2, rest in r3; r4 counts */
part:	clr r3
	clr r0
	mov $16,r4
1:	asl r0
	asl r1
	rol r3
	cmp r3,r2
	blo 2f
	sub r2,r3
	inc r0
2:	dec r4
	bne 1b
	rts pc
save:	mov (sp),r0
	mov r1,(sp)
	mov r2,-(sp)
	mov r3,-(sp)
	mov r4,-(sp)
	mov r0,-(sp)
	mov 12(sp),r1
	mov 14(sp),r2
	rts pc
___udivhi3: jsr pc,save
	jsr pc,part
	jmp out
___umodhi3: jsr pc,save
	jsr pc,part
	mov r3,r0
out:	mov (sp)+,r4
	mov (sp)+,r3
	mov (sp)+,r2
	mov (sp)+,r1
	rts pc
signs:	tst r1
	bpl 1f
	neg r1
1:	tst r2
	bpl 2f
	neg r2
2:	rts pc
___modhi3: jsr pc,save
	jsr pc,signs
	jsr pc,part
	mov r3,r0
	tst 10(sp)
	bpl out
	neg r0
	br out
___divhi3: jsr pc,save
	jsr pc,signs
	jsr pc,part
	tst 10(sp)
	bpl 1f
	neg r0
1:	tst 12(sp)
	bpl out
	neg r0
	br out
/* u8 march(void): steps to the next wall, 120 at most */
	.globl _march
_march:	mov r2,-(sp)
	mov r3,-(sp)
	mov r4,-(sp)
	mov r5,-(sp)
	mov *$_mx,r0
	mov *$_my,r1
	mov *$_mlx,r2
	mov *$_mly,r3
	mov $120,-(sp)
1:	add r2,r0
	add r3,r1
	mov r0,r4
	swab r4
	bic $0xfff8,r4
	mov r1,r5
	swab r5
	bic $0xfff8,r5
	asl r5
	add _rows_(r5),r4
	tstb (r4)
	bne 2f
	dec (sp)
	bne 1b
	inc (sp)
2:	mov r0,*$_mx
	mov r1,*$_my
	mov $121,r0
	sub (sp)+,r0
	mov (sp)+,r5
	mov (sp)+,r4
	mov (sp)+,r3
	mov (sp)+,r2
	rts pc
