# scenes.py: the four scenes for a picture of 64 by 32 coarse points in eight colours, in squares of 2 by 2 points with one colour each.
# It is made in two halves (by: 0 or 8, the first row of squares), so that little memory is enough. Places of things: in quarters of a point.
# pic(x,y,p,c) wants points plus 16; rowf, strip, roadr, wallc draw rows and columns of squares.
SCENES='''
def back(n):
    for k in down(8):
        r=by+k
        if r<15: a=BACK[n+r]; rowf(r,a)
def fly_draw():
    back(0)
    for i in range(12): dot(((SX[i]-(pos>>1))&63)+16,SY[i]+16,WHITE)
    for g in range(5): strip(g+10,g<<4,(pos>>LSH[g])&31 if g!=1 else (pos>>1)&31)
    for i in range(FN):
        a=(x[i]>>2)+16; b=(y[i]>>2)+16
        if h[i]: pic(a,b,P_BOOM,ORANGE); continue
        if i&1: pic(a,b,P_UFOA if i&2 else P_UFOB,i&3|4)
        else: pic(a,b,P_JETA if i&2 else P_JETB,WHITE if i&4 else YELLOW)
    # shots of the ship, one after the other
    a=(SIN[(step>>1)&31]>>2)
    a=(a&15) if not neg(a) else a
    a=44+a; b=31-(step&7)
    pic(a+3,b+8,P_SHOT,YELLOW); pic(a,40,P_SHIP,WHITE)
def race_draw():
    back(16)
    for g in range(9):
        a=bend-128; b=ROADW[g]; m=mul(a,BENDT[g])+32; mid[g]=m
        if g+6-by<8:
            e=(DEPTH[g]+(pos<<1))&32; roadr(g+6,m-b>>1,m+b>>1,GRASSA if e else GRASSB)
            y_=g+g+28; pic(m-b+16,y_,P_EDGE,WHITE if e else RED); pic(m+b+15,y_,P_EDGE,WHITE if e else RED)
            if e: pic(m+16,y_,P_LINE,YELLOW)
    a=pos&15
    for i in range(NT): dist[i+NC]=TREED[i]-a
    for i in down(NC): dist[i]=y[i]
    for i in range(1,NC+NT):
        k=ord[i]; b=dist[k]; j=i
        while j!=0:
            d=ord[j-1]
            if dist[d]>=b: break
            ord[j]=d; j-=1
        ord[j]=k
    for i in range(NC+NT):
        k=ord[i]; d=dist[k]
        if d<9 or d>=248: continue
        d=d>>2; g=ZROW[d]; b=ZSC[d]; c=ZSIZE[d]; y_=28+ZLINE[d]
        if k<NC:
            if h[k]&2: continue
            m=mul((x[k]-128)<<1,b); a=mid[g]+m+16-CARHW[c]
            pic(a,y_-CARHH[c],CARP[c],CARC[k])
        else:
            m=SIDEW[d]
            if not k&1: m=-m
            pic(mid[g]+m+16-TREEHW[c],y_-TREEHH[c],TREEP[c],GREEN if k&2 else CYAN)
    a=mid[8]+12+(vx[0]&1); pic(a,16+23,P_CARA,ORANGE)
def crowd_draw():
    back(32)
    for i in range(6): pic(((i<<3)+(i<<1)+(step>>2)&63)+16,18+(SIN[((i<<2)+step)&31]>>6),P_LAMP,CYAN if i&1 else MAGENTA)
    for i in range(CN):
        b=FLOORY[FLO[i]]-HOPT[h[i]]; a=(x[i]>>2)+14
        if h[i]!=0: k=P_MANC
        elif vy[i]&4: k=P_MANA
        else: k=P_MANB
        pic(a,b,k,MANC[i&7])
def rays():
    # a ray for each column of squares, distances in 16ths of a field
    cell0=(qh[0]<<4)|ph[0]; yy=yaw<<3
    for c in range(32):
        a=yy+FAN[c]; dx=DLX[a&127]; dz=DLX[a+64&127]; cell=cell0
        if a+64&128: ix=255; m=pl[0]; sx=mulh(dx,m)
        else: ix=1; m=0-pl[0]; sx=mulh(dx,m)
        if a&128: iz=240; m=ql[0]; sz=mulh(dz,m)
        else: iz=16; m=0-ql[0]; sz=mulh(dz,m)
        while 1:
            if sx<sz:
                cell=cell+ix; d=sx; k=maze[cell]
                if k: k=k+k-2; break
                sx=sx+dx
                if sx<dx: sx=255
            else:
                cell=cell+iz; d=sz; k=maze[cell]
                if k: k=k+k-1; break
                sz=sz+dz
                if sz<dz: sz=255
            if sx==255 and sz==255: k=1; d=255; break
        zb[c>>1]=d; d=mulh(d,FLAT[c]); wh[c]=(TALL[d>>1]<<4)|k; vb()
def battle_draw():
    back(48)
    for c in range(32): a=wh[c]; wallc(c,a&0xF0,WALLC[a&7])
    for g in range(1,NR+1):
        a=seen(g)
        if a==255 or dp>=100: continue
        a=a>>1
        if right: a=32+a
        else: a=32-a
        if a>=64: continue
        if zb[a>>2]<(dp<<1)-4: continue
        d=dp
        if step+(g<<3)&63<10: pic(a+13,16+12,P_BOOM,YELLOW)
        b=TALL[d]
        if d<14: pic(a+12,b+24,P_ROBA,WHITE)
        elif d<34: pic(a+13,b+27,P_ROBB,WHITE)
        else: pic(a+15,b+29,P_ROBC,WHITE)
def scene():
    title(sc); wait_(12); mode(PICTURE); nj=0; gone=0; bar=0
    if sc==0: fly_start()
    elif sc==1: race_start()
    elif sc==2: crowd_start()
    else: battle_start()
    if sc==1:
        for i in range(NC+NT): ord[i]=i
    total_h=0; total_l=0; step=0; more=MORE[sc]; left=LEFT[sc]; last=tick; due=tick
    while 1:
        if sc==0: fly_step(); sum(x[nj]); sum(y[nj])
        elif sc==1: race_step(); sum(bend); sum(x[nj])
        elif sc==2: crowd_step(); sum(x[nj]); sum(vy[nj])
        else: battle_step(); sum(pl[0]); sum(ql[0]); sum(ph[1]); rays(); sum(wh[step&15])
        by=0; half(); by=8; half()
        due+=PAC[sc]
        if neg(due-tick): due=tick
        a=step
        if sc==0: a=a>>1
        a=TUNE[a&31]; tone(a); a=tick-last; last=tick; total_l=total_l+a
        if total_l<a: total_h+=1
        step+=1; bar+=1
        if bar==BARN[sc]:
            bar=0; gone+=1
        left-=1
        if left==0:
            if more==0: break
            more-=1
    divide(); D1[sc]=q0; D2[sc]=q1; D3[sc]=q2
def half():
    if sc==0: fly_draw()
    elif sc==1: race_draw()
    elif sc==2: crowd_draw()
    else: battle_draw()
    if by: barr(gone)
    show()
def wait_(n):
    while n!=0:
        due=tick
        while tick==due: vb()
        n-=1
def main():
    tick=0; c0=0; c1=0; c2=0; c3=0; sc=4; title(4); wait_(ONLYW)
    for sc in range(ONLYA,4): scene()
    sc=5; title(5)
    for sc in range(4):
        say(sc,0,sc+4)
        a=D1[sc]
        if a: letter(18,sc+4,48+a)
        letter(19,sc+4,48+D2[sc]); letter(20,sc+4,46); letter(21,sc+4,48+D3[sc])
    hexa(c0,18); hexa(c1,20); hexa(c2,22); hexa(c3,24)
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: say(5,0,13)
    else: say(6,0,13)
    while 1: vb()
'''
