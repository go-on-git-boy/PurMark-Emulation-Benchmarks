# dsp.py OUT : the program of the signal processor, own work. It takes a list from the main processor, turns, lights, cuts and sets up all triangles and hands them to the drawing chip.
# Places: G what is kept (reached through i6), points of a model from POINTS on (16 numbers each), the memory both processors see at LIST (16 bits at a time), the ROM with models and pictures at ROM
import sys
from sasm import assemble
N=dict(G=0x28100,CUTA=0x28200,CUTB=0x28300,RECS=0x28400,PLANES=0x28600,POINTS=0x2A000,LIST=0x400000,COMM=0x3400000,CONF=0x3500000,ROM=0x3600000,CARD=0x2400000,PIC=0x2600000)
# offsets from i6
for i,n in enumerate("M00 M01 M02 M10 M11 M12 M20 M21 M22 MT0 MT1 MT2 E00 E01 E02 E10 E11 E12 E20 E21 E22 ET0 ET1 ET2 LW0 LW1 LW2 AMB LM0 LM1 LM2 ONE TR TG TB SIDE_X SIDE_Y WIDE NEAR FOCUS CX CY K255 BOTH TWO MAGIC FOUR KIND NPOINTS NTRI SAVE SIZE KEEP SERIAL EDGE".split()): N[n]=i-32
assert N["EDGE"]<32
S=[]; e=lambda s: S.append(s)
# how far forward is counted in quarters of a pace, so that 1 divided by it is what the chip wants. Adding and taking away a number so big that only sixteenths are left rounds the places on the screen
MAGIC=1.5*(1<<19)
FLOATS=dict(ONE=1,SIDE_X=.775/4,SIDE_Y=.585/4,WIDE=5/4,NEAR=.3*4,FOCUS=336*4,CX=256+MAGIC,CY=192+MAGIC,K255=255,TWO=2,MAGIC=MAGIC,FOUR=4,AMB=1)
e("""	mode1=0x10000
	nop
	m5=0
	m6=2
	m7=1
	i6=G""")
for r in range(8): e(f"	l{r}=0")
for k,v in FLOATS.items(): e(f"	r0=!{v}\n	dm({k},i6)=r0")
e("	r0=0\n	dm(BOTH,i6)=r0\n	dm(COMM+1)=r0\n	i2=PLANES")
for p in ((0,0,.25,-.3),(-1,0,1.25,0),(1,0,1.25,0),(0,-1,1.25,0),(0,1,1.25,0)):
    for v in p: e(f"	r0=!{v}\n	dm(i2,m7)=r0")
