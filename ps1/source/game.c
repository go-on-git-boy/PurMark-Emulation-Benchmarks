/* PlayStation Benchmark: four scenes that always play the same, for the first PlayStation. It uses the hardware only: no library, no program of the console, no interrupts.
   Every scene is a fixed number of steps, 60 a second in FLIGHT and RACE, 30 in CROWD and BATTLE; each step is one picture. */
typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef volatile unsigned short vu16; typedef unsigned char u8; typedef signed char s8; typedef short s16; typedef int s32;
#include "data.h"
#ifndef PART
#define PART -1
#endif
#ifndef LEVELS /* with -DLEVEL=2 it starts at level 2 */
#define LEVELS 2
#endif
static const unsigned EXPECT[2]={0xF59001C5u,0x13165293u};
static int lev; /* 0: level 1, 1: level 2 */
#define BY(a,b) (lev?(b):(a)) /* how much of a thing in level 1 and in level 2: as much as a real console can just hold with 60 60 30 30 pictures a second */
static const short STEPS[4]={600,600,300,300};
#define R32(a) (*(vu32*)(0x1F800000|(a)))
#define R16(a) (*(vu16*)(0x1F800000|(a)))
#define GP0 R32(0x1810)
#define GP1 R32(0x1814)
#define GPUSTAT R32(0x1814)
#define CHCR(n) R32(0x1088+(n)*16)
#define MADR(n) R32(0x1080+(n)*16)
#define BCR(n) R32(0x1084+(n)*16)
#define PHYS(p) ((u32)(p)&0xFFFFFF)
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }

/* ---- the geometry unit ---- */
#define MT(r,v) __asm__ volatile("mtc2 %0,$" #r ::"r"(v))
#define CT(r,v) __asm__ volatile("ctc2 %0,$" #r ::"r"(v))
#define MF(r) ({ u32 v_; __asm__ volatile("mfc2 %0,$" #r "\nnop":"=r"(v_)); v_; })
#define LW(r,p) __asm__ volatile("lwc2 $" #r ",%0"::"m"(*(const u32*)(p)))
#define SW(r,p) __asm__ volatile("swc2 $" #r ",%0":"=m"(*(u32*)(p)))
#define GO(c) __asm__ volatile("nop\nnop\n.word 0x4A000000|" #c)
#define RTPS 0x0180001
#define RTPT 0x0280030
#define NCLIP 0x1400006
#define NCCT 0x118043F
#define DPCS 0x0780010
#define MVR 0x0486012
typedef struct { s16 x,y,z,p; } V3; typedef struct { s16 m[9],pad; s32 t[3]; } M;
#define E(...) E_(__VA_ARGS__)
static s32 isin(int a) { return sint[a&1023]; } static s32 icos(int a) { return sint[(a&1023)+256]; }
static u32 rs; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16; }
static void setrot(const M* a) { const u32* w=(const u32*)a->m; CT(0,w[0]); CT(1,w[1]); CT(2,w[2]); CT(3,w[3]); CT(4,(s32)a->m[8]); }
static void settr(const M* a) { CT(5,a->t[0]); CT(6,a->t[1]); CT(7,a->t[2]); }
static void setlight(const M* a) { const u32* w=(const u32*)a->m; CT(8,w[0]); CT(9,w[1]); CT(10,w[2]); CT(11,w[3]); CT(12,(s32)a->m[8]); }
/* r = a * b, the turning part */
static void mmul(M* r,const M* a,const M* b) { setrot(a); for (int i=0;i<3;i++) { MT(0,(u16)b->m[i]|(u32)b->m[3+i]<<16); MT(1,b->m[6+i]); GO(0x0486012); s32 x=MF(9),y=MF(10),z=MF(11); r->m[i]=x; r->m[3+i]=y; r->m[6+i]=z; } }
static void mvec(const M* a,s32 x,s32 y,s32 z,s32* o) { setrot(a); MT(0,(x&0xFFFF)|y<<16); MT(1,z); GO(0x0486012); o[0]=MF(25); o[1]=MF(26); o[2]=MF(27); }
static void turn(M* m,int ax,int ay,int az) { s32 a=isin(ax),b=icos(ax),c=isin(ay),d=icos(ay),e=isin(az),f=icos(az); /* y, then x, then z */
	s32 ca=c*a>>12,da=d*a>>12; m->m[0]=(d*f+ca*e)>>12; m->m[1]=(ca*f-d*e)>>12; m->m[2]=c*b>>12; m->m[3]=b*e>>12; m->m[4]=b*f>>12; m->m[5]=-a; m->m[6]=(da*e-c*f)>>12; m->m[7]=(da*f+c*e)>>12; m->m[8]=d*b>>12; }
