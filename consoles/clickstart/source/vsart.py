# vsart.py : the pictures for the V.Smile and the ClickStart, whose cartridge has only 4 MB (tight: fewer heights and slices of wall). Behind: lines of 640 points of 15 bits straight out of the cartridge, twice as wide as they repeat, so that a line can begin anywhere.
# In front: pictures of 256 colours in the console's own sizes (8 to 64). BATTLE: slices of wall, four points wide, painted beforehand in 44 heights.
# data.bin holds words and starts at word 0x10000 of the cartridge; numbers in assets.h count words.
from art import *
import struct
import numpy as np
from letters import L as LETTERS
def scenes(g):
    S=g["S"]; H,LAND,LH,arr,define,D=(g[k] for k in ("H","LAND","LH","arr","define","DATA")); X=320; V=H-8; Bs=g["Bs"]; ORDER=(0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); BASE=0x10000
    def col(c,x=0,y=0): t=(ORDER[(y&3)*4+(x&3)]+.5)/16; q=lambda v:min(31,int(max(0,v)*31/255+t)); return q(c[0])<<10|q(c[1])<<5|q(c[2])
    flat=lambda c:col(c,1,1); mix=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3)); here=lambda:BASE+len(D)//2
    def words(w): D.extend(np.asarray(w,dtype="<u2").tobytes())
    def align(n):
        while here()%n: D.extend(b"\xff\xff"*(n-here()%n))
    def line(w): # 640 words that stay inside of 65536
        if here()%65536+640>65536: align(65536)
        a=here(); words(w); return a
    P,far=backs(X*2,H*2,LAND*2,LH*2,[b*2 for b in Bs],[f*2+1 for f in g["floors"]],lambda l:2+l*X*2*.42/(LH*2),X*2,1); at=[]
    black=line([0]*640); clear=line([0x8000]*640); define("BLACKLO",black&65535); define("BLACKHI",black>>16)
    for n in range(3):
        px=list(dots(P[n])); base={k:rgb(v) for k,v in COL[n][0].items()}; alt=dict(base); base.setdefault(13,(0,0,0)); alt.setdefault(13,(0,0,0))
        if COL[n][1]: alt.update({i+1:rgb(c) for i,c in enumerate(COL[n][1])})
        hz=((206,226,248),(255,226,180),(24,28,70))[n]
        def row(y,cols):
            t=(y/LAND)**2.4*.55 if n<2 and y<LAND else max(0,.62*(1-(y-LAND)/LH*2.1)) if n<2 else .45*(1-y/Bs[0]) if y<Bs[0] else 0; r=[]
            for x in range(X): q=[cols[px[(y*2+j)*X*2+x*2+i]] for j in (0,1) for i in (0,1)]; r.append(col(mix(tuple(sum(c[k] for c in q)/4 for k in range(3)),hz,t),x,y))
            return r*2
        a=[line(row(y,base)) for y in range(V)]+([line(row(y,alt)) for y in range(LAND,V)] if n<2 else []); a+=[black]*(344-len(a)); at.append(a)
    # in front of all, in the pictures of FLIGHT, RACE and CROWD: clouds near by, leaves on wires, grass
    for n in range(3):
        im=Image.new("RGBA",(X*4,H*4)); d=ImageDraw.Draw(im); R=random.Random(9+n); Z=4
        def blob(x,y,w,a,b):
            for k,(o,r) in enumerate(((0,.5),(.22,.8),(.45,1),(.7,.75),(.9,.45))): h=w*.2*r; d.ellipse(((x+o*w-w*.16*(1+r)/2)*Z,(y-h)*Z,(x+o*w+w*.16*(1+r)/2)*Z,(y+h*.7)*Z),fill=b if k&1 else a)
        if n==0: [blob(x,y,w,(255,255,255,255),(222,236,255,255)) for x,y,w in ((24,18,54),(150,10,40),(236,24,60))]
        elif n==1:
            d.line([(0,20*Z),(X*4,20*Z)],fill=(70,40,60,255),width=5); d.line([(0,26*Z),(X*4,26*Z)],fill=(70,40,60,255),width=5)
            for x in (40,200): d.rectangle((x*Z,14*Z,(x+3)*Z,34*Z),fill=(60,34,50,255)); d.rectangle(((x-8)*Z,17*Z,(x+11)*Z,19*Z),fill=(60,34,50,255))
        else:
            for f in [f+3 for f in g["floors"][1:]]+[V+1]:
                for x in range(4,X-4,6): h=R.randint(4,10); d.polygon([((x-3)*Z,f*Z),((x+R.randint(-3,3))*Z,(f-h)*Z),((x+3)*Z,f*Z)],fill=((30,96,50),(44,124,62))[x//6%2]+(255,)); R.random()<.15 and d.ellipse(((x-2)*Z,(f-h-3)*Z,(x+3)*Z,(f-h+2)*Z),fill=((240,130,150),(255,214,90))[x%2]+(255,))
        im=np.asarray(im.resize((X,H),Image.BOX)); a=[]
        for y in range(H):
            if y>=V: a.append(black); continue
            r=[flat(tuple(int(v) for v in im[y,x,:3]*(255./max(1,im[y,x,3])))) if im[y,x,3]>127 else 0x8000 for x in range(X)]; a.append(line(r*2) if any(v<0x8000 for v in r) else clear)
        at.append(a)
    for n in range(3): arr(f"linelo{n}","u16",[a&65535 for a in at[n]]); arr(f"linehi{n}","u8",[a>>16 for a in at[n]]); arr(f"frontlo{n}","u16",[a&65535 for a in at[3+n]]); arr(f"fronthi{n}","u8",[a>>16 for a in at[3+n]])
    # walls: 16 shades, the colours are lists 0 to 11
    R=random.Random(4); T=[]
    for k in range(3):
        bh,bw=((16,16),(32,32),(16,32))[k]; tone={}; t=[[0]*64 for _ in range(64)]
        for y in range(64):
            for x in range(64):
                rw=y//bh; q=(x+(rw%2)*bw//2)%64; c=q//bw; yy=y%bh; xx=q%bw; v=9+tone.setdefault((rw,c),R.randrange(-2,3))+R.choice((-1,0,0,0,1))
                if yy<2: v+=3
                if xx<2: v+=2
                if yy>=bh-2 or xx>=bw-2: v=3
                if k==2 and 16<=y<48 and 16<=x<48: v=2 if y in (16,47) or x in (16,47) else 15 if y//4%2 and R.random()<.45 else 5
                t[y][x]=min(15,max(1,v))
        T.append(np.array(t))
    PAIR=(((224,112,84),(34,12,14)),((112,190,120),(12,28,20)),((124,156,224),(14,18,42))); pal=[]
    for hi,lo in PAIR:
        for dark in range(4): pal+=[0x8000]+[flat(mix(lo,hi,max(0,v-dark*2.4)/15)) for v in range(1,16)]
    # the room behind them is made of eight pictures of 64 by 64 with lists 12 to 14
    M=V//2; room=np.array([mix((14,16,34),(66,82,140),abs(y+.5-M)/M) if y<M else mix((16,14,12),(150,124,92),min(1,abs(y+.5-M)/M)) for y in range(256)])
    # heights: the wall's height in points; how many squares (of 64 lines) one above the other
    HS=[]; h=4
    while h<104: HS.append(round(h)); h+=max(3,h*(.13 if S.get('tight') else .09))
    HS.append(104)
    while h<830: HS.append(round(h)); h*=1.17 if S.get('tight') else 1.085
    HS.append(830); align(128); TB=here(); define("WALLSEG",TB>>6); define("SLICE",3+bool(S.get('tight'))); define("SLICES",16 if S.get('tight') else 32); num=1; words([0]*128); first=[]; rows=[]
    for h in HS:
        top=M-h/2; r0,r1=(1,3) if h<=104 else (0,4); first.append(num); rows.append(r1-r0); ys=np.arange(r0*64,r1*64); v=(ys+.5-top)*64/h; ok=(v>=0)&(v<64)&(ys<V); vi=np.clip(v.astype(int),0,63)
        for k in range(3):
            for u in range(16 if S.get('tight') else 32):
                c=np.where(ok,T[k][vi,u*4+3] if S.get('tight') else T[k][vi,u*2+(1 if u*2%16 not in (14,0) else 0)] if h>=60 else (T[k][vi,u*2]+T[k][vi,u*2+1]+1)//2,0); w=np.zeros((len(ys),2),int); w[:,0]=c*0x1111; words(w.reshape(-1)); num+=r1-r0
    assert num<65536; arr("wallat","u16",first); arr("wallrows","u8",rows); print("heights",len(HS),"slices",num)
    arr("wallh","u8",[min(range(len(HS)),key=lambda i:abs(HS[i]-(830 if d<40 else min(830,33032/d)))) for d in range(1,2048,2)]) if 0 else None
    near_=[]
    for q in range(1024): d=q*4+2; h=830 if d<40 else min(830,33032/d); near_.append(min(range(len(HS)),key=lambda i:abs(HS[i]-h)))
    arr("wallh","u8",near_); define("BIGWALL",rows.index(4))
    # things: colours for all scenes at once is too few: a list for each scene, 1 to 239 (240 to 255 belong to the line at the bottom)
    align(2048); SB=here(); define("SPRSEG",SB>>6); words([0]*32); info=[]; nid=0
    big=lambda n:next(b for b in (8,16,32,64) if n<=b)
    def swap(px): # two points in a word, the left one in the low half
        a=np.asarray(px).reshape(-1,2); return a[:,0]|a[:,1]<<8
    for n in range(4):
        L=[]
        for nm,Q in g["OB"][n]:
            define(nm,nid+len(L)); kinds=[(SIZES[k],None) for k in range(6)] if len(Q)==len(SIZES) else [(s,None) for s in (8,16,24)] if nm in ("FOE","UFO") else [(dict(SHIP=32,FLAKE=5,CRIT=16,CRYS=11,SPARK=7)[nm],k) for k in range(len(Q))]
            f=dict(SHIP=lambda k:ship((24,12,0,-12,-24)[k]),FOE=lambda k:foe(),UFO=lambda k:ufo(),FLAKE=lambda k:flake(),CAR=lambda k:car(),TREE=lambda k:tree(),CRIT=critter,CRYS=crystal,ROBOT=lambda k:robot(),SPARK=lambda k:spark())[nm]
            for size,k in kinds: p=round(size*1.25)+(nm=="CRIT")*4; L.append((nm,size,p,f(k or 0).resize((p,p),Image.BOX)))
        nc=239 if n<3 else 12; px=[q[:3] for *_,im in L for q in dots(im) if q[3]>127]; q=Image.new("RGB",(len(px),1)); q.putdata(px); q=q.quantize(nc,Image.MEDIANCUT,kmeans=3); c=q.getpalette()[:nc*3]; c=[tuple(c[i:i+3]) for i in range(0,len(c),3)]; ca=np.array(c)
        off=1 if n<3 else 0xF0+1; pl=[0x8000]+[flat(v) for v in c]
        if n<3: pl+=[0]*(240-len(pl))
        else: robotpal=[0x8000,0x7fff,col((8,10,30)),flat((255,200,64))]+pl[1:]+[0]*(13-len(pl))
        for nm,size,p,im in L:
            b=big(p); a=np.asarray(im).astype(int); o=np.zeros((b,b),int); i=(((a[:,:,None,:3]-ca[None,None])**2).sum(3).argmin(2)+(1 if n<3 else 4))*(a[:,:,3]>127); o[:p,:p]=i
            wpt=b*b//2 if n<3 else b*b//4; align(wpt)
            if n==3:
                q=o.reshape(-1,4); w=q[:,0]<<4|q[:,1]|q[:,2]<<12|q[:,3]<<8
            else: w=swap(o)
            t=(here()-SB)//wpt; assert (here()-SB)%wpt==0 and 0<t<65536; words(w); sz={8:0,16:1,32:2,64:3}[b]; bx=box(size) if nm!="CRYS" else 8
            info+=[t,sz<<4|sz<<6|(0x2F01 if n==3 else 0x2003),p,(bx//2)*5//4-(p>>1),(12 if nm=="CRYS" else bx)-p,b-p]; nid+=1
        if n<3: arr(f"pal{n}","u16",pl)
    arr("thing_","s16",[(v^0x8000)-0x8000 for v in info])
    # what stands in the line at the bottom and on the pages: letters of 6 by 8 and 12 by 18 (as 16 by 32), one colour
    def one(im,b,h,c=15): # list 15, four bits a point
        align(b*h//4); t=(here()-SB)//(b*h//4); q=np.asarray(im).astype(int).reshape(-1,4)*c; words(q[:,0]<<4|q[:,1]|q[:,2]<<12|q[:,3]<<8); return t
    F=[[int(v,16) for v in LETTERS[chr(32+i)].split()] for i in range(64)]
    name_=[]
    for w in ("FLIGHT","RACE","CROWD","BATTLE"):
        o=np.zeros((8,64),int)
        for n,c in enumerate(w):
            for j in range(7):
                for i in range(5):
                    if F[ord(c)-32][j]&(16>>i): o[j,n*6+i]=1
        name_.append(one(o,64,8,1))
    arr("namet","u16",name_)
    def large(z,b,h):
        t=[]
        for f in F:
            o=np.zeros((h,b),int)
            for j in range(7):
                for i in range(5):
                    if f[j]&(16>>i): o[j*z+1:j*z+z+1,i*z+1:i*z+z+1]=np.maximum(o[j*z+1:j*z+z+1,i*z+1:i*z+z+1],2)
            for j in range(7):
                for i in range(5):
                    if f[j]&(16>>i): o[j*z:j*z+z,i*z:i*z+z]=1
            align(b*h//4); t.append((here()-SB)//(b*h//4)); q=o.reshape(-1,4); words(q[:,0]<<4|q[:,1]|q[:,2]<<12|q[:,3]<<8)
        return t
    arr("textt","u16",large(2,16,16));
    # the bar: three things of 64 by 8, the last one half empty, a picture for every 4 points
    bars=[]
    for wide,steps in ((64,17),(32,9)):
        for k in range(steps): o=np.zeros((8,64),int); o[1,:wide]=o[6,:wide]=1; o[2:6,:k*4]=3; bars.append(one(o,64,8,1))
    arr("bart","u16",bars); arr("botpal","u16",[0x8000,0x7fff,col((8,10,30)),flat((255,200,64))]+[0]*12)
    # the room: ceiling and floor, 64 by 64, lists 12 to 14 with dots between neighbours
        # three lists: above the middle, below it, the lowest part
    up=[tuple(room[int(i*115/14)]) for i in range(15)]; dn=[tuple(room[116+int(i*76/15)]) for i in range(15)]+[tuple(room[192+int(i*39/14)]) for i in range(15)]; pal+=[0x8000]+[flat(v) for v in up]+[0x8000]+[flat(v) for v in dn[:15]]+[0x8000]+[flat(v) for v in dn[15:]]
    def rough(ys,L):
        A=np.array(L); o=np.zeros((64,64),int)
        for y in ys:
            c=np.array(room[y]); d=((A-c)**2).sum(1); i=int(d.argmin()); j=min((q for q in (i-1,i+1) if 0<=q<len(L)),key=lambda q:d[q]); v=A[j]-A[i]; t=float(np.clip(((c-A[i])*v).sum()/max(1,(v*v).sum()),0,1))
            for x in range(64): o[y%64,x]=(j if (ORDER[(y&3)*4+(x&3)]+.5)/16<t else i)+1
        return o
    align(1024); r=[]
    for ys,L,p in ((range(0,64),up,12),(range(64,116),up,12),(range(116,128),dn[:15],13),(range(128,192),dn[:15],13),(range(192,232),dn[15:],14)):
        r+=[one(rough(ys,L),64,64,1),p]
    arr("roomt","u16",r); arr("pal3","u16",pal+robotpal)
    # the page behind the letters
    # with its letters: a third of the things the V.Smile has would not be enough for them
    X0=lambda n,z:(320-n*z*6)//2
    def sheet(texts):
        a=[[mix((14,22,54),(6,8,20),y/H) if (y//2+x//2)%16 else (24,36,76) for x in range(X)] for y in range(H)]
        for t,x0,y0,z in texts:
            for sh,c in ((1,(8,10,30)),(0,(255,255,255))):
                for n,ch in enumerate(t):
                    for j in range(7):
                        for i in range(5):
                            if F[ord(ch)-32][j]&(16>>i):
                                for y in range(z):
                                    for x in range(z): a[y0+j*z+y+sh][x0+(n*6+i)*z+x+sh]=c
        return [line([col(a[y][x],x,y) for x in range(X)]) for y in range(H)]
    mid=lambda t,y,z=2:(t,X0(len(t),z),y,z)
    lo=sheet([mid(S["name"],20,3),mid("BENCHMARK",50,3),mid("FOUR SCENES, EACH",90),mid("10 SECONDS. IT PLAYS",108),mid("BY ITSELF. TAKE THE",126),mid("TIME FROM THE FIRST",144),mid("SCENE TO THE RESULTS",162),mid("VERSION 1",196)])
    L=22; lo+=sheet([(S["name"],L,14,2),("V 1",L+20*12,14,2),("SCENE  GAME FPS  LOWEST",L,40,2)]+[(w,L,62+n*20,2) for n,w in enumerate(("FLIGHT","RACE","CROWD","BATTLE"))]+[("FULL SPEED SHOWS 60 FPS",L,150,2),("CHECK",L,176,2)])
    define("PAGEX",L); arr("paperlo","u16",[a&65535 for a in lo]); arr("paperhi","u8",[a>>16 for a in lo])
    # sound: waves of 32 points, 8 bits, a loop that ends with 255
    def wave(v): w=[max(1,min(254,int(x))) for x in v]+[255,255]; a=here(); words([w[i]|w[i+1]<<8 for i in range(0,len(w),2)]); return a
    R=random.Random(3); W=[wave([210 if i<8 else 100 for i in range(32)]),wave([200 if i<16 else 56 for i in range(32)]),wave([128+(i*12-90 if i<16 else (31-i)*12-90)*1.2 for i in range(32)]),wave([R.randrange(20,236) for _ in range(8190)])]
    arr("wavelo","u16",[a&65535 for a in W]); arr("wavehi","u8",[a>>16 for a in W]); print("cartridge words",hex(here()))