# ---- the drawing chip: its settings, then the pictures
def reg(a,v): e(f"	r0={v}\n	dm(CARD+{a})=r0\n	call idle")
def conf(a,v): e(f"	r0={v}\n	dm(CONF+{a})=r0")
conf(4,0xFF000000); conf(16,1)
reg(0x84,1); reg(0x85,0x108|8<<4|2<<20); reg(0x86,0x40|0x20|0x80|0x30<<23|1<<21|1<<22|96<<11); reg(0x87,383<<22); reg(0x80,2)
reg(0x82,27<<16|39); reg(0x83,384<<16|511); reg(0x88,602<<16|40); reg(0x89,425<<16|3); reg(0x85,0x8|8<<4|2<<20|0x1E000)
e("	r1=0\n	r2=0x01080808\n	r3=0\n	do clut times 32\n	r0=r1\n	dm(CARD+0x8a)=r0\n	call idle\n	r1=r1+r2\n	nop\nclut:	nop\n	r0=0x20ffffff\n	dm(CARD+0x8a)=r0\n	call idle")
reg(0x46,512); reg(0x47,384); reg(0xC2,0); reg(0xC1,32<<6)
e("""	r0=0
	dm(COMM)=r0
	dm(SERIAL,i6)=r0
	jump next
idle:	r12=0x380
	r13=4
idle1:	r11=dm(CARD)
	r11=r11 and r12
	if ne jump idle
	r13=r13-1
	if ne jump idle1
	rts
; ---- one number of the list: two halves
word:	r0=dm(i3,m7)
	r1=dm(i3,m7)
	r0=lshift r0 by 16
	r0=r0 or r1
	rts
fword:	r0=dm(i3,m7)
	r1=dm(i3,m7)
	r0=lshift r0 by 16
	r0=r0 or r1
	r1=-16
	f0=float r0 by r1
	rts
; ---- wait for the next list
next:	r15=dm(SERIAL,i6)
	r15=r15+1
	r1=255
	r15=r15 and r1
	dm(SERIAL,i6)=r15
wait:	r0=dm(COMM)
	r0=r0 and r1
	comp(r0,r15)
	if ne jump wait
	r0=lshift r15 by 2
	dm(COMM)=r0
	i3=LIST
	i5=CARD+0x30
order:	call word
	r1=1
	comp(r0,r1)
	if eq jump o_set
	r1=2
	comp(r0,r1)
	if eq jump o_mesh
	r1=3
	comp(r0,r1)
	if eq jump o_card
	r1=4
	comp(r0,r1)
	if eq jump o_eye
	r1=5
	comp(r0,r1)
	if eq jump o_pic
; the end: tell when all is drawn, change the pictures at the second beat of the screen, tell again
	r0=0
	dm(CARD+0x48)=r0
	call idle
	r15=dm(SERIAL,i6)
	r0=lshift r15 by 2
	r0=r0+1
	dm(COMM)=r0
	r0=5
	dm(CARD+0x4a)=r0
	r1=0x70000000
swap:	r0=dm(CARD)
	r0=r0 and r1
	if ne jump swap
	r0=lshift r15 by 2
	r1=2
	r0=r0+r1
	dm(COMM)=r0
	jump next
; ---- order 1: n times a place and what to write there
o_set:	call word
	r2=r0
	do set1 times r2
	call word
	i2=r0
	call word
	dm(i2,m7)=r0
	nop
set1:	nop
	jump order
; ---- order 4: the eye (9 numbers how it is turned, 3 where it is), then the light: 3 and the evenly spread part
o_eye:	i2=G+E00
	do eye1 times 16
	call fword
	dm(i2,m7)=r0
	nop
eye1:	nop
	jump order
; ---- order 5: a picture and all its halves from the ROM into the drawing chip
o_pic:	call word
	i4=r0
	call idle
	r4=256
	r5=PIC
pic1:	r6=r5
	r7=lshift r4 by -1
	r3=128
	do pic2 times r4
	i2=r6
	r6=r6+r3
	do pic3 times r7
	r0=dm(i4,m7)
	dm(i2,m7)=r0
	nop
pic3:	nop
	nop
pic2:	nop
	r3=0x8000
	r5=r5+r3
	r4=r7
	r3=1
	comp(r4,r3)
	if gt jump pic1
	r0=dm(i4,m7)
	i2=r5
	dm(i2,m7)=r0
	call idle
	jump order
; ---- order 2: a model: place in the ROM, 9 numbers how it is turned, 3 where it is, 3 its colour
o_mesh:	call word
	r1=ROM
	r0=r0+r1
	i4=r0
	i2=CUTA
	do mesh1 times 15
	call fword
	dm(i2,m7)=r0
	nop
mesh1:	nop
	i0=CUTA
	r0=dm(12,i0)
	dm(TR,i6)=r0
	r0=dm(13,i0)
	dm(TG,i6)=r0
	r0=dm(14,i0)
	dm(TB,i6)=r0
	r0=dm(i4,m7)
	dm(KIND,i6)=r0
	r0=dm(i4,m7)
	dm(NPOINTS,i6)=r0
	r0=dm(i4,m7)
	dm(NTRI,i6)=r0
	r0=dm(i4,m7)
	dm(SIZE,i6)=r0""")
