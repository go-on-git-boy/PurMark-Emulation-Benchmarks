# strings.py > strings.s : the strings. A string is drawn 8 points at a time. For every place in a square (8), every slope (-8 to 8 points aside on 8 along) and every
# kind of string there is a small program that writes just these points, so nothing has to be asked for a single point. This file writes those programs.
import re
WIRES=int(re.search(r'#define WIRES (\d+)',open('load.h').read())[1]); T=(WIRES+1)*32 # the marks lie this far behind the squares
KIND=[("steel",2,(1,2,3,2)),("thick",3,(1,1,2,3)),("gold",3,(4,5,6,5)),("cable",2,(3,3,2,3))]
O=[]; w=O.append
w(f"""| made by strings.py
	.text
	.globl bent_,wires_end_
| cells: a2 + d2 is the place in the map; the map has the offset of the square, or 0
take:	move.w free_squares,%d4
	bne.s 1f
	moveq #32,%d4		| none left: the square nobody sees
	rts
1:	subq.w #2,%d4
	move.w %d4,free_squares
	move.l %a0,-(%sp)	| the first square of the two may be in there
	lea free_list,%a0
	move.w (%a0,%d4.w),%d4
	lea (%a2,%d2.w),%a5
	move.w %d4,(%a5)
	sub.l #squares,%a5
	move.l names_,%a0
	move.w %a5,(%a0)+
	move.w %d4,(%a0)+
	move.l %a0,names_
	move.l live_end,%a0
	move.w %d4,(%a0)+
	move.w %a5,(%a0)+
	move.l %a0,live_end
	move.l (%sp)+,%a0
	rts
| a line from d0,d1 to d2,d3 (x + 64, y + 32), a6: tables of its kind
askl:	subq.w #8,%d0		| the ends may lie 4 points further than told
	cmp.w #495,%d0
	bhi.s 9f
	addq.w #8,%d0
	subq.w #8,%d2
	cmp.w #495,%d2
	bhi.s 9f
	addq.w #8,%d2
	subq.w #8,%d1
	cmp.w #271,%d1
	bhi.s 9f
	addq.w #8,%d1
	subq.w #8,%d3
	cmp.w #271,%d3
	bhi.s 9f
	addq.w #8,%d3
line:	move.w %d2,%d4
	sub.w %d0,%d4
	bpl.s 1f
	neg.w %d4
1:	move.w %d3,%d6
	sub.w %d1,%d6
	bpl.s 1f
	neg.w %d6
1:	cmp.w %d4,%d6
	bcs flat
	bne.s steep
	tst.w %d6
	bne.s steep
9:	rts
steep:	cmp.w %d1,%d3
	bge.s 1f
	exg %d0,%d2
	exg %d1,%d3
1:	lea nexts(%pc),%a4
	lea squares,%a2
	bsr ready
	bmi 9b
	lsl.w #7,%d4
	add.w %d4,%a2
nexts:	subq.w #1,%d6
	bmi 9b
	move.w %d7,%d2
	add.w %d1,%d0
	move.w %d0,%d7
	lsr.w #6,%d7
	move.w %d7,%d3
	sub.w %d2,%d3
	bpl.s 1f
	move.w %d7,%d2
1:	lsl.w #3,%d3
	moveq #7,%d4
	and.w %d2,%d4
	add.w %d4,%d3
	add.w %d3,%d3
	add.w %d3,%d3
	lsr.w #2,%d2
	and.w #0xFFFE,%d2
	move.l (%a6,%d3.w),%a5
	jmp (%a5)
flat:	exg %d0,%d1		| the same with x and y changed over
	exg %d2,%d3
	cmp.w %d1,%d3
	bge.s 1f
	exg %d0,%d2
	exg %d1,%d3
1:	lea nextf(%pc),%a4
	lea squares,%a2
	bsr ready
	bmi 9b
	add.w %d4,%d4
	add.w %d4,%a2
	lea {17*8*4}(%a6),%a6
	bsr.s nextf
	lea -{17*8*4}(%a6),%a6
	rts
nextf:	subq.w #1,%d6
	bmi 9b
	move.w %d7,%d2
	add.w %d1,%d0
	move.w %d0,%d7
	lsr.w #6,%d7
	move.w %d7,%d3
	sub.w %d2,%d3
	bpl.s 1f
	move.w %d7,%d2
1:	lsl.w #3,%d3
	moveq #7,%d4
	and.w %d2,%d4
	add.w %d4,%d3
	add.w %d3,%d3
	add.w %d3,%d3
	lsl.w #4,%d2
	and.w #0xFF80,%d2
	move.l (%a6,%d3.w),%a5
	jmp (%a5)
| along d1..d3, aside d0..d2. back: d0 aside * 64 at the first border of squares, d7 the same in whole points, d1 its step for 8 along, d6 how many squares, d4 the first one
ready:	move.w %d2,%d5
	sub.w %d0,%d5
	move.w %d3,%d6
	sub.w %d1,%d6
	add.w %d6,%d6
	lea parts_of,%a5
	muls.w (%a5,%d6.w),%d5	| 8 * 64 / length
	asr.l #6,%d5
	addq.w #4,%d3
	lsr.w #3,%d3
	move.w %d1,%d4
	addq.w #4,%d4
	lsr.w #3,%d4
	move.w %d3,%d6
	sub.w %d4,%d6
	beq.s 8f
	move.w %d4,%d7
	lsl.w #3,%d7
	sub.w %d1,%d7		| -4 to 4
	muls.w %d5,%d7
	asr.w #3,%d7
	lsl.w #6,%d0
	add.w #32,%d0
	add.w %d7,%d0
	move.w %d0,%d7
	lsr.w #6,%d7
	move.w %d5,%d1
	tst.w %d6
	rts
8:	moveq #-1,%d5
	rts
| bent_(x0,y0,x1,y1,x2,y2,kind,fine) : a string that bends towards x1,y1; in 2 pieces, or 4
bent_:	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 72(%sp),%d0
	bsr kind_
	move.w 50(%sp),%d0
	move.w 54(%sp),%d1
	move.w 58(%sp),%d2
	move.w 62(%sp),%d3
	move.w 66(%sp),%d4
	move.w 70(%sp),%d6
	add.w #64,%d0
	add.w #64,%d2
	add.w #64,%d4
	add.w #32,%d1
	add.w #32,%d3
	add.w #32,%d6
	tst.w 78(%sp)
	beq.s 1f
	bsr curve4
	bra.s 2f
1:	bsr curve
2:	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
| kind d0: a6 its tables, a3 the squares
kind_:	lea tables,%a6
	tst.b wire_turn
	beq.s 1f
	addq.w #4,%d0
1:	lsl.w #6,%d0
	add.w %d0,%a6		| 64 * 17 is what one kind has
	lsl.w #4,%d0
	add.w %d0,%a6
	lea slots-32,%a3
	rts
| whisk_(table,x,y,angle,kind) : the seven of a cat. table: 6 numbers for each, seen from the middle of its head
	.globl whisk_
whisk_:	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 64(%sp),%d0
	bsr.s kind_
	add.w #64,54(%sp)
	add.w #32,58(%sp)
	moveq #6,%d7
1:	move.w %d7,-(%sp)
	bne.s 2f
	moveq #2,%d0		| the low one is gold
	bsr.s kind_
2:	move.l 50(%sp),%a0
	move.w 56(%sp),%a1	| x
	move.w 60(%sp),%a2	| y
	move.w 64(%sp),%d7
	add.w #150,64(%sp)
	and.w #1023,%d7
	add.w %d7,%d7
	lea sine,%a4
	move.w (%a4,%d7.w),%d7
	asr.w #8,%d7
	asr.w #4,%d7
	move.b (%a0)+,%d0
	ext.w %d0
	add.w %a1,%d0
	move.b (%a0)+,%d1
	ext.w %d1
	add.w %a2,%d1
	move.b (%a0)+,%d2
	ext.w %d2
	add.w %a1,%d2
	move.b (%a0)+,%d3
	ext.w %d3
	add.w %a2,%d3
	sub.w %d7,%d3
	move.b (%a0)+,%d4
	ext.w %d4
	add.w %a1,%d4
	move.b (%a0)+,%d6
	ext.w %d6
	add.w %a2,%d6
	add.w %d7,%d6
	add.w %d7,%d6
	move.l %a0,50(%sp)
	bsr.s curve
	move.w (%sp)+,%d7
	dbra %d7,1b
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
| a bent string in two pieces: 0 (d0,d1), 1 (d2,d3), 2 (d4,d6)
curve:
	move.w %d0,%d5		| all three points well inside: nothing more to ask
	subq.w #8,%d5
	move.w %d2,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d4,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	lsr.w #1,%d5
	move.w %d1,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d3,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d6,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	and.w #0xFF00,%d5
	bne.s 5f
	bra two
5:	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d2
	add.w %d0,%d2
	add.w %d4,%d2
	asr.w #2,%d2
	add.w %d3,%d3
	add.w %d1,%d3
	add.w %d6,%d3
	asr.w #2,%d3
	move.w %d3,-(%sp)
	move.w %d2,-(%sp)
	bsr askl
	movem.w (%sp)+,%d0-%d3
	bra askl
curve4:
	move.w %d0,%d5		| all three points well inside: nothing more to ask
	subq.w #8,%d5
	move.w %d2,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d4,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	lsr.w #1,%d5
	move.w %d1,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d3,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d6,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	and.w #0xFF00,%d5
	bne.s 5f
	bra.s 6f
5:	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d2
	add.w %d0,%d2
	add.w %d4,%d2
	asr.w #2,%d2
	add.w %d3,%d3
	add.w %d1,%d3
	add.w %d6,%d3
	asr.w #2,%d3
	move.w %d3,-(%sp)
	move.w %d2,-(%sp)
	bsr askl
	movem.w (%sp)+,%d0-%d3
	bra askl
6:	| cut in the middle: 0, 01, m and m, 12, 2
	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d4
	asr.w #1,%d4
	add.w %d3,%d6
	asr.w #1,%d6		| 12
	add.w %d0,%d2
	asr.w #1,%d2
	add.w %d1,%d3
	asr.w #1,%d3		| 01
	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d4
	asr.w #1,%d4
	add.w %d3,%d6
	asr.w #1,%d6		| m
	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	bsr.s two
	movem.w (%sp)+,%d0-%d4/%d6
	bra two
two:	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d2
	add.w %d0,%d2
	add.w %d4,%d2
	asr.w #2,%d2
	add.w %d3,%d3
	add.w %d1,%d3
	add.w %d6,%d3
	asr.w #2,%d3
	move.w %d3,-(%sp)
	move.w %d2,-(%sp)
	bsr line
	movem.w (%sp)+,%d0-%d3
	bra line
| straight_(x0,y0,x1,y1,kind)
	.globl straight_
straight_: movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 64(%sp),%d0
	bsr kind_
	moveq #64,%d0
	move.l %d0,%d2
	moveq #32,%d1
	move.l %d1,%d3
	add.w 50(%sp),%d0
	add.w 54(%sp),%d1
	add.w 58(%sp),%d2
	add.w 62(%sp),%d3
	bsr askl
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
| wires_end_() : squares nobody drew into go back to the free ones; back: how many are to be sent
wires_end_: movem.l %d2-%d3/%a2-%a5,-(%sp)
	lea live,%a0
	move.l live_end,%a5
	lea slots-32+{T},%a2
	move.l names_,%a3
	lea free_list,%a4
	move.w free_squares,%d3
	move.b wire_turn,%d1	| the mark of this picture
	not.b %d1
	not.b wire_turn
	moveq #0,%d2		| the last one in use
1:	cmp.l %a0,%a5
	beq.s 4f
	move.l (%a0)+,%d0
	swap %d0
	cmp.b (%a2,%d0.w),%d1
	bne.s 2f
	cmp.w %d2,%d0
	bls.s 1b
	move.w %d0,%d2
	bra.s 1b
2:	move.w %d0,(%a4,%d3.w)
	addq.w #2,%d3
	swap %d0
	move.w %d0,(%a3)+
	clr.w (%a3)+
	lea squares,%a1
	clr.w (%a1,%d0.w)
	move.l -(%a5),-(%a0)	| the last one takes its place in the list
	bra.s 1b
4:	move.l %a5,live_end
	move.l %a3,names_
	move.w %d3,free_squares
	moveq #0,%d0
	move.w %d2,%d0
	lsr.w #5,%d0
	movem.l (%sp)+,%d2-%d3/%a2-%a5
	rts
""")
def cells(two,far):
    s="	move.w (%a2,%d2.w),%d4\n	bne.s 1f\n	jsr take\n1:	lea (%a3,%d4.w),%a0\n	"+MARK+" "+str(T)+"(%a0)\n"
    if two: s+=f"	add.w #{far},%d2\n"+s.replace('%a0','%a1')
    w(s.rstrip('\n'))
