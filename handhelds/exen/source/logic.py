# logic.py: what happens in the game, in the small language of mini.py: bytes without a sign. Every console brings its own sizes (build.py)
LOGIC='''
def add(v):
    # everything that moves goes into the check number
    c0+=v; c1+=c0; c2+=c1; c3+=c2
def rnd():
    seed=(seed<<2)+seed+17; return seed^(seed>>3)
def side(v,s):
    # v to the side, s: how large it is seen, from the middle
    if neg(v): v=-v; return CX-mulh(v,s)
    return CX+mulh(v,s)
def flight():
    cam=cam+SIN[(step<<1)&255]; pos+=2; hx=(cam>>4)
    pl+=1
    if pl>=GAP: pl-=GAP; first-=1; tx[first&(NT-1)]=rnd()
    land()
    for k in down(3): spr(((cam>>2)+CLX[k])&127,CLY[k]+32,P_cloud)
    for k in range(NU):
        # saucers come nearer and swing
        uz[k]=uz[k]+(step+k&1)
        if uz[k]>=64: uz[k]=rnd()&15
        z=uz[k]; u=SIN[(step<<2)+(k<<5)&255]<<2; u=u+UX[k]; x=side(u,SIZE[z]); y=HZ+32-6-mulh(SIZE[z],UY); add(x)
        if boom[k]: boom[k]-=1; spr(x,y,P_boom); continue
        spr(x,y,UFO[z>>3]); m=x-sx+8
        if sz<64 and m<16 and z>=sz: boom[k]=5; sz=64; score+=1; add(score); noise=6
    for k in range(NT):
        z=pl+GAPS[k]; i=(first+k)&(NT-1); u=tx[i]-cam
        if u+100<200:
            pass
        if z<62: x=side(u,SIZE[z]); m=x-CX+REACH; add(x)
        else: m=255
        if m<REACH+REACH: spr(x,HZ+32+LINE[z],TREE[z>>3])
    shx=CX+SIN[(step<<1)+64&255]; shy=SHY+(SIN[(step<<2)&255]>>7)+(SIN[(step<<2)&255]&3)
    if sz>=64:
        if step&3==0: sz=62; sx=shx; noise=3
    else:
        sz-=6
        if sz>=64: sz=64
        else: spr(sx,shy-SHOT[sz>>2],P_shot if sz>40 else P_dot)
    spr(shx,shy,P_ship); add(shx)
def road():
    # the middle of the road for every line, from below, then the lines
    rh=CX; rl=0; dh=lean; dl=0
    for d in down(GROUND):
        mid[d]=rh; add2(rh,rl,dh,dl)
        if FAR[d]+(pos&63)>=64: add2(dh,dl,ch1,cl1)
        else: add2(dh,dl,ch0,cl0)
    road_()
def race():
    pos+=3
    if pos<3: turn+=1
    k=(turn<<2)+(pos>>6)&15; ch0=CURVEH[k]; cl0=CURVEL[k]; k=(k+1)&15; ch1=CURVEH[k]; cl1=CURVEL[k]
    hx=hx+(ch0>>7)+(1 if cl0 and not neg(ch0) else 0) if step&1 else hx
    lean=0; road()
    pl+=1+(step&1)
    if pl>=GAP: pl-=GAP; first-=1; tx[first&(NT-1)]=rnd()&31
    for k in range(NT):
        z=pl+GAPS[k]; i=(first+k)&(NT-1)
        if z<62:
            m=mulh(SIZE[z],90+tx[i]); d=LINE[z]
            if i&1: x=mid[d]+m
            else: x=mid[d]-m
            add(x); m=x-CX+REACH
            if m<REACH+REACH: spr(x,HZ+32+d,TREE[z>>3])
    for k in range(NC):
        # the other cars: some are slower, some faster
        cz[k]=cz[k]+CARV[(step>>4)+k&7]
        if cz[k]>=62:
            if cz[k]<128: cz[k]=1; lane[k]=(rnd()&63)-32; score+=1
            else: cz[k]=1
        at_=k
        while at_ and cz[at_]<cz[at_-1]: # the farthest first
            t=cz[at_]; cz[at_]=cz[at_-1]; cz[at_-1]=t; t=lane[at_]; lane[at_]=lane[at_-1]; lane[at_-1]=t; at_-=1
    for k in range(NC):
        z=cz[k]; d=LINE[z]; x=side(lane[k]<<1,SIZE[z]); x=x+mid[d]-CX; add(x); m=x-CX+REACH
        if m<REACH+REACH: spr(x,HZ+32+d,CAR[z>>3])
    x=CX+(ch0<<2)+(cl0>>6)+(SIN[(step<<3)&255]>>7&1); spr(x,H+32-FOOT,P_me); add(x)
def crowd():
    pos+=1; k=(pos>>1)&7; t=(pos&7)<<3
    floor_()
    for i in range(NM):
        mx[i]=mx[i]+mvx[i]; my[i]=my[i]+mvy[i]
        if mx[i]<LEFTM: mvx[i]=1
        if mx[i]>=RIGHTM: mvx[i]=255
        if my[i]<TOPM: mvy[i]=1
        if my[i]>=LOWM: mvy[i]=255
        if hop[i]: hop[i]-=1
        elif (rnd()&31)==0: hop[i]=15; mvx[i]=(rnd()&2)-1; mvy[i]=(rnd()&2)-1
        add(mx[i]); add(my[i])
    for i in range(1,NM):
        for j in range(0,i):
            # who meets jumps apart
            m=mx[i]-mx[j]+NEAR
            if m<NEAR+NEAR:
                a=my[i]-my[j]+NEAR
                if a<NEAR+NEAR:
                    if m>=NEAR: mvx[i]=1; mvx[j]=255
                    else: mvx[i]=255; mvx[j]=1
                    if a>=NEAR: mvy[i]=1; mvy[j]=255
                    else: mvy[i]=255; mvy[j]=1
                    hop[i]=15; score+=1
                    if step&15==0: noise=2
    for i in range(1,NM):
        # the hindmost first
        j=i
        while j and my[j]<my[j-1]:
            t=my[j]; my[j]=my[j-1]; my[j-1]=t; t=mx[j]; mx[j]=mx[j-1]; mx[j-1]=t; t=mvx[j]; mvx[j]=mvx[j-1]; mvx[j-1]=t; t=mvy[j]; mvy[j]=mvy[j-1]; mvy[j-1]=t; t=hop[j]; hop[j]=hop[j-1]; hop[j-1]=t; j-=1
    for i in range(NF): spr(((FANX[i]-pos)&127)+16,FANY[i]+32,P_fan)
    for i in range(NM): spr(mx[i]+32,my[i]+32-HOPS[hop[i]],P_man1 if (step+i)&2 else P_man0)
def cell(a,n):
    # what stands n eighths of a cell away in direction a
    gh=px; gl=pxl; ih=py; il=pyl; dh=COSH[a]; dl=COSL[a]; eh=SINH[a]; el=SINL[a]
    for i in down(n): add2(gh,gl,dh,dl); add2(ih,il,eh,el)
    return MAZE[(ih&240)|(gh>>4)]
def battle():
    # walk until a wall is near, then turn
    if cell(look,4) or cell(look,8): look=look+spin
    else:
        if cell(look+32,3): look-=4
        elif cell(look-32,3): look+=4
        dh=COSH[look]; dl=COSL[look]; eh=SINH[look]; el=SINL[look]
        for n in down(WALK): add2(px,pxl,dh,dl); add2(py,pyl,eh,el)
    add(px); add(py); add(look)
    for k in range(NB): seen[k]=255
    for c in range(NR):
        a=look+RAY[c]; gh=px; gl=pxl; ih=py; il=pyl; dh=COSH[a]; dl=COSL[a]; eh=SINH[a]; el=SINL[a]; n=0
        ray()
        n=mulh(n<<2,FC[c]); hh[c]=TALL[n]; how[c]=((gh&240)!=o); add(n)
    maze_()
    for k in range(NB):
        if hit[k]:
            hit[k]-=1; spr(hx_[k],MID+36,P_boom)
            if hit[k]==0: rob[k]=FREE[rnd()&15]
        elif seen[k]!=255:
            z=seen[k]; x=(at_c[k]<<2)+34; y=MID+32+mulh(TALL[z],240); add(x)
            if z>8: spr(x,y,ROBOT[z>>4])
            m=x-CX+6
            if m<12 and fire==0: fire=6; aim=k
    if fire:
        fire-=1; spr(CX,MID+32+2+(fire<<1),P_shot)
        if fire==0: hit[aim]=5; hx_[aim]=CX; score+=1; add(score); noise=6
    if step&7==0: # one comes out of the dark, somewhere ahead
        k=step>>3&(NB-1)
        if hit[k]==0 and cell(look+(rnd()&31)-16,20)==0: rob[k]=(ih&240)|(gh>>4)
def scene():
    cam=0; pos=0; hx=0; pl=0; first=0; sz=64; sx=0; score=0; seed=77; turn=0; noise=0; fire=0; px=24; pxl=0; py=24; pyl=0; look=48; spin=244; aim=0; gone=0; bar=0
    for i in range(NT): tx[i]=rnd()&31
    for i in range(NU): uz[i]=(i<<4)&63; boom[i]=0
    for i in range(NC): cz[i]=CARZ[i]; lane[i]=(rnd()&63)-32
    for i in range(NM): mx[i]=LEFTM+(i<<3)&63; my[i]=TOPM+(rnd()&31); mvx[i]=(rnd()&2)-1; mvy[i]=(rnd()&2)-1; hop[i]=0
    for i in range(NB): rob[i]=FREE[i<<2]; hit[i]=0
    low=255; count=0; second=0; start()
    for step in range(STEPS[part]):
        clear()
        if part==0: flight()
        elif part==1: race()
        elif part==2: crowd()
        else: battle()
        bar+=1
        if bar==BARN[part]: bar=0; gone+=1
        add(score); name(); frame()
    lowest[part]=low
def frame():
    # finish the picture, wait for its time, sound for this step
    ready(); count+=1; wait(PACE[part]); flip()
    beat+=TUNEV[part]; k=(beat>>3)&31
    if noise: noise-=1; tone(NOISE+(noise<<1))
    else: tone(TUNE[k])
def page():
    clear(); fill(0,ALL,0)
def two(v):
    # a number of two figures, right after another in the buffer of letters
    n=0
    while v>=10: v-=10; n+=1
    num=n<<4|v
def main():
    c0=0; c1=0; c2=0; c3=0; part=0; quiet(); page(); TITLE; ready(); wait(1); flip(); wait(1)
    if ONLY<4:
        while 1: part=ONLY; scene()
    wait(PAUSE)
    for part in range(4): scene()
    quiet(); clear(); fill(0,ALL,0); RESULT; ready(); wait(1); flip()
    while 1: wait(1)
'''