# the model's and the eye's turning together: M[k][i] = m[i].e[k]; its place; the light as the model sees it
def dot(a,b,to,off=None):   # a: three offsets from i0, b: three names from i6
    e(f"	f0=dm({a[0]},i0)\n	f4=dm({b[0]},i6)\n	f8=f0*f4,f0=dm({a[1]},i0)\n	f4=dm({b[1]},i6)\n	f12=f0*f4,f0=dm({a[2]},i0)\n	f8=f8+f12,f4=dm({b[2]},i6)\n	f12=f0*f4\n	f8=f8+f12\n	dm({to},i6)=f8")
for k in range(3): e(f"	f0=dm({9+k},i0)\n	f1=dm(ET{k},i6)\n	f0=f0-f1\n	dm({9+k},i0)=f0")
for k in range(3):
    for i in range(3): dot([i*3,i*3+1,i*3+2],[f"E{k}{j}" for j in range(3)],f"M{k}{i}")
    dot([9,10,11],[f"E{k}{j}" for j in range(3)],f"MT{k}")
for i in range(3): dot([i*3,i*3+1,i*3+2],["LW0","LW1","LW2"],f"LM{i}")
e("	f4=dm(FOUR,i6)")
for n in ("M20","M21","M22","MT2"): e(f"	f0=dm({n},i6)\n	f0=f0*f4\n	dm({n},i6)=f0")
# is all of it on the screen, or nothing of it? SIZE is a bit more than half of its size
e("	f4=dm(SIZE,i6)\n	f5=-f4\n	f15=dm(MT2,i6)\n	r0=dm(BOTH,i6)\n	dm(EDGE,i6)=r0\n	r1=1")
for side,place in (("SIDE_X","MT0"),("SIDE_Y","MT1")): e(f"""	f2=dm({side},i6)
	f2=f2*f15,f0=dm({place},i6)
	f0=abs f0
	f2=f2-f0
	comp(f2,f5)
	if lt jump order
	comp(f2,f4)
	if lt dm(EDGE,i6)=r1""")
e("""	f0=dm(FOUR,i6)
	f1=recips f0
	f2=f15*f1
	comp(f2,f5)
	if lt jump order
	f0=dm(NEAR,i6)
	f0=f0*f1
	f2=f2-f0
	comp(f2,f4)
	if lt dm(EDGE,i6)=r1""")
def project():      # f13 f14 f15: a point as the eye sees it, onto the screen; f0 and f1 are its place in the picture. i7: the point
    e("""	f9=recips f15,f3=dm(TWO,i6)
	f8=f9*f15
	f8=f3-f8
	f9=f9*f8,f4=dm(FOCUS,i6)
	f4=f4*f9,dm(7,i7)=f9
	f13=f13*f4
	f14=f14*f4
	f0=f0*f9,f5=dm(CX,i6)
	f1=f1*f9,f6=dm(CY,i6)
	f13=f13+f5,dm(5,i7)=f0
	f14=f6-f14,dm(6,i7)=f1
	f11=dm(MAGIC,i6)
	f14=f14-f11
	f13=f13-f11,dm(1,i7)=f14
	dm(0,i7)=f13""")
e("""	i7=POINTS
	m4=16
	f3=dm(TWO,i6)
	f7=dm(K255,i6)
	f11=dm(MAGIC,i6)
	r0=dm(EDGE,i6)
	r1=dm(KIND,i6)
	r0=pass r0
	if eq jump inside
	r1=pass r1,r0=dm(NPOINTS,i6)
	if eq jump go0
	jump go1
inside:	r1=pass r1,r0=dm(NPOINTS,i6)
	if eq jump go2
	jump go3""")