def put(v,l,a): # the 8 points of one line
    h,o=v>>16,v&0xFFFF; q=l*4
    if not v: return
    r=lambda q: f"{q}(%{a})" if q else f"(%{a})"
    if not o: w(f"	ori.w #{h},{r(q)}")
    elif not h: w(f"	ori.w #{o},{r(q+2)}")
    else: w(f"	ori.l #{v},{r(q)}")
def nib(v,x,c): return v|c<<(28-4*x)
T_=[]
for MARK,name,wide,c in [(m,n+m,w_,c_) for m in ('st','sf') for n,w_,c_ in KIND]:
    for flat in (0,1):
        for k in range(17):
            s=k if k<=8 else k-17 # the table goes on below 0, see the order below
            for ph in range(8):
                pass
        def one(s,ph):
            L=[[0]*8,[0]*8]
            for i in range(8):
                f=(i+.5)/8; a=ph+int(abs(s)*(f if s>=0 else 1-f))
                for j in range(wide):
                    b=a+j
                    if b>15: continue
                    if flat: L[b>>3][b&7]=nib(L[b>>3][b&7],i,c[(i+j)&3])
                    else: L[b>>3][i]=nib(L[b>>3][i],b&7,c[(i+j)&3])
            return L
        T_.append((name,flat))
        for s in range(-8,9):
            for ph in range(8):
                L=one(s,ph); w(f"{name}{flat}_{s+8}_{ph}:"); cells(any(L[1]),128 if flat else 2)
                for l in range(8): put(L[0][l],l,'a0')
                for l in range(8): put(L[1][l],l,'a1')
                w("	addq.l #2,%a2" if flat else "	lea 128(%a2),%a2"); w("	jmp (%a4)")
w(f"	.section .bss\n	.globl slots\n	.balign 32\n	.space 32\nslots: .space {2*T}\n	.text")
w("	.balign 2\nparts_of: .word 0,"+",".join(str(min(32767,round(32768/k))) for k in range(1,512)))
w("	.balign 4\ntables = .+%d"%(8*8*4)) # slope 0 is in the middle
for name,flat in T_:
    for s in range(-8,9): w("	.long "+",".join(f"{name}{flat}_{s+8}_{ph}" for ph in range(8)))
open('strings.s','w').write("\n".join(O)+"\n")
