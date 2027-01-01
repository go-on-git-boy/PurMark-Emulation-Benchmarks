| decode.s : draws a picture of the film into the hidden picture, for the 68000. Every code of the film is one or two bytes; the tables (made by make_acan.py, put into memory by the C part) say which piece of this program draws it and where from.
| a0 the codes, a1 where the picture is drawn, a2 the scene's tables, a3 the middle of the drawn squares, a6 how far the shown picture is from the hidden one, d6 the sum
	.text
	.globl handlers_,K2,K3,K4,K1_draw,draw_,H_stay,H_cut,H_end,H_more,H_m0,H_m2,H_m4,H_m6,K0,K1,K_draw,K_more,K_near,K_split,K_two,K_raw,Kstep
	.equ COL,1920	| from one column of 8 points to the next
	.macro DISP
	moveq #0,%d0
	move.b (%a0)+,%d0
	add.w %d0,%d0
	add.w %d0,%d0
	movea.w (%a2,%d0.w),%a4
	move.w 2(%a2,%d0.w),%d1
	add.w %d1,%d6
	jmp (%a4)
	.endm
| u32 draw_(const u8* codes, u8* to, void* tables, const u8* squares, long back)
draw_:	movem.l %d2-%d7/%a2-%a6,-(%sp)
	movem.l 48(%sp),%a0-%a3
	movea.l 64(%sp),%a6
	moveq #0,%d6
	lea 1024(%a2),%a5	| B: left ones 0 to 511, right ones from 512
	DISP
H_end:	move.l %d6,%d0
	move.l %a0,next_
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
H_stay:	adda.w %d1,%a1
	DISP
H_more:	moveq #0,%d0
	move.b (%a0)+,%d0
	add.w %d0,%d0
	add.w %d0,%d0
	add.w %d1,%d0
	movea.w (%a2,%d0.w),%a4
	move.w 2(%a2,%d0.w),%d1
	add.w %d1,%d6
	jmp (%a4)
H_m0:	lea (%a1,%d1.w),%a4
	adda.l %a6,%a4
	.rept 16
	move.l (%a4)+,(%a1)+
	.endr
	DISP
	.macro MV o
	lea (%a1,%d1.w),%a4
	adda.l %a6,%a4
	.set r,0
	.rept 8
	.if \o==4
	move.l r*8(%a4),(%a1)+
	move.l COL-4+r*8(%a4),(%a1)+
	.elseif \o==2
	move.l r*8(%a4),(%a1)+
	move.w r*8+4(%a4),(%a1)+
	move.w COL-2+r*8(%a4),(%a1)+
	.else
	move.w r*8(%a4),(%a1)+
	move.l COL-6+r*8(%a4),(%a1)+
	move.w COL-2+r*8(%a4),(%a1)+
	.endif
	.set r,r+1
	.endr
	DISP
	.endm
H_m2:	MV 2
H_m4:	MV 4
H_m6:	MV 6
| the four squares of a cut one. Every one has its own copy of the special pieces, Kstep apart
	.macro TAIL k,to
	move.l (%a4)+,%a1@(OFF:w)
	move.l (%a4)+,%a1@(OFF+8:w)
	move.l (%a4)+,%a1@(OFF+16:w)
	move.l (%a4),%a1@(OFF+24:w)
	.endm
	.macro ONE k,bt,next
	moveq #0,%d0
	move.b (%a0)+,%d0
	add.w %d0,%d0
	move.w \bt(%a5,%d0.w),%d1
	bmi spec\k
	add.w %d1,%d6
	lea (%a3,%d1.w),%a4
	TAIL \k
	.endm
	.macro OFFS k
	.if \k==0
	.set OFF,0
	.set UP,0
	.elseif \k==1
	.set OFF,4
	.set UP,0
	.elseif \k==2
	.set OFF,32
	.set UP,32
	.else
	.set OFF,36
	.set UP,32
	.endif
	.endm
H_cut:	OFFS 0
	moveq #0,%d0
	move.b (%a0)+,%d0
	add.w %d0,%d0
	move.w (%a5,%d0.w),%d1
	bmi.w spec0
	add.w %d1,%d6
	lea (%a3,%d1.w),%a4
	TAIL 0
back0:	OFFS 1
	moveq #0,%d0
	move.b (%a0)+,%d0
	add.w %d0,%d0
	add.w #512,%d0
	move.w (%a5,%d0.w),%d1
	bmi.w spec1
	add.w %d1,%d6
	lea (%a3,%d1.w),%a4
	TAIL 1
back1:	OFFS 2
	moveq #0,%d0
	move.b (%a0)+,%d0
	add.w %d0,%d0
	move.w (%a5,%d0.w),%d1
	bmi.w spec2
	add.w %d1,%d6
	lea (%a3,%d1.w),%a4
	TAIL 2