def points(k):      # one step in each line: the points through the matrix, their light and colour, onto the screen. k: 0 plain, 1 lit, 2 plain, 3 lit and all on the screen
    lit=k&1; edge=k<2
    e(f"""go{k}:	do pts{k} times r0
	f0=dm(i4,m7)
	f1=dm(i4,m7)
	f2=dm(i4,m7)
	f4=dm(M00,i6)
	f8=f0*f4,f5=dm(M01,i6)
	f12=f1*f5,f6=dm(M02,i6)
	f12=f2*f6,f8=f8+f12,f4=dm(M10,i6)
	f8=f8+f12,f15=dm(MT0,i6)
	f9=f0*f4,f13=f8+f15,f5=dm(M11,i6)
	f12=f1*f5,f6=dm(M12,i6)
	f12=f2*f6,f9=f9+f12,f4=dm(M20,i6)
	f9=f9+f12,f15=dm(MT1,i6)
	f8=f0*f4,f14=f9+f15,f5=dm(M21,i6)
	f12=f1*f5,f6=dm(M22,i6)
	f12=f2*f6,f8=f8+f12,f0=dm(i4,m7)
	f8=f8+f12,f15=dm(MT2,i6)
	f15=f8+f15,f1=dm(i4,m7)""")
    if edge: e(f"""	r10=0
	f4=dm(SIDE_X,i6)
	f4=f4*f15,f5=dm(SIDE_Y,i6)
	f5=f5*f15,f6=dm(NEAR,i6)
	f8=abs f13,dm(9,i7)=f13
	f9=abs f14,dm(10,i7)=f14
	comp(f8,f4),dm(11,i7)=f15
	if gt jump side{k}
	comp(f9,f5)
	if gt jump side{k}
	comp(f15,f6)
	if lt jump side{k}
back{k}:	dm(8,i7)=r10""")
    if lit: e("""	f9=recips f15,f2=dm(i4,m7)
	f8=f9*f15,f4=dm(LM0,i6)
	f8=f3-f8,f5=dm(LM1,i6)
	f9=f9*f8,f6=dm(LM2,i6)
	f8=f0*f4,dm(7,i7)=f9
	f12=f1*f5,f10=dm(i4,m7)
	f12=f2*f6,f8=f8+f12,f0=dm(i4,m7)
	f8=f8+f12,f15=dm(AMB,i6)
	f8=f8+f15,f1=dm(i4,m7)
	f8=max(f8,f15),f4=dm(TR,i6)
	f4=f4*f10,f5=dm(TG,i6)
	f4=f4*f8,f6=dm(TB,i6)
	f4=min(f4,f7)
	f5=f5*f0,dm(2,i7)=f4
	f5=f5*f8
	f5=min(f5,f7)
	f6=f6*f1,dm(3,i7)=f5
	f6=f6*f8
	f6=min(f6,f7),f4=dm(FOCUS,i6)""")
    else: e("""	f9=recips f15,f2=dm(i4,m7)
	f8=f9*f15,f4=dm(TR,i6)
	f8=f3-f8,f5=dm(TG,i6)
	f9=f9*f8,f6=dm(TB,i6)
	f4=f4*f0,dm(7,i7)=f9
	f4=min(f4,f7)
	f5=f5*f1,dm(2,i7)=f4
	f5=min(f5,f7)
	f6=f6*f2,dm(3,i7)=f5
	f6=min(f6,f7),f4=dm(FOCUS,i6)""")
    e(f"""	f4=f4*f9,dm(4,i7)=f6
	f13=f13*f4,f0=dm(i4,m7)
	f14=f14*f4,f1=dm(i4,m7)""")
    if edge: e("	dm(12,i7)=f0\n	dm(13,i7)=f1")
    e(f"""	f0=f0*f9,f5=dm(CX,i6)
	f1=f1*f9,f6=dm(CY,i6)
	f13=f13+f5,dm(5,i7)=f0
	f14=f6-f14,dm(6,i7)=f1
	f14=f14-f11
	f13=f13-f11,dm(1,i7)=f14
	nop
pts{k}:	dm(i7,m4)=f13
	jump {'tris' if edge else 'whole'}""")
