"""Emulator Benchmark for the Cassette Vision (uPD777). Builds the .bin777 and .ptn777 files."""
import sys
from asm777 import Asm, nxt, bin777, ptn777
import art
PAT, P7, P8 = art.tables()

V = {'SY': (0, 0), 'SX': (0, 1), 'SP': (0, 2), 'SC': (0, 3)}
def put(h, names):
    for l, n in enumerate(names.split()):
        if n != '-':
            assert n not in V and not (l == 3 and h < 0x19 and n[0] != '_'), n
            V[n] = (h, l)
put(0x1F, 'ROW TI TMP TM2')
put(0x1E, 'CK CK1 CK2 CK3')
put(0x1D, 'T0 T1 FP FC')
put(0x1C, 'F0 F1 F2 F3')
put(0x1B, 'MT MS MK FR')
# race and flight
put(23, 'POS IX EC -')
put(17, 'XCA TOPA CRV -'); put(18, 'WWA PDA DIR -'); put(19, 'PLA BASA WL -')
put(20, 'XCB TOPB CM -'); put(21, 'WWB PDB CH -'); put(22, 'PLB BASB - -')
V['OD'] = (17, 0); V['CL'] = (22, 2); V['WH'] = (24, 0)      # OD+2..4: depth and fraction of the three cars
# crowd
put(0x19, 'BAND PHA PHB BCOL')
# battle
B = {}
def putb(h, names):
    for l, n in enumerate(names.split()):
        if n != '-':
            assert not (l == 3 and h < 0x19), n
            V[n] = (h, l)
putb(0x13, 'RXH RXL N -'); putb(0x14, 'RYH RYL COL -'); putb(0x15, 'DXH DXL LAST -'); putb(0x16, 'DYH DYL ANG -')
putb(0x17, 'SXH SXL LEG -'); putb(0x18, 'SYH SYL QQ -'); putb(0x19, 'PXH PXL PYH PYL'); putb(0x1A, 'VX VY AH AL')
putb(0x12, '- - SG -')     # the fourth thing of BATTLE never uses its picture number as a sprite there
putb(0x11, '- - - -')

SPAN = 9        # places 9..16: long strips; places 0..8: things
A = Asm(V)
A.const = dict(PAT)
low, high = [], []

def text(line, s):
    s = s.center(12).rstrip()
    out = []
    for i, c in enumerate(s):
        if c != ' ': out.append('@SP+%d ; =%d' % (i, PAT[c]))
    return ' ; '.join(out)

