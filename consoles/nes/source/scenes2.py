# scenes2.py : what scenes.py found goes into the picture memory; things in front; the ways that cars, cats and loudspeakers go, calculated as in the Dreamcast game
BANKOF={}
bank("sky",b"".join(code(t) for t in S0)+bytes(1024-len(S0)*16))
FILM=b""
for i,(o,A,T,M,n) in enumerate(CHN):
    bank(f"ch{i}",b"".join(code(t) for t in T)+bytes(3072-len(T)*16)); at=attr(A)
    p=bytes(int(x) for x in M[32:])+bytes(range(32))+bytes(at[:48]); assert len(p)==816; FILM+=p
    if i%10==9: FILM+=bytes(32)
FILM+=bytes(-len(FILM)%8192); open("film.bin","wb").write(FILM); OUT_.append(f"#define NCH {NCH}\n#define FILM_KB {len(FILM)//8192}")
bank("land",b"".join(allc(p[8:]) for p in LAND)) # lines 192 to 231
pal=lambda P:[x for p in P for x in (BG,*p)]
def shrink(a,w,h,sx=None,foot=1,g=1.15):
    """the figure in a, sx points wide (else as wide as it fits), standing in the middle of the lower edge of w by h points"""
    a=a.astype(float); al=a[...,3]>40; ys=np.nonzero(al.any(1))[0]; xs=np.nonzero(al.any(0))[0]; a=a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; p=np.dstack([a[...,:3]*a[...,3:]/255,a[...,3]])
    k=min(w/p.shape[1],h/p.shape[0]/1.25) if sx is None else sx/p.shape[1]; W,H=max(1,round(p.shape[1]*k)),min(h,max(1,round(p.shape[0]*k*1.25))) # 5 points here are as wide as 4 are high
    q=np.dstack([np.asarray(Image.fromarray(p[...,c].astype(np.float32)).resize((W,H),Image.BOX)) for c in range(4)]); o=np.zeros((h,w,4)); x=(w-W)//2; y=h-H if foot else (h-H)//2; o[y:y+H,x:x+W]=q
    return np.dstack([np.clip(o[...,:3]*255/np.maximum(o[...,3:],1)*g,0,255),o[...,3]])
# the sky of RACE, with the finish line and the eye that belongs to it. It moves with the end of the road
EXX=132; EXS=-8 # the eye stands in whole squares, because these have their own colours
def rtop(i):
    m=tone(np.vstack([np.repeat(D["rsky"][:1,:,:3],RSH,0),D["rsky"][:240-RSH,:,:3]]).astype(float),1.12); m[RTOP-8:]=np.repeat(m[RTOP-8:RTOP-7].mean(1,keepdims=True),256,1)[0]
    r=D[f"reye{i}"]; r=np.vstack([np.zeros((RSH,256,4),np.uint8),r[:240-RSH]]); r[:,:EXX]=0; r[:67]=0; r[67:88,:136]=0; e=np.zeros((240,256,4)); e[48:80,96:128]=shrink(D[f'eye{(2,0,1,3)[i]}'],32,32,23,1,1.); r=np.where(e[...,3:]>r[...,3:],e,r); r[...,3]=np.where(r[...,3]>110,255,0); return tone(over(rgba(m),np.dstack([np.clip(r[...,:3]*1.1,0,255),r[...,3:]])),1.),r
