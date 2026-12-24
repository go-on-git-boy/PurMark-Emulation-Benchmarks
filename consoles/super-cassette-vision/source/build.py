# build.py OUT.bin [EXPECT] : the whole game for the Super Cassette Vision. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, u7801.py) are here
import sys,math,os
import u7801
from mini import Mini
from asm import assemble
from common import *
from logic import LOGIC
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
ONLY=os.environ.get("ONLY","")
PACE=eval(os.environ.get("PACE","[3,5,3,5]")); STEPS=[630//p for p in PACE]
FN,CN,FL,NC,NR,NT,NFL=36,54,4,6,5,14,20
# ---- pictures: layers of one colour. 16 by 16 points are one picture of the chip, 32 by 32 are four (n, n+1 below, n+8 right, n+9)
TILES=[None]*80
def tile(rows): # 16 numbers of 16 bits: rows in pairs, four points in each half byte
    o=[]
    for y in range(0,16,2):
        for s in (12,8): pass
        a,b=rows[y],rows[y+1]; o+=[(a>>12&15)<<4|b>>12&15,(a>>8&15)<<4|b>>8&15,(a>>4&15)<<4|b>>4&15,(a&15)<<4|b&15]
    return o
def new(rows):
    k=next(i for i in range(79,-1,-1) if TILES[i] is None); TILES[k]=tile(rows); return k
def pic(art,on,w,h=0): # w points wide, standing on the lower edge, in the middle of 16 or 32
    h=h or w; b=16 if w<=16 else 32; a=scale(art,w,h); g=["."*b]*(b-h)+["."*((b-w)//2)+r+"."*(b-w-(b-w)//2) for r in a]; f=lambda y,x:[sum(1<<(15-i) for i in range(16) if g[y+j][x+i] in on) for j in range(16)]
    if b==16: return new(f(0,0))
    k=next(i for i in range(0,71) if not i&9 and all(TILES[i+d] is None for d in(0,1,8,9)))
    for d,y,x in((0,0,0),(1,16,0),(8,0,16),(9,16,16)): TILES[k+d]=tile(f(y,x))
    return k
P={}
def layers(n,art,sizes,*sets):
    for i,on in enumerate(sets): P[n+"abc"[i]]=[pic(art,on,w) for w in sizes]
JET=["#..............#","##............##","###....##....###","####...##...####",".#####.##.#####.","..############..","...##########...","....########....",".....######.....","......####......","......#yy#......",".......yy.......",".......yy.......","................","................","................"]
SHIP=[".......##.......",".......##.......","......####......","......####......",".....######.....",".....##ww##.....",".....##ww##.....","....###ww###....","...##########...","..############..",".######..######.","####........####","##....yyyy....##","......yyyy......",".......yy.......","................"]
CRY=[".......##.......","......####......",".....######.....","....########....","....########....",".....######.....","......####......",".......##.......","................"]*1+["................"]*7
layers("CAR",CAR,(28,16,8),"#cwy","kk","yyw"); layers("TREE",TREE,(28,16,8),"#","w"); layers("ROB",ROBOT,(28,16,8),"#","ry"); layers("UFO",UFO,(8,16),"#",); P["UFOb"]=[pic(["................"]*7+["..####.##.####..","................",".#.##.####.##.#."]+["................"]*6,"#",w) for w in(8,16)]
layers("JET",JET,(8,16),"#","y"); layers("SHIP",SHIP,(28,),"#","w","y"); 
MA=[[r.ljust(8,".") for r in m] for m in MAN]; big=lambda m:["".join(c*2 for c in r) for r in m for _ in (0,1)]
P["MAN"]=[pic(big(m),"X",16) for m in (MA[0],MA[2])]; P["EYE"]=[pic(["................"]*2+[".....ww.ww......",".....w#.w#......"]+["................"]*4+["....######......"]*3+["................"]*5,"w#",16)]
P["CRY"]=[pic(CRY,"#",16)]; P["DOT"]=[new([0]*6+[0x0C00,0x0C00]+[0]*8)]; P["BLK"]=[new([0xFF00]*8+[0]*8)]; P["LINE"]=[new([0x3C00]*8+[0]*8)]; P["BOOM"]=[pic(["..#...#....#..#.","...#..#..#..#...","#...#.##.#.#..#.",".##..####..#.#..","...########.....","..##########..#.","#.###########.#.",".############...","..############..",".############.##","#..#########....",".#..#######..#..","...#.####..#..#.","..#..#..#...#...",".#...#...#....#.","................"],"#",16)]
print("pictures used",80-TILES.count(None))
# ---- letters: 8 by 8, rows in pairs: left and right half
LT=" 0123456789ABCDEFGHIKLMNOPRSTUVWXY.=%:"; FO=[[0]*0+[v<<2 for v in glyph(c)]+[0] for c in LT]
FA=[[(f[2*k]>>4)<<4|f[2*k+1]>>4 for k in range(4)] for f in FO]; FB=[[(f[2*k]&15)<<4|f[2*k+1]&15 for k in range(4)] for f in FO]
STR=["SUPER CASSETTE","VISION BENCHMARK","FOUR SCENES, EACH".replace(",",""),"10 SECONDS. IT PLAYS","BY ITSELF.  VERSION 1","FLIGHT","RACE","CROWD","BATTLE","SCENE       FPS","42.0 SECONDS = 100%","FULL SPEED "+" ".join("%d"%(60//p) for p in PACE),"CHECK","AS IT SHOULD BE","NOT AS IN THIS ONE","SCV BENCHMARK VERSION 1"]
SRC=LOGIC+'''
def mul(u,v):
    sg=u^v
    if neg(u): u=-u
    if neg(v): v=-v
    a=mulh(u,v)<<1
    if neg(sg): return -a
    return a
def letter(ch,co,ly):
    ch=ch<<2
    for k in range(4):
        yy=ly+(k<<1); t=M12[yy>>4]+(co>>1); lo_=(t<<5)|((yy&14)<<1)|((co&1)<<1); hi_=(t>>3)+0x20; t=FA[ch+k]; poke(); lo_=lo_+1; t=FB[ch+k]; poke()
def say(sn,co,ly):
    i=SP_[sn]
    if sn>=SPLIT:
        while 1:
            a=TX2[i]; i+=1
            if a==255: break
            letter(a,co,ly); co+=1
    else:
        while 1:
            a=TX1[i]; i+=1
            if a==255: break
            letter(a,co,ly); co+=1
def page():
    # an empty page: 84 pictures that together hold seven lines of 24 letters
    wipe(); fill(0); begin()
    for g in range(7):
        c=ROWC[g]; y_=48+(g<<4)
        if sc>=4: y_=y_+16
        for k in range(12): spr(32+(k<<4),y_,M12[g]+k,c)
    show()
def wait_(n):
    while n!=0:
        due=tick
        while tick==due: vb()
        n-=1
def hexa(n,co): letter((n>>4)+1,co,84); letter((n&15)+1,co+1,84)
def sky(d):
    # d: which of four pictures lies behind
    begin(); show(); fill(0x11)
    for g in range(1,14): b=BACK[(d<<4)+g]; row_(g,b)
def land():
    for g in range(5):
        a=LP[g]+LSP[g]; LP[g]=a; b=(a>>3)&31; strip(g+9,b,g<<5)
def fly():
    fly_step(); sum(x[nj]); sum(y[nj]); land(); begin()
    for i in down(NFL):
        a=fx[i]-1-(i&1); b=fy[i]+2+((i&1)<<1)
        if b>=210: b=0
        fx[i]=a; fy[i]=b; spr(a,b+22,P_DOT,6)
    for i in down(FN):
        c=0
        if y[i]>=56: c=1
        b=y[i]+22; a=x[i]
        if h[i]&2: spr(a,b,P_BOOM,9)
        elif i&1: spr(a,b,UFOA[c],14); spr(a,b,UFOB[c],12)
        else: spr(a,b,JETA[c],10); spr(a,b,JETB[c],9)
    a=112+asr(SIN8[(step<<1)&255],1); b=170+asr(SIN8[(step*4+64)&255],3); spr4(a,b,P_SHIPA,15); spr4(a,b,P_SHIPB,2); spr4(a,b,P_SHIPC,9)
def race():
    race_step(); sum(bend); sum(x[nj]); begin()
    # the road: 14 rows of 8 points, far to near
    for g in range(14):
        a=bend-128; b=ROADW[g]; m=120+mul(a,BENDT[g]); mid[g]=m; e=(DEPTH[g]+(pos<<1))&32; road(g,m-b,m+b,e)
        c=15
        if e: c=8
        y_=134-16+16+(g<<3)-14; spr(m-b,y_,P_BLK,c); spr(m+b-4,y_,P_BLK,c)
        if e and g>1: spr(m-4,y_,P_LINE,15)
    # who stands where: far ones first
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
        g=ZROW[d]; b=ZSC[d]; c=ZSIZE[d]; y_=122+ZLINE[d]
        if k<NC:
            a=mid[g]+mul((x[k]-128)<<1,b)
            if h[k]&2: continue
            if c==0: a-=12; y_=y_-28; spr4(a,y_,P_CARA0,CARC[k]); spr4(a,y_,P_CARB0,1); spr4(a,y_,P_CARC0,12)
            else: a-=4; y_=y_-14; spr(a,y_,CARA[c],CARC[k]); spr(a,y_,CARB[c],1)
        else:
            m=SIDEW[d]
            if k&1: a=mid[g]+m
            else: a=mid[g]-m
            if a<12 or a>=222: continue
            if c==0:
                a-=12; y_=y_-28
                if a<222: spr4(a,y_,P_TREEA0,7); spr4(a,y_,P_TREEB0,13)
            else: a-=4; y_=y_-14; spr(a,y_,TREEA[c],7); spr(a,y_,TREEB[c],13)
    a=112+asr(bend-128,1); spr4(a,198,P_CARA0,9); spr4(a,198,P_CARB0,1); spr4(a,198,P_CARC0,12)
def crowd():
    crowd_step(); sum(x[nj]); sum(vy[nj]); begin()
    for i in down(NFL-8): spr((fx[i]&127)+((fx[i]>>1)&63)+24,28+(SIN8[((i<<4)+(step<<2))&255]>>5&7),P_CRY,6)
    for i in down(CN):
        b=FLOORY[i&3]-HOPT[h[i]]; a=x[i]+26
        if h[i]!=0: k=P_MAN1
        else: k=MANT[(vy[i]>>2)&1]
        spr(a,b,k,MANC[i&7]); spr(a,b,P_EYE,15)
    # the water at the bottom
    strip(12,(step>>2)&31,0x80); strip(13,(step>>1)&31,0xA0)
def rays():
    # 24 rays, distances in 16ths of a field
    cell0=(qh[0]<<4)|ph[0]; yy=yaw<<3
    for c in down(24):
        a=yy+FAN[c]; dx=DLX[a]; dz=DLX[a+64&255]; cell=cell0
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
        zb[c]=d; d=mulh(d,FLAT[c]); b=TALL[d]; wh[c]=b; wk[c]=k
        a=28+(c<<3); m=WALLC[k]
        if b&7:
            spr(a,134-b,P_BLK,m); spr(a,126+b,P_BLK,m)
def battle():
    battle_step(); sum(pl[0]); sum(ql[0]); sum(ph[1]); begin(); rays(); sum(wh[step&15])
    for g in range(1,NR+1):
        a=seen(g)
        if a==255 or dp>=100: continue
        a=(a<<1)-(a>>2)
        if right: a=124+a
        else: a=124-a
        if a<28 or a>=220: continue
        c=a-28>>3
        if zb[c]<(dp<<1)-4: continue
        d=dp<<1; b=TALL[d]
        if step+(g<<3)&63<10:
            for i in down(6): spr(a+asr(SIN8[(i*43+step*9)&255],3),124+asr(SIN8[(i*85+step*17)&255],3),P_DOT,12)
        if d<24: a-=12; y_=136+(b>>1)-20; spr4(a,y_,P_ROBA0,14); spr4(a,y_,P_ROBB0,8)
        elif d<56: a-=4; y_=122+(b>>1); spr(a,y_,P_ROBA1,14); spr(a,y_,P_ROBB1,8)
        else: a-=4; y_=122+(b>>1); spr(a,y_,P_ROBA2,14)
def scene():
    page(); say(5+sc,0,0); wait_(16); tiles(); sky(sc); nj=0; song=0; gone=0; bar=0
    for i in range(NC+NT): ord[i]=i
    for i in range(NFL): fx[i]=i*13+20; fy[i]=(i*51)&127
    for i in range(5): LP[i]=0
    if sc==0: fly_start()
    elif sc==1: race_start()
    elif sc==2: crowd_start()
    else: battle_start()
    song=1; total_h=0; total_l=0; step=0; more=MORE[sc]; left=LEFT[sc]; last=tick; due=tick
    while 1:
        if sc==0: fly()
        elif sc==1: race()
        elif sc==2: crowd()
        else: battle()
        due+=PAC[sc]
        if neg(due-tick): due=tick
        while tick!=due: vb()
        if sc==3:
            for c in range(24): column(c,wh[c]>>3,wk[c])
        a=tick-last; last=tick; total_l=total_l+a
        if total_l<a: total_h+=1
        show(); step+=1; bar+=1
        if bar==BARN[sc]:
            bar=0
            if gone<24: gone+=1; hi_=0x31; lo_=0xC2+gone; t=0x1C; poke()
        left-=1
        if left==0:
            if more==0: break
            more-=1
    song=0; divide(); D1[sc]=q0; D2[sc]=q1; D3[sc]=q2
def main():
    tick=0; song=0; bang=0; c0=0; c1=0; c2=0; c3=0; nstep=0; beat=0; note=0; old_=0
    sc=4
    for i in range(7): ROWC[i]=15
    ROWC[0]=12; ROWC[1]=12; page(); say(0,5,0); say(1,4,16); say(2,3,40); say(3,2,54); say(4,1,68); wait_(ONLYW)
    for sc in range(ONLYA,4): scene()
    sc=5; ROWC[1]=15; ROWC[5]=6; ROWC[6]=5; page(); say(15,0,0); say(9,0,12)
    for sc in range(4):
        b=24+(sc<<3)+(sc<<1); say(5+sc,0,b); letter(D1[sc]+1,11,b); letter(D2[sc]+1,12,b); letter(POINT,13,b); letter(D3[sc]+1,14,b)
    say(10,0,68); say(12,0,84); hexa(c0,7); hexa(c1,9); hexa(c2,11); hexa(c3,13)
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: say(13,0,96)
    else: say(14,0,96)
    while 1: vb()
'''
SRC=SRC.replace("i*13+20","MUL13[i]").replace("(i*51)&127","MUL51[i]").replace("(step*4+64)&255","((step<<2)+64)&255").replace("i*43+step*9","MUL51[i]+(step<<3)").replace("i*85+step*17","MUL13[i]+(step<<4)")
SRC=SRC.replace("y_=134-16+16+(g<<3)-14;","y_=118+(g<<3);")
FAR_=dict(x=64,y=64,vx=64,vy=64,h=64,way=8,ph=8,qh=8,pl=8,ql=8,LP=5,fx=24,fy=24,mid=14,dist=24,ord=24,zb=24,wh=24,wk=24,D1=4,D2=4,D3=4,ROWC=8)
m=Mini(u7801.Cpu(far=FAR_)); m.array(**FAR_)
m.c.extern=dict(poke=[],wipe=[],fill=["v"],begin=[],show=[],spr=["x","y","t","c"],spr4=["x","y","t","c"],row_=["g","b"],strip=["g","o","t"],road=["g","l","r","e"],column=["c","h","k"],tiles=[],divide=[],vb=[],mulh=["u","v"])
for f,a in m.c.extern.items(): m.var(*[f"{f}_{q}" for q in a])
m.var("tick","t","hi_","lo_","sp0","sp1","bang","note","song","beat","nstep","old_","q0","q1","q2","total_h","total_l","sc","r0","r1","r2","r3","ran")
K=dict(FN=FN,CN=CN,FL=FL,NC=NC,NR=NR,NT=NT,NFL=NFL,XL=20,XH=206,XR=127,YH=122,YR=63,HX=9,HY=8,SLOW=0,CWID=188,MEET=6,STEP=20,ONLYA=int(ONLY or 0),ONLYW=4 if ONLY else 240,POINT=LT.index("."))
for n,v in P.items():
    K["P_"+n]=v[0]
    for i,q in enumerate(v): K[f"P_{n}{i}"]=q
T=m.table
for n in("UFOa","UFOb","JETa","JETb","CARa","CARb","TREEa","TREEb"): T(n.upper(),P[n]); K["P_"+n.upper()]=P[n][0]
for n in list(K):
    if n.startswith("P_"): K[n.upper()]=K[n]
T("MANT",P["MAN"])
m.consts(**K,**{f"E{i}":EXP>>(24-8*i)&255 for i in range(4)})
T("FA",sum(FA,[])); T("FB",sum(FB,[])); T("M12",[12*i for i in range(8)]); S1=[];S2=[];SP=[]
for i,s in enumerate(STR):
    q=[LT.index(c) for c in s]+[255]; b=S1 if len(S1)+len(q)<=250 and not S2 else S2; SP.append(len(b)); b+=q
    if b is S2 and "SPLIT" not in m.const: m.consts(SPLIT=i)
T("TX1",S1); T("TX2",S2 or [255]); T("SP_",SP); m.const.setdefault("SPLIT",99)
T("LANE",[-26,-9,9,26]); T("SIN",[63*math.sin(a*math.pi/16) for a in range(40)]); T("SIN8",[127*math.sin(a*math.pi/128) for a in range(256)])
T("BACK",sum([[0]+r+[0]*(15-len(r)) for r in([0x22,0x22,0x23,0x33,0x36,0x66,0x6F,0x66,0x47,0x77,0x44,0x77,0x44],[0x99,0x9B,0xBB,0xBF,0xCF,0xCC,0x77,0x47,0x77,0x77,0x77,0x77,0x77],[0x00,0x00,0x00,0x07,0x07,0x00,0x07,0x02,0x00,0x07,0x02,0x22,0x62],[0]*7+[0xD]*6)],[]))
T("LSP",[3,5,8,12,16]); R=__import__("random").Random(3)
def strip(cols,n=32): return [cols[0] if R.random()<.55 else cols[1] for _ in range(n)]
LANDT=[]
for g in range(4):
    a=strip((4,7) if g&1 else (7,13)); b=strip((4,7)); LANDT+=[a[i]<<4|b[i] for i in range(32)]
for g in range(2):
    a=strip((2,6)); b=strip((2,3) if g else (2,6)); LANDT+=[a[i]<<4|b[i] for i in range(32)]
LANDT+=[7<<4|4 if i&3 else 0xD4 for i in range(32)]; T("LANDT",LANDT[:224])
f=lambda g:(g+.5)/14
T("ROADW",[round(5+82*f(g)) for g in range(14)]); T("BENDT",[round(127*(1-f(g))**2) for g in range(14)]); Z=lambda g:12/(f(g)+.045); T("DEPTH",[min(255,round(Z(g)*3)) for g in range(14)])
def row(d): # depth 4 to 250: place on the road, 0 far to 1 near
    return max(0,min(1,(26/(d+20))-.09))
rr=[row(d) for d in range(256)]; T("ZROW",[min(13,int(r*14)) for r in rr]); T("ZLINE",[int(r*112)&254 for r in rr]); T("ZSC",[round(100*(.06+.94*r)) for r in rr]); T("ZSIZE",[0 if r>.5 else 1 if r>.16 else 2 for r in rr]); T("SIDEW",[round(12+104*r) for r in rr])
T("TREED",[8+16*i for i in range(NT)]); T("CARC",[8,2,12,10,4,6]); T("MUL13",[(i*13+20)&255 for i in range(24)]); T("MUL51",[(i*51)&127 for i in range(24)])
T("FLOORY",[66,106,146,176]); T("HOPT",[round(28*(1-((i-7.5)/7.5)**2)) if i else 0 for i in range(16)]); T("MANC",[9,10,12,4,9,11,8,5])
fan=[math.atan((c-11.5)/11.5*.66) for c in range(24)]; T("FAN",[round(a*128/math.pi) for a in fan]); T("FLAT",[min(255,round(256*math.cos(a))) for a in fan]); T("DLX",[min(255,round(16/max(1e-6,abs(math.cos(a*math.pi/128))))) for a in range(256)])
T("TALL",[min(94,max(4,2*round(700/max(1,d)))) for d in range(256)]); mz=[int(c) and 1+(x//3+y//3)%3 for y,r in enumerate(MZ) for x,c in enumerate(r)]; T("maze",mz); WC=[9,8,4,7,6,3]; T("WALLC",WC)
CT=[]
for hh in range(12): CT.append([ (0xF0 if 0<(16-2*r)<=hh or 0<=2*r-17<hh else 0)|(0x0F if 0<16-(2*r+1)<=hh or 0<=(2*r+1)-17<hh else 0) for r in range(1,14)]+[0]*3)
CT=[[ (0xF0 if (r*2<17 and 17-r*2<=hh) or (r*2>=17 and r*2-16<=hh) else 0)|(0x0F if (r*2+1<17 and 16-r*2<=hh) or (r*2+1>=17 and r*2-15<=hh) else 0) for r in range(1,14)]+[0]*3 for hh in range(12)]
for k in range(6): T(f"COL{k}",sum([[(q&(WC[k]*17))|(~q&(0 if r<7 else 0x0D if r==7 else 0xDD)&255) for r,q in enumerate(c)] for c in CT],[]))
T("LEFT",[s&255 for s in STEPS]); T("MORE",[s>>8 for s in STEPS]); T("PAC",PACE); T("BARN",[max(1,s//24) for s in STEPS]); T("NUM",sum([[(s*600)&255,(s*600)>>8&255,(s*600)>>16,0] for s in STEPS],[]))
pr=[0 if v is None else v for v in[330,392,494,392,440,392,330,294,330,494,587,494,440,494,392,330]]; T("NOTES",sum([[max(32,min(255,round(1.5e6/32/(q/1)))),0] for q in pr],[]))
m.code(SRC)
S=set(m.tab)|set(FAR_)
A='''
;;; mulh: mulh_u times mulh_v, the upper 8 bits
mulh:	ldaw mulh_u
	mov b,a
	ldaw mulh_v
	mov c,a
	mvi a,0
	clc
MULBITS	ret
;;; vb: has the television begun a new picture? counts it and moves the tune on
vb:	sknitf2
	jmp vb1
	ret
vb1:	inrw tick
	nop
	jmp music
;;; spr: one picture in front: x, y, number, colour
spr:	lhld sp0
	ldaw spr_y
	stax hl+
	ldaw spr_c
	stax hl+
	ldaw spr_x
	stax hl+
	ldaw spr_t
	stax hl+
	shld sp0
	sknitf2
	jmp vb1
	ret
spr4:	lhld sp0
	ldaw spr4_y
	ori a,1
	stax hl+
	ldaw spr4_c
	stax hl+
	ldaw spr4_x
	ori a,1
	stax hl+
	ldaw spr4_t
	stax hl+
	shld sp0
	sknitf2
	jmp vb1
	ret
begin:	lxi hl,LIST
	shld sp0
	ret
;;; show: what is left of the list is empty, then all of it to the chip
show:	lhld sp0
show1:	mov a,h
	eqi a,hi(LIST)+2
	jmp show2
	jmp show3
show2:	mvi a,0
	stax hl+
	stax hl+
	inx hl
	inx hl
	jmp show1
show3:	lxi hl,LIST
	lxi de,0x3200
	mvi c,255
	block
	mvi c,255
	block
	jmp vb
poke:	ldaw hi_
	mov h,a
	ldaw lo_
	mov l,a
	ldaw t
	stax hl
	ret
wipe:	lxi hl,0x2000
	mvi b,10
wipe1:	mvi a,0
wipe2:	stax hl+
	stax hl+
	stax hl+
	stax hl+
	mov a,l
	eqi a,0
	jmp wipe1
	dcr b
	jmp wipe1
	lxi hl,0x3400
	mvi a,0x13
	stax hl+
	mvi a,0
	stax hl+
	stax hl+
	mvi a,0xF0
	stax hl+
	jmp vb
fill:	lxi hl,0x3000
	mvi b,1
fill1:	ldaw fill_v
	stax hl+
	mov a,l
	eqi a,0
	jmp fill1
	dcr b
	jmp fill1
	jmp vb
tiles:	lxi hl,SHAPES
	lxi de,0x2000
	mvi b,9
tiles1:	mvi c,255
	block
	dcr b
	jmp tiles1
	jmp vb
;;; place: hl is where row A, column 3 of the squares begins
place:	mov b,a
	slr a
	slr a
	slr a
	adi a,0x30
	mov h,a
	mov a,b
	sll a
	sll a
	sll a
	sll a
	sll a
	adi a,3
	mov l,a
	ret
row_:	ldaw row__g
	call place
	mvi c,23
	ldaw row__b
row_1:	stax hl+
	dcr c
	jmp row_1
	ret
;;; strip: 24 squares of a pattern of 32, from place strip_o on
strip:	ldaw strip_g
	call place
	lxi de,LANDT
	ldaw strip_t
	add a,e
	mov b,a
	ldaw strip_o
	mov c,a
	mvi a,24
	staw r0
strip1:	mov a,c
	ani a,31
	add a,b
	mov e,a
	ldax de
	stax hl+
	inr c
	nop
	dcrw r0
	eqiw r0,0
	jmp strip1
	jmp vb
;;; road: row g (0 to 13) of 8 points: grass, asphalt from l to r. Two rows share a byte
road:	ldaw road_g
	slr a
	adi a,7
	call place
	mvi a,4
	oniw road_e,32
	mvi a,7
	mov b,a		; grass
	ldaw road_l
	suinb a,20
	mvi a,0
	slr a
	slr a
	slr a
	staw r0
	ldaw road_r
	suinb a,24
	mvi a,0
	slr a
	slr a
	slr a
	staw r1
	oniw road_g,1
	jmp roadhi
	mvi c,0
road1:	ldax hl
	ani a,0xF0
	staw r2
	call road9
	oraw r2
	stax hl+
	inr c
	nop
	eqi c,24
	jmp road1
	jmp vb
road9:	mov a,c		; what colour has square c
	ltaw r0
	jmp road8
	mov a,b
	ret
road8:	gtaw r1
	jmp road7
	mov a,b
	ret
road7:	mvi a,14
	ret
roadhi:	mvi c,0
road2:	ldax hl
	ani a,0x0F
	staw r2
	call road9
	sll a
	sll a
	sll a
	sll a
	oraw r2
	stax hl+
	inr c
	nop
	eqi c,24
	jmp road2
	jmp vb
;;; column: a slice of the maze, 13 squares high; h: height in rows, k: which wall
column:	ldaw column_h
	sll a
	sll a
	sll a
	sll a
	mov e,a
	ldaw column_k
	adi a,hi(COL0)
	mov d,a
	mvi h,0x30
	ldaw column_c
	adi a,0x23
	mov l,a
	mvi c,12
col1:	ldax de+
	stax hl
	mov a,l
	adi a,32
	mov l,a
	mov a,h
	aci a,0
	mov h,a
	dcr c
	jmp col1
	jmp vb
;;; divide: 600 times the steps by the pictures of the television: three figures
divide:	mviw q0,0
	mviw q1,0
	mviw q2,0
	ldaw sc
	sll a
	sll a
	adi a,lo(NUM)
	mov l,a
	mvi h,hi(NUM)
	ldax hl+
	staw r0
	ldax hl+
	staw r1
	ldax hl+
	staw r2
div1:	ldaw r0
	subw total_l
	staw r0
	ldaw r1
	sbbw total_h
	staw r1
	ldaw r2
	sbi a,0
	staw r2
	oni a,128
	jmp div2
	ret
div2:	inrw q2
	nop
	eqiw q2,10
	jmp div1
	mviw q2,0
	inrw q1
	nop
	eqiw q1,10
	jmp div1
	mviw q1,0
	inrw q0
	nop
	jmp div1
;;; music: a step every 9 pictures. The sound chip takes its orders byte after byte
music:	eqiw song,0
	jmp mus1
	eqiw beat,0
	jmp mus0
	ret
mus0:	mviw beat,0
	mvi a,0
	mov 0x3600,a
	ret
mus1:	ldaw h+0
	inrw beat
	nop
	eqiw beat,9
	ret
	mviw beat,1
	inrw nstep
	nop
	ldaw nstep
	ani a,31
	adi a,lo(NOTES)
	mov l,a
	mvi h,hi(NOTES)
	ldax hl
	staw note
	eqiw note,0
	jmp mus2
	jmp mus3
mus2:	mvi a,2
	mov 0x3600,a
	call pause
	mvi a,0xC0
	mov 0x3600,a
	call pause
	ldaw note
	mov 0x3600,a
	call pause
	mvi a,16
	mov 0x3600,a
	ret
; a rest: every second time a drum
mus3:	mvi a,1
	mov 0x3600,a
	call pause
	mvi a,0x20
	mov 0x3600,a
	call pause
	mvi a,3
	mov 0x3600,a
	call pause
	mvi a,9
	mov 0x3600,a
	mviw r3,6
mus4:	call pause
	mvi a,0
	mov 0x3600,a
	dcrw r3
	eqiw r3,0
	jmp mus4
	ret
pause:	mvi a,40
paus1:	dcr a
	jmp paus1
	ret
'''.replace("	ldaw h+0\n","")
A=A.replace("MULBITS","".join(f"\tslr c\n\tskncy\n\tjmp ma{i}\n\trlr a\n\tjmp mb{i}\nma{i}:\tadd a,b\n\trlr a\nmb{i}:\n" for i in range(8)))
D="LIST = 0x2E00\n"; w=0xFF80
FA_=0x2B00
for n,l in m.vars:
    if n in FAR_:
        if (FA_&255)+l>256: FA_=(FA_+255)&~255
        D+=f"{n} = {FA_}\n"; FA_+=l
    else: D+=f"{n} = {w}\n"; w+=l
print("fast memory",w-0xFF80,"of 128, other",hex(FA_)); assert w<=0x10000 and FA_<=0x2E00
by=lambda n,v:f"{n}:"+"".join("\tdb "+",".join(str(int(q)&255) for q in v[i:i+16])+"\n" for i in range(0,len(v),16))
tb="".join(("\talign 256\n" if n in("FA","FB","maze","SIN8","DLX","TALL","ZROW","ZLINE","ZSC","ZSIZE","SIDEW","LANDT","TX1","TX2","BACK") or n.startswith("COL") else f"\troom {len(v)}\n")+by(n,v) for n,v in sorted(m.tab.items(),key=lambda t:(not t[0].startswith("COL"),t[0] if t[0].startswith("COL") else "",-len(t[1]))))
t=D+"""
	org 0x8000
	db 0x48
go:	di
	mvi v,0xFF
	lxi sp,0x2E00
	mvi a,0xFF
	mov mk,a
	mvi a,0x40
	mov mc,a
	mvi a,8
	mov pc,a
	lxi hl,0xFF80
	mvi b,127
	mvi a,0
go1:	stax hl+
	dcr b
	jmp go1
	jmp main
"""+u7801.tidy(m.text())+A+tb+"SHAPES:\n"+"".join(by("sh%d"%i,q or [0]*32) for i,q in enumerate(TILES))+"end0:\n"
open("/tmp/scv.asm","w").write(t); o,S=assemble(t,u7801.enc,big=False)
open("/tmp/scv.sym","w").write("\n".join(f"{v:x} {k}" for k,v in sorted(S.items(),key=lambda t:t[1]) if v>=0x8000 and v<0xFF00))
print("program and pictures",S["end0"]-0x8000,"of 32512"); assert S["end0"]<=0xFF00
import struct,zlib
B=bytes(o.get(a,255)&255 for a in range(0x8000,0x10000)); open(sys.argv[1],"wb").write(B)
# the same for the emulator EmuSCV, which wants to be told what is in an unknown cartridge: one part of 32 KB at 0x8000, the same in all four banks
open(os.path.splitext(sys.argv[1])[0]+".cart","wb").write(b"EmuSCV\x19\x84\x07\x17CART"+struct.pack("<BB6HI",1,1,0xF161,0,0,0,0,0,zlib.crc32(B*4))+B)
