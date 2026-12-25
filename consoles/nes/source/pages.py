# pages.py : title, result page, tables and sound. Part of gen.py
M_=D
# ---- title page: the Dreamcast's own, moved 5 lines up so that the letters below have their room. Four sets of colours; each square of 16 takes the one that fits best
T0=0x0F; TP=[(0x30,0x10,0x00),(0x07,0x17,0x27),(0x28,0x27,0x17),(0x25,0x27,0x17)]
TIT=[((150,85,30),0x27),((120,65,28),0x17),((95,50,25),0x17),((245,170,45),0x28),((215,140,30),0x28),((190,70,80),0x25),((205,120,95),0x25),((150,140,150),0x30),((110,85,110),0x10),((35,110,80),0x1B),((20,5,12),0x0F),((60,20,40),0x0F),((0,0,0),0x0F)]
def page_(L): # the night behind the cat is black here
    m=L[...,:3].astype(int); o=near(m,TIT); g=m[:,:1]; o[abs(m-g).max(2)<7]=0x0F; return o
tc=page_(D["title"]); tl=near(np.asarray(D["titlet"])[...,:3],[((255,200,60),0x28),((255,150,40),0x27),((230,110,40),0x27),((240,130,160),0x25),((0,0,0),0x0F),((60,20,45),0x0F)])
im=np.full((240,256),0x0F,np.uint8); im[8:40]=tl[4:36]; c=tc[69:205].copy(); q=(c!=0x0F); n4=sum(np.roll(q,d,a) for d,a in ((1,0),(-1,0),(1,1),(-1,1))); im[64:200]=tidy(c)
FX=-np.ones((15,16),int); FX[6]=2; FX[:4]=2; FX[3:4]=0; FX[12]=1; FX[12,:4]=FX[12,12:]=0; FX[13]=3; FX[14]=0
MY=[[(int(FX[y,x]),) if FX[y,x]>=0 else ((1,2,3) if (np.isin(im[y*16:y*16+16,x*16:x*16+16],(0x27,0x17))).sum()>12 else range(4)) for x in range(16)] for y in range(15)]; o_,A=flat(im,T0,TP,sets([im],T0,TP,MY)); lo,a=o_[8:40],o_[64:200]
T,ix,U=few(cells(o_[:40]),64); bank("logo",T); arr("logo_m","u8",[192+i if i else 0 for i in ix],"O4")
T,ix,U=few(cells(a),256); bank("cat",T+bytes(4096-len(T))); arr("cat_m","u8",ix,"O4")
AA=np.zeros((16,16),int); AA[:15]=A; arr("title_a","u8",[int(AA[y,x]|AA[y,x+1]<<2|AA[y+1,x]<<4|AA[y+1,x+1]<<6) for y in range(0,16,2) for x in range(0,16,2)],"O4")
EL,ER,EY=89,137,128 # the eyes of the cat are things in front, for green next to brown
def eye(x): # white, green, black; the rest is the head behind
    m=D["title"][EY+5:EY+21,x:x+24,:3].astype(int); r,g,b=m[...,0],m[...,1],m[...,2]; o=np.zeros(r.shape,np.uint8); o[(r>150)&(g>95)&(b>90)]=3; o[(g>r+12)]=2; o[(m.max(2)<45)]=1; o[(m.min(2)>150)]=3; return o