low.append(f'''
init: flags 0 0 ; A=#1 ; fl a ; fr a
  A=#0 ; B=#0 ; C=#0 ; D=#0 ; @ROW
i1: a=>ma ; h-=#1 ; jp i1
  jp far1
''')
low.append('''
row: sk4h ; jp row2 ; jp row          # to the next row of the picture (four lines)
row2: sk4h ; jp row2 ; ret
''')
low.append('''
fstart: skvb ; jp fs2 ; jp fstart     # end of the blank lines, row 0 begins
fs2: @ROW ; =0 ; ret
''')
low.append('''
rec: skb m,#16 ; jp rec2                 # A = 512 / (TI + 1), at most 127
rec1: jpm 0
rec2: shr m,1 ; js rec1 ; shr a ; ret
sin: jpm 1                            # A = sine of a sixteenth of a quarter turn, or a note
''')
low.append('''
mix: @CK ; m+=a ; NOP ; a=m,1 ; m+=a ; NOP ; a=m,2 ; m+=a ; NOP ; a=m,3 ; m+=a ; NOP ; ret
tick: @FP ; m+=#6 ; nop ; skb m,#63 ; jp tk2 ; ret
tk2: m-=#31,2 ; nop ; m-=#31 ; nop ; m-=#1 ; nop ; @FC ; m+=#1 ; nop ; ret
''')
low.append('''
fend: skvb ; jp fend                  # wait for the blank lines, then music and scene time
  @FR ; m+=#1 ; NOP
  @MT ; m-=#1 ; jp fe5
  =6 ; @MS ; m+=#1 ; NOP
  a=m ; @TMP ; m=a ; shr m ; shr m ; shr m ; a=m ; B=#7 ; a&=b ; @TI ; m=a ; js sin
  a+=a ; b=a ; A=#1 ; b-=a ; nop ; fr b
  @MS ; a=m ; @MK ; b=m ; a+=b ; shr b
  @MS ; skz m&b ; a+=b ; @TMP ; m+=a ; NOP ; a=m ; B=#7 ; a&=b ; @TI ; m=a ; js sin ; fl a
fe5: @T0 ; m+=#1 ; nop ; skb m,#21 ; jp fe6 ; ret
fe6: =0 ; @T1 ; m+=#1 ; nop ; skb m,#30 ; jp fe7 ; ret
fe7: =0 ; retskip
''')
low.append('''
scan: @ROW ; a=m ; a+=a ; @SY+8       # the things that touch this row
sc1: skne m,a,0 ; jp sc2
sc3: h-=#1 ; jp sc1 ; ret
sc2: m+=#2,3 ; nop ; m+=#17,0 ; jp sc4
  m-=#16,0 ; nop ; jp sc3
sc4: nrm ; jp sc3
one: skne m,a,0 ; jp on2 ; ret
on2: m+=#2,3 ; nop ; m+=#17,0 ; jp on4
  m-=#16,0 ; nop ; ret
on4: nrm ; ret
''')
low.append(f'''
clr: @SP+11                           # empty text line, colour from A
cl1: ={PAT[' ']} ; l 3 ; m=a,2 ; h-=#1 ; jp cl1 ; ret
tset: A=#77 ; B=#6 ; @SY+11
ts1: =126 ; l 1 ; m=a ; l 0 ; a-=b ; nop ; h-=#1 ; jp ts1 ; ret
tline: js row ; @SC+11                 # seven rows with twelve places
ln1: nrm ; m+=#16 ; nop ; h-=#1 ; jp ln1
  @SC ; skb m,#112 ; ret ; jp tline
''')
low.append('''
dig: @TMP ; m=a ; skb m,#7 ; m+=#1 ; nop ; skb m,#15 ; m+=#1 ; nop ; a=m ; ret
''')
# the long strips get their fixed parts, all things are out of sight
low.append(f'''
clrs: A=#0 ; B=#0 ; C=#0 ; D=#0 ; @SY+26      # clear all but the lasting values
cs1: a=>ma ; h-=#1 ; jp cs1
  B=#11 ; C=#solid ; A=#126 ; @SY+16
cs2: a=>ma ; h-=#1 ; jp cs2 ; ret
''')
low.append('''
keep: @FC ; a=m ; =0 ; @FP ; =6 ; ret
''')
# ---------------------------------------------------------------- road part shared by FLIGHT and RACE
low.append(f'''
stripe: @IX ; a=m ; @TI ; m=a ; js rec ; @POS ; b=m ; a+=b ; @TMP ; m=a ; A=#8 ; skz m&a ; ret ; retskip
''')
# ---------------------------------------------------------------- things
def thing(k, y, x, p, c, prio=1):
    return f'@SY+{k} ; A=#{2 * y | prio} ; B=#{x} ; C=#{PAT[p]} ; D=#{c * 2} ; a=>ma'

# ================================================================ main
high.append(f'''
main: js tset
  A=#41 ; mode a                      # title: dark ground, letters bright
  flags 1 1
ti0: js fstart ; js row ; js row ; js row ; js row ; js row ; js row
  A=#2 ; js clr ; {text(0, 'EMULATOR')} ; js tline ; js row
  A=#2 ; js clr ; {text(0, 'BENCHMARK')} ; js tline ; js row ; js row ; js row
  A=#12 ; js clr ; {text(0, 'CASSETTE')} ; js tline ; js row
  A=#12 ; js clr ; {text(0, 'VISION')} ; js tline ; js row ; js row ; js row
  js fend ; nop ; @T1 ; skb m,#11 ; jp flight ; jp ti0
''')
def grad(base, steps):
    s = f'  @ROW ; A=#{base * 2}\n'
    for r, c in steps: s += f'  skb m,#{r} ; A=#{c * 2}\n'
    return s

