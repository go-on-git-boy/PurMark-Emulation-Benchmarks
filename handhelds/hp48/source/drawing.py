# drawing.py: the HP 48's own parts of the game in the Saturn's language: start, clock and sound, drawing.
# A line of the picture has 48 nibbles, 34 of them are seen; 16 lines above and below are there too, so nothing has to be cut off.
COPY34="""    a=dat1 w
    dat0=a w
    d0=d0+ 16
    d1=d1+ 16
    a=dat1 w
    dat0=a w
    d0=d0+ 16
    d1=d1+ 16
    a=dat1 b
    dat0=a b
"""
PUT34="""    dat0=a w
    d0=d0+ 16
    dat0=a w
    d0=d0+ 16
    dat0=a b
    d0=d0+ 16
"""
SPRLINE="""    a=dat0 a
    c=dat1 a
    a=a&c a
    d1=d1+ 5
    c=dat1 a
    a=a!c a
    dat0=a a
    d1=d1+ 5
    d0=d0+ 48
"""
def text(H,HZ,HILL,G,NR):
    return f"""
    org 0
    p= 0
    sethex
    jmp boot
    org 15
; ---- the clock's call: turn the loudspeaker round, set the clock again, count the time
    st=0 0
    gonc @1
    st=1 0
@1: r4=a a
    r3=c a
    ad0ex
    r2=a a
    d0=(5) OUTV
    c=dat0 a
    d0=(2) LOUD
    a=dat0 a
    a=a-c a
    d0=(2) OUTV
    dat0=a a
    c=a a
    out=c
    d0=(2) PERIOD
    c=dat0 a
    a=c a
    a=a-1 a
    d0=(5) IO+56
    dat0=a a
    a=0 a
    d0=d0+ 3
    dat0=a a
    d0=(2) 47
    a=a+con a,3
    dat0=a 1
    d0=(5) TICKS
    a=dat0 a
    a=a+c a
    dat0=a a
    a=r2 a
    d0=a
    c=r3 a
    a=r4 a
    ?st=1 0,@2
@2: rti
boot:
    c=(5) IO
    config
    c=(5) 0xC0000
    config
    c=(5) 0x80000
    config
    a=0 w               ; the variables start at 0
    d0=(5) 0x80000
    c=(5) 0x1000
@1: dat0=a w
    d0=d0+ 16
    c=c-1 a
    gonc @1
    d0=(5) PERIOD
    a=(5) 32
    dat0=a a
    d0=(5) WAY
    a=(5) BUF0
    dat0=a a
    call flip_
    d0=(5) IO+37        ; 14 nibbles of every line are not seen
    a=(5) 14
    dat0=a 3
    d0=(2) 40
    a=(5) 63
    dat0=a b
    d0=(2) 1
    a=(5) 24
    dat0=a b
    d0=(2) 0
    a=(5) 10            ; on, two points further to the left
    dat0=a 1
    d0=(2) 56
    a=(5) 31
    dat0=a a
    d0=(2) 47
    a=(5) 3
    dat0=a 1
    a=0 a
    jmp main_
start_:
    d0=(5) TICKS
    a=dat0 a
    d0=(2) BASE
    dat0=a a
    a=0 a
    d0=(5) sc_
    dat0=a b
    rtn
ticks_:                 ; 32 in a second, since BASE
    d0=(5) TICKS
    a=dat0 a
    d0=(2) BASE
    c=dat0 a
    a=a-c a
    asr a
    asr a
    c=0 a
    c=(2) 255
    ?a<=c a,@1
    a=c a
@1: d0=(2) LAST
    dat0=a a
    rtn
tick0_:
    d0=(5) LAST
    a=dat0 a
    asl a
    asl a
    d0=(2) BASE
    c=dat0 a
    a=a+c a
    dat0=a a
    a=0 a
    rtn
tone_:
    c=a a               ; 5 nibbles for each tone: half of its length
    a=a+a a
    a=a+a a
    a=a+c a
    c=(5) TONES
    a=a+c a
    d1=a
    a=dat1 a
    d0=(5) PERIOD
    dat0=a a
    d0=(2) LOUD
    a=0 a
    a=(3) 0x800
    dat0=a a
    a=0 a
    rtn
quiet_:
    a=0 a
    d0=(5) LOUD
    dat0=a a
    d0=(2) OUTV
    dat0=a a
    rtn
flip_:                  ; the painted picture is shown, the other one is painted
    d0=(5) SCR
    a=dat0 a
    d0=(5) IO+32
    dat0=a a
    d0=(5) WAY
    a=dat0 a
    c=(5) BUF0+BUF1
    c=c-a a
    dat0=c a
    d0=(5) SCR
    dat0=c a
    a=(5) 47*48+10
    c=c-a a
    d0=(5) SCRM
    dat0=c a
    a=0 a
    rtn
row:                    ; D0 at line A
    asl a
    c=a a
    a=a+a a
    a=a+c a
    d0=(5) SCR
    c=dat0 a
    a=a+c a
    d0=a
    rtn
wipe_:                  ; the lowest 7 lines
    a=0 a
    a=(2) {H-7}
    call row
    c=0 a
    c=(2) 6
    jmp cls_go
cls_:
    a=0 a
    call row
    c=0 a
    c=(2) {H-1}
cls_go:
    a=0 w
@1:
{PUT34}    c=c-1 a
    gonc @1
    rtn
spr_:
    d0=(5) spr__x
    a=0 a
    a=dat0 b
    c=(2) 17
    ?a<c b,@no
    c=(2) {4*NR+40}
    ?a>=c b,@no
    r0=a a
    d0=(5) spr__y
    a=dat0 b
    c=(2) 32
    ?a<c b,@no
    c=(2) {H+47}
    ?a>=c b,@no
    asl a
    c=a a
    a=a+a a
    a=a+c a
    c=r0 a
    b=c a
    bsrb a
    bsrb a
    a=a+b a
    d0=(5) SCRM
    c=dat0 a
    c=c+a a
    d=c a
    a=0 a
    d0=(5) spr__p
    a=dat0 b
    a=a+a a
    a=a+a a
    c=r0 a
    ?cbit=0 0,@1
    a=a+1 a
@1: ?cbit=0 1,@2
    a=a+con a,2
@2: c=a a
    asl a
    a=a-c a
    c=(5) PICT
    a=a+c a
    d1=a
    a=dat1 a
    d1=d1+ 5
    c=dat1 a
    c=c+d a
    d0=c
    d1=d1+ 5
    c=dat1 a
    d1=a
    pc=c
SPRL:
{SPRLINE*16}
@no: a=0 a
    rtn
hills_:                 ; an empty sky, then the hills
    a=0 a
    call row
    a=0 w
"""+PUT34*(HZ-HILL)+f"""    a=0 a
    d0=(5) hx_
    a=dat0 b
    c=0 a
    c=(2) 63
    a=a&c a
    c=(5) HILLT
    a=a+c a
    d1=a
    a=0 a
    a=(2) {HZ-HILL}
    call row
"""+(COPY34+"    d0=d0+ 16\n    d1=d1+ 80\n")*HILL+f"""    rtn
land_:                  ; every line of the land is there in 8 places, light and dark
    call hills_
    a=0 a
    d1=(5) cam_
    a=dat1 b
    asrb a
    c=0 a
    c=(1) 7
    a=a&c a
    asl a
    c=a a
    a=a+a a
    a=a+c a
    c=(5) LANDT
    a=a+c a
    b=a a
    c=(5) FAR
    d=c a
    d1=(5) pos_
    a=0 a
    a=dat1 b
    r1=a a
@1: c=d a
    d1=c
    a=dat1 b
    c=r1 a
    a=a+c b
    c=b a
    ?abit=0 3,@2
    a=(5) {G*384}
    c=c+a a
@2: d1=c
{COPY34}    d0=d0+ 16
    c=(5) 384
    b=b+c a
    c=d a
    c=c+1 a
    c=c+1 a
    d=c a
    c=(5) FAR+{2*G}
    ?d#c a,@1
    a=0 a
    rtn
road__:                 ; every line of the street lies ready much wider than the display
    call hills_
    c=(5) STRIP
    b=c a
    c=(5) FAR
    d=c a
    d1=(5) pos_
    a=0 a
    a=dat1 b
    r1=a a
@1: c=d a
    d1=c
    a=dat1 b
    c=r1 a
    a=a+c b
    c=b a
    ?abit=0 3,@2
    a=(5) 448
    c=c+a a
@2: r0=c a
    c=(5) mid_-FAR
    c=c+d a
    d1=c
    a=0 a
    a=dat1 b
    c=a a
    a=a+a a
    a=a+a a
    a=a+c a
    c=(5) MIDT
    a=a+c a
    d1=a
    a=dat1 a
    c=r0 a
    a=a+c a
    d1=a
{COPY34}    d0=d0+ 16
    c=(5) 896
    b=b+c a
    c=d a
    c=c+1 a
    c=c+1 a
    d=c a
    c=(5) FAR+{2*G}
    ?d#c a,@1
    a=0 a
    rtn
floor__:                ; 8 lines of a pattern, k_ and t_ say where it stands
    a=0 a
    call row
    a=0 a
    d1=(5) t_
    a=dat1 b
    a=a+a a
    d1=(5) k_
    c=0 a
    c=dat1 b
    a=a+c a
    asl a
    c=(5) FLOORT
    a=a+c a
    r0=a a
    c=0 a
    c=(1) {H//8-1}
@1: a=r0 a
    d1=a
"""+("    a=dat1 w\n"+PUT34+"    d1=d1+ 16\n")*8+f"""    c=c-1 a
    goc @2
    jmp @1
@2: a=0 a
    rtn
maze__:
    a=0 a
    call row
    a=0 w
    c=0 a
    c=(2) {H//2-1}
@1:
{PUT34}    c=c-1 a
    gonc @1
    c=0 a
    c=(2) {H//8-1}
@2: d1=(5) FLOORM
"""+("    a=dat1 w\n    d1=d1+ 16\n"+PUT34)*4+f"""    c=c-1 a
    goc @3
    jmp @2
@3: d0=(5) SCR
    c=dat0 a
    b=c a
    c=(5) hh_
    d=c a
@4: c=d a               ; one column after another, four points wide
    d1=c
    a=0 a
    a=dat1 b
    a=a+a a
    c=(5) how_-hh_
    c=c+d a
    d1=c
    c=0 a
    c=dat1 b
    a=a+c a
    asl a
    c=(5) WALLT
    a=a+c a
    d1=a
    c=dat1 a
    c=c+b a
    d0=c
    d1=d1+ 5
    c=dat1 a
    rstk=c
    d1=d1+ 5
    a=dat1 1
    d1=d1+ 1
    c=dat1 1
    rtn
WALL:
"""+("    dat0=a 1\n    d0=d0+ 48\n    dat0=c 1\n    d0=d0+ 48\n")*(H//2)+f"""
    b=b+1 a
    c=d a
    c=c+1 a
    c=c+1 a
    d=c a
    c=(5) hh_+{2*NR}
    ?d=c a,@5
    jmp @4
@5: a=0 a
    rtn
marks_:                 ; a copy of the maze, every place 256 nibbles from the next, that also knows where the robots stand
    d0=(5) step_
    a=0 a
    a=dat0 b
    ?a#0 a,@2
    d1=(5) MAZE
    d0=(5) CELLS
@1: a=dat1 1
    dat0=a 1
    d1=d1+ 2
    d0=d0+ 256
    ad0ex
    d0=a
    c=(5) CELLS+65536
    ?a#c a,@1
    jmp @4
@2: d1=(5) WAS
    c=0 a
    c=(1) 3
@3: a=dat1 a
    d0=a
    a=0 a               ; robots stand on free places only
    dat0=a 1
    d1=d1+ 5
    c=c-1 a
    gonc @3
@4: d1=(5) rob_
    c=0 a
    c=(1) 3
    b=c a
    d0=(5) WAS
@5: a=0 a
    a=dat1 b
    asl a
    asl a
    c=(5) CELLS
    a=a+c a
    dat0=a a
    d0=d0+ 5
    cd0ex
    r0=c a
    d0=a
    c=(1) 2
    dat0=c 1
    c=r0 a
    d0=c
    d1=d1+ 2
    b=b-1 a
    gonc @5
    a=0 a
    rtn
ray_:                   ; A and B: place and way across, D and R0: down, both walk an eighth of a place at a time; A S and B S count
    a=0 a
    d0=(5) dl_
    a=dat0 4
    b=a a
    d0=(5) el_
    a=0 a
    a=dat0 4
    asl a
    r0=a a
    d0=(5) il_
    c=0 a
    c=dat0 4
    csl a
    d=c a
    d0=(5) gl_
    a=0 w
    a=dat0 4
    d1=(5) CELLS
    p= 15
    a=(1) 4             ; 60 steps
    c=(1) 3
    b=c s
    p= 3
@1: a=a+b a
    c=r0 a
    d=d+c a
    c=d a
    c=a wp
    csr a
    d1=cs
    d1=(2) 0
    c=dat1 p
    ?c#0 p,@3
@2: a=a+1 s
    gonc @1
    b=b-1 s
    gonc @1
@4: p= 0
    r0=a w
    a=a-b a             ; the place before: from which side the wall is seen
    asr a
    asr a
    c=0 a
    c=(2) 240
    a=a&c b
    d0=(5) o_
    dat0=a b
    a=r0 w
    asr a
    asr a
    d0=(5) gh_
    dat0=a b
    a=r0 w
    call count
    d0=(5) n_
    dat0=a b
    a=0 a
    rtn
@3: ?cbit=0 13,@4        ; a wall
    c=0 p               ; a robot is looked for once in a picture
    dat1=c p
    c=d a               ; a robot: which one, and is it the first time?
    c=a wp
    csr a
    csr a
    csr a
    p= 0
    r1=c a
    d0=(5) KEEP
    dat0=a w
    d0=d0+ 16
    abex w
    dat0=a w
    abex w
    d0=d0+ 16
    c=d a
    dat0=c a
    call count
    b=a a
"""+"".join(f'''    d1=(5) rob_+{2*k}
    a=dat1 b
    c=r1 a
    ?a#c b,@n{k}
    d1=(5) seen_+{2*k}
    a=dat1 b
    c=(2) 255
    ?a#c b,@n{k}
    a=b a
    dat1=a b
    d1=(5) at_c_+{2*k}
    d0=(5) c_
    a=dat0 b
    dat1=a b
@n{k}:
''' for k in range(4))+f"""    d0=(5) KEEP
    a=dat0 w
    d0=d0+ 16
    c=dat0 w
    b=c w
    d0=d0+ 16
    c=dat0 a
    d=c a
    p= 3
    d1=(5) CELLS
    jmp @2
count:                  ; how many steps: 16 for every turn of A S
    a=0 a
    aslc
    b=0 a
    bslc
    c=0 a
    c=(1) 3
    c=c-b p
    csl a
    a=a+c a
    a=a-con a,4
    rtn
text_:                  ; x counts letters
    d0=(5) text__y
    a=0 a
    a=dat0 b
    call row
    d0=(5) text__x
    call aside
    d0=(5) text__n
    c=0 a
    c=dat0 b
    d=c a
    d0=(5) text__p
    a=0 a
    a=dat0 b
    a=a+a a
    c=(5) TEXT
    a=a+c a
    r1=a a
@1: d=d-1 a
    goc @2
    c=r1 a
    d1=c
    c=c+1 a
    c=c+1 a
    r1=c a
    a=0 a
    a=dat1 b
    call letter
    jmp @1
@2: a=0 a
    rtn
aside:                  ; D0 says where x stands; line in A
    c=a a
    a=0 a
    a=dat0 b
    a=a+c a
    r0=a a
    rtn
letter:                 ; five lines of 4 points at R0
    c=a a
    a=a+a a
    a=a+a a
    a=a+c a
    c=(5) FONT
    a=a+c a
    d1=a
    c=r0 a
    d0=c
    c=c+1 a
    r0=c a
    c=dat1 a
"""+"    dat0=c 1\n    csr a\n    d0=d0+ 48\n"*5+"""    rtn
hexa_:
    d0=(5) hexa__y
    a=0 a
    a=dat0 b
    call row
    d0=(5) hexa__x
    call aside
    d0=(5) hexa__v
    a=0 a
    a=dat0 b
    asr b
    call letter
    d0=(5) hexa__v
    a=0 a
    a=dat0 1
    call letter
    a=0 a
    rtn
bar_:                   ; how far the scene is
    d0=(5) gone_
    a=0 a
    a=dat0 b
    asl a
    c=(5) BARS
    a=a+c a
    d1=a
    a=0 a
    a=(2) 59
    call row
    d0=d0+ 20
    a=dat1 12
    dat0=a 12
    d0=d0+ 48
    dat0=a 12
    a=0 a
    rtn
"""