def sides(k):  # what a point is outside of: 1 near side, 2 4 8 16 too far aside for the chip, 32 to 256 the four sides of the screen
    e(f"""side{k}:	comp(f15,f6)
	if lt r10=bset r10 by 0
	f8=-f4
	f9=-f5
	comp(f13,f4)
	if gt r10=bset r10 by 5
	comp(f13,f8)
	if lt r10=bset r10 by 6
	comp(f14,f5)
	if gt r10=bset r10 by 7
	comp(f14,f9)
	if lt r10=bset r10 by 8
	f6=dm(WIDE,i6)
	f6=f6*f15
	f8=-f6
	comp(f13,f6)
	if gt r10=bset r10 by 1
	comp(f13,f8)
	if lt r10=bset r10 by 2
	comp(f14,f6)
	if gt r10=bset r10 by 3
	comp(f14,f8)
	if lt r10=bset r10 by 4
	jump back{k}""")
for k in range(4): points(k)
sides(0); sides(1)
# ---- the triangles of a model that is all on the screen: which way round they go, the others are left out
e("""whole:	r7=dm(NTRI,i6)
	do whole9 times r7
	i0=dm(i4,m7)
	i1=dm(i4,m7)
	i2=dm(i4,m7)
	f0=dm(0,i0)
	f1=dm(0,i1)
	f8=f0-f1,f2=dm(0,i2)
	f10=f1-f2,f4=dm(1,i0)
	f5=dm(1,i1)
	f9=f4-f5,f6=dm(1,i2)
	f11=f5-f6
	f12=f8*f11
	f13=f10*f9
	f12=f12-f13
	if gt call drawn
	nop
whole9:	nop
	jump order""")
e("""tris:	r7=dm(NTRI,i6)
	do tri9 times r7
	i0=dm(i4,m7)
	i1=dm(i4,m7)
	i2=dm(i4,m7)
	r0=dm(8,i0)
	r1=dm(8,i1)
	r2=dm(8,i2)
	r3=r0 and r1
	r3=r3 and r2
	if ne jump tri8
	r3=r0 or r1
	r3=r3 or r2
	r4=31
	r3=r3 and r4
	if ne call cut
	r3=pass r3
	if eq call draw
tri8:	nop
	nop
tri9:	nop
	jump order""")
# ---- one triangle, i0 i1 i2: the way round, sorted from top to bottom, then how much everything changes for each step right and down
e("""draw:	f0=dm(0,i0)
	f1=dm(0,i1)
	f2=dm(0,i2)
	f8=f0-f1,f4=dm(1,i0)
	f10=f1-f2,f5=dm(1,i1)
	f9=f4-f5,f6=dm(1,i2)
	f11=f5-f6
	f12=f8*f11
	f13=f10*f9,f14=dm(BOTH,i6)
	f12=f12-f13
	f13=f12*f14
	f12=max(f12,f13)
	f12=pass f12
	if le rts
drawn:	comp(f4,f5)
	if le jump sort1
	f7=pass f4
	f4=pass f5
	f5=pass f7
	r7=i0
	i0=i1
	i1=r7
sort1:	comp(f5,f6)
	if le jump sort2
	f7=pass f5
	f5=pass f6
	f6=pass f7
	r7=i1
	i1=i2
	i2=r7
	comp(f4,f5)
	if le jump sort2
	f7=pass f4
	f4=pass f5
	f5=pass f7
	r7=i0
	i0=i1
	i1=r7
sort2:	f0=dm(0,i0)
	f1=dm(0,i1)
	f8=f0-f1,f2=dm(0,i2)
	f10=f1-f2,dm(-14,i5)=f0
	f9=f4-f5,dm(-13,i5)=f4
	f11=f5-f6,dm(-12,i5)=f1
	f12=f8*f11,dm(-11,i5)=f5
	f13=f10*f9,dm(-10,i5)=f2
	f12=f12-f13,dm(-9,i5)=f6
	f13=recips f12,f14=dm(TWO,i6)
	f7=f13*f12,f0=dm(2,i0)
	f7=f14-f7,f1=dm(2,i1)
	f13=f13*f7,f2=dm(2,i2)
	f8=f8*f13
	f9=f9*f13
	f10=f10*f13
	f11=f11*f13""")