# ---------------------------------------------------------------- FLIGHT
# a pyramid: XC TOP / WW PD / PL BAS lie together, its three strips seven places before
low.append('''
pyr: skb m,a,1 ; ret ; h+=#2 ; l 1 ; skge m,a,0 ; ret
  h-=#1 ; m+=#1,0 ; nop ; b=m,0 ; h-=#1 ; a=m,1 ; h-=#6 ; m=a,1 ; a-=b,1 ; jp pa ; A=#0
pa: h-=#1 ; m=a,1 ; nrm ; h+=#1 ; nrm ; a=m,1 ; a+=b,1 ; h+=#1 ; m=a,1 ; nrm ; ret
pmove: a=m,1 ; a+=a,1 ; a+=a,1 ; B=#6 ; a+=b,0 ; h+=#1 ; m+=a,1 ; jp pq ; h-=#1 ; m+=#1,1 ; nop ; jp pr
pq: h-=#1 ; NOP
pr: skb m,#28 ; =1
  A=#28 ; b=m,1 ; a+=b,1 ; h+=#1 ; m=a,1
  h-=#1 ; b=m,1 ; shr b ; shr b ; A=#28 ; a-=b,1 ; nop ; h-=#1 ; m=a,1
  h+=#1 ; a=m,0 ; =0 ; a+=b,0 ; a+=b,0 ; b=a,0 ; A=#47 ; a-=b,0 ; nop ; h-=#1 ; m=a,0 ; ret
opp: a=m,1 ; a+=a,1 ; a+=a,1 ; B=#5 ; a+=b,1 ; m+=a,0 ; jp oq ; m+=#1,0 ; nop
oq: skb m,#25 ; =3
  A=#op0 ; skb m,#9 ; A=#op1 ; skb m,#16 ; A=#op2 ; b=m,2 ; h-=#17 ; m=a,0
  A=#26 ; a+=b,0 ; a+=a,0 ; B=#1 ; a|=b,0 ; m=a,0 ; ret
''')
high.append(f'''
flight: js keep ; js clrs ; A=#19 ; mode a
  @MK ; =1 ; @T0 ; =0 ; @T1 ; =0 ; @PDB ; =12
  @SC+{SPAN + 1} ; =12 ; @SC+{SPAN + 2} ; =10 ; @SC+{SPAN + 4} ; =12 ; @SC+{SPAN + 5} ; =10
  @SP+{SPAN + 7} ; =clouds
  {thing(8, 43, 41, 'pl0', 7)} ; {thing(7, 43, 48, 'pl1', 7)}
  {thing(0, 2, 60, 'sun', 6)} ; {thing(2, 0, 0, 'shot', 6)} ; {thing(3, 0, 0, 'shot', 6)}
  @SC+4 ; =8 ; @SC+5 ; =12 ; @SC+6 ; =8
fl0: js fstart ; @IX ; =0
fl1:
{grad(1, [(9, 3), (19, 0)])}
  @SC+{SPAN} ; m=a ; @SC+{SPAN + 3} ; m=a ; @SC+{SPAN + 6} ; m=a
  @ROW ; skb m,#28 ; jp fl3 ; @SY+{SPAN} ; nrm
  @ROW ; skb m,#11 ; jp fl2 ; jp fl5
fl2: skb m,#18 ; jp fl5
  @SC+{SPAN + 7} ; nrm ; m+=#16 ; nop ; jp fl5
fl3: js stripe ; jp fl4 ; A=#4 ; jp fl6
fl4: A=#6
fl6: @SC+{SPAN} ; m=a ; nrm ; @SC+{SPAN + 3} ; m=a ; @SC+{SPAN + 6} ; m=a
  @IX ; m+=#1 ; nop
fl5: @ROW ; a=m ; @TOPA ; js pyr ; @ROW ; a=m ; @TOPB ; js pyr
  js scan
  js row ; @ROW ; m+=#1 ; nop ; skb m,#58 ; jp fl7 ; jp fl1
fl7: js fend ; jp fl8 ; js keep ; @F0 ; m=a ; jp race
fl8: js tick ; @XCA ; a=m ; js mix ; @SX+8 ; a=m ; js mix
  @POS ; m+=#1 ; NOP
  @SC+{SPAN + 7} ; =14 ; @FR ; a=m ; shr a ; shr a ; B=#7 ; a&=b ; B=#4 ; a+=b ; @SX+{SPAN + 7} ; m=a
  @PDA ; js pmove ; @PDB ; js pmove ; b=a ; @XCB ; A=#94 ; a-=b ; nop ; m=a
  js sway ; B=#38 ; a+=b ; @SX+8 ; m=a ; B=#7 ; a+=b ; @SX+7 ; m=a
  js foes ; jp fl0
''')
low.append('''
sway: @FR ; a=m ; shr a ; shr a ; @TMP ; m=a ; skb m,#16 ; jp sw2 ; jp sw3       # 0..15 to and fro
sw2: A=#31 ; b=m ; a-=b ; nop
sw3: ret
''')
low.append(f'''
foes: @EC ; m+=#1 ; nop ; skb m,#90 ; =0                # three enemies come nearer, then shots
  a=m ; shr a ; shr a ; @TMP ; m=a
  A=#en0 ; skb m,#7 ; A=#en1 ; skb m,#14 ; A=#en2 ; @SP+4 ; m=a ; @SP+5 ; m=a ; @SP+6 ; m=a
  @TMP ; b=m ; A=#44 ; @SX+5 ; m=a ; a+=b ; a+=b ; @SX+4 ; m=a ; A=#44 ; a-=b ; nop ; a-=b ; nop ; @SX+6 ; m=a
  A=#62 ; b&=a ; A=#49 ; a-=b ; nop ; @SY+5 ; m=a ; B=#8 ; a+=b ; @SY+4 ; m=a ; @SY+6 ; m=a
  @EC ; skb m,#60 ; jp fs9 ; A=#0 ; jp fsa
fs9: a=m ; shr a ; B=#62 ; b-=a ; nop ; a=b ; a+=a ; B=#1 ; a|=b
fsa: @SY+2 ; m=a ; @SY+3 ; m=a
  @SX+8 ; a=m ; @SX+3 ; m=a ; B=#7 ; a+=b ; @SX+2 ; m=a ; ret
''')
# ---------------------------------------------------------------- RACE
def carx(k, r):
    return f'@SC+{k} ; skb m,#16 ; jp cx{k} ; @SX+{k} ; m={r}\ncx{k}: nop\n'