static s32 farz=9000; static int wide; static M cam; static s32 cx,cy,cz; /* where the eye is and how it looks */
static void look(s32 x,s32 y,s32 z,int yaw,int pitch,int roll) { M t; turn(&t,-pitch,yaw,roll); for (int i=0;i<3;i++) for (int j=0;j<3;j++) cam.m[i*3+j]=t.m[j*3+i]<<(i?0:wide); cx=x; cy=y; cz=z; cam.t[0]=cam.t[1]=cam.t[2]=0; setrot(&cam); settr(&cam); }
static M L0={{2900,2500,1450, -2600,900,-3000, 0,-4096,0}}; /* where the light comes from: three lamps */
static void lamps(int r,int g,int b,int amb) { CT(13,amb); CT(14,amb); CT(15,amb+(amb>>3)); CT(16,(r&0xFFFF)|900<<16); CT(17,(500)|g<<16); CT(18,1000|600<<16); CT(19,(b&0xFFFF)|1500<<16); CT(20,900); }

/* ---- the picture unit ---- */
static int otn=1304;
#define OTN otn
#define OTM 1640
#define PKW 36000
#define FAR 264 /* 0 to 7: letters and bars; 8 to 263: the mirror; from FAR on: the scene */
static u32 ot[2][OTM], pkt[2][PKW]; static u32 *pk,*o; static int buf;
#define LINK(z,n) (pk[0]=(n)<<24|(o[z]&0xFFFFFF),o[z]=PHYS(pk),pk+=(n)+1)
#define CLUT(n) ((480<<6|(20+(n)))<<16)
#define TP(abr) ((10|(abr)<<5)<<16)
static int wide; /* 1: 640 points across, drawn as 320 for the hands of this program */
#define WD (320<<wide)
static int big; /* the pictures of 128 by 128 */
#define CELL(n) (big?((n)&1)<<7|((n)>>1&1)<<15:((n)&3)<<6|((n)>>2)<<14)
#define TQ(n,abr) (big?(13+((n)>>2)|(abr)<<5)<<16:TP(abr))
#define CS (big?127:63)
#define SKYCLUT ((481<<6|32)<<16)
static void gpuwait(void) { while (CHCR(2)&0x01000000); while (!(GPUSTAT&0x04000000)); }
static void load(int x,int y,int w,int h,const void* p) { gpuwait(); GP1=0x04000000; GP0=0xA0000000; GP0=y<<16|x; GP0=h<<16|w; GP1=0x04000002; MADR(2)=PHYS(p); BCR(2)=(w*h/32)<<16|16; CHCR(2)=0x01000201; gpuwait(); }
static void dmaclear(u32* p,int n) { MADR(6)=PHYS(p+n-1); BCR(6)=n; CHCR(6)=0x11000002; while (CHCR(6)&0x01000000); }
static void area(int z,int x,int y,int w,int h,int ox,int oy) { x<<=wide; w<<=wide; ox<<=wide; u32* p=pk; p[1]=0xE3000000|y<<10|x; p[2]=0xE4000000|(y+h-1)<<10|(x+w-1); p[3]=0xE5000000|(oy&0x7FF)<<11|(ox&0x7FF); LINK(z,3); }
static int fby(void) { return buf?240:0; }
static void box(int z,int x,int y,int w,int h,u32 c) { x<<=wide; w<<=wide; u32* p=pk; p[1]=c; p[2]=y<<16|(x&0xFFFF); p[3]=h<<16|w; LINK(z,3); }
static void mode(int z,u32 tp) { pk[1]=0xE1000400|tp; LINK(z,1); }
static void text(int x,int y,u32 c,const char* t) { for (;*t;t++,x+=8) { int q=*t-32; if (q<=0||q>63) continue; u32* p=pk; if (wide) { u32 t=192+(q>>5)*10<<8|(q&31)<<3,X=x*2; p[1]=0x2C000000|c; p[2]=y<<16|X; p[3]=CLUT(12)|t; p[4]=y<<16|X+16; p[5]=TP(0)|t+(q%32==31?7:8); p[6]=y+10<<16|X; p[7]=t+(10<<8); p[8]=y+10<<16|X+16; p[9]=t+(10<<8)+(q%32==31?7:8); LINK(2,9); continue; } p[1]=0x64000000|c; p[2]=y<<16|(x&0xFFFF); p[3]=CLUT(12)|(192+(q>>5)*10)<<8|(q&31)<<3; p[4]=10<<16|8; LINK(2,4); } }
static char* num(char* e,int v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void gt4(int z,u32 a,u32 b,u32 c,u32 d,u32 ca,u32 cb,u32 cc,u32 cd,u32 uv,int s,u32 cl,u32 tp) { u32* p=pk; p[1]=0x3C000000|ca; p[2]=a; p[3]=uv|cl; p[4]=cb; p[5]=b; p[6]=(uv+s)|tp; p[7]=cc; p[8]=c; p[9]=uv+(s<<8); p[10]=cd; p[11]=d; p[12]=uv+s+(s<<8); LINK(z,12); }
static void ft4(int z,u32 a,u32 b,u32 c,u32 d,u32 col,u32 uv,int s,u32 cl,u32 tp) { u32* p=pk; p[1]=0x2C000000|col; p[2]=a; p[3]=uv|cl; p[4]=b; p[5]=(uv+s)|tp; p[6]=c; p[7]=uv+(s<<8); p[8]=d; p[9]=uv+s+(s<<8); LINK(z,9); }
static void g4(int z,u32 a,u32 b,u32 c,u32 d,u32 ca,u32 cb,u32 cc,u32 cd) { u32* p=pk; p[1]=0x38000000|ca; p[2]=a; p[3]=cb; p[4]=b; p[5]=cc; p[6]=c; p[7]=cd; p[8]=d; LINK(z,8); }
static inline s32 side(u32 a,u32 b,u32 c) { MT(12,a); MT(13,b); MT(14,c); GO(0x1400006); return MF(24); }
#define XY(x,y) ((u32)(y)<<16|((x)&0xFFFF))
static inline int out4(u32 a,u32 b,u32 c,u32 d) { s16 e=a,f=b,g=c,h=d; if (e<0&&f<0&&g<0&&h<0) return 1; if (e>=WD&&f>=WD&&g>=WD&&h>=WD) return 1; s32 i=(s32)a>>16,j=(s32)b>>16,k=(s32)c>>16,l=(s32)d>>16; if (i<0&&j<0&&k<0&&l<0) return 1; return i>239&&j>239&&k>239&&l>239; }
static inline int depth(int z) { z=FAR+(z>>3); return z>OTN-4?OTN-4:z; }
/* a picture that always faces the eye; k: 0x2E.. see-through */
static void sprite(s32 x,s32 y,s32 z,int size,int cell,u32 col,int abr) { x-=cx; y-=cy; z-=cz; if (x>16000||x<-16000||z>16000||z<-16000) return; MT(0,(x&0xFFFF)|y<<16); MT(1,z); GO(0x0180001); int sz=MF(19); if (sz<120) return; u32 q=MF(14); int w=size*256/sz,W=w<<wide,px=(s16)q,py=(s32)q>>16; if (px+W<0||px-W>=WD||py+w<0||py-w>239||w<1) return; if (w>250) return; ft4(depth(sz),XY(px-W,py-w),XY(px+W,py-w),XY(px-W,py+w),XY(px+W,py+w),col|(abr<0?0:0x02000000),CELL(cell),CS,CLUT(cell),TQ(cell,abr<0?0:abr)); }

/* a thing made of points and faces with four corners, lit by the lamps; r: how it stands in the world */
typedef struct { u8 nv,nf; const V3* v; const V3* n; const u8 (*f)[4]; } Model; 
#define PAD 0x1F800000 /* the fast kilobyte inside the processor */
#define sxy ((u32*)PAD)
#define col ((u32*)(PAD+128))
#define szz ((u16*)(PAD+256))

static void model(const Model* m,const M* r,u32 rgb,int cell,int flags) { M w,l; s32 x=r->t[0]-cx,y=r->t[1]-cy,z=r->t[2]-cz; if (x>15000||x<-15000||z>15000||z<-15000) return; mvec(&cam,x,y,z,w.t); if (w.t[2]<150||w.t[2]>farz) return; { s32 k=w.t[2]+500,q=w.t[0]<0?-w.t[0]:w.t[0]; if (q>k<<wide) return; }
	mmul(&w,&cam,r); mmul(&l,&L0,r); setrot(&w); settr(&w); setlight(&l); MT(6,rgb|0x3C000000);
	for (int i=0;i<m->nv;i+=3) { const V3* p=m->v+i; LW(0,p); LW(1,&p->z); LW(2,p+1); LW(3,&p[1].z); LW(4,p+2); LW(5,&p[2].z); GO(0x0280030); SW(12,&sxy[i]); SW(13,&sxy[i+1]); SW(14,&sxy[i+2]); szz[i]=MF(17); szz[i+1]=MF(18); szz[i+2]=MF(19); p=m->n+i; LW(0,p); LW(1,&p->z); LW(2,p+1); LW(3,&p[1].z); LW(4,p+2); LW(5,&p[2].z); GO(0x118043F); SW(20,&col[i]); SW(21,&col[i+1]); SW(22,&col[i+2]); }
	for (int i=0;i<m->nf;i++) { const u8* f=m->f[i]; u32 a=sxy[f[0]],b=sxy[f[1]],c=sxy[f[2]],d=sxy[f[3]]; if (side(a,b,c)<=0) continue; if (out4(a,b,c,d)) continue; int q=(szz[f[0]]+szz[f[1]]+szz[f[2]]+szz[f[3]])>>2; if (flags&1) g4(depth(q)+1,a,b,c,d,col[f[0]]&0xFFFFFF,col[f[1]],col[f[2]],col[f[3]]); else gt4(depth(q),a,b,c,d,col[f[0]]&0xFFFFFF,col[f[1]],col[f[2]],col[f[3]],CELL(cell),CS,CLUT(cell),TQ(cell,0)); } }
#define K 2365
static const V3 cubn[9]={{-K,-K,-K},{K,-K,-K},{-K,K,-K},{K,K,-K},{-K,-K,K},{K,-K,K},{-K,K,K},{K,K,K}}; static const u8 cubf[6][4]={{0,1,2,3},{5,4,7,6},{4,0,6,2},{1,5,3,7},{4,5,0,1},{2,3,6,7}};
#define BOX(n,x0,x1,y0,y1,z0,z1) static const V3 n##v[9]={{x0,y0,z0},{x1,y0,z0},{x0,y1,z0},{x1,y1,z0},{x0,y0,z1},{x1,y0,z1},{x0,y1,z1},{x1,y1,z1}}; static const Model n={8,6,n##v,cubn,cubf}

/* ---- time and buttons nobody presses ---- */
static u32 hb,last; static u32 lines(void) { u16 n=R16(0x1110); hb+=(u16)(n-(u16)last); last=n; return hb; } /* lines of the television since the start: 263 for a picture */
static void vblank(void) { R32(0x1070)=~1u; while (!(R32(0x1070)&1)); lines(); }
static u32 flip; static int step,sc,rate=2; /* rate: how many pictures of the television one step lasts */ static void music(void);
#ifdef DEBUG
static u32 used,us[4],ug[4];
#endif
static void begin(void) { o=ot[buf]; pk=pkt[buf]; dmaclear(o,OTN); }
static void end(void) { area(OTN-1,0,fby(),320,240,0,fby()); u32 t;
#ifdef DEBUG
	{ u32 u=lines()-flip; if (u>used&&step>1&&step<STEPS[sc]) used=u; if (u>us[sc]&&step>1&&step<STEPS[sc]) us[sc]=u; gpuwait(); u=lines()-flip; if (u>ug[sc]&&step>1&&step<STEPS[sc]) ug[sc]=u; }
#endif
	gpuwait(); do { vblank(); t=lines(); } while (t-flip<263*rate-90); flip=t; GP1=0x05000000|(buf?0:240)<<10; GP1=0x04000002; MADR(2)=PHYS(&o[OTN-1]); BCR(2)=0; CHCR(2)=0x01000401; buf^=1; if (rate==2||step&1) music(); }

/* ---- sound: 24 voices ---- */
#define SPU(v,r) R16(0x1C00+(v)*16+(r))
static int beat,song; static const s16 PITCH[12]={4096,4340,4598,4871,5161,5468,5793,6137,6502,6889,7298,7732};
static int pitch(int n) { int p=PITCH[n%12],k=n/12; return k>4?p<<(k-4)>16383?16383:p<<(k-4):p>>(4-k); }
static void key(int v,int s,int p,int l,int r,int adsr1,int adsr2) { SPU(v,0)=l; SPU(v,2)=r; SPU(v,4)=p; SPU(v,6)=0x1000/8+spu_at[s]/8; SPU(v,8)=adsr1; SPU(v,10)=adsr2; if (v<16) R16(0x1D88)=1<<v; else R16(0x1D8A)=1<<(v-16); }
static void sound(void) { static const s16 rev[32]={0x00C0,0x0080, 0x5800,0x5000,-0x4800,0x4000,-0x3C00,0x5000,0x4C00,0x4800, 0x0C40,0x0B20,0x0920,0x0790,0x0A60,0x07E0, 0x0B21,0x0901, 0x0780,0x05C0,0x0610,0x0410,0x05C1,0x03A0,0x0400,0x0260,0x0240,0x0140, 0x4000,0x4000};
	R16(0x1DAA)=0; R16(0x1D80)=0; R16(0x1D82)=0; R16(0x1D84)=0x2000; R16(0x1D86)=0x2000; R16(0x1D8C)=0xFFFF; R16(0x1D8E)=0xFF; R32(0x1D90)=0; R32(0x1D94)=0; R32(0x1D98)=0; for (int v=0;v<24;v++) for (int r=0;r<16;r+=2) SPU(v,r)=0; R16(0x1DB0)=0; R16(0x1DB2)=0;
	R16(0x1DAA)=0x8000; R16(0x1DAC)=4; R16(0x1DA6)=0x1000/8; R16(0x1DAA)=0x8000|0x20; while ((R16(0x1DAE)&0x3F)!=0x20); R32(0x1014)=0x200931E1; MADR(4)=PHYS(spu); BCR(4)=(sizeof spu/64)<<16|16; CHCR(4)=0x01000201; while (CHCR(4)&0x01000000);
	R16(0x1DA2)=(0x80000-0x7000)/8; for (int i=0;i<32;i++) R16(0x1DC0+i*2)=rev[i]; R16(0x1DAA)=0xC080; R32(0x1D98)=0x00FF0FFF; }
static void volume(int v) { R16(0x1D80)=v; R16(0x1D82)=v; }
static const u8 CHORD[8][4]={{45,48,52,57},{41,45,48,53},{36,43,48,52},{43,47,50,55},{45,48,52,57},{41,45,50,53},{40,44,47,52},{45,48,52,57}}; static const s8 TUNE[64]={12,0,15,0,16,0,19,16, 17,0,12,0,9,0,12,0, 16,0,19,0,24,0,19,16, 14,0,19,0,23,0,14,0, 12,12,15,0,16,0,24,16, 17,0,21,0,26,0,21,0, 23,0,20,0,16,0,14,11, 12,0,16,0,21,0,24,0};
static void music(void) { if (!song) return; int s=beat++; if (s&3) return; s>>=2; int bar=s>>3&7,q=s&63; if (TUNE[q]) { int v=q&3; key(v,2,pitch(48+TUNE[q]),0x0A00,0x0600,0x8CC8,0x4FC9); key(4+v,0,pitch(60+TUNE[q])+6,0x0500,0x0900,0x8CC8,0x4FC9); }
	if (!(s&7)) for (int i=0;i<4;i++) key(8+i,1,pitch(CHORD[bar][i]+12),i&1?0x0C00:0x0500,i&1?0x0500:0x0C00,0xAE8F,0x5FCC); if (!(s&1)) key(12+(s>>1&1),0,pitch(CHORD[bar][0]-12+(s&2?12:0)),0x1200,0x1200,0x88C8,0x4FC8);
	if (!(s&3)) key(14,3,0x1000,0x2200,0x2200,0x80FF,0x1FC0); if ((s&3)==2) key(15,4,0x1000,0x1400,0x1600,0x80FF,0x1FC0); key(16+(s&1),4,0x2C00,0x0400,0x0500,0x80FF,0x1FC0); }
static void boom(int v) { static int n; n=n+1&3; key(18+n,5,0x0900+(rnd()&0x3FF),v,v,0x80FF,0x1FC0); }

/* ---- what all scenes share ---- */
typedef struct { s32 x,y,z; s16 a,v,ph,t,k,hit,vx,vy,vz,b; } Act; static Act act[32]; static int nact; static u32 ch,ck;
typedef struct { s32 x,y,z; s16 vx,vy,vz,life; u32 c; } Spark; static Spark spk[280]; static int nspk;
static void burst(s32 x,s32 y,s32 z,int n,u32 c,int v) { static int at; for (;n--;) { Spark* p=&spk[at]; at=at+1<nspk?at+1:0; p->x=x; p->y=y; p->z=z; p->vx=(rnd()&127)-64; p->vy=-(s32)(rnd()&127)+20; p->vz=(rnd()&127)-64; p->life=20+(rnd()&31); p->c=c; } boom(v); }
static void sparks(int floor,int size) { for (int i=0;i<nspk;i++) { Spark* p=&spk[i]; if (p->life<=0) continue; if (rate==2) { p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; p->vy+=5; p->life--; } else { p->x+=p->vx>>1; p->y+=p->vy>>1; p->z+=p->vz>>1; if (step&1) { p->vy+=5; p->life--; } } if (p->y>floor) { p->y=floor; p->vy=-p->vy*5/8; } int l=p->life>31?31:p->life; u32 c=p->c; sprite(p->x,p->y,p->z,size+(32-l)*2,7,((c&255)*l>>5)|((c>>8&255)*l>>5)<<8|((c>>16&255)*l>>5)<<16,1); } }
static void backdrop(int page,int yaw,int low) { int x=-(yaw*5/4%320)<<wide,n=255>>wide; /* corners have to stay below 1024 */ for (int i=0;i<2<<wide;i++,x+=320) { if (wide&&(x>=640||x<=-320)) continue; u32 uv=page<<15|(wide&&i&1?128:0); u32* p=pk; int y0=low-150; p[1]=0x2C808080; p[2]=XY(x,y0); p[3]=uv|SKYCLUT; p[4]=XY(x+320,y0); p[5]=(uv+n)|(11|1<<7)<<16; p[6]=XY(x,low+20); p[7]=uv+(127<<8); p[8]=XY(x+320,low+20); p[9]=uv+n+(127<<8); LINK(OTN-3,9); } }
static void hud(const char* n) { text(16,216,0x808080,n); box(3,200,218,104,8,0x60000000); box(3,201,219,102,6,0x60505050); box(2,201,219,1+step*101/STEPS[sc],6,0x6040C0FF); mode(3,10); }
#include "scenes.h"

/* ---- the run ---- */
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static int fps[4],low[4];
static void page(u32 c) { begin(); u32* p=pk; p[1]=0x02000000|c; p[2]=fby()<<16; p[3]=240<<16|WD; LINK(OTN-2,3); }
static u32 total; static void scene(int k) { u32 t0,from,t; int worst=999,sec; rate=2; for (int i=0;i<2;i++) { page(0); end(); } sc=k; u32 first=lines(); rate=k<2?1:2; sec=60/rate; memset(act,0,sizeof act); memset(spk,0,sizeof spk); rs=k*7919+1; step=0; cx=cy=cz=0; beat=0; song=1; CT(24,160<<16<<wide); CT(25,(k==0?110:k==1?108:112)<<16); CT(26,256);
	if (k==0) flight_in(); else if (k==1) race_in(); else if (k==2) crowd_in(); else battle_in(); t0=from=lines(); for (;step<STEPS[k];step++) { begin(); if (k==0) { flight(); flight_out(); } else if (k==1) { race(); race_out(); } else if (k==2) { crowd(); crowd_out(); } else { battle(); battle_out(); } end(); t=lines(); if (step%sec==sec-1) { int f=(sec*15780+(t-from)/2)/(t-from); if (f<worst) worst=f; from=t; } }
	fps[k]=(STEPS[k]*15780u*10+(lines()-t0)/2)/(lines()-t0); low[k]=worst; for (int i=0;i<nact;i++) { Act* a=&act[i]; ch=(ch<<1|ch>>31)^a->x; ck=(ck<<1|ck>>31)+a->y+ch; ch+=a->z*31+a->a; ck^=ch<<3; } ck+=rs; rate=2; if (PART>=0) return; while (lines()-first<165207u-200) { page(0); end(); } total+=lines()-first; }
/* ---- a button: the first controller, asked on the pages with text only */
static int swap(int v) { for (int i=0;i<4000&&!(R16(0x1044)&1);i++); *(volatile u8*)0x1F801040=v; for (int i=0;i<4000&&!(R16(0x1044)&2);i++); int r=*(volatile u8*)0x1F801040; for (int i=0;i<300;i++) (void)R16(0x1044); return r; }
static u32 buttons(void) { static u32 before=0xFFFF; R16(0x104A)=0x40; R16(0x104A)=0; R16(0x1048)=0x0D; R16(0x104E)=0x88; R16(0x104A)=0x1003; for (int i=0;i<300;i++) (void)R16(0x1044); swap(1); int id=swap(0x42),a=swap(0); u32 v=0; if (a==0x5A&&id!=0xFF) { v=swap(0); v|=swap(0)<<8; v^=0xFFFF; } R16(0x104A)=0; u32 n=v&~before; before=v; return n; } /* those pressed since the last time */
#define START 8
#define RIGHT 0x20
#define LEFT 0x80
static void level(int l) { wide=l>0;  lev=big=l; otn=l?1640:1304; farz=l?12700:9000; GP1=0x03000001; GP1=0x08000001|wide<<1; rate=2; for (int i=0;i<2;i++) { page(0); end(); } GP1=0x03000000; }
static u32 v; static char* secs(char* e,u32 l,int per) { return num(e,(l/16*160+per/2)/per,1); } /* lines of the television as seconds: 15734 are one */
static void result(void) { char b[16]; page(0x401808); text(24,14,0x40FFFF,"PLAYSTATION BENCHMARK: LEVEL"); text(256,14,0x40FFFF,num(b+16,lev+1,0)); text(24,36,0xE0A060,"SCENE        PS1 FPS    LOWEST"); for (int i=0;i<4;i++) { int y=52+i*12; text(24,y,0x808080,NAME[i]); char* p=num(b+16,fps[i],1); text(184-(int)(b+15-p)*8,y,0x808080,p); p=num(b+16,low[i],0); text(264-(int)(b+15-p)*8,y,0x808080,p); }
	text(24,106,0x808080,"AT FULL SPEED THIS RUN LASTS"); text(256,106,0x40FFFF,secs(b+16,total,15734)); text(24,118,0x808080,"SECONDS. YOUR SPEED IN PER CENT ="); { char* p=num(b+16,(total/16*1600+7867)/15734,0); text(24,130,0x40FFFF,p); text(24+(int)(b+15-p)*8,130,0x40FFFF," / SECONDS BY WATCH"); }
	if (lev<LEVELS-1) { text(24,150,0x40C0FF,"90 PER CENT OR MORE? THAT IS UP TO"); text(24,162,0x40C0FF,secs(b+16,total,14161)); text(64,162,0x40C0FF,"SECONDS. THEN PRESS START"); text(24,174,0x40C0FF,"FOR LEVEL 2, WHICH IS HARDER."); } else { text(24,150,0x40C0FF,"THE HARDEST LEVEL. LESS FPS THAN"); text(24,162,0x40C0FF,"60 60 30 30 IS THE CONSOLE'S LIMIT,"); text(24,174,0x40C0FF,"NOT A SLOW EMULATOR."); }
	text(24,194,0xE0A060,"SAME RUN CHECK"); for (int i=0;i<8;i++) { int q=v>>(28-i*4)&15; b[i]=q<10?'0'+q:'A'+q-10; } b[8]=0; text(152,194,0x808080,b); text(24,206,v==EXPECT[lev]?0x40C040:0x4040FF,v==EXPECT[lev]?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); text(24,222,0x906040,"VERSION 2"); mode(2,10);
#ifdef DEBUG
	for (int i=0;i<4;i++) { text(110+i*50,222,0x808080,num(b+16,us[i],0)); text(110+i*50,208,0x808080,num(b+16,ug[i],0)); }
#endif
	end(); }
int main(void) { R32(0x1074)=0; R32(0x1070)=0; R32(0x10F0)=0x0FEDCBA9; GP1=0; GP1=0x08000001; GP1=0x06C60260; GP1=0x07040010; GP1=0x04000002; R16(0x1114)=0x100; last=R16(0x1110); GP0=0xE6000000; GP0=0x02000000; GP0=0; GP0=479<<16|1008;
	load(640,0,64,256,atlas); load(704,0,128,256,sky); load(832,0,192,256,large); { static u16 c[256+16] __attribute__((aligned(4))); for (int i=0;i<256;i++) c[i]=i<13*16?atlas_pal[i]:0; load(320,480,256,1,c); load(512,481,256,1,sky_pal); } sound(); volume(0x3000); buf=0;
	for (int i=0;i<2;i++) { page(0); end(); } GP1=0x03000000;
#ifdef LEVEL
	level(LEVEL-1);
#endif
	if (PART>=0) for (;;) scene(PART);
	int l=lev; for (int i=0;i<120;i++) { u32 q=buttons(); if (q&LEFT&&l) l--; if (q&RIGHT&&l<LEVELS-1) l++; if (q&(LEFT|RIGHT)) i=0; if (q&START) break; char b[4]; page(0x401808); text(72,40,0x40FFFF,"PLAYSTATION BENCHMARK"); text(40,76,0x808080,"FOUR SCENES, 10 SECONDS EACH."); text(16,92,0x808080,"IT PLAYS BY ITSELF, NOTHING TO PRESS."); text(16,120,0xE0A060,"TAKE THE TIME WITH A WATCH FROM THE"); text(16,134,0xE0A060,"FIRST SCENE TO THE RESULT PAGE."); text(128,166,0x40C0FF,"LEVEL"); text(176,166,0x40C0FF,num(b+4,l+1,0)); text(64,180,0x808080,"LEFT AND RIGHT CHANGE IT"); text(16,214,0x906040,"VERSION 2"); mode(2,10); end(); }
	for (;;) { level(l); total=0; ch=ck=0; for (int k=0;k<4;k++) scene(k); v=ch^(ck<<7|ck>>25); song=0; R16(0x1D8C)=0xFFFF; R16(0x1D8E)=0xFF; int go=0; while (!go) { result(); go=buttons()&START&&l<LEVELS-1; } l++; } }
