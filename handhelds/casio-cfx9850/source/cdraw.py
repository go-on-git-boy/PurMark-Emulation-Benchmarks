# cdraw.py: the calculator's own parts of the game: start, clock, drawing.
# The picture is painted in strips 8 points wide, a strip fills 256 bytes: plane 0 at 32 to 95, plane 1 at 160 to 223, the lowest line first; around it is room, so nothing has to be cut off
def text(H,G,NB,B0,RATE,NSMALL):
    strips=lambda t: t*16
    return f"""
    dsize= 0x3F         ; t: 16 bytes, q: 4, a block: 64
    clock 0x91
    ss= 0x20            ; the tables go into the memory
    ds= 0x40
    mov.w P,#TABLES
    lar= P
    sp= P
    mov.w P,#TABLEN
@1: block
    sub.w P,#1
    jnz @1
    mov.w P,#0          ; the rest is empty
    lar= P
    mov.t V,#0
    mov.b A,#32
@2: put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    put.t V
    sub.b A,#1
    jnz @2
    mov.w P,#0x7FFF
    ss= 0x40
    sp= P
    mov.w DLY,#30
    mov.b A,#1
    port= A
    =time LAST
    jmp main_
start_:
    mov.b FRM,#0
    =time LAST
    ret
pause_:                 ; until the clock's second has changed so many times
    mov.b T,$pause__n
@1: =time A
    cmp.b A,LAST
    jnz @2
    rest
    jmp @1
@2: mov.b LAST,A
    sub.b T,#1
    jnz @1
    ret
tact_:                  ; the clock knows whole seconds only: so many pictures belong to one, and the rest between them is set so that they fill it
    mov.w R,DLY
@1: sub.w R,#1
    jc @2
    rest
    jmp @1
@2: add.b FRM,#1
    cmp.b FRM,#{RATE}
    jz @3
    ret
@3: mov.b FRM,#0
    mov.w R,#0
    =time A
    cmp.b A,LAST
    jnz @late
@4: rest
    add.w R,#1
    =time A
    cmp.b A,LAST
    jz @4
    mov.b LAST,A
    cmp.w R,#24
    jc @5
    sub.w R,#24
    shr4.w R
    shr.w R
    add.w DLY,R
    ret
@5: cmp.w DLY,#2
    jc @6
    sub.w DLY,#1
@6: ret
@late:
    mov.w R,DLY
    shr.w R
    shr.w R
    sub.w DLY,R
    mov.b T,A
    sub.b T,LAST
    jnc @7
    add.b T,#60
@7: mov.b LAST,A
    mov.b A,#{RATE}     ; pictures by seconds
    mov.b R,#255
@8: add.b R,#1
    sub.b A,T
    jnc @8
    cmp.b R,$low_
    jnc @6
    mov.b $low_,R
    ret
flip_:                  ; the finished picture into the display's memory, the right strip first
    =sp T2
    mov.w R,#0
    lar= R
    ds= 0x60
    mov.w R,#{(B0+15)*256+32}
{strips('''    sp= R
    block
    sub.b R+1,#1
''')}    mov.w R,#{(B0+15)*256+160}
{strips('''    sp= R
    block
    sub.b R+1,#1
''')}    ds= 0x40
    sp= T2
    ret
cls_:
    mov.w Q,#ZERO
    mov.w P,#ZERO
same:                   ; every strip like the 64 bytes at Q and P
    =sp T2
    mov.w R,#{B0*256+32}
{strips('''    sp= Q
    lar= R
    block
    add.b R+1,#1
''')}    mov.w R,#{B0*256+160}
{strips('''    sp= P
    lar= R
    block
    add.b R+1,#1
''')}    sp= T2
    ret
wipe_:                  ; the lowest 7 lines
    mov.t V,#0
    mov.w Q,#{B0*256+32}
{strips('''    mov.w P,Q
    mov.q (P),V
    add.b P,#4
    mov.w (P),V
    add.b P,#2
    mov.b (P),V
    add.b P,#122
    mov.q (P),V
    add.b P,#4
    mov.w (P),V
    add.b P,#2
    mov.b (P),V
    add.b Q+1,#1
''')}    ret
hills_:                 ; sky and hills, 32 columns that go round
    mov.b A,$hx_
    mov.w Q,#{B0*256+32+G}
    mov.b T,#16
@1: and.b A,#31
    mov.w P,#HILLT
    mov.b R,A
    mov.b R+1,#0
    shl4.w R
    shl.w R
    shl.w R
    add.w P,R
    lar= P
    get.t V
    get.t V+16
    get.t V+32
    mov.w R,Q
    mov.t (R),V
    add.b R,#16
    mov.q (R),V+16
    add.b R,#4
    mov.q (R),V+20
    add.b R,#108
    mov.t (R),V+24
    add.b R,#16
    mov.q (R),V+40
    add.b R,#4
    mov.q (R),V+44
    add.b A,#1
    add.b Q+1,#1
    sub.b T,#1
    jnz @1
    ret
land_:                  ; the fields: ready for 8 places, light and dark bands turned over by the way that is done
    mov.b A,$pos_
    and.b A,#15
    mov.b R,#0
    mov.b R+1,A
    shr.w R
    shr.w R             ; 64 apart
    mov.w P,#BANDS
    add.w P,R
    lar= P
    get.t V
    get.t V+16
    get.t V+32
    mov.b A,$cam_
    shr.b A
    and.b A,#7
    shl.b A
    shl.b A             ; 1024 apart
    mov.w P,#LANDT
    add.b P+1,A
    =sp T2
    mov.w R,#{B0*256+32}
{strips('''    sp= P
    lar= R
    block
    =sp P
    mov.w Q,R
    xor.t (Q),V
    add.b Q,#16
    xor.t (Q),V+16
    add.b Q,#16
    xor.t (Q),V+32
    add.b R+1,#1
''')}    mov.w R,#{B0*256+160}
    mov.w P,#ZERO
{strips('''    sp= P
    lar= R
    block
    add.b R+1,#1
''')}    sp= T2
    jmp hills_
road__:                 ; line by line out of the street's picture, that is ready for 8 places and much wider than the display
    mov.w T2,#0         ; T2+1: 6 for every line
    mov.b T3,#0         ; the line
@1: mov.w R,#mid_       ; where its middle is
    add.b R,T3
    mov.b A,(R)
    mov.w P,#ROADT
    add.b P,A
    add.b P,A
    jnc @2
    add.b P+1,#1
@2: mov.w Q,(P)
    add.b Q+1,T2+1
    mov.w R,#FAR
    add.b R,T3
    mov.b A,(R)
    add.b A,$pos_
    and.b A,#8
    jz @3
    add.w Q,#96
@3: ds= 0x24
    mov.t V,(Q)
    add.w Q,#48
    mov.t V+16,(Q)
    ds= 0x40
    mov.w P,#{B0*256+32+G-1}
    sub.b P,T3
{"".join(f'''    mov.b (P),V+{j}
    add.b P+1,#1
''' for j in range(16))}    sub.b P+1,#16
    add.b P,#128
{"".join(f'''    mov.b (P),V+{16+j}
    add.b P+1,#1
''' for j in range(16))}    add.b T2+1,#6
    add.b T3,#1
    cmp.b T3,#{G}
    jnz @1
    jmp hills_
floor__:                ; k_ and t_ say how far the floor has moved
    mov.b A,$t_         ; eight times 0 to 7
    mov.b Q+1,A
    mov.b Q,#0
    shr4.w Q            ; 160 apart
    mov.b P+1,A
    mov.b P,#0
    shr4.w P
    shr.w P
    shr.w P
    add.w Q,P
    mov.b A,#0
    sub.b A,$k_
    and.b A,#7
    mov.b P,A
    mov.b P+1,#0
    add.w Q,P
    mov.w P,#FLOORT
    add.w Q,P
    mov.w P,Q
    add.w P,#80
    jmp same
maze__:                 ; every strip has two rays, each with a ready wall of its height
    mov.w T2,#hh_
    mov.w T4,#{B0*256+32}
    mov.b T3,#16
@1: mov.w R,T2
    mov.b A,(R)         ; how high
    add.w R,#how_-hh_
    mov.b P+1,(R)       ; which kind
    mov.b P,#0
    shr.w P
    or.b P,A            ; 128 bytes for each: kind*128+height
    mov.b P+1,P
    mov.b P,#0
    shr.w P
    mov.w R,#WALLT
    add.w P,R
    add.w T2,#1
    mov.w R,T2
    mov.b A,(R)
    add.w R,#how_-hh_
    mov.b Q+1,(R)
    mov.b Q,#0
    shr.w Q
    or.b Q,A
    mov.b Q+1,Q
    mov.b Q,#0
    shr.w Q
    mov.w R,#WALLT
    add.w Q,R
    add.w T2,#1
    mov.w R,T4
"""+"".join(f"""    ds= 0x23
    mov.t V,(P)
    mov.t V+16,(Q)
    add.w P,#16
    add.w Q,#16
    and.t V,#0xF0
    and.t V+16,#0x0F
    or.t V,V+16
    ds= 0x40
    mov.t (R),V
    add.b R,#{80 if j==3 else 16}
""" for j in range(8))+f"""    add.b T4+1,#1
    sub.b T3,#1
    jnz @1
    ret
marks_:                 ; a copy of the maze that also knows where the robots stand
    cmp.b $step_,#0
    jnz @2
    =sp T2
    mov.w R,#MAZE
    sp= R
    mov.w R,#CELLS
    lar= R
    block
    block
    block
    block
    sp= T2
    jmp @3
@2:
"""+"".join(f"""    mov.w R,#WAS+{j}
    mov.b P,(R)
    mov.b P+1,#CELLS>>8
    mov.b (P),#0
""" for j in range(NB))+"@3:\n"+"".join(f"""    mov.w R,#rob_+{j}
    mov.b P,(R)
    mov.b P+1,#CELLS>>8
    mov.b (P),#2
    mov.w R,#WAS+{j}
    mov.b (R),P
""" for j in range(NB))+f"""    ret
ray_:                   ; an eighth of a place at a time, both ways at once
    mov.b P+1,#CELLS>>8
@1: add.w $gl_,$dl_
    add.w $il_,$el_
    mov.b P,$gh_
    shr4.b P
    mov.b T,$ih_
    and.b T,#0xF0
    or.b P,T
    cmp.b (P),#0
    jnz @3
@2: add.b $n_,#1
    cmp.b $n_,#60
    jnz @1
@4: mov.w R,$gl_
    sub.w R,$dl_
    and.b R+1,#0xF0
    mov.b $o_,R+1
    ret
@3: cmp.b (P),#1
    jz @4
    mov.b (P),#0        ; a robot is looked for once in a picture
"""+"".join(f"""    mov.w R,#rob_+{j}
    cmp.b (R),P
    jnz @n{j}
    mov.w R,#seen_+{j}
    cmp.b (R),#255
    jnz @n{j}
    mov.b (R),$n_
    mov.w R,#at_c_+{j}
    mov.b (R),$c_
@n{j}:
""" for j in range(NB))+f"""    jmp @2
spr_:                   ; x and y (the lowest line) come with 32 added
    cmp.b $spr__p,#{NSMALL}
    jnc @big
    cmp.b $spr__x,#17
    jc @no
    cmp.b $spr__x,#168
    jnc @no
    cmp.b $spr__y,#32
    jc @no
    cmp.b $spr__y,#{H+47}
    jnc @no
    call place
    mov.b T,#3
@1: ds= 0x22
    lar= P
    get.t V
    get.t V+16
    get.t V+32
    =lar P
    ds= 0x40
    and.t (Q),V
    or.t (Q),V+16
    add.b Q,#128
    and.t (Q),V
    or.t (Q),V+32
    add.b Q,#128
    add.b Q+1,#1
    sub.b T,#1
    jnz @1
@no: ret
@big:
    cmp.b $spr__x,#176
    jnc @no
    cmp.b $spr__y,#32
    jc @no
    cmp.b $spr__y,#{H+62}
    jnc @no
    call place
    sub.b Q+1,#1
    mov.b T,#10
@2: ds= 0x22
    lar= P
    get.t V
    get.t V+16
    get.t V+32
    =lar P
    ds= 0x40
    and.t (Q),V
    or.t (Q),V+16
    add.b Q,#128
    and.t (Q),V
    or.t (Q),V+32
    add.b Q,#128+16
    sub.b T,#1
    jz @no
    test.b T,#1
    jnz @2
    sub.b Q,#32
    add.b Q+1,#1
    jmp @2
place:                  ; P: the picture for this place in a strip, Q: where it goes
    mov.b R,$spr__p
    mov.b R+1,#0
    shl4.w R
    mov.b A,$spr__x
    and.b A,#7
    shl.b A
    or.b R,A
    mov.w P,#PICT
    add.w R,P
    mov.w P,(R)
    mov.b A,$spr__x
    shr.b A
    shr.b A
    shr.b A
    add.b A,#{B0-5}
    mov.b Q+1,A
    mov.b Q,#127
    sub.b Q,$spr__y
    ret
text_:                  ; x counts strips, two letters in each
    mov.w T4,#TEXT
    mov.b R,$text__p
    mov.b R+1,#0
    add.w T4,R
    mov.b Q+1,$text__x
    add.b Q+1,#{B0}
    mov.b Q,#223
    sub.b Q,$text__y
@1: mov.w R,T4
    mov.w T2,(R)
    call letters
    add.b Q+1,#1
    add.w T4,#2
    sub.b $text__n,#2
    jnz @1
    ret
hexa_:
    mov.b T2,$hexa__v
    shr4.b T2
    mov.b T2+1,$hexa__v
    and.b T2+1,#15
    mov.b Q+1,$hexa__x
    add.b Q+1,#{B0}
    mov.b Q,#223
    sub.b Q,$hexa__y
letters:                ; T2: two letters, 8 lines each
    mov.w P,#FONT
    mov.b R,T2
    mov.b R+1,#0
    shl4.w R
    shr.w R
    add.w P,R
    mov.q V,(P)
    add.w P,#4
    mov.b V+4,(P)
    mov.w P,#FONT
    mov.b R,T2+1
    mov.b R+1,#0
    shl4.w R
    shr.w R
    add.w P,R
    mov.q V+8,(P)
    add.w P,#4
    mov.b V+12,(P)
    shl4.q V
    shl4.b V+4
    or.q V,V+8
    or.b V+4,V+12
    mov.w R,Q
    sub.b R,#4
    mov.q (R),V
    add.b R,#4
    mov.b (R),V+4
    ret
bar_:                   ; how far the scene is
    mov.w R,#{(B0+9)*256+32+3}
    mov.b T,$gone_
    mov.w V,#0xFFFF
@1: cmp.b T,#0
    jz @2
    mov.w (R),V
    add.b R,#128
    mov.w (R),V
    add.b R,#128
    add.b R+1,#1
    sub.b T,#1
    jmp @1
@2: ret
"""
