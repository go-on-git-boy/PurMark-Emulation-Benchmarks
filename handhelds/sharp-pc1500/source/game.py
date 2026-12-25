# game.py: the game for a display of one line, 156 by 7 points. x counts with 16 added, y is the highest line of a picture.
# Bytes without a sign; the language is mini.py
LOGIC='''
def add(v):
    c0+=v; c1+=c0; c2+=c1; c3+=c2
def rnd():
    seed=(seed<<2)+seed+17; return seed^(seed>>3)
def fly():
    # over hills, everything comes from the right
    pos+=2; land(pos)
    for k in range(NCL):
        if step&3==k&3: clx[k]=clx[k]-1
        if clx[k]<176: spr(clx[k],0,P_cloud)
    shy=SHY[step&63]; shx=SHX[step&63]
    for k in range(NS):
        if sx[k]!=0:
            sx[k]=sx[k]+6
            if sx[k]>=172: sx[k]=0
            else: spr(sx[k],sy[k],P_shot)
    if step&3==0:
        k=step>>2&(NS-1); sx[k]=shx+10; sy[k]=shy; tone(3)
    for k in range(NU):
        ux[k]=ux[k]-SPEED[k]
        if ux[k]>=192 or ux[k]<4: ux[k]=190; uy[k]=rnd()&3; boom[k]=0
        y=uy[k]+BOB[(step>>1)+k&7]; add(ux[k]); add(y)
        if ux[k]<175:
            if boom[k]: 
                boom[k]-=1; spr(ux[k],y,P_boom+(step&1))
                if boom[k]==0: ux[k]=2
            else:
                spr(ux[k],y,P_ufo+(step>>1&1))
                for j in range(NS):
                    m=sx[j]-ux[k]
                    if m<9 and sx[j]!=0:
                        m=sy[j]-y+1
                        if m<4: boom[k]=4; sx[j]=0; score+=1; tone(9)
    spr(shx,shy,P_ship); add(shx)
def race():
    # a road seen from above, two lanes
    pos+=3; road(pos&15)
    for k in range(NC):
        cx[k]=cx[k]-CARV[(step>>4)+k&7]
        if cx[k]>=188: cx[k]=cx[k]&3; 
        if cx[k]<4: cx[k]=187; lane[k]=rnd()&1
        add(cx[k])
    for i in range(1,NC):
        for j in range(0,i):
            # two that touch: one of them goes to the other lane
            if lane[i]==lane[j]:
                m=cx[i]-cx[j]+11
                if m<22: lane[i]=lane[i]^1; score+=1; cx[i]=cx[i]+2; break
    m=0
    for k in range(NC):
        a=cx[k]-mex+10
        if a<30 and lane[k]==mel: m=1
        if gap[k]!=lane[k]<<2: gap[k]=gap[k]+(1 if lane[k] else 255)
        if cx[k]<175: spr(cx[k],1+gap[k]-(gap[k]>>2),P_car0+(k&1))
    if m and hold==0: mel=mel^1; hold=6; tone(5)
    if hold: hold-=1
    a=mel<<2
    if mey!=a: mey=mey+(1 if mel else 255)
    mex=SHX[step&63]+30; spr(mex,1+mey-(mey>>2),P_me); add(mey)
def crowd():
    pos+=1; street(pos&15)
    for i in range(NM):
        mx[i]=mx[i]+mv[i]
        if mx[i]<18: mv[i]=1
        if mx[i]>=166: mv[i]=255
        if hop[i]: hop[i]-=1
        elif rnd()&31==0: hop[i]=7; mv[i]=(rnd()&2)-1
        add(mx[i]); add(hop[i])
    for i in range(1,NM):
        for j in range(0,i):
            m=mx[i]-mx[j]+4
            if m<9:
                if m>=4: mv[i]=1; mv[j]=255
                else: mv[i]=255; mv[j]=1
                score+=1
                if hop[i]==0 and rnd()&3==0: hop[i]=7
    for i in range(NM):
        k=HOP[hop[i]]
        if hop[i]: a=P_man2
        else: a=P_man0+((step+i>>1)&1)
        spr(mx[i],k,a)
def cell(a,n):
    gh=px; gl=pxl; ih=py; il=pyl; dh=COSH[a]; dl=COSL[a]; eh=SINH[a]; el=SINL[a]
    for i in down(n): add2(gh,gl,dh,dl); add2(ih,il,eh,el)
    return MAZE[(ih&240)|(gh>>4)]
def battle():
    if cell(look,4) or cell(look,8): look=look+spin
    else:
        if cell(look+32,3): look-=8
        elif cell(look-32,3): look+=8
        dh=COSH[look]; dl=COSL[look]; eh=SINH[look]; el=SINL[look]
        for n in down(2): add2(px,pxl,dh,dl); add2(py,pyl,eh,el)
    add(px); add(py); add(look)
    marks()
    for k in range(NB): seen[k]=255
    for c in range(NR):
        a=look+RAY[c]; gh=px; gl=pxl; ih=py; il=pyl; dh=COSH[a]; dl=COSL[a]; eh=SINH[a]; el=SINL[a]
        ray(); add(n)
        a=TALL[n]
        if (gh&240)!=o: a+=8
        hh[c]=a
    walls()
    for k in range(NB):
        if hit[k]:
            hit[k]-=1; spr(hx[k],1,P_boom+(step&1))
            if hit[k]==0: rob[k]=FREE[rnd()&15]
        elif seen[k]!=255:
            z=seen[k]; x=(at_c[k]<<2)+(at_c[k]<<1)+15; add(x)
            if z<14: spr(x,0,P_rob2)
            elif z<28: spr(x+1,1,P_rob1)
            else: spr(x+2,2,P_rob0)
            m=x-83
            if m<17 and fire==0: fire=3; aim=k; hx[k]=x
    if fire:
        fire-=1; spr(91,3+(fire&1),P_shot); spr(91-(fire<<3),3,P_shot); spr(91+(fire<<3),3,P_shot)
        if fire==0: hit[aim]=3; score+=1; add(score); tone(9)
    if step&3==0:
        k=step>>2&(NB-1)
        if hit[k]==0 and cell(look+(rnd()&15)-8,20)==0: rob[k]=(ih&240)|(gh>>4)
def scene():
    pos=0; score=0; seed=77; mel=0; mey=0; mex=60; hold=0; fire=0; px=24; pxl=0; py=24; pyl=0; look=48; spin=244; aim=0
    for i in range(NS): sx[i]=0; sy[i]=0
    for i in range(NCL): clx[i]=20+(i<<5)+(i<<4)
    for i in range(NU): ux[i]=60+(i<<4); uy[i]=rnd()&3; boom[i]=0
    for i in range(NC): cx[i]=10+(i<<4); lane[i]=i&1; gap[i]=(i&1)<<2
    for i in range(NM): mx[i]=20+(i<<2)+(i<<1); mv[i]=(rnd()&2)-1; hop[i]=0
    for i in range(NB): rob[i]=FREE[i<<2]; hit[i]=0
    group=RATE[part]>>1; start()
    for step in range(STEPS[part]):
        if part==0: fly()
        elif part==1: race()
        elif part==2: crowd()
        else: battle()
        add(score)
        if step<NAMED[part]: wipe(26); text(0,6,part*6)
        flip(); tact()
    # pictures a second: twice the steps through the half seconds, rounded down
    i=halves(); a=STEPS[part]; k=0
    while a>=i: a-=i; k+=1
    m=0; a+=a
    if a>=i: m=1
    lowest[part]=k+k+m
def two(v,x):
    n=0
    while v>=10: v-=10; n+=1
    hexa(x,n<<4|v)
def main():
    c0=0; c1=0; c2=0; c3=0
    if ONLY<4:
        while 1: part=ONLY; scene()
    wipe(156); TITLE1; flip(); pause(4); wipe(156); TITLE2; flip(); pause(4)
    for part in range(4): scene()
    wipe(156); RESULT
    flip()
    while 1: pause(1)
'''
TILE=0
def text(NR,CELLS,NB):
    return f"""
start:
    rie
    sp 0x7BFF
    lda #0              ; the memory is empty at the start
    ldx 0x4000
@1: sin x
    cpxh #0x70
    jnz @1
    io sta [0xF00D]     ; the clock chip: a second and its half on one line
    io sta [0xF008]
    lda #2
    io sta [0xF008]
    lda #0
    io sta [0xF008]
    lda #8
    io sta [0xF008]
    lda #20
    sta [DLY]
    ldx RAYROM          ; the walk of the rays changes itself, so it goes into the memory
    ldy ray_
    ldul #RAYLEN-1
@2: tin
    lop @2
    dpon
    jmp main_
half:                   ; A: 64 or 0, changes every half second
    io lda [0xF00F]
    and #64
    ret
halves_:
    lda [HALVES]
    ret
start_:
    call half
    sta [LAST]
    sta [SEEN]
    lda #0
    sta [FRM]
    sta [HALVES]
    sta [DLY]
    ret
pause_:
@1: call half
    cpa [LAST]
    jz @1
    sta [LAST]
    addm [pause__n],#255
    jnz @1
    ret
ms:                     ; a thousandth of a second
    ldul #113
@1: lop @1
    ret
edge:                   ; counts the half seconds of a scene
    call half
    cpa [SEEN]
    jz @1
    sta [SEEN]
    addm [HALVES],#1
@1: ret
tact_:                  ; the clock is too slow for single pictures: a group of them fills half a second, and the rest between them is set by that
    call edge
    lda [DLY]
    sta [T]
@1: lda [T]
    jz @2
    call ms
    addm [T],#255
    bra @1
@2: addm [FRM],#1
    lda [FRM]
    cpa [group_]
    jz @3
    ret
@3: lda #0
    sta [FRM]
    sta [T]
    call half
    cpa [LAST]
    jnz @late
@4: call ms
    lda [T]
    cpa #240
    jc @7
    addm [T],#1
@7: call half
    cpa [LAST]
    jz @4
    sta [LAST]
    call edge
    lda [T]             ; early: more rest
    cpa #20
    jnc @5
    sec
    sbc #20
    shr
    shr
    shr
    shr
    rec
    adc [DLY]
    sta [DLY]
    ret
@5: cpa #8
    jc @6
    lda [DLY]
    jz @6
    addm [DLY],#255
@6: ret
@late:                  ; less rest
    sta [LAST]
    lda [DLY]
    shr
    shr
    sta [T]
    lda [DLY]
    sec
    sbc [T]
    sta [DLY]
    ret
flip_:                  ; four points of a column lie in one byte, together with those of the column 78 further
    ldx BUF+16
    ldy 0x7000
    ldul #38
    call @1
    ldx BUF+16+39
    ldy 0x7100
    ldul #38
@1: lda xl
    rec
    adc #78
    ldxl a
    lda (x)
    sta [T]
    lda xl
    sec
    sbc #78
    ldxl a
    lda (x)
    and #15
    sta [T2]
    lda [T]
    aex
    and #0xF0
    or [T2]
    sin y
    lda (x)
    aex
    and #15
    sta [T2]
    lda [T]
    and #0xF0
    or [T2]
    sin y
    incx
    lop @1
    ret
land_:                  ; the hills: 256 columns that go round
    lda [land__p]
    ldxl a
    ldxh #HILLS>>8
    ldy BUF+16
    ldul #155
@1: lda (x)
    incxl
    sin y
    lop @1
    ret
road_:
    lda [road__p]
    ldxh #ROADS>>8
    bra same
street_:
    lda [street__p]
    ldxh #STREET>>8
same:                   ; a pattern of 16 columns, ready much longer
    ldxl a
    ldy BUF+16
    ldul #155
@1: tin
    lop @1
    ret
wipe_:
    lda [wipe__n]
    deca
    ldul a
    ldy BUF+16
    lda #0
@1: sin y
    lop @1
    ret
spr_:
    lda [spr__p]        ; 8 heights of every picture
    shl
    shl
    shl
    rec
    adc [spr__y]
    shl
    ldxl a
    lda #PICT>>8
    adc #0
    ldxh a
    lin x
    sta [T]
    lda (x)
    ldxl a
    lda [T]
    ldxh a
    lda [spr__x]
    ldyl a
    ldyh #BUF>>8
    lin x
    ldul a
@1: lin x               ; points that stay, points that are set
    and (y)
    or (x)
    incx
    sin y
    lop @1
    ret
letter:                 ; A at Y
    ldxl a
    shl
    rec
    adc xl
    ldxl a
    ldxh #FONT>>8
    ldul #2
@1: tin
    lop @1
    incy
    ret
text_:
    lda [text__x]
    shl
    shl
    rec
    adc #16
    ldyl a
    ldyh #BUF>>8
@1: lda [text__p]
    ldxl a
    ldxh #TEXT>>8
    lda (x)
    call letter
    addm [text__p],#1
    addm [text__n],#255
    jnz @1
    ret
hexa_:
    lda [hexa__x]
    shl
    shl
    rec
    adc #16
    ldyl a
    ldyh #BUF>>8
    lda [hexa__v]
    aex
    and #15
    call letter
    lda [hexa__v]
    and #15
    bra letter
tone_:
    ret
marks_:                 ; a copy of the maze that also knows where the robots stand
    lda [step_]
    jnz @2
    ldx MAZE
    ldy CELLS
    ldul #255
@1: tin
    lop @1
    bra @3
@2:
"""+"".join(f"""    lda [WAS+{j}]
    ldxl a
    ldxh #CELLS>>8
    lda #0
    sta (x)
""" for j in range(NB))+"@3:\n"+"".join(f"""    lda [rob_+{j}]
    sta [WAS+{j}]
    ldxl a
    ldxh #CELLS>>8
    lda #2
    sta (x)
""" for j in range(NB))+f"""    lda [px_]           ; not where we stand
    ret
walls_:                 ; six columns for each ray
    lda #0
    sta [T]
    ldy BUF+16
@1: lda [T]
    rec
    adc #hh_&255
    ldxl a
    ldxh #hh_>>8
    lda (x)
    shl
    shl
    shl
    ldxl a
    ldxh #WALL>>8
    tin
    tin
    tin
    tin
    tin
    tin
    addm [T],#1
    lda [T]
    cpa #{NR}
    jnz @1
    ret
"""
RAYS="""
ray_:                   ; X: place and way across, Y: down; the numbers to add are written into the commands
    lda [dl_]
    sta [DL+1]
    lda [dh_]
    sta [DH+1]
    lda [el_]
    sta [EL+1]
    lda [eh_]
    sta [EH+1]
    lda [gl_]
    ldxl a
    lda [gh_]
    ldxh a
    lda [il_]
    ldyl a
    lda [ih_]
    ldyh a
    ldul #0
    lda #0
    sta [n_]
    ldxl a
    lda [gl_]
    ldxl a
@1: lda xh
    sta [o_]
    lda xl
    rec
DL: adc #0
    ldxl a
    lda xh
DH: adc #0
    ldxh a
    lda yl
    rec
EL: adc #0
    ldyl a
    lda yh
EH: adc #0
    ldyh a
    and #0xF0
    ldul a
    lda xh
    aex
    and #15
    rec
    adc ul
    ldul a
    lduh #CELLS>>8
    lda (u)
    jnz @3
@2: addm [n_],#1
    lda [n_]
    cpa #32
    jnz @1
@4: lda xh
    sta [gh_]
    lda [o_]
    and #0xF0
    sta [o_]
    ret
@3: cpa #1
    jz @4
    lda #0
    sta (u)             ; a robot is looked for once in a picture
    call robots
    bra @2
"""
def robots(NB):
    return "robots:\n"+"".join(f"""    lda ul
    cpa [rob_+{j}]
    jnz @n{j}
    lda [seen_+{j}]
    cpa #255
    jnz @n{j}
    lda [n_]
    sta [seen_+{j}]
    lda [c_]
    sta [at_c_+{j}]
@n{j}:
""" for j in range(NB))+"    ret\n"