back2:	OFFS 3
	moveq #0,%d0
	move.b (%a0)+,%d0
	add.w %d0,%d0
	add.w #512,%d0
	move.w (%a5,%d0.w),%d1
	bmi.w spec3
	add.w %d1,%d6
	lea (%a3,%d1.w),%a4
	TAIL 3
back3:	lea 64(%a1),%a1
	DISP
	.macro SPEC k
spec\k:	lea (%a2,%d1.w),%a4
	move.w (%a4)+,%d0
	move.w (%a4),%d1
	add.w %d1,%d6
	movea.w %d0,%a4
	jmp %a4@(\k*Kstep:w)
	.endm
	SPEC 0
	SPEC 1
	SPEC 2
	SPEC 3
	.macro KIND k,more,near,split,two,raw,draw,put
	OFFS \k
\draw:	moveq #0,%d0
	move.b (%a0)+,%d0
	lsl.w #4,%d0
	add.w %d0,%d6
	add.w %d0,%d1
	lea (%a3,%d1.w),%a4
	TAIL \k
	bra.w back\k
\more:	moveq #0,%d0
	move.b (%a0)+,%d0
	add.w %d0,%d0
	add.w %d0,%d0
	add.w %d0,%d1
	bra.w spec\k
\near:	lea (%a1,%d1.w),%a4
	adda.l %a6,%a4
	move.l %a4@(UP:w),%a1@(OFF:w)
	move.l %a4@(UP+8:w),%a1@(OFF+8:w)
	move.l %a4@(UP+16:w),%a1@(OFF+16:w)
	move.l %a4@(UP+24:w),%a1@(OFF+24:w)
	bra.w back\k
\split:	lea (%a1,%d1.w),%a4
	adda.l %a6,%a4
	.set r,0
	.rept 4
	move.w %a4@(UP+r*8:w),%a1@(OFF+r*8:w)
	move.w %a4@(UP+COL-6+r*8:w),%a1@(OFF+2+r*8:w)
	.set r,r+1
	.endr
	bra.w back\k
\two:	move.b (%a0)+,%d0
	move.b %d0,%d2
	lsl.w #8,%d2
	move.b %d0,%d2
	add.w %d2,%d6
	move.w %d2,%d3
	swap %d2
	move.w %d3,%d2
	move.b (%a0)+,%d0
	move.b %d0,%d3
	lsl.w #8,%d3
	move.b %d0,%d3
	add.w %d3,%d6
	move.w %d3,%d0
	swap %d3
	move.w %d0,%d3
	eor.l %d2,%d3
	lea four_,%a4
	.set r,0
	.rept 2
	moveq #0,%d0
	move.b (%a0)+,%d0
	add.w %d0,%d6
	move.w %d0,%d4
	and.w #0xF0,%d0
	lsr.w #2,%d0
	move.l (%a4,%d0.w),%d5
	and.l %d3,%d5
	eor.l %d2,%d5
	move.l %d5,%a1@(OFF+r*16:w)
	and.w #15,%d4
	add.w %d4,%d4
	add.w %d4,%d4
	move.l (%a4,%d4.w),%d5
	and.l %d3,%d5
	eor.l %d2,%d5
	move.l %d5,%a1@(OFF+8+r*16:w)
	.set r,r+1
	.endr
	bra.w back\k
\raw:	.set r,0
	.rept 4
	move.b (%a0)+,%a1@(OFF+r*8:w)
	move.b (%a0)+,%a1@(OFF+1+r*8:w)
	move.b (%a0)+,%a1@(OFF+2+r*8:w)
	move.b (%a0)+,%a1@(OFF+3+r*8:w)
	.set r,r+1
	.endr
	bra.w back\k
	.endm
K0:	KIND 0,K_more,K_near,K_split,K_two,K_raw,K_draw
K1:	KIND 1,k1a,k1b,k1c,k1d,k1e,K1_draw
K2:	KIND 2,k2a,k2b,k2c,k2d,k2e,k2f
K3:	KIND 3,k3a,k3b,k3c,k3d,k3e,k3f
K4:
	.equ Kstep,K1-K0
handlers_: .word H_stay,H_cut,H_end,H_more,H_m0,H_m2,H_m4,H_m6,K_draw,K_more,K_near,K_split,K_two,K_raw
	.balign 2
four_:	.set v,0
	.rept 16
	.long ((v>>3)&1)*0xFF000000+((v>>2)&1)*0xFF0000+((v>>1)&1)*0xFF00+(v&1)*0xFF
	.set v,v+1
	.endr