NM=np.zeros((16,24),np.uint8)
for i,c in enumerate("NES"): NM[4:12,i*8:i*8+8]=FONT[ord(c)-32]*3
sheet("t_title",[("LOOK_L",eye(EL)),("LOOK_R",eye(ER)),("SYSTEM",NM)])
OUT_.append(f"#define EYE_L {EL}\n#define EYE_R {ER}\n#define EYE_Y {EY}")
LOOK["title"]=(o_,A,TP,T0)
# ---- result page: inside the Dreamcast's mouth. The teeth close in four steps of 8 lines; three parts of 80 lines with 64 pieces each
RP=[(0x05,0x16,0x37)]; W_M=[]
MOU=[((165,40,48),0x16),((140,30,40),0x05),((100,20,35),0x05),((225,175,125),0x37),((195,145,105),0x37),((190,135,105),0x37),((130,55,55),0x05),((185,80,80),0x16),((15,6,16),0x0F),((0,0,0),0x16)]
m=near(D["mouth"],MOU); m[210:][m[210:]==0x0F]=0x16
gum=0x05; up_,dn=m[:113].copy(),m[113:].copy()
for f in range(4):
    d=8*(3-f); n=np.full((240,256),gum,np.uint8); n[:113-d]=up_[d:]; n[113+d:]=dn[:127-d]; o=flat(n,0x0F,RP)[0]; o[14:210,24:232]=2; o[16:208,24:232]=0; W_M.append(o)
mb=[]; mm=np.zeros((4,30,32),int)
for z in range(3):
    T,ix,U=few(np.concatenate([cells(o[z*80:z*80+80]) for o in W_M]),64); mb.append(T+bytes(1024-len(T))); mm[:,z*10:z*10+10]=np.array(ix).reshape(4,10,32)
bank("mouth",b"".join(mb)); mm=np.where(mm>0,mm+192,0); arr("mouth_m","u8",mm[0].ravel(),"O4"); LOOK["mouth"]=(W_M,)
SD=[(f,y,x) for f in (1,2,3) for y in range(30) for x in range(32) if mm[f,y,x]!=mm[f-1,y,x]]; print("   mouth changes",len(SD),file=sys.stderr)
RU=[] # runs: how many, place low, place high, pieces
for f in (1,2,3):
    y=0
    while y<960:
        p,q=mm[f].ravel(),mm[f-1].ravel()
        if p[y]==q[y]: y+=1; continue
        n=1
        while n<16 and (y+n)%32 and (p[y+n:y+n+2]!=q[y+n:y+n+2]).any(): n+=1
        RU+=[n,(0x2000+y)&255,(0x2000+y)>>8]+list(p[y:y+n]); y+=n
    RU+=[0]
arr("mouth_go","u8",RU,"O4")
AA=np.zeros((16,16),int); AA[1]=1; AA[3:7,7:10]=1; AA[11]=2; AA[0]=3; AA[13:]=3; AA[:,:2]=3; AA[:,14:]=3
arr("result_a","u8",[int(AA[y,x]|AA[y,x+1]<<2|AA[y+1,x]<<4|AA[y+1,x+1]<<6) for y in range(0,16,2) for x in range(0,16,2)],"O4")
for n,v in AT.items(): OUT_.append(f"#define {n} {v}")
# ---- tables
s_=lambda a,n,k: round(k*math.sin(a*2*math.pi/n))
arr("sine","s8",[s_(a,256,127) for a in range(320)])
arr("ripple","u8",[int(round(24+a*.12*math.sin(2*math.pi*i/32))) for a in range(8) for i in range(120)],"O2") # what a fart does to the audience
import re as _r; j=open("jokes.h").read(); J=[int(v) for v in _r.search(r"MOUTH\[300\]=\{([\d,]+)\}",j).group(1).split(",")]; arr("mouth_","u8",J,"O2")
exec(open("snd2.py").read())
SQ=[i*i//4 for i in range(512)]; o=[]
def z(n,v,k): o.append(f"{n}: .byte "+",".join(str(x>>k&255) for x in v))
z("square_l",SQ,0); z("square_h",SQ,8); SD=[(i-255)**2//4 for i in range(511)]+[0]; z("squad_l",SD,0); z("squad_h",SD,8)
z("idy",[(y&0xF8)<<2&255 for y in range(256)],0); z("page",[y>>6 for y in range(256)],0)
open("notes.s","w").write("\n".join([".p2align 8"]+o+SN)+"\n")
assert len(CHR)<=256; print(len(CHR),"KB",file=sys.stderr); CHR+=[bytes(1024)]*(256-len(CHR)); open("chr.bin","wb").write(b"".join(CHR)); open("assets.h","w").write("\n".join(OUT_)+"\n")
