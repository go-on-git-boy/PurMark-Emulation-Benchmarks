# pages.py : title, result page, tables and sound. Part of gen.py
from film import fit,nes,tone
M_=np.load("master.npz")
# ---- title page: the Dreamcast's own, moved 5 lines up so that the letters below have their room. Four sets of colours; each square of 16 takes the one that fits best
T0=0x0F; TP=[(0x30,0x10,0x00),(0x07,0x17,0x27),(0x28,0x27,0x17),(0x25,0x17,0x07)]
def dark(m): # what is only the night behind the cat
    m=m[...,:3].astype(float); g=m[:,:1]; m=np.where(abs(m-g).max(2,keepdims=True)<9,0,m); return m
tc=dark(M_["title"]); tl=dark(np.vstack([M_["titlet"],M_["title"][36:]]))
im=np.zeros((240,256,3)); im[8:40]=tone(tl[4:36],1.1); im[64:200]=tone(tc[69:205],1.25,1.1,1.1); im[64:200][tc[69:205].sum(2)==0]=0
FX=-np.ones((15,16),int); FX[:4]=2; FX[3:4]=0; FX[12]=1; FX[12,:4]=FX[12,12:]=0; FX[13]=3; FX[14]=0
o_,A=nes(im,T0,TP,FX,.06); lo,a=o_[8:40],o_[64:200]
T,ix,U=few(cells(o_[:40]),64); bank("logo",T); arr("logo_m","u8",[192+i if i else 0 for i in ix],"O4")
T,ix,U=few(cells(a),256); bank("cat",T+bytes(4096-len(T))); arr("cat_m","u8",ix,"O4")
AA=np.zeros((16,16),int); AA[:15]=A; arr("title_a","u8",[int(AA[y,x]|AA[y,x+1]<<2|AA[y+1,x]<<4|AA[y+1,x+1]<<6) for y in range(0,16,2) for x in range(0,16,2)],"O4")
EL,ER,EY=89,137,128 # the eyes of the cat are things in front, for green next to brown
def eye(x): # white, green, black; the rest is the head behind
    m=M_["title"][EY+5:EY+21,x:x+24,:3].astype(int); r,g,b=m[...,0],m[...,1],m[...,2]; o=np.zeros(r.shape,np.uint8); o[(r>150)&(g>95)&(b>90)]=3; o[(g>r+12)]=2; o[(m.max(2)<45)]=1; o[(m.min(2)>150)]=3; return o
NM=np.zeros((16,24),np.uint8)
for i,c in enumerate("NES"): NM[4:12,i*8:i*8+8]=FONT[ord(c)-32]*3
sheet("t_title",[("LOOK_L",eye(EL)),("LOOK_R",eye(ER)),("SYSTEM",NM)])
OUT_.append(f"#define EYE_L {EL}\n#define EYE_R {ER}\n#define EYE_Y {EY}")
LOOK["title"]=(o_,A,TP,T0)
# ---- result page: inside the Dreamcast's mouth. The teeth close in four steps of 8 lines; three parts of 80 lines with 64 pieces each
RP=[(0x05,0x16,0x37)]; W_M=[]
m=M_["mouth"][...,:3].astype(float); k=m.sum(2)<30; k|=np.roll(k,2,0)|np.roll(k,2,1)|np.roll(k,-2,1)|np.roll(k,-2,0); m[k]=(158,44,56)
gum=np.array([150,52,60.]); up_,dn=m[:113].copy(),m[113:].copy()
for f in range(4):
    d=8*(3-f); n=np.zeros((240,256,3))+gum; n[:113-d]=up_[d:]; n[113+d:]=dn[:127-d]; o=fit(tone(n,.95,1.1),[0x0F,*RP[0]],.05)[0]; o[14:210,24:232]=2; o[16:208,24:232]=0; W_M.append(o)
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
