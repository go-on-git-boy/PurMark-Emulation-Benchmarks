# gcom.py OUT.tgc START.zip [CHECK] [ONLY] : the Game.com. ONLY 0 to 3 repeats one scene without an end, for measuring
# The console's own drawing chip puts every picture together; the processor only tells it what goes where.
import sys,os,math,io,zipfile
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"gcom_"))
import numpy as np
from PIL import Image,ImageDraw
from asm import assemble,image
import sm8521,art
art.SCENES=("FLIGHT","RACE","CROWD","BATTLE")
from common import *
from logic import LOGIC
CHECK=int(sys.argv[3],16) if len(sys.argv)>3 else 0xA37D305C; ONLY=int(sys.argv[4]) if len(sys.argv)>4 else 9
W,H,HZ=100,80,30; SEE=73; G=H-HZ; NR=50; HZT=150; PACE=eval(os.environ.get("PACE","[5,5,5,7]")); LONG=[1575//p for p in PACE] # places of 2 points; the clock runs 150 times a second
T=tables(W,H,HZ,0,fov=64); T.pop("land"); near=7.0; K=(G-1)*near; dist=lambda z: near+(63-z)*VIEW
# ---------------------------------------------------------------- pictures: 0 light to 3 dark, in squares of 256x256
banks=[]
def bank(): banks.append(np.zeros((256,256),int)); return len(banks)-1 # [x][y]: the console keeps columns
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def grey(a): # numbers from 0 to 3 with a fraction, as a pattern of whole ones; a is [y][x]
    h,w=a.shape; y,x=np.mgrid[0:h,0:w]; return np.clip(np.floor(a+BAY[y%4,x%4]),0,3).astype(int)
rng=np.random.default_rng(7)
def noise(n):
    v=np.zeros((n,n))
    for f in(4,8,16,32,64):
        g=rng.random((f,f)); i=np.arange(n)*f/n; a=i.astype(int); t=i-a; t=t*t*(3-2*t); g=np.pad(g,((0,1),(0,1)),"wrap")
        u=g[a][:,a]*(1-t)[None]+g[a][:,a+1]*t[None]; d=g[a+1][:,a]*(1-t)[None]+g[a+1][:,a+1]*t[None]; v+=(u*(1-t)[:,None]+d*t[:,None]-.5)/f**.5
    return v
NZ=noise(256)
x=np.arange(256)
# skies: flight, race. They go round at both sides
B_SKY=bank()
for s in(0,1):
    a=np.zeros((60,256)); 
    for y in range(60): a[y]=(.95-.95*y/42 if s==0 else .1+.6*max(0,(20-y)/20))+NZ[(y*4)%256]*.25
    a=grey(np.clip(a,0,1.2))
    for k,(hh,pen,edge) in enumerate(((34,1,2),(22,2,3))):
        t=60-hh*(.6+.25*np.sin(x*2*math.pi/256*(3+2*k)+k+s*2)+.13*np.sin(x*2*math.pi/256*(8+3*k)+s)+.05*np.sin(x*2*math.pi/256*(21+k)))
        for y in range(60): m=y>=t; a[y][m]=pen; a[y][m&((x*3+y*5)%11==0)]=pen-1 if k==0 else 1; a[y][m&(y<t+1.5)]=edge
    banks[B_SKY][:,s*64:s*64+60]=a.T
# the fields: 16 places, light and dark ones; the program turns the two round by the colours 0-1 and 2-3
B_LAND=len(banks)
for ph in range(16):
    if ph%2==0: bank()
    a=np.zeros((100,256),int)
    for r in range(100):
        z=K/(r/2+1); per=2*16*(7/max(7,z))*2.2*W/96; u=(x-100)/per+ph/16; f=(u%1<.5)
        n=NZ[int(z*9)%256][(((u%1)*256).astype(int))%256]+NZ[(r*7)%256][x]*.4; fine=per>12
        a[r]=np.where(f,(n>.30 if fine else 0),2+(n>.12)) if per>5 else 1+((x+r)&1)
    banks[-1][:,(ph&1)*100:(ph&1)*100+100]=a.T
# the road: twice, for the light and the dark stretches
B_ROAD=bank()
for v in(0,1):
    a=np.zeros((100,256),int)
    for r in range(100):
        z=K/(r/2+1); w=2*(r/2+1.5)/G*W*.40; u=np.abs(x-128+.5); n=NZ[int(z*9)%256][(x*3)%256]
        g=np.where(n>.15,3,2) if v else np.where(n>.2,1,0)
        kerb=max(1.2,w*.12); q=(x-128)/max(w,1); road=np.where(NZ[int(z*7)%256][((q*70).astype(int))%256]>.18,2,1)
        a[r]=np.where(u<w,road,np.where(u<w+kerb,0 if v else 3,g))
        if v==0: a[r][u<max(.6,w*.035)]=0
        a[r][(u>w*.93)&(u<w)]=0
    banks[B_ROAD][:,v*100:v*100+100]=a.T
# the floor of the crowd: goes on at all sides
B_FLOOR=bank(); yy,xx=np.mgrid[0:256,0:256]; f=((xx//32)+(yy//32))&1; a=np.where(f==1,.25,1.05)+NZ*.6; e=((xx%32)<1)|((yy%32)<1); a=grey(np.clip(a,0,1.9)); a[e]=2
c=((xx%64-32)**2+(yy%64-32)**2)**.5; a[(c>10)&(c<11.4)]=2; banks[B_FLOOR][:,:]=a.T
# the maze: ceiling and floor, then the walls in 36 heights, 8 columns of 4 points each, two sides
B_HALL=bank(); a=np.zeros((160,256)); MID=36
for y in range(160): a[y]=(2.95-1.0*(1-y/72) if y<72 else 2.6-2.3*(y-72)/88)+NZ[(y*5)%256]*.5
banks[B_HALL][:,:160]=grey(a).T
WB=[];WX=[];WY=[]; pos=[]; 
def strip(n):
    for k in pos:
        if k[2]+n<=256: r=(k[0],k[1],k[2]); k[2]+=n; return r
    b=len(pos)//8; pos.append([b,(len(pos)%8)*32,n]); return b,pos[-1][1],0
where={}
for t in range(36,0,-1): where[t]=strip(4*t)
NW=max(w[0] for w in where.values())+1; B_WALL=len(banks); [bank() for _ in range(2*NW)]
for t in range(1,37):
    b,l,o=where[t]; n=4*t; WB.append(b); WX.append(o); WY.append(l)
    for s in(0,1):
        for c in range(8):
            for y in range(n):
                q=(y+.5)/n*6; r=int(q); br=(c+(r%2)*4)%8; edge=(q%1<max(.14,6/n)) or br==0
                v=2.7 if edge else (.35 if s==0 else 1.25)+NZ[(r*37+int(q*20))%256][(c*9+r*50)%256]*1.1+(.35 if br in(7,) else 0)
                for i in range(4): banks[B_WALL+s*NW+b][l+c*4+i][o+y]=int(min(3,max(0,v+BAY[y%4][i])))
# things in front: 0 lets through what is behind
PIC={}; shelf=[]
def thing(name,im,w,h=None):
    h=h or w; a=np.array(im.resize((w,h),Image.LANCZOS if w>=40 else Image.BOX)).astype(int); on=a[...,3]>127; l=(a[...,0]*3+a[...,1]*6+a[...,2])/10
    s=np.sort(l[on]); lo,hi=s[len(s)*3//10],s[len(s)*6//10]; q=np.where(on,1+(l<=hi)+(l<lo),0); p=np.pad(on,1)
    if w>8: q[on&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:])]=3
    put(name,q)
def put(name,q):
    h,w=q.shape; assert w%4==0 and h%2==0,(name,w,h)
    for k in shelf: # columns stand on shelves
        if k[2]>=h and k[3]+w<=256 and k[2]<h+14: break
    else:
        room={}
        for k in shelf: room[k[0]]=max(room.get(k[0],0),k[1]+k[2])
        for b,e in room.items():
            if e+h<=256: k=[b,e,h,0]; break
        else: k=[bank(),0,h,0]
        shelf.append(k)
    b,o,_,l=k; k[3]+=w; banks[b][l:l+w,o:o+h]=q.T; PIC[name]=(b,o,l,w//4,h//2)
four=lambda v:max(8,int(round(v/4))*4)
P=[]; S8=[four(118*7/dist(8*i+5)) for i in range(8)]
def add(name,*a): P.append(name); thing(name,*a)
for i,b in enumerate((24,12,0,-12,-24)): add(f"ship{i}",art.ship(b),56)
for i in range(8): add(f"ufo{i}",art.ufo() if i&1 else art.foe(),max(8,four(S8[i]*.6)))
for i in range(8): add(f"tree{i}",art.tree(),S8[i])
for i in range(8): add(f"car{i}",art.car(),max(8,four(S8[i]*.66)))
add("me",art.car(),60); T["TALL"]=[36]+[max(1,min(36,round(880/n))) for n in range(1,256)]
RS=[four(4*T["TALL"][4*(4*i+2)]*.72) for i in range(16)]; seen={}
for i,n in enumerate(RS):
    if n not in seen: add(f"rob{i}",art.robot(),n); seen[n]=i
for k in range(4): add(f"man{k}",art.critter(k),20)
for k in range(4): add(f"fan{k}",art.crystal(k),16)

def burst():
    im,d=art.canvas()
    for r,c,o in((31,"402010",0),(23,"ff8020",.2),(14,"ffffd0",.4)): d.polygon([(256+8*r*(1 if k&1 else .55)*math.cos(k*math.pi/9+o),256+8*r*(1 if k&1 else .55)*math.sin(k*math.pi/9+o)) for k in range(18)],fill=art.rgb(c))
    return im
add("boom",burst(),40); add("shot",art.spark(),12); add("dot",art.flake(),8)
c=np.zeros((22,64),int); yy,xx=np.mgrid[0:22,0:64]
for a,b,r in((14,14,7),(26,10,9),(40,10,9),(50,14,7),(32,15,9)):
    c[(xx-a)**2+(yy-b)**2<=r*r]=9
c[18:]=0; q=np.pad(c>0,1); inn=q[:-2,1:-1]&q[2:,1:-1]&q[1:-1,:-2]&q[1:-1,2:]; cloud=np.where(c>0,np.where(inn,9,2),0)
P.append("cloud"); put("cloud",np.where(cloud==9,1,cloud))
# letters and the strip below the picture
CH=" 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.-+"; B_FONT=bank()
def word(a,x,y,s,pen,k=1):
    for i,ch in enumerate(s):
        g=np.array(art.glyph(ch)).reshape(8,8).repeat(k,0).repeat(k,1); h=a[y:y+8*k,x+i*8*k:x+i*8*k+8*k]; h[g[:h.shape[0],:h.shape[1]]>0]=pen
a=np.zeros((256,256),int)
for i,ch in enumerate(CH): word(a,(i&31)*8,(i>>5)*8,ch,3)
for i,n in enumerate(art.SCENES): # x: 0, y: 32 + 16 for each
    y=32+16*i; a[y:y+14,:200]=3; word(a,6,y+3,n,0); word(a,72,y+3,f"{i+1}-4",1); a[y+3:y+11,110:194]=1; a[y+4:y+10,111:193]=3
a[96:104,:200]=0; a[96:104,7:200:8]=3
banks[B_FONT][:,:]=a.T
# the first and the last page
B_PAGE=bank(); a=np.zeros((160,256)); 
for y in range(160): a[y]=.2+1.5*y/160+NZ[(y*3)%256]*.3
a=grey(a); L0=banks[B_LAND][:,0:100].T; a[100:160]=L0[20:80]; a[44:100][np.arange(44,100)[:,None]>=94-6*np.sin(x/17)[None]-4*np.sin(x/7)[None]]=2
def paste(a,name,X,Y):
    b,o,l,w,h=PIC[name]; q=banks[b][l:l+w*4,o:o+h*2].T; r=a[Y:Y+h*2,X:X+w*4]; q=q[:r.shape[0],:r.shape[1]]; r[q>0]=q[q>0]
paste(a,"cloud",8,46); paste(a,"cloud",128,38); paste(a,f"tree{6}",6,78); paste(a,"tree5",164,84); paste(a,"ship2",72,52); paste(a,"car6",112,104); paste(a,"man1",56,120); paste(a,"man3",34,128); paste(a,"rob4" if "rob4" in PIC else "rob3",146,116)
a[2:34,:200]=3; a[3,:200]=0; a[32,:200]=0; word(a,36,5,"GAME.COM",0,2); word(a,28,22,"CORE BENCHMARK 2.0",0); a[144:160,:200]=3; word(a,8,148,"42 SECONDS NO BUTTONS",0)
banks[B_PAGE][:,:160]=a.T
B_END=bank(); a=np.zeros((160,256),int); a[:]=(yy:=np.mgrid[0:160,0:256][0])*0; a[:18]=3; word(a,8,5,"RESULT",0); word(a,96,5,"VERSION 2.0",0); a[20,:]=2; a[142:160]=3; word(a,8,147,"42 SECONDS IS RIGHT",0)
banks[B_END][:,:160]=a.T
if "PICS" in os.environ: # to look at
    n=len(banks); o=np.zeros((256*((n+5)//6),256*6),"uint8")
    for i,b in enumerate(banks): o[i//6*256:i//6*256+256,i%6*256:i%6*256+256]=(255-85*b.T).astype("uint8")
    Image.fromarray(o).save(os.environ["PICS"])
# ---------------------------------------------------------------- where they lie: 512 KB; the program at $40000, pictures behind it and then from the start on
place=[0x12+i for i in range(14)]+[0x20+i for i in range(16)]; assert len(banks)<=30,len(banks); dm=lambda i:place[i]
for i,q in enumerate(range(B_LAND,B_LAND+8)): assert dm(q)==dm(B_LAND)+i
for i,q in enumerate(range(B_WALL,B_WALL+2*NW)): assert dm(q)==dm(B_WALL)+i,"walls"
# ---------------------------------------------------------------- tables and program
SX={}; TX=[]
def say(s):
    if s not in SX: SX[s]=len(TX); TX.extend(CH.index(c) for c in s)
    return f"{len(s)},{SX[s]}"
RES=f"cover({dm(B_END)}); text(1,26,{say('SLOWEST SECOND')})\n"
for k,n in enumerate(art.SCENES): RES+=f"    text(1,{40+14*k},{say(n)}); two(lowest[{k}]); hexa(9,{40+14*k},num); text(12,{40+14*k},{say('PICTURES')})\n"
RES+=f"    text(1,104,{say('CHECK')}); hexa(9,104,c0); hexa(11,104,c1); hexa(13,104,c2); hexa(15,104,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(1,122,{say('AS IT SHOULD BE')})\n    else: text(1,122,{say('NOT AS IT SHOULD BE')})"
NT,NU,NC,NM,NB,DEEP=knob('NT',32),knob('NU',8),knob('NC',8),knob('NM',32),4,knob('DEEP',60)
C=dict(ALL=H,W=W,H=H,HZ=HZ,CX=W//2+32,GROUND=G,NT=NT,GAP=64//NT,NU=NU,UY=4,REACH=70,SHY=32+68,FOOT=9,NC=NC,NM=NM,NF=6,NB=NB,NR=NR,DEEP=DEEP,MID=MID,ONLY=ONLY,LEFTM=6,RIGHTM=94,TOPM=12,LOWM=71,NEAR=7,NOISE=24,HZT=HZT,
    B_SKY=dm(B_SKY),B_LAND=dm(B_LAND),B_ROAD=dm(B_ROAD),B_FLOOR=dm(B_FLOOR),B_HALL=dm(B_HALL),B_WALL=dm(B_WALL),NWALL=NW,B_FONT=dm(B_FONT),B_PAGE=dm(B_PAGE),**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)},**{"P_"+n:i for i,n in enumerate(P)})
i=lambda n:C["P_"+n]; C.update(P_ship=i("ship0"),P_man0=i("man0"),P_man1=i("man1"),P_fan=i("fan0"))
tab=dict(T); ang=[math.atan((c+.5-NR/2)/(NR/2))*128/math.pi for c in range(NR)]; tab["RAY"]=[b8(round(a)) for a in ang]; tab["FC"]=[min(255,round(255*math.cos(a*math.pi/128))) for a in ang]
tab.update(UFO=[i(f"ufo{k}") for k in range(8)],TREE=[i(f"tree{k}") for k in range(8)],CAR=[i(f"car{k}") for k in range(8)],ROBOT=[i(f"rob{seen[n]}") for n in RS],
    CLX=[40,120,200],CLY=[14,22,12],CARZ=[5+56*k//NC for k in range(NC)],UX=[b8(v) for v in(-60,50,-10,20,-35,70,5,-80)][:NU],GAPS=[64//NT*k for k in range(NT)],SHOT=[round(38*(1-k/16)) for k in range(16)],PACE=PACE,BARN=[l//10 for l in LONG],LAPS=[l>>8 for l in LONG],LEFT=[l&255 for l in LONG],TUNEV=[2]*4,
    FANX=[5,30,52,70,95,118],FANY=[14,60,30,70,22,46],BANKED=[2,1,0,1,2,3,4,3],TEXT=TX,WB=WB,WX=WX,WY=WY,
    PB=[dm(PIC[n][0]) for n in P],PX=[PIC[n][1] for n in P],PY=[PIC[n][2] for n in P],PW=[PIC[n][3] for n in P],PH=[PIC[n][4] for n in P])
tab["CURVEH"]=T["CURVEH"]; per=[round(4915200/32/(2*f))-1 for f in NOTE]; tab["PERH"]=[p>>8 for p in per]; tab["PERL"]=[p&255 for p in per]
IO=dict(MMU3=0x27,MMU4=0x28,LCDC=0x30,DMC=0x34,DMX1=0x35,DMY1=0x36,DMDX=0x37,DMDY=0x38,DMX2=0x39,DMY2=0x3A,DMPL=0x3B,DMBR=0x3C,DMVP=0x3D,SGC=0x40,SG0L=0x42,SG1L=0x44,SG0TH=0x46,SG0TL=0x47,SG1TH=0x48,SG1TL=0x49,SG2L=0x4A,SG2TH=0x4C,SG2TL=0x4D,TM0C=0x50,TM0D=0x51)
DRAW='''
def blit(mode):
    # the processor sleeps until the chip is ready
    DMC=mode
    asm("@w:\\nhalt\\nbbs [DMC],#7,@w")
def cover(cb):
    DMBR=cb; DMX1=0; DMY1=0; DMX2=0; DMY2=0; DMDX=159; DMDY=199; DMPL=0xE4; blit(0x83)
def text(tx_x,tx_y,tx_n,tx_p):
    DMBR=B_FONT; DMDX=7; DMDY=7; DMX2=tx_y; DMPL=0xE4; lx=tx_x<<3
    for tx_i in down(tx_n):
        tx_c=TEXT[tx_p]; tx_p+=1; letter()
def letter():
    DMY1=(tx_c&31)<<3; DMX1=(tx_c>>5)<<3; DMY2=lx; lx=lx+8; blit(0x83)
def hexa(hx_x,hx_y,hx_v):
    DMBR=B_FONT; DMDX=7; DMDY=7; DMX2=hx_y; DMPL=0xE4; lx=hx_x<<3
    tx_c=(hx_v>>4)+1; letter(); tx_c=(hx_v&15)+1; letter()
def fill(fy,fn,fv): pass
def spr(sp_x,sp_y,sp_p):
    # x: the middle, y: below the lowest line, both 32 more, in steps of two points
    if sp_x>=170: return
    sp_h=PW[sp_p]; sp_r=sp_x+sp_h
    if sp_r<33: return
    sp_c=sp_h+32
    if sp_x<sp_c: sp_c-=sp_x; sp_l=32
    else: sp_l=sp_x-sp_h; sp_c=0
    if sp_l>=132: return
    if sp_r>132: sp_r=132
    if sp_y<33: return
    sp_v=PH[sp_p]; sp_b=sp_v+32
    if sp_y<sp_b: sp_b-=sp_y; sp_t=32
    else: sp_t=sp_y-sp_v; sp_b=0
    if sp_t>=SEE: return
    if sp_y>SEE: sp_y=SEE
    DMBR=PB[sp_p]; DMY1=PY[sp_p]+(sp_c<<1); DMX1=PX[sp_p]+(sp_b<<1); DMDY=((sp_r-sp_l)<<1)-1; DMDX=((sp_y-sp_t)<<1)-1
    DMX2=(sp_t-32)<<1; DMY2=(sp_l-32)<<1; DMPL=0xE4; blit(0x82)
def name():
    DMBR=B_FONT; DMX1=(part<<4)+32; DMY1=0; DMX2=146; DMY2=0; DMDX=13; DMDY=199; DMPL=0xE4; blit(0x83)
    if gone: DMX1=96; DMX2=151; DMY2=112; DMDX=3; DMDY=(gone<<3)-1; blit(0x83)
def sky(sk):
    DMBR=B_SKY; DMX1=sk; DMY1=hx; DMX2=0; DMY2=0; DMDX=59; DMDY=199; DMPL=0xE4; blit(0x83); DMDX=1
def land():
    sky(0); DMY1=0; DMBR=B_LAND+((cam&15)>>1); la=100 if cam&1 else 0; lb=60
    for ld in range(43):
        DMX1=la; DMX2=lb; la=la+2; lb=lb+2
        if (FAR[ld]+pos)&8: DMPL=0xE4
        else: DMPL=0x4E
        blit(0x83)
def road_():
    sky(64); DMBR=B_ROAD; la=0; lb=60
    for ld in range(43):
        DMX2=lb; lb=lb+2; DMY1=192-(mid[ld]<<1)-(mil[ld]>>7)
        if (FAR[ld]+pos)&8: DMX1=la
        else: DMX1=la+100
        la=la+2; blit(0x83)
def floor_():
    DMBR=B_FLOOR; DMX1=pos; DMY1=pos<<1; DMX2=0; DMY2=0; DMDX=145; DMDY=199; DMPL=0xE4; blit(0x83)
def maze_():
    DMBR=B_HALL; DMX1=0; DMY1=0; DMX2=0; DMY2=0; DMDX=145; DMDY=199; DMPL=0xE4; blit(0x83); DMDY=3; lb=0
    for c in range(NR):
        ma=hh[c]-1; mb=(ma<<2)+3; mt=70-(ma<<1); DMX2=mt
        if mt+mb>=146: mb=145-mt
        DMDX=mb; DMX1=WX[ma]; DMY1=WY[ma]+txu[c]; DMBR=B_WALL+WB[ma]+how[c]; DMY2=lb; lb=lb+4
        if ma<5: DMPL=0xF9
        else: DMPL=0xE4
        blit(0x83)
def clear(): pass
def ready(): pass
def start(): last=TM0D; sc=0
def flip():
    # show what was drawn, draw into the other one
    LCDC=LCDC^64; DMVP=DMVP^2
def wait(n):
    while 1:
        tk=TM0D-last
        if tk>=n: break
    last=last+tk; sc=sc+tk
    if sc>=HZT:
        sc=sc-HZT
        if count<low: low=count
        count=0
def quiet(): SGC=0
def tone(tv):
    if tv>=NOISE: SG2TH=(tv-NOISE)<<1; SG2TL=200; SG2L=9; SG0L=0; SG1L=0; SGC=0x87; return
    SG2L=0; SG0TH=PERH[tv]; SG0TL=PERL[tv]; SG0L=9
    if beat&31<8: tw=tv; SG1TH=(PERH[tw]<<1)|(PERL[tw]>>7); SG1TL=PERL[tw]<<1; SG1L=6
    SGC=0x83
def ray():
    asm("""mov r6,#DEEP
        @l:
        mov r4,[gh_]
        addw [gh_],[dh_]
        addw [ih_],[eh_]
        mov r0,[ih_]
        and r0,#$F0
        mov r3,[gh_]
        swap r3
        and r3,#15
        or r3,r0
        cmp r2,[MAZE+rr2]
        jnz @h
ROBS        @n:
        dbnz r6,@l
        br @h
SEEN        @h:
        and r4,#$F0
        mov [o_],r4
        mov r0,#DEEP
        sub r0,r6
        mov [n_],r0""")
'''.replace("SEEN","".join(f'''        @r{k}:
        cmp [seen_+{k}],#255
        jnz @n
        mov r0,#DEEP
        sub r0,r6
        mov [seen_+{k}],r0
        mov [at_c_+{k}],[c_]
        br @n
''' for k in range(NB))).replace("ROBS","".join(f"        cmp r3,[rob_+{k}]\n        jz @r{k}\n" for k in range(NB))).replace("SEE",str(32+SEE))
src=LOGIC
def change(a,b,n=1):
    global src
    assert src.count(a)==n,(a,src.count(a)); src=src.replace(a,b)
change("ROBOT[z>>4]","ROBOT[z>>2]")
change("&127,CLY","&255,CLY"); change("mid[d]=rh;","mid[d]=rh; mil[d]=rl;"); change("P_fan)","P_fan+((step>>2)+i&3))"); change("P_man1 if (step+i)&2 else P_man0","P_man0+((step>>1)+i&3)")
change("shx=CX+SIN[(step<<1)+64&255]","shx=CX+(SIN[(step<<1)+64&255]<<3)"); change("spr(shx,shy,P_ship)","spr(shx,shy,P_ship+BANKED[(step>>4)&7])")
change("x=(at_c[k]<<2)+34; y=MID+32+mulh(TALL[z],240)","x=(at_c[k]<<1)+33; y=MID+32+TALL[z<<2]"); change("if z>8: spr","if z>4: spr")
change("spin=244","spin=252"); change("look-=4","look-=2"); change("look+=4","look+=2")
change("for n in down(WALK): add2(px,pxl,dh,dl); add2(py,pyl,eh,el)","if step&1: add2(px,pxl,dh,dl); add2(py,pyl,eh,el)");
change("; how[c]=((gh&240)!=o); add(n)","""
        if (gh&240)!=o: how[c]=NWALL; txu[c]=(ih&14)<<1
        else: how[c]=0; txu[c]=(gh&14)<<1
        add(n)""")
change("    for step in range(STEPS[part]):\n","    step=255; left=LEFT[part]; lap=LAPS[part]\n    while 1:\n        step+=1\n"); change("add(score); name(); frame()\n","add(score); name(); frame()\n        left-=1\n        if left==0:\n            if lap==0: break\n            lap-=1\n")
change("if bar==BARN[part]: bar=0; gone+=1","if bar==BARN[part]:\n            bar=0\n            if gone<10: gone+=1")
change("wait(PAUSE)","for k in down(4): wait(150)")
change("TITLE;","cover(B_PAGE);"); change("RESULT; ",RES+"\n    "); 
arrays=dict(rob=NB,seen=NB,at_c=NB,tx=NT,uz=NU,boom=NU,cz=NC,lane=NC,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,mil=G,hh=NR,how=NR,txu=NR,hit=NB,hx_=NB,lowest=4)
names=set(C)|set(tab)|set(FN)|set(IO)
pairs=["gh","gl","ih","il","dh","dl","eh","el"]
def build(zp):
    m=Mini(sm8521.Cpu(zp)); m.consts(**C)
    for k,v in tab.items(): m.table(k,v)
    m.arr={k+"_":n for k,n in arrays.items()}
    for k in list(arrays): m.names.add(k+"_")
    for k in IO: m.names.add(k)
    m.code(logic(src+DRAW,names)); return m
def places(m):
    text=m.text(); import re; from collections import Counter
    n=Counter(re.findall(r"\[(\w+)\]",text)); v=[k for k,_ in m.vars]; fast=[k+"_" for k in pairs]; rest=sorted((k for k in v if k not in fast),key=lambda k:-n[k])
    P={}; a=0x80
    for k in fast: P[k]=a; a+=1
    for k in ("rob_","seen_","at_c_"): P[k]=a; a+=arrays[k[:-1]]
    for k in rest:
        if a<0x100: P[k]=a; a+=1
        else:
            if a==0x100: b=0x100
            P[k]=b; b+=1; a=0x101
    b=b if a>0x100 else 0x100
    for k,l in m.arr.items():
        if k not in P: P[k]=b; b+=l
    assert b<=0x380,hex(b); return P,b
m=build(set(IO)); PL,top=places(m); m=build(set(IO)|{k for k,v in PL.items() if v<256}); PL,top=places(m)
equ="".join(f"{k} = {v}\n" for k,v in {**IO,**PL}.items())+"".join(f"{k} = {int(v)&255}\n" for k,v in C.items())
data="".join(f"{k}: db "+",".join(str(x&255) for x in v)+"\n" for k,v in m.tab.items())
A=equ+f"""
    org $4000
    db 0,$20,$40,$20,1 ; the head of a cartridge: bank and place of the start
    db 'T','i','g','e','r','D','M','G','C' ; by this the console knows a cartridge
    db 0,0,0,'B','E','N','C','H','M','A','R','K',0,0,$A5,0,0,0
    org $4020
    cmp r2,#0 ; other messages of the console: nothing to do
    jz begin
    ret
begin: di
    db $2E,0 ; the first set of registers
    mov [$19],#$40
    movw [$1C],#$0400
    clr [$10]
    clr [$11]
    mov [MMU3],#$21
    mov [MMU4],#$22
    mov r2,#0
    mov r0,#0
    mov r3,#$80
@a: mov [rr2],r0
    inc r3
    jnz @a
    movw rr6,#$0100
@b: mov [rr6+],r0
    cmpw [$6],#$0380
    jnz @b
    mov r3,#0
@c: mov r0,[WAVE+rr2]
    mov [$60+rr2],r0
    inc r3
    cmp r3,#32
    jnz @c
    mov [$40],#0
    clr [TM0D]
    mov [TM0C],#$86 ; 150 counts a second
    clr [DMVP]
    bbs [LCDC],#6,@d
    mov [DMVP],#2
@d: jmp main_
{m.text()}
CODE_END:
    org $6000
WAVE: db $11,$33,$55,$77,$77,$55,$33,$11,$FF,$DD,$BB,$99,$99,$BB,$DD,$FF
    db $44,$44,$44,$44,$44,$44,$44,$44,$CC,$CC,$CC,$CC,$CC,$CC,$CC,$CC
{data}
"""
out,sym=assemble(A,sm8521.enc)
if "SYM" in os.environ: open(os.environ["SYM"],"w").write(A+"\n"+"\n".join(f"{v:04x} {k}" for k,v in sorted(sym.items(),key=lambda t:t[1])))
end=max(out)+1; assert sym["CODE_END"]<=0x6000 and end<=0x8000,(hex(sym["CODE_END"]),hex(end))
rom=bytearray(b"\xff"*0x80000); rom[0x40000:0x44000]=image(out,0x4000,0x8000)
for i,b in enumerate(banks):
    q=b.reshape(256,64,4); d=(q[...,0]<<6|q[...,1]<<4|q[...,2]<<2|q[...,3]).astype("uint8").tobytes(); o=place[i]*0x4000%0x80000; rom[o:o+0x4000]=d
rom[0x40000+0x5673]=(0x5A-rom[0x40000+0x08A7]-rom[0x40000+0x6B41])&255 # three places that the console adds up
open(sys.argv[1],"wb").write(rom)
# the start program: takes the place of the console's own one, starts the cartridge and nothing else
B="""
    org $1000
    dw stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop
    org $1020
    di
    db $2E,0
    mov [$19],#$40
    movw [$1C],#$0400
    clr [$10]
    clr [$11]
    mov [$31],#$07
    mov [$32],#$27
    mov [$30],#$B0
    mov [$17],#$40
    mov [$26],#$20
    mov r2,#0
    jmp $4020
stop: iret
""".replace("iret","db $F9")
bo,_=assemble(B,sm8521.enc); z=zipfile.ZipFile(sys.argv[2],"w",zipfile.ZIP_DEFLATED)
for n,d in (("internal.bin",image(bo,0x1000,0x2000)),("external.bin",b"\xff"*0x40000)): z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),d,zipfile.ZIP_DEFLATED)
z.close(); print("code",hex(sym["CODE_END"]),"tables",hex(end),"memory",hex(top),"pictures",len(banks))