high.append(f'''
race: js clrs ; A=#9 ; mode a
  @MK ; =3 ; @OD+3 ; =11 ; @OD+4 ; =18
  @SP+{SPAN + 7} ; =hills2
  {thing(8, 43, 41, 'car0', 7)} ; {thing(7, 43, 48, 'car1', 7)} ; {thing(6, 50, 41, 'car2', 4)} ; {thing(5, 50, 48, 'car3', 4)}
  {thing(0, 9, 30, 'sun', 6, 0)} ; {thing(1, 3, 62, 'cloud', 7)}
  @SC+4 ; =12 ; @SC+3 ; =14 ; @SC+2 ; =8
  jp ra7
ra0: js fstart ; @IX ; =0
ra1:
{grad(1, [(7, 5), (15, 4), (22, 6)])}
  @SC+{SPAN} ; m=a ; nrm
  @ROW ; skb m,#17 ; jp ra2 ; jp ra4
ra2: skb m,#21 ; jp ra3 ; @SC+{SPAN + 7} ; nrm ; m+=#16 ; nop ; jp ra4
ra3: @SC+{SPAN + 7} ; nrm ; m+=#16 ; nop ; @SC+{SPAN + 2} ; nrm ; m+=#16 ; nop
ra4: js scan ; js row ; @ROW ; m+=#1 ; nop ; skb m,#28 ; jp ra5 ; jp ra1
ra5: @SP+{SPAN + 2} ; =solid ; @SC+{SPAN + 2} ; =0 ; @SC+{SPAN + 4} ; =0
ra6: js stripe ; jp rb1 ; A=#4 ; B=#14 ; @SC+{SPAN + 3} ; =14 ; jp rb2
rb1: A=#6 ; B=#8 ; @SC+{SPAN + 3} ; =0
rb2: @SC+{SPAN} ; m=a ; nrm ; @SC+{SPAN + 6} ; m=a ; @SC+{SPAN + 1} ; m=b ; @SC+{SPAN + 5} ; m=b
  @CM ; b=m ; a=m ; shr a ; shr a ; shr a ; shr a ; shr a ; m-=a ; nop ; b+=b
  @DIR ; skb m,#1 ; jp rl
  @CL ; m+=b ; jp rl3 ; @CH ; m+=#1 ; nop ; jp rl3
rl: @CL ; m-=b ; jp rl3 ; @CH ; m-=#1 ; nop
rl3: @WL ; A=#96 ; m+=a ; jp rw ; @WH ; m+=#1 ; nop
rw: @WH ; b=m ; @CH ; a=m ; a-=b ; jp rx ; A=#0
rx: @SX+{SPAN + 2} ; m=a ; @SX+{SPAN + 1} ; m=a ; m-=#2 ; NOP ; nrm ; h+=#1 ; nrm
  @CH ; a=m ; @SX+{SPAN + 3} ; m=a ; nrm ; @SX+{SPAN + 4} ; m=a ; m+=#1 ; nop ; nrm
  a+=b ; @SX+{SPAN + 5} ; m=a ; nrm ; @SX+{SPAN + 6} ; m=a ; m+=#2 ; nop ; nrm
  b=m ; @WH ; a=m ; @TMP ; m=a ; shr m ; shr m ; a=m ; b-=a ; nop ; A=#4 ; b-=a ; nop
{carx(4, 'b')}{carx(2, 'b')}
  @WH ; a=m ; @TMP ; b=m ; a-=b ; nop ; b=a ; A=#3 ; b+=a ; @CH ; a=m ; a-=b ; nop
{carx(3, 'a')}
  js scan ; js row ; @IX ; m+=#1 ; nop ; @ROW ; m+=#1 ; nop ; skb m,#58 ; jp ra8 ; jp ra6
ra8: @SX+{SPAN + 2} ; a=m ; js mix ; js fend ; jp ra9 ; js keep ; @F1 ; m=a ; jp crowd
ra9: js tick
ra7: @POS ; m+=#1 ; NOP
  @T1 ; A=#4 ; skz m&a ; jp rc1
  @CRV ; m+=#1 ; nop ; skb m,#63 ; m-=#1 ; nop ; jp rc2
rc1: @CRV ; skb m,#1 ; m-=#1 ; nop
rc2: skb m,#1 ; jp rc3 ; @T1 ; a=m ; B=#4 ; a+=b ; B=#8 ; a&=b ; @DIR ; m=a
rc3: @CRV ; a=m ; @CM ; m=a ; shr a ; shr a ; b=a ; shr a ; b+=a
  @DIR ; skb m,#1 ; jp rc4 ; A=#47 ; a-=b ; nop ; jp rc5
rc4: A=#47 ; a+=b
rc5: @CH ; m=a ; b=a ; shr b ; shr b ; A=#29 ; a+=b ; jp race2
''')
high.append(f'''
race2: @SX+8 ; m=a ; @SX+6 ; m=a ; B=#7 ; a+=b ; @SX+7 ; m=a ; @SX+5 ; m=a
  @WH ; =2 ; @CL ; =0 ; @WL ; =0
  @CRV ; a=m ; shr a ; shr a ; B=#7 ; a&=b ; B=#4 ; a+=b ; @SX+{SPAN + 2} ; m=a ; shr a ; a+=b ; @SX+{SPAN + 7} ; m=a
  @SP+{SPAN + 2} ; =hills ; @SC+{SPAN + 7} ; =4 ; @SC+{SPAN + 2} ; =6
  @OD+2 ; js opp ; @OD+3 ; js opp ; @OD+4 ; js opp
  jp ra0
''')
# ---------------------------------------------------------------- CROWD
high.append(f'''
crowd: js clrs ; A=#41 ; mode a ; @MK ; =2
  @SY+11 ; =126 ; @SP+11 ; =solid ; @SX+11 ; =11
  jp cr5
cr0: js fstart
cr1: js tline
  @BAND ; m+=#1 ; nop ; js band ; @BAND ; skb m,#8 ; jp cr4 ; jp cr1
cr4: js fend ; jp cr5 ; js keep ; @F2 ; m=a ; jp battle
cr5: js tick ; @PHA ; a=m ; js mix ; @BAND ; =0 ; js band ; jp cr0
''')
low.append(f'''
band: @FR ; a=m ; @TMP ; m=a ; @BAND ; A=#1 ; skz m&a ; jp ba1
  @TMP ; a=m ; shr a ; B=#15 ; a&=b ; jp ba2                    # rows 0, 2, 4, 6 walk to the right
ba1: @TMP ; b=m ; shr b ; A=#2 ; @BAND ; skz m&a ; b+=b ; A=#15 ; b&=a ; b-=a ; nop ; a-=a ; a-=b ; NOP ; B=#15 ; a&=b
ba2: @PHA ; m=a ; B=#83 ; a+=b ; B=#8 ; @SX+10
ba3: m=a ; a-=b ; NOP ; h-=#1 ; jp ba3
  A=#2 ; @TMP ; shr m ; shr m ; skz m&a ; jp ba4
  A=#wa0 ; B=#wb1 ; @BAND ; skb m,#3 ; A=#wc0 ; skb m,#5 ; B=#wd1 ; jp ba7
ba4: A=#wa1 ; B=#wb0 ; @BAND ; skb m,#3 ; A=#wc1 ; skb m,#5 ; B=#wd0
ba7: @TMP ; m=a ; @TM2 ; m=b
  @SP+10
ba8: m=a ; h-=#1 ; jp bb1 ; jp bb2
bb1: m=b ; h-=#1 ; jp ba8
bb2: @BAND ; A=#12 ; skb m,#1 ; A=#0 ; skb m,#2 ; A=#4 ; skb m,#3 ; A=#8 ; skb m,#4 ; A=#2 ; skb m,#5 ; A=#12 ; skb m,#6 ; A=#10 ; skb m,#7 ; A=#0 ; @SC+10
bb3: m=a ; h-=#1 ; jp bb4 ; jp bb5
bb4: =14 ; h-=#1 ; jp bb3
bb5: @BAND ; A=#1 ; B=#0 ; skz m&a ; B=#6 ; @SC+11 ; m=b ; ret
''')
# ---------------------------------------------------------------- BATTLE
high.append(f'''
battle: js clrs ; A=#1 ; mode a ; @MK ; =5
  A=#11 ; B=#5 ; @SX+14
bt1: m=a,2 ; =solid ; l 1 ; a+=b ; h-=#1 ; jp bt1
  @VX ; =8 ; @VY ; =8 ; @COL ; =14 ; @LEG ; =31
  @SY+15 ; =102 ; @SY+16 ; =101 ; @SY+17 ; =101 ; @SX+15 ; =47 ; @SX+16 ; =50 ; @SX+17 ; =57
  @SP+15 ; =so1 ; @SP+16 ; =gun0 ; @SP+17 ; =gun1 ; @SC+16 ; =14 ; @SC+17 ; =14 ; @SC+15 ; =8
  js view ; js begin
bt2: js fstart
bt3: @ROW ; a=m ; b=a ; skb m,#29 ; jp bt4
  A=#29 ; b=a-b ; nop ; b+=b ; A=#0 ; jp bt5
bt4: A=#28 ; b-=a ; nop ; b+=b ; A=#6 ; @SX+14 ; l 3 ; x m,a ; nrm ; x m,a
bt5: @SY+14
bo1: skb m,b,0 ; jp bw0
bo3: h-=#1 ; jp bo1 ; jp bd
bw0: nrm
bw3: h-=#1 ; jp bw1 ; jp bd
bw1: skb m,b,3 ; jp bw2
  x m,a ; nrm ; x m,a,0 ; jp bo3
bw2: skb m,#64 ; jp bw5 ; nrm
bw5: l 0 ; jp bw3
bd: @ROW ; a=m ; a+=a ; @SY+15 ; js one ; @SY+16 ; js one ; @SY+17 ; js one
  js ray ; js ray ; NOP
  js row ; @ROW ; m+=#1 ; nop ; skb m,#58 ; jp bt7 ; jp bt3
bt7: js fend ; jp bt8 ; js keep ; @F3 ; m=a ; jp result
bt8: @SY+8 ; a=m ; js mix ; js walk ; js view ; js foe ; jp bt2
''')
def add14(r, d):
    return f'@{d}L ; a=m ; @{r}L ; m+=a ; jp a{r} ; @{r}H ; m+=#1 ; nop\na{r}: @{d}H ; a=m ; @{r}H ; m+=a ; NOP\n'