RT=[rtop(i) for i in range(4)]; P_R[3]=(0x25,0x36,0x1B); y,x=np.mgrid[0:15,0:16]; ey=cell_(RT[0][1][...,3]>128)>.04; AR=np.where(ey,np.where((x<=7),3,1),0); AR[8:]=0
yy=np.nonzero(RT[0][1][...,3].max(1)>128)[0]; xx=np.nonzero(RT[0][1][...,3].max(0)>128)[0]; print("   finish line",yy[[0,-1]],xx[[0,-1]],file=sys.stderr)
E4=[fit(shrink(D[f'eye{(2,0,1,3)[i]}'],32,32,23,1,1.)[...,:3],[BG]+list(P_R[3]),.0)[0] for i in range(4)]
RU=[night(nes(m[0],BG,P_R,AR,.05)[0],m[0],m[1][...,3]<128,AR) for m in RT]; 
for o,q in zip(RU,E4): o[48:80,96:128]=np.where(shrink(D['eye2'],32,32,23,1,1.)[...,3]>110,q,0)
r1=part("rtop",RU,0,15,6); m=np.zeros((18,32),int); m[:15]=r1[0].reshape(15,32); arr("rtop_m","u8",m[:15].ravel(),"O1")
RF[7,:16]=AR[7]; RF[7,16:]=0 # these squares stand half above the first line of the road
RD=[night(nes(x[0],BG,P_R,RF,.05)[0],x[0],~x[2],RF)[RTOP:232] for x in RM]
bank("road",b"".join(allc(p) for p in RD))
R0=np.zeros((15,16),int); R0[7:]=RF[7:,:16]; R1=RF[:,16:].copy(); R1[:7]=0; R0[:7]=AR[:7]; R0[7]=np.where(AR[7]>0,AR[7],0); arr("race_a0","u8",attr(R0),"O1"); arr("race_a1","u8",attr(R1),"O1")
arr("club_a","u8",attr(AC),"O2"); arr("band_a","u8",attr(AB),"O3")
for n in ("rtop","club","clublow","band","bandlow"): b=LOOK[n][3]; arr(n+"_b","u8",[x for f in b for x in f],{"r":"O1","c":"O2","b":"O3"}[n[0]])
# ---- things in front
def spr4(o,pal,lam=.05,cut=110): v=fit(o[...,:3],list(pal),lam)[0]+1; return np.where(o[...,3]>cut,v,0).astype(np.uint8)
AMPC=(0x0F,0x00,0x10); EYEC=(0x0F,0x1B,0x36); 
def eyes(i): # skin and white, open or shut; what moves is a thing of its own
    a=D["eye2"].copy(); 
    if 1: r,g,b=[a[...,k].astype(int) for k in range(3)]; m=((g>r+10)|((r+g+b)<90)|((r>230)&(g>230)&(b>230)))&(np.hypot(*(np.mgrid[0:192,0:256]-np.array([101,129])[:,None,None]))<38); a[m,:3]=(235,200,190)
    if i: yy,xx=np.mgrid[0:192,0:256]; m=(((xx-129)/88)**2+((yy-96)/42)**2<1); a[m,:3]=(222,120,140); a[m&(abs(yy-104-14*(1-((xx-129)/88.)**2))<5),:3]=(120,20,30)
    o=shrink(a,32,32,26,1,1.); v=spr4(o,(0x05,0x25,0x35),.0); return v