P=[(2,0),(3,1),(4,2),(5,5),(6,6),(7,7)]   # where it lies in a point, which number it is for the chip
for j,(o,r) in enumerate(P):
    n=P[j+1][0] if j<5 else None; q=P[j-1][1] if j else None
    e("	f4=f0-f1"+(f",dm({8+q},i5)=f7" if j else "")); e(f"	f5=f1-f2,dm({r-8},i5)=f0")
    e("	f6=f4*f11"+(f",f0=dm({n},i0)" if n else "")); e("	f7=f5*f9"+(f",f1=dm({n},i1)" if n else "")); e("	f6=f6-f7"+(f",f2=dm({n},i2)" if n else ""))
    e(f"	f7=f5*f8,dm({r},i5)=f6\n	f3=f4*f10\n	f7=f7-f3")
e("	dm(15,i5)=f7\n	dm(16,i5)=f12\n	rts")
# ---- a triangle that has to be cut: five sides one after the other, then a fan of what is left. Eight numbers for each corner. Leaves r3 = 1, so that nothing is drawn after it
e("cut:	i7=CUTA")
for i in range(3):
    for o in (9,10,11,12,13,2,3,4): e(f"	f0=dm({o},i{i})\n	dm(i7,m7)=f0")
e("""	r15=3
	r9=CUTA
	r13=CUTB
	i2=PLANES
	r14=5
	dm(SAVE,i6)=r14
cut1:	f4=dm(i2,m7)
	f5=dm(i2,m7)
	f6=dm(i2,m7)
	f7=dm(i2,m7)
	r0=lshift r15 by 3
	r0=r0+r9
	i0=r9
	i7=r0""")
for j in range(8): e(f"	f0=dm({j},i0)\n	dm({j},i7)=f0")
e("""	i7=r13
	r14=0
	do cut3 times r15
	f0=dm(0,i0)
	f1=dm(1,i0)
	f2=dm(2,i0)
	f10=f0*f4
	f12=f1*f5
	f10=f10+f12
	f12=f2*f6
	f10=f10+f12
	f10=f10+f7
	f0=dm(8,i0)
	f1=dm(9,i0)
	f2=dm(10,i0)
	f11=f0*f4
	f12=f1*f5
	f11=f11+f12
	f12=f2*f6
	f11=f11+f12
	f11=f11+f7
	f10=pass f10
	if lt jump cut2
	r14=r14+1""")
for j in range(8): e(f"	f0=dm({j},i0)\n	dm(i7,m7)=f0")
e("""cut2:	f3=f10*f11
	f3=pass f3
	if ge jump cut4
	f12=f10-f11,f2=dm(TWO,i6)
	f3=recips f12
	f8=f3*f12
	f8=f2-f8
	f3=f3*f8
	f8=f3*f12
	f8=f2-f8
	f3=f3*f8
	f3=f3*f10
	r14=r14+1""")
for j in range(8): e(f"	f0=dm({j},i0)\n	f1=dm({8+j},i0)\n	f1=f1-f0\n	f1=f1*f3\n	f0=f0+f1\n	dm(i7,m7)=f0")
e("""cut4:	modify(i0,8)
	nop
cut3:	nop
	r0=r9
	r9=r13
	r13=r0
	r15=r14
	r0=3
	comp(r15,r0)
	if lt jump cut9
	r0=dm(SAVE,i6)
	r0=r0-1
	dm(SAVE,i6)=r0
	if ne jump cut1
	dm(KEEP,i6)=r15
	i0=r9
	i7=RECS
	do cut5 times r15
	f13=dm(0,i0)
	f14=dm(1,i0)
	f15=dm(2,i0)
	f0=dm(5,i0)
	dm(2,i7)=f0
	f0=dm(6,i0)
	dm(3,i7)=f0
	f0=dm(7,i0)
	dm(4,i7)=f0
	f0=dm(3,i0)
	f1=dm(4,i0)""")
