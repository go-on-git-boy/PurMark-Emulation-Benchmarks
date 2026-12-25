# gen2.py : the second half of gen.py: things in front, title, result page, tables
AT={}
def rot(im,a): return im.rotate(-a,Image.NEAREST,fillcolor=255)
def spr(P,pal,deg=0): 
    if deg: P.im=rot(P.im,deg)
    s=P.small(); return pick(s,pal,None,edge=.45)
def sheet(name,l):
    d=b""
    for n,a in l: AT[n]=len(d)//16; d+=tall(a)
    print("   ",name,len(d)//16,"of 256",file=sys.stderr); assert len(d)<=4096; bank(name,d+bytes(4096-len(d))); LOOK[name]=l
CAT3=(0x0F,0x27,0x37)
def flyer(w,s,deg,wh=1): P=Pic(w,w); head(P,w/2,w/2+s*.12,s,mouth=.5,simple=1,whisk=wh,stripes=s>9); return spr(P,CAT3,deg)
def dot(r,w=8,y=8): P=Pic(w,16); P.poly([(w/2+r*(1 if i&1 else .45)*math.cos(i*math.pi/4),y+r*(1 if i&1 else .45)*math.sin(i*math.pi/4)) for i in range(8)],0x28); P.oval(w/2,y,r*.35,r*.35,0x30); return spr(P,(0x0F,0x28,0x30))
SPARKS=[("SPARK0",dot(4)),("SPARK1",dot(3.1)),("SPARK2",dot(2.0)),("SPARK3",dot(1.2))]
def bar(n): a=np.zeros((16,8),np.uint8); a[4:9]=1; a[5:8,:n]=3; a[7,:n]=2; return a
SPARKS+=[(f"BAR{n}",bar(n)) for n in range(9)] # how far the scene is: eight points in each piece
sheet("t_flight",[(f"HERO{k}",flyer(32,13,(k-2)*14)) for k in range(5)]+[(f"FLY{k}",flyer(16,7,k*22.5-45,0)) for k in range(8)]+[(f"MID{k}",flyer(24,9.5,(k-1)*20)[:, :] if 0 else np.vstack([np.zeros((8,24),np.uint8),flyer(24,9.8,(k-1)*20)])) for k in range(3)]+[("F_"+n,a) for n,a in SPARKS])
def small(P,n,w,h,pal): # n large, standing on the middle of the lower edge of a box
    im=P.im.resize((n*SS,n*SS),Image.NEAREST); o=Image.new("L",(w*SS,h*SS),255); o.paste(im,((w-n)//2*SS,(h-n)*SS)); Q=Pic(w,h); Q.im=o; return spr(Q,pal)
def sized(n,P,pal): return [(n+str(k),small(P,k,w,h,pal)) for k,w,h in ((32,32,32),(24,24,32),(16,16,16),(12,16,16),(8,8,16),(5,8,16))]
B1=0x12 # every car has its own colour, this is only the place of it
def car(P,cx,y,s): # from behind; y: the ground; s: half its width
    X=lambda x:cx+x*s; Y=lambda v:y-v*s
    P.box(X(-.92),Y(.34),X(-.52),Y(0),INK); P.box(X(.52),Y(.34),X(.92),Y(0),INK); P.poly([(X(-.80),Y(.6)),(X(-.62),Y(1.18)),(X(.62),Y(1.18)),(X(.80),Y(.6))],INK); P.poly([(X(-.70),Y(.66)),(X(-.56),Y(1.10)),(X(.56),Y(1.10)),(X(.70),Y(.66))],B1); P.poly([(X(-.56),Y(.70)),(X(-.46),Y(1.02)),(X(.46),Y(1.02)),(X(.56),Y(.70))],INK)
    P.box(X(-1.0),Y(.74),X(1.0),Y(.16),INK); P.box(X(-.93),Y(.67),X(.93),Y(.24),B1); P.box(X(-.86),Y(.58),X(-.50),Y(.40),0x30); P.box(X(.50),Y(.58),X(.86),Y(.40),0x30); P.box(X(-.26),Y(.50),X(.26),Y(.34),0x30)
CAR=Pic(32,32); car(CAR,16,32,13); car(CAR,15,18.5,8.4); car(CAR,17,9.8,5)
CP=(0x0F,B1,0x30)
TO=Pic(32,32); TO.poly([(5,32),(4,14),(7,4),(12,2),(16,6),(20,2),(25,4),(28,14),(27,32)],0x15); TO.poly([(7,32),(6,14),(9,6),(12,4),(16,8.5),(20,4),(23,6),(26,14),(25,32)],0x37); TO.poly([(8,30),(8,14),(10,8),(13,8),(12,30)],0x30)
def one(w,h,s,x=None): P=Pic(w,h); car(P,x or w/2,h,s); return spr(P,CP)
sheet("t_race",sized("CAR",CAR,CP)+sized("TOOTH",TO,(0x15,0x37,0x30))+[("ME0",one(32,32,15)),("ME1",one(24,16,9.5)),("ME2",one(16,16,6)),("ME3",one(8,16,3.8))]+[("R_"+n,a) for n,a in SPARKS])
def laugh(k): # a mouth that walks
    P=Pic(32,32); s=math.sin(k*math.pi/2); c=math.cos(k*math.pi/2); y=abs(s)*1.5
    for e in (-1,1): x=16+e*4; f=x+e*s*5; g=30-max(0,e*c)*3; P.line([(x,17-y),(f+1,24-y/2),(f,g)],2.6,0x25); P.line([(f-3,g+.6),(f,g+.6)],2.6,0x25)
    o=(.5,1,.7,1)[k]; P.oval(16,10-y,14.5,6+3.4*o,0x15); P.oval(16,9.6-y,12.6,4.8+3.4*o,0x25); P.oval(16,10-y,10.6,2.4+3.4*o,0x0F); P.box(9,10-y-1.6-2.4*o,23,10-y-.2-1.2*o,0x30); return spr(P,(0x0F,0x25,0x30)) if 0 else pick(P.small(),(0x15,0x25,0x30),0x0F)*((P.small()!=255).sum(2)>28)
def puff(r,w,h=16):
    P=Pic(w,h); q=random.Random(int(r*7)); cx,cy=w/2,h/2
    for c,d in ((0x19,1.),(0x29,.80)):
        for i in range(6): a=i*math.pi/3+.4; P.oval(cx+math.cos(a)*r*.5,cy+math.sin(a)*r*.45,r*.5*d+(0 if d<1 else .4),r*.5*d+(0 if d<1 else .4),c)
        P.oval(cx,cy,r*.6*d,r*.6*d,c)
    P.oval(cx-r*.3,cy-r*.35,r*.25,r*.18,0x38); return spr(P,(0x19,0x29,0x38))
def note(k): P=Pic(8,16); P.oval(3,12,2.4,1.9,0x28); P.line([(5,12),(5,4)],1.1,0x28); P.line([(5,4),(7,6+k)],1.4,0x28); return spr(P,(0x0F,0x28,0x30))
sheet("t_crowd",[(f"LAUGH{k}",laugh(k)) for k in range(4)]+[("PUFF0",puff(7.4,16)),("PUFF1",puff(5.6,16)),("PUFF2",puff(3.6,8)),("PUFF3",puff(2.2,8)),("NOTE0",note(0)),("NOTE1",note(2))]+[("C_"+n,a) for n,a in SPARKS])
def kitten(): # it holds on to its string
    P=Pic(32,32); 
    for w,c in ((5.4,INK),(3.6,0x27)):
        for e in (-1,1): P.line([(16+e*6,20),(16+e*3,3)],w,c); P.line([(16+e*4,26),(16+e*6,30.5)],w,c)
        P.line([(16,18),(16,26)],w*2.2,c); P.line([(20,27),(27,28),(28,22)],w*.7,c)
    head(P,16,14.5,8.6,simple=1,whisk=0,stripes=0,mouth=.5); P.oval(16,25,3,3.4,0x37); return P
def grave(): P=Pic(16,32); P.box(3,8,13,32,INK); P.oval(8,9,5.5,6,INK); P.box(4,9,12,32,0x10); P.oval(8,9.5,4.4,4.8,0x10); P.box(7,8,9,18,0x30); P.box(5,11,11,13,0x30); return P
sheet("t_battle",sized("KIT",kitten(),CAT3)+[("NOTE2",note(0)),("NOTE3",note(2))]+[(n+"B",a) for n,a in SPARKS])
# ---- title page: 256 by 240. The name, the cat, four sets of colours; each square of 16 takes the one that fits best
T0=0x0F; TP=[(0x28,0x27,0x17),(0x07,0x27,0x37),(0x30,0x04,0x00),(0x28,0x07,0x27)]
def paint(P,pals,bg):
    s=P.small(); H,W=s.shape[:2]; s=np.where(s==255,bg,s); o=np.zeros((H,W),np.uint8); A=np.zeros((H//16,W//16),int); E=np.zeros((len(pals),256)); 
    for k,p in enumerate(pals):
        for c in np.unique(s): E[k,c]=min((((RGB[c]-RGB[q])**2)*[3,5,2]).sum() for q in list(p)+[bg])
    for y in range(0,H//16*16,16):
        for x in range(0,W,16):
            b=s[y:y+16,x:x+16]; k=int(np.argmin([E[k][b].sum()*(1+.01*k) for k in range(len(pals))])); A[y//16,x//16]=k; o[y:y+16,x:x+16]=pick(b,pals[k],bg)
    return o,A
import logo
lg=np.asarray(logo.picture(56).convert("RGBA")).astype(int); lo=np.zeros((64,256),np.uint8); 
for y in range(56):
    for x in range(224):
        p=lg[y,x]
        if p[3]<128 or p[:3].sum()<140: continue
        lo[y+8,x+16]=3 if p[2]>110 and p[1]<140 else (1 if y<27 else (2 if y<36 or (y<44 and (x+y)&1) else 2))
lo[31:33]=np.where(lo[31:33]>0,3,0) if 0 else lo[31:33]
T,ix,U=few(cells(lo),192); bank("logo",T); arr("logo_m","u8",[64+i for i in ix],"O4")
P=Pic(256,128); HX,HY,HS=128,70,48; head(P,HX,HY,HS,tape=1,out=0x07,eye=0x37,iris=0x37,wd=0x04,wl=0x30); 
im=np.asarray(P.im).copy(); im[im==0x35]=0x37; P.im=Image.fromarray(im); P.d=ImageDraw.Draw(P.im)
eb=[]
for e in (-1,1): x,y=HX+e*.43*HS,HY-.12*HS; eb.append((x,y))
im=np.asarray(P.im).copy(); yy,xx=np.mgrid[0:128*SS,0:256*SS]; 
for x,y in eb: k=(((xx/SS-x)/(.27*HS))**2+((yy/SS-y)/(.235*HS))**2<1)&(yy/SS>y+.6)&(im==0x0F); im[k]=0x37
k=((abs(xx/SS-HX)<11)&(yy/SS>HY+.06*HS)&(yy/SS<HY+.30*HS)&(im==0x25)); im[k]=0x07; im[im==0x25]=0x07
P.im=Image.fromarray(im); a,A=paint(P,TP[1:],T0); A+=1
T,ix,U=few(cells(a),256); bank("cat",T+bytes(4096-len(T))); arr("cat_m","u8",ix,"O4")
AA=np.zeros((16,16),int); AA[4]=2; AA[5:13]=A; AA[14]=2; arr("title_a","u8",[int(AA[y,x]|AA[y,x+1]<<2|AA[y+1,x]<<4|AA[y+1,x+1]<<6) for y in range(0,16,2) for x in range(0,16,2)],"O4")
def iris(e): # what moves in the eye; its top is cut off by the lid
    P=Pic(24,16); P.oval(12,1,8.6,10,0x1B); P.oval(12,1,4.4,6.6,0x0F); P.oval(14.6,2.6,1.7,1.7,0x30); return spr(P,(0x0F,0x1B,0x30))
nose=Pic(16,16); nose.poly([(1,3),(15,3),(10,12),(6,12)],0x25); nose.oval(8,4,7,3.4,0x25); nose.oval(5,3,2,1.2,0x35)
ear=Pic(24,32); s=HS; ear.poly([(24*.0+1,30),(3.5,3),(22,22)],0x25); ear.poly([(3,28),(4.5,8),(9,14)],0x15)
sheet("t_title",[("IRIS",iris(0)),("NOSE",spr(nose,(0x15,0x25,0x35))),("EARL",spr(ear,(0x15,0x25,0x35))),("EARR",spr(ear,(0x15,0x25,0x35))[:,::-1])])
OUT_.append(f"#define EYE_L {round(eb[0][0])}\n#define EYE_R {round(eb[1][0])}\n#define EYE_Y {64+round(eb[0][1])}\n#define NOSE_Y {64+round(HY+.14*HS)}")
LOOK["title"]=(lo,a,A,TP,T0)
# ---- result page: inside the mouth
FR=np.zeros((240,256),np.uint8)
for y in range(240):
    for x in range(256):
        e=min(x,255-x,y-8 if y>=8 else 0,231-y if y<232 else 0); e=max(e,0)
        if e<16: FR[y,x]=1 if e<9 and (x*3+y*5+(x*y>>5))%7 else 2
def tooth(a,n,l): # n points wide, l long, pointing down
    return [[(3 if abs(x-n/2+.5)<(n/2-1)*(1-(y/l)**3)**.5 else 0) for x in range(n)] for y in range(l)]
TT_=tooth(0,16,11); TS_=tooth(0,16,9)
for i in range(0,256,16):
    for y in range(9):
        for x in range(16):
            if TS_[y][x]:
                if 16<=i<240: FR[8+5+y,i+x]=3; FR[231-5-y,i+x]=3
for i in range(24,216,16):
    for y in range(11):
        for x in range(16):
            if TT_[y][x]: FR[i+x,5+y]=3; FR[i+x,250-y]=3
T,ix,U=few(cells(FR),64); bank("mouth",T); arr("mouth_m","u8",[192+i if i else 0 for i in ix],"O4"); LOOK["mouth"]=(FR,)
AA=np.zeros((16,16),int); AA[2]=2; AA[9:11]=1; AA[11:]=3; AA[:2]=3; AA[:,0]=3; AA[:,15]=3 # colours of the squares: 0 text, 1 gold, 2 purple, 3 the mouth
arr("result_a","u8",[int(AA[y,x]|AA[y,x+1]<<2|AA[y+1,x]<<4|AA[y+1,x+1]<<6) for y in range(0,16,2) for x in range(0,16,2)],"O4")
for n,v in AT.items(): OUT_.append(f"#define {n} {v}")
# ---- tables
s_=lambda a,n,k: round(k*math.sin(a*2*math.pi/n))
arr("sine","s8",[s_(a,256,127) for a in range(320)])
FAR=5000; b=6
arr("deep_","u8",[min(255,round(FAR/(i*4+b)/2)) for i in range(88)],"O1") # how far each line of the road is, in steps of 2
ROW=[max(0,min(87,round((FAR/max(z*4,1)-b)/4))) for z in range(256)]; WIDE=[min(255,round(1.30*(max(0,min(87,(FAR/max(z*4,1)-b)/4))+3))) for z in range(256)]
# where the road goes: 256 places on a round course; for each one x and page of the 88 lines, 32 places in 8 KB
CUR=lambda s:1.0*math.sin(s*2*math.pi/256)+.9*math.sin(s*2*math.pi*2/256+1.1)+.8*math.sin(s*2*math.pi*3/256+2.6)
zz=[FAR/(i*4+b)/14 for i in range(88)]; RB=b""; big=0; RO=[]
for s in range(256):
    X=[]; 
    for zv in zz: n=24; X.append(sum((zv-zv*(j+.5)/n)*CUR(s+zv*(j+.5)/n) for j in range(n))*zv/n/zv)
    RO.append(X)
big=max(abs(v) for X in RO for v in X); RO=[[v*150/big for v in X] for X in RO]
for s in range(256):
    v=[int(round(128-RO[s][i])) for i in range(88)]; e=bytes(x&255 for x in v)+bytes((144+i>>6)|((x>>8&1)<<2) for i,x in enumerate(v)); RB+=e+bytes(256-len(e))
open("road.bin","wb").write(RB)
hd=[0.]; [hd.append(hd[-1]+CUR(s)) for s in range(256)]; hd=[h-hd[256]*i/256 for i,h in enumerate(hd)][:256]; mh=(max(hd)+min(hd))/2; hs=max(hd)-mh
arr("sky_x","u8",[round(128+100*(h-mh)/hs) for h in hd],"O1")
arr("stripe","u8",[BANK["road"]+(i>>3)+(11 if (min(255,round(FAR/(i*4+b)/2))*2//2+q)&8 else 0) for q in range(16) for i in range(88)],"O1")
arr("fret","u8",[BANK["neck"]+(i>>3)+(11 if (min(255,round(FAR/(i*4+b)/2))+q)%16<2 else 0) for q in range(16) for i in range(88)],"O3")
# strings that swing: two waves of 32 steps each, larger near to us
WV=bytes(int(round(128+(1+13*(i/88)**1.4)*math.sin(2*math.pi*(p/32+i/50)))) for p in range(32) for i in range(88))+bytes(int(round((.6+6*(i/88)**1.2)*math.sin(2*math.pi*(p/32-i/17))))&255 for p in range(32) for i in range(88))
open("wave.bin","wb").write(WV+bytes(8192-len(WV)))
arr("ripple","u8",[int(round(24+a*.4*math.sin(2*math.pi*i/32))) for a in range(8) for i in range(120)],"O2") # what a fart does to the audience
import re as _r; j=open("jokes.h").read(); J=[int(v) for v in _r.search(r"MOUTH\[300\]=\{([\d,]+)\}",j).group(1).split(",")]; arr("mouth_","u8",J,"O2")
exec(open("snd2.py").read())
SQ=[i*i//4 for i in range(512)]; o=[]
def z(n,v,k): o.append(f"{n}: .byte "+",".join(str(x>>k&255) for x in v))
z("square_l",SQ,0); z("square_h",SQ,8); SD=[(i-255)**2//4 for i in range(511)]+[0]; z("squad_l",SD,0); z("squad_h",SD,8); z("row_",ROW,0); z("wide_",WIDE,0); z("size_",[0 if w>92 else 1 if w>66 else 2 if w>44 else 3 if w>32 else 4 if w>18 else 5 for w in WIDE],0) # a product of two bytes is the difference of two squares
z("idy",[(y&0xF8)<<2&255 for y in range(256)],0); z("page",[y>>6 for y in range(256)],0)
open("notes.s","w").write("\n".join([".p2align 8"]+o+SN)+"\n")
import pickle; pickle.dump((LOOK,BANK,AT),open('/tmp/look.p','wb'))
assert len(CHR)<=256; print(len(CHR),"KB",file=sys.stderr); CHR+=[bytes(1024)]*(256-len(CHR)); open("chr.bin","wb").write(b"".join(CHR)); open("assets.h","w").write("\n".join(OUT_)+"\n")