def iris_(): a=D["eye2"][66:140,92:166].copy(); r,g,b=[a[...,k].astype(int) for k in range(3)]; a[...,3]=np.where((g>r+10)|((r+g+b)<120)|((r>230)&(g>230)&(b>230)),255,0); o=shrink(a,16,16,9,0,1.); return spr4(o,(0x0F,0x1B,0x30),.0,128)
def dot(r,w=8,y=8): P=Pic(w,16); P.poly([(w/2+r*(1 if i&1 else .45)*math.cos(i*math.pi/4),y+r*(1 if i&1 else .45)*math.sin(i*math.pi/4)) for i in range(8)],0x28); P.oval(w/2,y,r*.35,r*.35,0x30); return pick(P.small(),(0x16,0x28,0x30),None,edge=.45)
def barp(n): a=np.zeros((16,8),np.uint8); a[4:9]=0; a[5:8]=1; a[5:8,:n]=2; return a
SPK=[("SPARK0",dot(3.4)),("SPARK1",dot(2.6)),("SPARK2",dot(1.8)),("SPARK3",dot(1.1))]+[(f"BAR{n}",barp(n)) for n in range(9)]
AT={}
def sheet(name,l):
    d=b""
    for n,a in l: AT[n]=len(d)//16; d+=tall(a)
    print("   ",name,len(d)//16,"of 256",file=sys.stderr); assert len(d)<=4096; bank(name,d+bytes(4096-len(d))); LOOK[name]=l
AMPS=[(40,48),(32,32),(24,32),(16,16),(16,16),(8,16),(8,16)]; AMPW=(38,29,22,15,11,8,5)
def ampp(i): o=shrink(D["amp"],*AMPS[i],AMPW[i],1,1.); k=o[...,:3].mean(2); o[...,:3]=np.clip((k-34)*4.2,0,255)[...,None]; return spr4(o,AMPC,.03)
sheet("t_flight",[(f"AMP{i}",ampp(i)) for i in range(7)]+[("EYE0",eyes(0)),("EYE1",eyes(1)),("EYEI",iris_())]+[("F_"+n,a) for n,a in SPK])
CARC=((0x0F,0x16,0x10),(0x0F,0x28,0x10),(0x0F,0x1A,0x10)); CARS=[(40,32),(32,32),(24,16),(16,16),(16,16),(8,16),(8,16)]; CARW=(40,28,20,15,11,8,5)
sheet("t_race",[(f"CAR{k}_{i}",spr4(shrink(D[f"car{k}"],*CARS[i],CARW[i],1,1.2),CARC[k],.03)) for k in range(3) for i in range(7)]+[("R_"+n,a) for n,a in SPK])
LC=(0x05,0x36,0x0F)
def laugh(i): # its inside is black too, so it takes three colours of its own
    a=D[f"laugh{i}"][:,60:200]; al=a[...,3]>40; o=np.zeros((192,128,4),np.uint8); o[:]=a[:192,6:134]; ys=np.nonzero(D["laugh2"][...,3].max(1)>40)[0]; o=o[ys[0]:ys[-1]+1]; xs=np.nonzero(o[...,3].max(0)>40)[0]; 
    q=np.dstack([np.asarray(Image.fromarray((o[...,c].astype(np.float32)*(o[...,3]/255. if c<3 else 1)).astype(np.float32)).resize((32,48),Image.BOX)) for c in range(4)]); return spr4(np.dstack([np.clip(q[...,:3]*255/np.maximum(q[...,3:],1)*1.2,0,255),q[...,3]]),LC,.02,90)
def little(w): o=shrink(D["little"],8,16,w,0,1.2); return spr4(o,(0x0F,0x1B,0x36),.0)
sheet("t_crowd",[(f"LAUGH{k}",laugh(k)) for k in range(4)]+[("LIT0",little(4)),("LIT1",little(6)),("LIT2",little(8))]+[("C_"+n,a) for n,a in SPK])
KC=((0x0F,0x17,0x27),(0x0F,0x00,0x10),(0x0F,0x10,0x36)); KP=(0,1,2,1,0,2,1)
def kit(i,j): a=D[f"kit{i}_{j}"]; o=shrink(a,24,32,None,1,1.35 if i!=3 else 1.6); return spr4(o,KC[KP[i]],.02,100)
sheet("t_battle",[(f"KIT{i}_{j}",kit(i,j)) for i in range(7) for j in range(2)]+[(n+"B",a) for n,a in SPK])
# ---- ways. The Dreamcast's screen is 640 by 480; here 256 by 240
TAU=2*math.pi; sn_=lambda x:math.sin(x*TAU)
cx=lambda z:7*sn_(z*.00557)+z*z*.0011
cy=lambda z:1.4*sn_(z*.0119)
CH=5.4; HOR=RTOP # the road: line i lies zc in front of the eye
ZC=[CH*192/(i+1.2) for i in range(112)]
def middle(i,sw): z=ZC[i]-13.5; return 128+(cx(min(z,75))-cx(-12)-sw)*153.6/ZC[i]
SWN=128; RB=b""
for s in range(SWN):
    sw=(s-63.5)/63.5*1.2; v=[int(round(256-middle(i,sw))) for i in range(112)] # the picture's middle is at 256
    RB+=bytes(x&255 for x in v)+bytes(((RTOP+i)>>6)|((x>>8&1)<<2) for i,x in enumerate(v)); RB+=bytes(32)
open("road.bin","wb").write(RB+bytes(-len(RB)%8192)); OUT_.append(f"#define ROAD_KB {len(RB)//8192}")
arr("sway_x","u8",[int(round(sn_(0)-(s-63.5)/63.5*1.2*153.6/66))&255 for s in range(SWN)],"O1")
RBK=[]; 
for p in range(NRD): RBK+=[BANK["road"]+p*14+(i>>3) for i in range(112)]
arr("road_b","u8",RBK,"O1")
# cars: every eighth picture where each of the six stacks stands
NS=76; CT=[[],[],[]]; Z0=(-4.6,1,9,19,31,44)
CX=[];CY=[];CSZ=[]
OFFS=[];SIZ=[]
for i in range(6):
    n=(4,4,3,3,2,2)[i]
    for t in range(NS):
        T=t*8/60; z=Z0[i]+sn_(T*.07+i*.23)*2; zc=z+13.5; l=2.6 if i&1 else -2.6; sw=1.2*sn_(T*.13); CX.append(int(round(128+(cx(z)+l-cx(-12)-sw)*153.6/zc))); CY.append(int(round(HOR+(5.4-1.0)*192/zc+1)))
    zc=Z0[i]+13.5+1; s=1.45; h=0; 
    for k in range(4):
        w=2*s*153.6/zc if k<n else 0; q=min(range(7),key=lambda j:abs(CARW[j]-w)) if k<n else 255; SIZ.append(q); OFFS.append(int(round(h*192/zc))); h+=1.27*s*.86; s*=.62
arr("car_x","u8",CX,"O1"); arr("car_y","u8",CY,"O1"); 
CSH=(6,0,4,2,2,3,3); CHW=(20,16,12,8,8,4,4); cl=[]
for i in range(6):
    for k in range(4):
        q=SIZ[i*4+k]
        if q!=255: col=(i+k)%3; am=(1.5*(k+1),1.0*(k+1),.6*(k+1),.4*(k+1),.3,.2)[i]; cl.append((i,CHW[q],OFFS[i*4+k]+CARS[q][1]+1,AT[f"CAR{col}_{q}"]|1,col,CSH[q],16*(0 if am<.8 else 1 if am<1.8 else 2 if am<3.2 else 3),5+2*k))
OUT_.append(f"#define NCAR {len(cl)}")
for n,j in (("car_i",0),("car_dx",1),("car_dy",2),("car_t",3),("car_c",4),("car_n",5),("car_h",6),("car_f",7)): arr(n,"u8",[c[j] for c in cl],"O1")
arr("hop_","u8",[int(round(a*abs(sn_(p/16+.01)))) for a in (0,1.4,2.8,5) for p in range(16)],"O1")
# the loudspeakers: place and size of those that come near, for every distance how large and how low
A_=D["amps"]; tr=lambda t:4*t; ok=[]
hills=lambda x,z:2.6*sn_(x*.0143+.159)*math.cos(TAU*z*.0127)+1.2*sn_(x*.0334+z*.0207)
for x,wz,s,f in A_:
    if abs(x)>27 or wz<-2 or wz>86: continue
    if abs(x)<7 and wz<45+0: continue # there the cats are
    ok.append((wz,x,s*f*.5+s*.5))
ok.sort(key=lambda a:a[0]); sel=[]
for a in ok: # not two in the same place
    if all(abs(a[0]-b[0])>3.2 or abs(a[1]-b[1])>9 for b in sel): sel.append(a)
print("    loudspeakers",len(sel),file=sys.stderr); NA=len(sel); OUT_.append(f"#define NAMP {NA}")
assert len(sel)<256; az=[max(0,round((a[0]+17)*4)) for a in sel]; arr("amp_zl","u8",[z&255 for z in az],"O0"); arr("amp_zh","u8",[z>>8 for z in az],"O0"); arr("amp_c","u8",[(1 if abs(a[1])<14 else 0)|(64 if i%4==1 else 0)|(2 if abs(a[1])<14 else 0) for i,a in enumerate(sel)],"O0"); arr("amp_x","s8",[max(-127,min(127,round(a[1]*4))) for a in sel],"O0"); arr("amp_s","u8",[round(a[2]*16) for a in sel],"O0"); arr("amp_h","u8",[x&255 for x in [round(hills(a[1],a[0])*8) for a in sel]],"O0")
FH=240*.5-16+.032*TAU*185 # the horizon
DZ=[max(9,k*.25) for k in range(256)]
arr("far_k","u8",[min(255,round(148*.25/z*64)) for z in DZ],"O0"); print("    horizon",FH,file=sys.stderr)
e_=[round(7*185/(192+i+.5-FH)*4) for i in range(40)]; OUT_.append("static const u8 __attribute__((aligned(256))) O0 band_b_[1024]={"+",".join(str(BANK["land"]+(i>>3)+(5 if (e_[i]+t)&8 else 0) if i<40 else 0) for t in range(16) for i in range(64))+"};")
arr("SIZE_","u8",[0 if w>=34 else 1 if w>=26 else 2 if w>=19 else 3 if w>=13 else 4 if w>=9 else 5 if w>=6 else 6 for w in range(256)],"O0"); arr("far_y","u8",[min(255,round(FH+7*185/z)) for z in DZ],"O0"); arr("far_w","u8",[min(255,round(148/z*256/16)) for z in DZ],"O0"); 
# the kittens on their strings
e_=(1.6,3.2,1.2,4.6,1.4,3,1.9); KX=[];KY=[]
for i in range(7):
    for t in range(NS):
        T=t*8/60; X=(i-3)*3.05+sn_(i*.37)*.3*.8; Y=3.75+e_[i]+sn_(T*.3+i*.29)*.7; Z=2.2+(i&1)*1.6; lo=T-1.2*i-1
        if lo>0: Y+=lo*.12; Z-=lo*.12
        zc=Z+12.5; KX.append(int(round(128+X*166.4/zc))); KY.append(int(round(120-8+(5.2-Y-.55)*208/zc))) # middle of it
arr("kit_x","u8",KX,"O3"); arr("kit_y","u8",KY,"O3"); print("    kittens at",[(KX[i*NS],KY[i*NS]) for i in range(7)],file=sys.stderr)
# little eyes out of the laughter: 14, each on its own way, 32 steps
LX=[];LY=[];LS=[]
for i in range(14):
    for t in range(32): u=t/32; z=5-u*4; zc=z+11.2; e=.12+u*.16; LX.append(max(0,min(255,round(128+(7.6-u*9+sn_(i*.37)*3)*180.4/zc)))); LY.append(max(0,min(255,round(120-8+(4.7-(4.6+u*5+sn_(i*.7)))*225/zc)))); LS.append(0 if e*2*200/zc<5 else 1 if e*2*200/zc<7 else 2)
arr("lit_x","u8",LX,"O2"); arr("lit_y","u8",LY,"O2")

for n,P in (("FLIGHT",P_F),("RACE",P_R),("CROWD",P_C),("BATTLE",P_B)): OUT_.append(f"#define BG_{n} "+",".join(hex(x) for x in pal(P)))