low.append(f'''
ray: {add14('RX', 'DX')}{add14('RY', 'DY')}
  a=m ; @RXH ; b=m ; a&=b ; B=#16 ; skz a&b ; jp hit
  @N ; m+=#1 ; nop ; skb m,#30 ; jp hit3 ; ret
hit: @N ; a=m ; @TI ; m=a ; js rec ; shr a ; B=#62 ; a&=b ; @TM2 ; m=a
  @RXH ; a=m ; B=#4 ; a+=b ; B=#8 ; skz a&b ; jp hit1 ; A=#10 ; jp hit2
hit1: A=#2
hit2: @LAST ; ske m,a ; jp hit4 ; B=#64 ; a|=b ; jp hit5
hit4: m=a
hit5: b=a ; jp hit6
hit3: @TM2 ; =0 ; @LAST ; =0 ; B=#2
hit6: @COL ; a=m ; h=a,3 ; m=b ; @TM2 ; b=m ; h=a,0 ; m=b
  a=b ; js mix
  @COL ; m-=#1 ; jp hit7 ; =14 ; js tick ; js begin ; retskip
hit7: @N ; =0 ; {add14('DX', 'PX')}
  @PYL ; a=m ; @DYL ; m+=a ; jp ady ; @DYH ; m+=#1 ; nop
ady: @PYH ; a=m ; @DYH ; m+=a ; NOP
  @VX ; a=m ; @RXH ; m=a ; @RXL ; =0 ; @VY ; a=m ; @RYH ; m=a ; @RYL ; =0 ; retskip
begin: @SXH ; a=m ; @DXH ; m=a ; @SXL ; a=m ; @DXL ; m=a ; @SYH ; a=m ; @DYH ; m=a ; @SYL ; a=m ; @DYL ; m=a
  @N ; =0 ; @LAST ; =0
  @VX ; a=m ; @RXH ; m=a ; @RXL ; =0 ; @VY ; a=m ; @RYH ; m=a ; @RYL ; =0 ; ret
''')
# the parts of a direction: X(q) = +sin, +cos, -sin, -cos
low.append(f'''
comp: @ANG ; a=m ; B=#15 ; a&=b ; @QQ ; b=m ; @TI ; m=a ; A=#1 ; skz b&a ; jp cm1 ; jp cm2
cm1: B=#15 ; a=m ; b-=a ; nop ; m=b
cm2: m+=#8 ; nop ; js sin
  B=#2 ; @QQ ; skz m&b ; jp cm3 ; @SG ; =0 ; ret
cm3: @SG ; =1 ; ret
acc: @SG ; skb m,#1 ; jp acn
  @AL ; m+=a ; ret ; @AH ; m+=#1 ; NOP ; ret
acn: @AL ; m-=a ; ret ; @AH ; m-=#1 ; NOP ; ret
dirp: @AH ; =0 ; @AL ; =0 ; js comp ; js acc ; js acc ; js acc ; js acc      # four times the forward part
  @QQ ; m+=#1 ; nop ; js comp ; @SG ; b=m ; A=#1 ; a-=b ; nop ; m=a ; @TI ; a=m ; nop
  js sin ; js acc ; js acc ; shr a ; js acc                                   # less two and a half times the side part
  shr a ; @TMP ; m=a ; shr a ; shr a ; b=m ; a+=b ; @SG ; skb m,#1 ; jp dp1
  b=a ; a-=a ; a-=b ; NOP ; @TM2 ; =127 ; jp dp2 
dp1: @TM2 ; =0
dp2: @TMP ; m=a ; ret
view: @ANG ; a=m ; shr a ; shr a ; shr a ; shr a ; @QQ ; m=a ; js dirp
  @TMP ; a=m ; @PXL ; m=a ; @TM2 ; a=m ; @PXH ; m=a ; @AH ; a=m ; @SXH ; m=a ; @AL ; a=m ; @SXL ; m=a
  js dirp
  @TMP ; a=m ; @PYL ; m=a ; @TM2 ; a=m ; @PYH ; m=a ; @AH ; a=m ; @SYH ; m=a ; @AL ; a=m ; @SYL ; m=a ; ret
''')
low.append(f'''
walk: @LEG ; m-=#1 ; jp wk3 ; =0                      # turn on the crossing
  @ANG ; m+=#1 ; nop ; A=#63 ; m&=a ; A=#15 ; skz m&a ; ret
  @LEG ; =63 ; ret
wk3: @ANG ; a=m ; A=#1 ; skb m,#48 ; jp wx- 
'''.replace('jp wx-', 'jp wk7') + f'''
  skb m,#32 ; jp wk6 ; skb m,#16 ; jp wk5
  @VY ; m+=a ; NOP ; ret
wk5: @VX ; m+=a ; NOP ; ret
wk6: @VY ; m-=a ; NOP ; ret
wk7: @VX ; m-=a ; NOP ; ret
foe: @T0 ; a=m ; A=#so0 ; @T1 ; b=m ; B=#7 ; a=m ; a&=b ; @TMP ; m=a
  A=#so0 ; B=#54 ; skb m,#2 ; A=#so1 ; skb m,#4 ; A=#so2 ; skb m,#6 ; A=#boom
  @SP+15 ; m=a ; @SY+15 ; =55 ; @FR ; a=m ; shr a ; shr a ; shr a ; B=#15 ; a&=b ; B=#40 ; a+=b ; @SX+15 ; m=a
  @T0 ; A=#2 ; B=#50 ; skz m&a ; B=#51 ; @SX+16 ; m=b ; A=#7 ; b+=a ; @SX+17 ; m=b ; ret
''')
# ---------------------------------------------------------------- result
def two(v, s, sub='two'):
    return f'@SP+{s} ; xh ; @{v} ; js {sub}'