project()
e("""	modify(i0,8)
	modify(i7,16)
	nop
cut5:	nop
	r15=dm(KEEP,i6)
	r15=r15-1
	r15=r15-1
	r0=RECS+16
	dm(SAVE,i6)=r0
	do cut6 times r15
	i0=RECS
	r0=dm(SAVE,i6)
	i1=r0
	r1=16
	r0=r0+r1
	i2=r0
	dm(SAVE,i6)=r0
	call draw
	nop
	nop
cut6:	nop
cut9:	r3=1
	rts
; ---- order 3: an upright square as the eye sees it: right, up, forward, half its width and height; the picture's place: left, top, right, bottom; its colour and how solid
o_card:	i2=CUTA
	do card1 times 13
	call fword
	dm(i2,m7)=r0
	nop
card1:	nop
	i0=CUTA
	f15=dm(2,i0)
	f0=dm(FOUR,i6)
	f15=f15*f0,f0=dm(NEAR,i6)
	comp(f15,f0)
	if lt jump order
	r0=dm(BOTH,i6)
	dm(SAVE,i6)=r0
	r0=!-1.
	dm(BOTH,i6)=r0
	r0=dm(12,i0)
	dm(CARD+0x2c)=r0
	i7=RECS""")
for a,b in ((0,0),(0,1),(1,1),(1,0)):
    e(f"""	f13=dm(0,i0)
	f0=dm(3,i0)
	f13=f13{'+-'[1-a]}f0
	f14=dm(1,i0)
	f0=dm(4,i0)
	f14=f14{'-+'[1-b]}f0
	f15=dm(2,i0)
	f0=dm(FOUR,i6)
	f15=f15*f0
	f0=dm({5+a*2},i0)
	f1=dm({6+b*2},i0)"""); project()
    for j in range(3): e(f"	r0=dm({9+j},i0)\n	dm({2+j},i7)=r0")
    e("	modify(i7,16)")
e("""	i0=RECS
	i1=RECS+16
	i2=RECS+32
	call draw
	i0=RECS
	i1=RECS+32
	i2=RECS+48
	call draw
	r0=dm(SAVE,i6)
	dm(BOTH,i6)=r0
	jump order""")
boot_at=20
main,names=assemble("\n".join(S),0x20400,N)
# the first 256 steps are fetched by the processor itself, one byte for each 16 bits of the shared memory; they fetch the rest, three numbers for each step
boot,_=assemble("""	nop
	nop
	nop
	nop
	m7=1
	m15=1
	l3=0
	l11=0
	i3=LIST+0x600
	i11=0x20400
	r7=COUNT
	do more times r7
	r0=dm(i3,m7)
	r1=dm(i3,m7)
	r2=dm(i3,m7)
	r0=lshift r0 by 16
	r0=r0 or r1
	px2=r0
	px1=r2
	nop
	pm(i11,m15)=px
	nop
more:	nop
	jump MAIN
""".replace("pm(i11,m15)=px","nop"),0x20000,dict(LIST=N["LIST"],COUNT=len(main),MAIN=0x20400))
boot[boot_at]=2<<45|1<<44|3<<41|7<<38|31<<33|1<<32|1<<31|0xDB<<23   # PM(I11,M15)=PX
assert len(boot)<=256 and 0x600//2+len(main)*3//2+2<=16384,"too long"
half=[(w>>8*k&255) for w in boot+[0]*(256-len(boot)) for k in range(6)]
for w in main: half+=[w>>32,w>>16&0xFFFF,w&0xFFFF]
if len(half)&1: half.append(0)
open(sys.argv[1],"wb").write(b"".join(h.to_bytes(2,"big") for h in half)); print("signal processor:",len(main),"steps")
if len(sys.argv)>2: open(sys.argv[2],"w").write("".join(f"{v:X} {k}\n" for k,v in sorted(names.items(),key=lambda x:x[1]) if 0x20000<=v<0x24000 and k.upper() not in N))
