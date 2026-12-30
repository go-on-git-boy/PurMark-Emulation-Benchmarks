# logic.py: what moves in the four scenes, the same steps on every run, for the consoles with little memory. Bytes only.
# The console gives: FN CN (things in FLIGHT and CROWD), XL XH YH (edges), NC (cars), HOPS, FL (floors), CWID (width of the crowd's floor), NR (robots)
LOGIC='''
def seed(a):
    ra=a; rb=a+7; rc=1; rx=0
def rnd():
    rx+=1; ra=ra^rc^rx; rb=rb+ra; rc=(rc+(rb>>1))^ra
    return rc
def sum(a):
    c0=((c0<<1)|(c0>>7))^a; c1=c1+c0; c2=((c2<<1)|(c2>>7))^c1; c3=c3+c2
def fly_start():
    seed(1)
    for i in down(FN):
        x[i]=XL+8+(rnd()&XR); y[i]=1+(rnd()&YR); h[i]=0
        if rnd()&1: vx[i]=1
        else: vx[i]=255
        if rnd()&1: vy[i]=1
        else: vy[i]=255
        if i&1: vx[i]=vx[i]<<1
    pos=0
def fly_step():
    pos+=2
    for i in down(FN):
        a=x[i]+vx[i]
        if a<XL: a=XL; vx[i]=-vx[i]
        elif a>=XH: a=XH; vx[i]=-vx[i]
        x[i]=a
        if (i^step)&1:
            a=y[i]+vy[i]
            if a==0 or a>=YH: vy[i]=-vy[i]
            else: y[i]=a
        if h[i]!=0: h[i]=h[i]-1
    nj+=1
    if nj>=FN: nj=0
    j=nj; a=x[j]; b=y[j]
    for i in down(FN):
        if i!=j and h[i]==0 and x[i]-a+HX<HX+HX and y[i]-b+HY<HY+HY:
            h[i]=6; h[j]=6; vx[i]=-vx[i]; vy[j]=-vy[j]
def race_start():
    seed(2); bend=128; want=128; pos=0; a=20
    for i in down(NC):
        y[i]=a; a+=256//NC
        x[i]=128+LANE[i&3]; vx[i]=0; vy[i]=1+(i&1); h[i]=0
def race_step():
    pos+=3
    if step&31==0: want=64+(rnd()&127)
    if bend<want: bend+=1
    elif bend!=want: bend-=1
    for i in down(NC):
        a=y[i]-vy[i]
        if a<4:
            a=250; vy[i]=1+(rnd()&1); x[i]=128+LANE[rnd()&3]
        y[i]=a
        if h[i]!=0: h[i]=h[i]-1
        elif (step+(i<<4))&63==0: vx[i]=(rnd()&2)-1
        a=x[i]+vx[i]
        if a<88: a=88; vx[i]=0
        elif a>=168: a=168; vx[i]=0
        x[i]=a
    nj+=1
    if nj>=NC: nj=0
    j=nj; a=y[j]; b=x[j]
    for i in down(NC):
        if i!=j and h[i]==0 and y[i]-a+8<16 and x[i]-b+20<40:
            h[i]=12
            if x[i]<b: vx[i]=255; vx[j]=1
            else: vx[i]=1; vx[j]=255
def crowd_start():
    seed(3)
    for i in down(CN):
        x[i]=rnd()&XR; vy[i]=rnd(); h[i]=0
        if rnd()&1: vx[i]=1
        else: vx[i]=255
def crowd_step():
    for i in down(CN):
        vy[i]=vy[i]+1
        if (step^i)&SLOW==0:
            a=x[i]+vx[i]
            if a==255: a=CWID-1
            elif a>=CWID: a=0
            x[i]=a
        if h[i]!=0: h[i]=h[i]-1
        elif vy[i]&63==5: h[i]=15
    nj+=1
    if nj>=CN: nj=0
    j=nj; a=x[j]
    if h[j]==0:
        i=j+FL
        while i<CN:
            if x[i]-a+MEET<MEET+MEET and h[i]==0:
                h[i]=15
                if x[i]<a: vx[i]=255; vx[j]=1
                else: vx[i]=1; vx[j]=255
            i+=FL
def wall(a,b): return maze[((b&15)<<4)|(a&15)]
def go(d):
    # thing g walks one step in direction d if the field ahead is free. 1: a wall
    a=ph[g]; b=qh[g]
    if d==0:
        if pl[g]>=88: a+=1
    elif d==1:
        if ql[g]>=88: b+=1
    elif d==2:
        if pl[g]<168: a-=1
    elif ql[g]<168: b-=1
    if wall(a,b): return 1
    if d==0:
        a=pl[g]+STEP; pl[g]=a
        if a<STEP: ph[g]=ph[g]+1
    elif d==1:
        a=ql[g]+STEP; ql[g]=a
        if a<STEP: qh[g]=qh[g]+1
    elif d==2:
        a=pl[g]
        if a<STEP: ph[g]=ph[g]-1
        pl[g]=a-STEP
    else:
        a=ql[g]
        if a<STEP: qh[g]=qh[g]-1
        ql[g]=a-STEP
    return 0
def battle_start():
    seed(4); yaw=0; turn=0
    for g in down(NR+1):
        ph[g]=1+(g<<1)+g; qh[g]=1; pl[g]=128; ql[g]=128; way[g]=g&3; h[g]=0
def battle_step():
    if turn!=0: turn-=1; yaw=(yaw+1)&31
    else:
        g=0
        if go(yaw>>3): turn=8
    for g in range(1,NR+1):
        if h[g]!=0: h[g]=h[g]-1
        elif go(way[g]): way[g]=rnd()&3
        if (step+(g<<4))&63==0:
            # from time to time it comes back to the walker
            a=ph[0]; b=qh[0]; pl[g]=pl[0]; ql[g]=ql[0]; d=yaw>>3; way[g]=d; h[g]=0
            for k in down(3):
                if d==0: a+=1
                elif d==1: b+=1
                elif d==2: a-=1
                else: b-=1
                if wall(a,b): break
                ph[g]=a; qh[g]=b
def seen(g):
    # where thing g stands from the walker: dp ahead in 8ths of a field, the answer is how far aside (64: as far as ahead), 255: not there. right: 1 if to the right
    a=ph[g]-ph[0]
    if a+6>=13: return 255
    ex=(a<<4)+(pl[g]>>4)-(pl[0]>>4)
    a=qh[g]-qh[0]
    if a+6>=13: return 255
    ey=(a<<4)+(ql[g]>>4)-(ql[0]>>4)
    c=SIN[yaw+8]; s=SIN[yaw]
    dp=mul(ex,c); a=mul(ey,s); dp=dp+a
    if neg(dp) or dp<3: return 255
    sd=mul(ey,c); a=mul(ex,s); sd=sd-a; right=1
    if neg(sd): sd=-sd; right=0
    if sd>=dp: return 255
    q=0
    for k in down(6):
        sd=sd<<1; q=q<<1
        if sd>=dp: sd=sd-dp; q+=1
    return q
'''
MUL='''
def mul(u,v):
    # u times v, both with a sign, by 128
    a=0; sg=u^v
    if neg(u): u=-u
    if neg(v): v=-v
    for k2 in down(7):
        if u&1: a=a+v
        a=a>>1; u=u>>1
    if neg(sg): return -a
    return a
'''