# the drawing, once for displays that hold 8 points of a line in a byte, once for those that hold 8 points of a column
ROWS='''def text(x,y,n,p):
    # n letters from place p of the text on; x counts two letters
    for tr in range(5):
        at(y+tr,x)
        for ti in range(0,n,2):
            put((FONT[(TEXT[p+ti]<<2)+TEXT[p+ti]+tr]<<4)|FONT[(TEXT[p+ti+1]<<2)+TEXT[p+ti+1]+tr])
def fill(y,n,v):
    # n lines in one pattern
    at(y,0)
    for fr in range(n):
        for fb in down(BW): put(v)
def name():
    # the scene's name and how far it is
    if BAR:
        fill(H-7,7,0); text(0,H-6,6,part*6)
        at(H-5,BW-7)
        for nb in range(6): put(255 if nb<gone else 0)
        at(H-4,BW-7)
        for nb in range(6): put(255 if nb<gone else 0)
    elif step<NAMED: fill(H-7,7,0); text(0,H-6,6,part*6)
def land():
    # sky, hills, land in perspective: every line takes its pattern from its distance
    fill(0,HZ-HILL,0)
    for r in range(HILL):
        at(HZ-HILL+r,0); t=(r<<LOGW)
        for b in range(BW): put(HILLS[t+((b+hx)&(WAVE-1))])
    ph=(cam>>1)&7
    for d in range(GROUND):
        src(LAND,LH[d],LL[d]+(ph<<LOGB)); at(HZ+d,0); m=MESH[d&1]
        if (FAR[d]+pos)&8:
            for b in down(BW): put(get()&m)
        else:
            for b in down(BW): put((get()^255)&m)
def hexa(x,y,v):
    for tr in range(5): at(y+tr,x); put((FONT[((v>>4)<<2)+(v>>4)+tr]<<4)|FONT[((v&15)<<2)+(v&15)+tr])
def road_():
    fill(0,HZ-HILL,0)
    for r in range(HILL):
        at(HZ-HILL+r,0); t=(r<<LOGW)
        for b in range(BW): put(HILLS[t+((b+hx)&(WAVE-1))])
    for d in range(GROUND):
        at(HZ+d,0); a=mid[d]-WIDE[d]; e=mid[d]+WIDE[d]; m=mid[d]
        if (FAR[d]+pos)&8: g=DARK[d&1]; m=0
        else: g=PALE[d&3]
        ab=a>>3; eb=e>>3; mb=m>>3; b=4; ga=(g&LEFT[a&7])|BIT[a&7]
        while b<BW+4:
            if b<ab or b>eb: put(g)
            elif b==ab:
                if ab==eb: put(ga&LEFT[e&7]|(g&~LEFT[e&7])|BIT[e&7])
                else: put(ga)
            elif b==eb: put((g&~LEFT[e&7])|BIT[e&7])
            elif b==mb: put(BIT[m&7])
            else: put(0)
            b+=1
def floor_():
    at(0,0)
    for r in range(H):
        a=FLOOR[((r+k)&7)|t]
        for b in down(BW): put(a)
def maze_():
    c=0
    while c<NR:
        a=hh[c]; e=hh[c+1]; b=MID-a; i=MID-e; a=a+a; e=e+e; at(0,c>>1); m=WALLA[how[c]]; t=WALLB[how[c]]; o=WALLA[how[c+1]]; u=WALLB[how[c+1]]
        for y in range(H):
            if y&1: v=m; w=o
            else: v=t; w=u
            if y-b<a: g=v
            elif y<MID: g=0
            else: g=FLOORA[y&3]
            if y-i<e: g=(g&240)|(w&15)
            elif y<MID: g=g&240
            else: g=(g&240)|(FLOORA[y&3]&15)
            put(g); skip(BW-1)
        c+=2
'''
COLS='''def text(x,y,n,p):
    # n letters from place p of the text on; x counts two letters, y lines of 8
    at(y,x<<3)
    for ti in range(n):
        t=TEXT[p+ti]<<2
        for tr in range(4): put(FONT[t+tr])
def hexa(x,y,v):
    at(y,x<<3); t=(v>>4)<<2
    for tr in range(4): put(FONT[t+tr])
    t=(v&15)<<2
    for tr in range(4): put(FONT[t+tr])
def fill(y,n,v):
    at(y,0)
    for fr in range(n):
        for fb in down(W): put(v)
def name():
    fill(7,1,0); text(0,7,6,part*6); at(7,W-44)
    for nb in range(40): put(124 if nb<(gone<<2) else 68 if nb!=39 else 124)
def hills():
    fill(0,2,0); at(2,0)
    for b in range(W): put(HILLS[(b+hx)&255])
def land():
    hills(); ph=(cam>>1)&7
    for g in range(GROUND>>3):
        t=(g<<3)|ph
        for d in range(8):
            inv=inv>>1
            if (FAR[(g<<3)+d]+pos)&8: inv=inv|128
        src(LAND,LH[t],LL[t]); at(3+g,0)
        for b in down(W>>1): put((get()^inv)&85); put((get()^inv)&170)
def road_():
    hills()
    for g in range(GROUND>>3):
        for d in range(8):
            inv=inv>>1
            if (FAR[(g<<3)+d]+pos)&8: inv=inv|128
        for b in range(4): grass[b]=(DARK[b]&inv)|(PALE[b]&~inv)
        a=grass[0]; m=grass[1]; e=grass[2]; k=grass[3]; at(3+g,0)
        for b in down(W>>2): put(a); put(m); put(e); put(k)
        for r in range(8):
            d=(g<<3)+r; a=mid[d]-WIDE[d]; e=mid[d]+WIDE[d]; m=mid[d]; k=BIT[r]
            if a<32: a=32
            elif a<W+32: at(3+g,a-32); orp(k); a+=1
            if e>=W+32: e=W+32
            if a<e:
                at(3+g,a-32); a=e-a; t=~k
                andrun(a,t)
                if e<W+32: orp(k)
            if (inv&k)==0 and m-32<W: at(3+g,m-32); orp(k)
def floor_():
    for g in range(H>>3):
        at(g,0)
        for b in down(BW):
            src(FLOOR,0,k<<3)
            for r in down(8): put(get())
def maze_():
    for c in range(NR):
        a=hh[c]; m=WALLA[how[c]]; n=WALLB[how[c]]
        b=MID-a; e=MID+a
        for r in range(H>>3):
            if b>=8: b-=8; t=0
            else: t=MASK[b]; b=0
            if e>=8: e-=8; o=255
            else: o=~MASK[e]; e=0
            i=t&o; at(r,c<<2)
            if r<4: o=(m&i); u=(n&i)
            else: o=(m&i)|(FLOORA&~i); u=(n&i)|(FLOORB&~i)
            put(o); put(u); put(o); put(u)
'''

# one ray through the maze; a console may bring its own
RAY='''def ray():
    while n<DEEP:
        o=gh&240; add2(gh,gl,dh,dl); add2(ih,il,eh,el); m=(ih&240)|(gh>>4)
        if MAZE[m]: break
        if m==rob[0] and seen[0]==255: seen[0]=n; at_c[0]=c
        if m==rob[1] and seen[1]==255: seen[1]=n; at_c[1]=c
        if m==rob[2] and seen[2]==255: seen[2]=n; at_c[2]=c
        if m==rob[3] and seen[3]==255: seen[3]=n; at_c[3]=c
        n+=1
'''