low.append('''
two: a=m,0 ; @TM2 ; =0 ; @TMP ; m=a
tw1: @TMP ; skb m,#10 ; jp tw2 ; a=m
tw3: js dig ; xh ; h+=#1 ; m=a,2 ; h-=#1 ; xh ; @TM2 ; a=m ; js dig ; xh ; m=a,2 ; ret
tw2: m-=#10 ; nop ; @TM2 ; m+=#1 ; nop ; jp tw1
hex: a=m,0 ; b=a ; shr b ; shr b ; shr b ; shr b ; @TM2 ; m=b ; B=#15 ; a&=b ; jp tw3
''')
def hexd(v, s): return two(v, s, 'hex')
def result(want):
    ck = [want >> 24 & 127, want >> 16 & 127, want >> 8 & 127, want & 127]
    cmp_ = ' ; '.join(f'@{v} ; A=#{c} ; ske m,a ; jp bad' for v, c in zip(('CK', 'CK1', 'CK2', 'CK3'), ck))
    return f'''
result: A=#1 ; fl a ; fr a ; @SY+15 ; A=#0 ; B=#0 ; C=#0 ; D=#0
rs1: a=>ma ; h-=#1 ; jp rs1
  js tset ; A=#41 ; mode a
rs0: js fstart ; js row
  A=#12 ; js clr ; {text(0, 'RESULT V1')} ; js tline ; js row ; js row
  A=#2 ; js clr ; {text(0, 'FPS       ')} ; {two('F0', 5)} ; {two('F1', 8)} ; js tline ; js row
  A=#2 ; js clr ; {two('F2', 5)} ; {two('F3', 8)} ; js tline ; js row ; js row
  A=#14 ; js clr ; {text(0, 'CHECK')} ; js tline ; js row
  A=#14 ; js clr ; {hexd('CK', 2)} ; {hexd('CK1', 4)} ; {hexd('CK2', 6)} ; {hexd('CK3', 8)} ; js tline ; js row ; js row
  A=#4 ; js clr ; {cmp_} ; {text(0, 'RIGHT')}
bad: nop
  js tline ; js row
rs4: skvb ; jp rs4 ; jp rs0
'''
REC = [min(127, 512 // (i + 1)) for i in range(16)]
import math
SIN = [round(127 * math.sin((i + .5) * math.pi / 32)) for i in range(16)]
NOTE = [60, 53, 48, 40, 36, 30, 27, 24]

def build(want):
    A.secs = []
    A.fixed = {0: ('jp', 'init'), 0x380: 0x401, nxt(0x380) | 0x400: ('jp', 'main')}
    A.preset = {'far1': 0x380}
    for i, k in enumerate(REC):
        a = i << 2 | 2
        A.fixed[a] = 0x600 | k; assert nxt(a) not in A.fixed or i == 0; A.fixed[nxt(a)] = 0x20
    for i, k in enumerate(SIN):
        a = 0x400 | (i + 8) << 2 | 3
        A.fixed[a] = 0x600 | k; assert nxt(a) not in A.fixed; A.fixed[nxt(a)] = 0x20
    for i, k in enumerate(NOTE):
        A.fixed[0x400 | i << 2 | 3] = ('jp', 'nt%d' % i)
        A.add(1, f'nt{i}: A=#{k + 1} ; ret')
    for s in low: A.add(0, s)
    for s in high: A.add(1, s)
    A.add(1, result(want))
    return A.link('init')

if __name__ == '__main__':
    want = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0
    rom = build(want)
    open(sys.argv[1] + '.bin777', 'wb').write(bin777(rom, 'EMULATOR BENCHMARK V1'))
    open(sys.argv[1] + '.ptn777', 'wb').write(ptn777(P7, P8, []))
    print('words used', len(rom), 'of 2032, free', A.stat)
