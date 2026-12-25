/* PlayStation Benchmark, "You Are Being Measured": four scenes that always play the same, for the first PlayStation. It uses the hardware only: no library, no program of the console, no interrupts.
   Every scene is a fixed number of steps, 60 a second in FLIGHT and RACE, 30 in CROWD and BATTLE; each step is one picture. */
typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef volatile unsigned short vu16; typedef unsigned char u8; typedef signed char s8; typedef short s16; typedef int s32;
#include "data.h"
#ifndef PART
#define PART -1
#endif
#define CONSOLE "PLAYSTATION"
#include "load.h"
#ifdef GPUT
#define GPUT_ 1
#else
#define GPUT_ 0
#endif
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
#define LW3(p) __asm__ volatile("lwc2 $0,0(%0)\nlwc2 $1,4(%0)\nlwc2 $2,8(%0)\nlwc2 $3,12(%0)\nlwc2 $4,16(%0)\nlwc2 $5,20(%0)"::"r"(p))
#define GO(c) __asm__ volatile("nop\nnop\n.word 0x4A000000|" #c)
#define RTPS 0x0180001
#define RTPT 0x0280030
#define NCLIP 0x1400006
#define NCCT 0x118043F
#define DPCS 0x0780010
#define MVR 0x0486012
typedef struct { s16 m[9],pad; s32 t[3]; } M;
#define E(...) E_(__VA_ARGS__)
static s32 isin(int a) { return sint[a&1023]; } static s32 icos(int a) { return sint[(a&1023)+256]; }
static u32 rs; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16; }
static void setrot(const M* a) { const u32* w=(const u32*)a->m; CT(0,w[0]); CT(1,w[1]); CT(2,w[2]); CT(3,w[3]); CT(4,(s32)a->m[8]); }
static void settr(const M* a) { CT(5,a->t[0]); CT(6,a->t[1]); CT(7,a->t[2]); }
static void setlight(const M* a) { const u32* w=(const u32*)a->m; CT(8,w[0]); CT(9,w[1]); CT(10,w[2]); CT(11,w[3]); CT(12,(s32)a->m[8]); }
/* r = a * b, the turning part */
static void mmul(M* r,const M* a,const M* b) { setrot(a); for (int i=0;i<3;i++) { MT(0,(u16)b->m[i]|(u32)b->m[3+i]<<16); MT(1,b->m[6+i]); GO(0x0486012); s32 x=MF(9),y=MF(10),z=MF(11); r->m[i]=x; r->m[3+i]=y; r->m[6+i]=z; } }
static void mvec(const M* a,s32 x,s32 y,s32 z,s32* o) { setrot(a); MT(0,(x&0xFFFF)|y<<16); MT(1,z); GO(0x0486012); o[0]=MF(25); o[1]=MF(26); o[2]=MF(27); }
static void mvec_again(s32 x,s32 y,s32 z,s32* o) { MT(0,(x&0xFFFF)|y<<16); MT(1,z); GO(0x0486012); o[0]=MF(25); o[1]=MF(26); o[2]=MF(27); } /* with the turning of the last mvec */
static void turn(M* m,int ax,int ay,int az) { if (!(ax|az)) { s32 c=isin(ay),d=icos(ay); m->m[0]=d; m->m[1]=0; m->m[2]=c; m->m[3]=0; m->m[4]=4096; m->m[5]=0; m->m[6]=-c; m->m[7]=0; m->m[8]=d; return; } s32 a=isin(ax),b=icos(ax),c=isin(ay),d=icos(ay),e=isin(az),f=icos(az); /* y, then x, then z */
	s32 ca=c*a>>12,da=d*a>>12; m->m[0]=(d*f+ca*e)>>12; m->m[1]=(ca*f-d*e)>>12; m->m[2]=c*b>>12; m->m[3]=b*e>>12; m->m[4]=b*f>>12; m->m[5]=-a; m->m[6]=(da*e-c*f)>>12; m->m[7]=(da*f+c*e)>>12; m->m[8]=d*b>>12; }
static s32 farz=9000; static int wide; static M cam; static s32 cx,cy,cz; /* where the eye is and how it looks */
static void look(s32 x,s32 y,s32 z,int yaw,int pitch,int roll) { M t; turn(&t,-pitch,yaw,roll); for (int i=0;i<3;i++) for (int j=0;j<3;j++) cam.m[i*3+j]=t.m[j*3+i]<<(i?0:wide); cx=x; cy=y; cz=z; cam.t[0]=cam.t[1]=cam.t[2]=0; setrot(&cam); settr(&cam); }
/* ---- the picture unit ---- */
#define OTN 1640
#define OTM 1640
#define PKW 60000
#define FAR 264 /* 0 to 7: letters and bars; 8 to 263: the mirror; from FAR on: the scene */
static u32 ot[2][OTM], pkt[2][PKW]; static u32 *pk,*o; static int buf;
#define LINK(z,n) (pk[0]=(n)<<24|(o[z]&0xFFFFFF),o[z]=PHYS(pk),pk+=(n)+1)
#define CLUT(n) (((480+((n)>>4))<<6|(20+((n)&15)))<<16)
#define FONT CLUT(24)
#define TP(abr) ((10|(abr)<<5)<<16)
static int wide; /* 1: 640 points across, drawn as 320 for the hands of this program */
#define WD (320<<wide)
#define CELL(n) (((n)&1)<<7|((n)>>1&1)<<15)
#define TQ(n,abr) (((n)<12?13+((n)>>2):26+((n)-12>>2))|(abr)<<5)<<16
#define CS 127
#define SKYCLUT ((482<<6|20)<<16)
static void gpuwait(void) { while (CHCR(2)&0x01000000); while (!(GPUSTAT&0x04000000)); }
static void load(int x,int y,int w,int h,const void* p) { gpuwait(); GP1=0x04000000; GP0=0xA0000000; GP0=y<<16|x; GP0=h<<16|w; GP1=0x04000002; MADR(2)=PHYS(p); BCR(2)=(w*h/32)<<16|16; CHCR(2)=0x01000201; gpuwait(); }
static void dmaclear(u32* p,int n) { MADR(6)=PHYS(p+n-1); BCR(6)=n; CHCR(6)=0x11000002; while (CHCR(6)&0x01000000); }
static void area(int z,int x,int y,int w,int h,int ox,int oy) { x<<=wide; w<<=wide; ox<<=wide; u32* p=pk; p[1]=0xE3000000|y<<10|x; p[2]=0xE4000000|(y+h-1)<<10|(x+w-1); p[3]=0xE5000000|(oy&0x7FF)<<11|(ox&0x7FF); LINK(z,3); }
static int fby(void) { return buf?240:0; }
static void box(int z,int x,int y,int w,int h,u32 c) { x<<=wide; w<<=wide; u32* p=pk; p[1]=c; p[2]=y<<16|(x&0xFFFF); p[3]=h<<16|w; LINK(z,3); }
static void mode(int z,u32 tp) { pk[1]=0xE1000400|tp; LINK(z,1); }
static void text(int x,int y,u32 c,const char* t) { for (;*t;t++,x+=8) { int q=*t-32; if (q<=0||q>63) continue; u32* p=pk; if (wide) { u32 t=192+(q>>5)*10<<8|(q&31)<<3,X=x*2; p[1]=0x2C000000|c; p[2]=y<<16|X; p[3]=FONT|t; p[4]=y<<16|X+16; p[5]=TP(0)|t+(q%32==31?7:8); p[6]=y+10<<16|X; p[7]=t+(10<<8); p[8]=y+10<<16|X+16; p[9]=t+(10<<8)+(q%32==31?7:8); LINK(2,9); continue; } p[1]=0x64000000|c; p[2]=y<<16|(x&0xFFFF); p[3]=FONT|(192+(q>>5)*10)<<8|(q&31)<<3; p[4]=10<<16|8; LINK(2,4); } }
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

/* a thing made of points and faces, with its light already in it. r: how it stands in the world; its columns may be longer or shorter than 1 */
#define PAD 0x1F800000 /* the fast kilobyte inside the processor */
#define sxy ((u32*)PAD)
#define szz ((u16*)(PAD+512))
static void eye(void) { setrot(&cam); settr(&cam); }
static int big=4096; static void size(M* m,int x,int y,int z) { for (int i=0;i<9;i+=3) { m->m[i]=m->m[i]*x>>12; m->m[i+1]=m->m[i+1]*y>>12; m->m[i+2]=m->m[i+2]*z>>12; } big=x>y?x:y; if (z>big) big=z; }
static void place(M* m,s32 x,s32 y,s32 z) { m->t[0]=x; m->t[1]=y; m->t[2]=z; }
/* the faces of one part. in: all of it is in the picture, so nothing has to be cut; near_: some of it may be too close */
#define IDX u32 q=f[0]; int A=q&255,B=q>>8&255,C=q>>16&255,D=q>>24; u32 a=sxy[A],b=sxy[B],c=sxy[C]; if (side(a,b,c)<=0) continue
#define SKIP(d) if (!in) { if (out4(a,b,c,d)) continue; if (near_&&(szz[A]<110||szz[B]<110||szz[C]<110)) continue; }
#define DEPTH(sum) (in?FAR+((sum)>>5):depth((sum)>>2))
#define FAST(z,n) (P[0]=(n)<<24|(O[z]&0xFFFFFF),O[z]=PHYS(P),P+=(n)+1)
static inline __attribute__((always_inline)) void faces(const Part* m,const int in,const int near_) { const u32 *f=m->f,*fe; u32 *e,*P=pk,*const O=o;
	for (fe=f+m->g4*5;f<fe;f+=5) { IDX; u32 dd=sxy[D]; SKIP(dd); if (!in&&near_&&szz[D]<110) continue; e=P; e[1]=0x38000000|f[1]; e[2]=a; e[3]=f[2]; e[4]=b; e[5]=f[3]; e[6]=c; e[7]=f[4]; e[8]=dd; int o_=DEPTH(szz[A]+szz[B]+szz[C]+szz[D]); FAST(o_,8); }
	for (fe=f+m->g3*4;f<fe;f+=4) { IDX; (void)D; SKIP(c); e=P; e[1]=0x30000000|f[1]; e[2]=a; e[3]=f[2]; e[4]=b; e[5]=f[3]; e[6]=c; int o_=DEPTH(szz[A]+szz[B]+2*szz[C]); FAST(o_,6); }
	for (fe=f+m->t4*8;f<fe;f+=8) { IDX; u32 dd=sxy[D]; SKIP(dd); if (!in&&near_&&szz[D]<110) continue; e=P; u32 u=f[7]; e[1]=0x3C000000|f[1]; e[2]=a; e[3]=f[5]; e[4]=f[2]; e[5]=b; e[6]=f[6]; e[7]=f[3]; e[8]=c; e[9]=u; e[10]=f[4]; e[11]=dd; e[12]=u>>16; int o_=DEPTH(szz[A]+szz[B]+szz[C]+szz[D]); FAST(o_,12); }
	for (fe=f+m->t3*7;f<fe;f+=7) { IDX; (void)D; SKIP(c); e=P; e[1]=0x34000000|f[1]; e[2]=a; e[3]=f[4]; e[4]=f[2]; e[5]=b; e[6]=f[5]; e[7]=f[3]; e[8]=c; e[9]=f[6]; int o_=DEPTH(szz[A]+szz[B]+2*szz[C]); FAST(o_,9); } 
	pk=P; }
static void thing(const Thing* t,const M* r) { M* const w=(M*)(PAD+768); /* the turning of the eye always lies in the geometry unit here */ s32 x=r->t[0]-cx,y=r->t[1]-cy,z=r->t[2]-cz; int reach=t->reach*big>>12; big=4096; if (x>15000||x<-15000||z>15000||z<-15000) return; MT(0,(x&0xFFFF)|y<<16); MT(1,z); GO(0x0486012); w->t[0]=MF(25); w->t[1]=MF(26); w->t[2]=MF(27); s32 d=w->t[2],qx=(w->t[0]<0?-w->t[0]:w->t[0])>>wide,qy=w->t[1]<0?-w->t[1]:w->t[1]; if (d+reach<130||d-reach>farz||qx>(d+reach)*5/8+reach||qy>(d+reach)/2+reach) return;
	s32 n=d-reach; int in=n>140&&d+reach<10900&&qx+reach<n*5/8&&qy+reach<n*15/32,near_=n<140; for (int i=0;i<3;i++) { MT(0,(u16)r->m[i]|(u32)r->m[3+i]<<16); MT(1,r->m[6+i]); GO(0x0486012); s32 a=MF(9),b=MF(10),e=MF(11); w->m[i]=a; w->m[3+i]=b; w->m[6+i]=e; } setrot(w); settr(w);
	for (int k=0;k<t->n;k++) { const Part* m=&t->p[k]; const V3* p=m->v; u32* s=sxy; u16* h=szz; for (int i=m->nv;i>0;i-=3,p+=3,s+=3,h+=3) { LW3(p); GO(0x0280030); SW(12,s); SW(13,s+1); SW(14,s+2); h[0]=MF(17); h[1]=MF(18); h[2]=MF(19); }
		if (in) faces(m,1,0); else faces(m,0,1); } (void)near_; eye(); }

/* ---- time ---- */
static u32 hb,last; static u32 lines(void) { u16 n=R16(0x1110); hb+=(u16)(n-(u16)last); last=n; return hb; } /* lines of the television since the start: 263 for a picture */
static void vblank(void) { R32(0x1070)=~1u; while (!(R32(0x1070)&1)); lines(); }
static u32 flip; static int step,sc,rate=2,unit=2,now,half_; /* unit: how many pictures of the television one step of the movement lasts */ /* rate: how many pictures of the television one step lasts */ static void music(void);
#ifdef DEBUG
static u32 used,us[4],ug[4],pf[4][10],pl;
#define T(i) { u32 l_=lines(); pf[sc][i]+=l_-pl; pl=l_; }
#endif
#ifndef T
#define T(i)
#endif
static int film_new; static void film_show(void); static void begin(void) { o=ot[buf]; pk=pkt[buf]; dmaclear(o,OTN); }
static void end(void) { area(OTN-1,0,fby(),320,240,0,fby()); u32 t;
#ifdef DEBUG
	{ u32 u=lines()-flip; if (u>used&&step>1&&rate==1&&step<STEPS[sc]) used=u; if (u>us[sc]&&step>1&&rate==1&&step<STEPS[sc]) us[sc]=u; gpuwait(); u=lines()-flip; if (!GPUT_&&u>ug[sc]&&step>1&&rate==1&&step<STEPS[sc]) ug[sc]=u; }
#endif
	gpuwait(); do { vblank(); t=lines(); } while (t-flip<263*rate-90); flip=t; if (film_new) film_show(); GP1=0x05000000|(buf?0:240)<<10; GP1=0x04000002; MADR(2)=PHYS(&o[OTN-1]); BCR(2)=0; CHCR(2)=0x01000401; buf^=1;
#ifdef GPUT
	{ u32 a=lines(); gpuwait(); a=lines()-a; if (a>ug[sc]&&step>1&&rate==1&&step<STEPS[sc]) ug[sc]=a; }
#endif
	 if (rate==2||!half_) music(); }

/* ---- sound: 24 voices ---- */
#define SPU(v,r) R16(0x1C00+(v)*16+(r))
static int beat,song; static u32 rs2; static int rnd2(void) { rs2=rs2*1103515245u+12345u; return rs2>>16; } /* a second dice, for sounds only */ static const s16 PITCH[12]={4096,4340,4598,4871,5161,5468,5793,6137,6502,6889,7298,7732};
static int pitch(int n) { int p=PITCH[n%12],k=n/12; return k>4?p<<(k-4)>16383?16383:p<<(k-4):p>>(4-k); }
static void key(int v,int s,int p,int l,int r,int adsr1,int adsr2) { SPU(v,0)=l; SPU(v,2)=r; SPU(v,4)=p; SPU(v,6)=0x1000/8+spu_at[s]; SPU(v,8)=adsr1; SPU(v,10)=adsr2; if (v<16) R16(0x1D88)=1<<v; else R16(0x1D8A)=1<<(v-16); }
static void sound(void) { static const s16 rev[32]={0x00C0,0x0080, 0x5800,0x5000,-0x4800,0x4000,-0x3C00,0x5000,0x4C00,0x4800, 0x0C40,0x0B20,0x0920,0x0790,0x0A60,0x07E0, 0x0B21,0x0901, 0x0780,0x05C0,0x0610,0x0410,0x05C1,0x03A0,0x0400,0x0260,0x0240,0x0140, 0x4000,0x4000};
	R16(0x1DAA)=0; R16(0x1D80)=0; R16(0x1D82)=0; R16(0x1D84)=0x2000; R16(0x1D86)=0x2000; R16(0x1D8C)=0xFFFF; R16(0x1D8E)=0xFF; R32(0x1D90)=0; R32(0x1D94)=0; R32(0x1D98)=0; for (int v=0;v<24;v++) for (int r=0;r<16;r+=2) SPU(v,r)=0; R16(0x1DB0)=0; R16(0x1DB2)=0;
	R16(0x1DAA)=0x8000; R16(0x1DAC)=4; R16(0x1DA6)=0x1000/8; R16(0x1DAA)=0x8000|0x20; while ((R16(0x1DAE)&0x3F)!=0x20); R32(0x1014)=0x200931E1; MADR(4)=PHYS(spu); BCR(4)=(sizeof spu/64)<<16|16; CHCR(4)=0x01000201; while (CHCR(4)&0x01000000);
	R16(0x1DA2)=(0x80000-0x7000)/8; for (int i=0;i<32;i++) R16(0x1DC0+i*2)=rev[i]; R16(0x1DAA)=0xC081; R32(0x1D98)=0x00FF0FFF; }
/* the level: every scene comes out of the emulators at about -20 LUFS, with the disc and without */
#define LEVEL 0x3A00
#define EFFECT 45 /* per cent: a meow or a bang stays below the music */
static const u8 ALONE[4]={34,34,51,30};
static void volume(int v) { R16(0x1D80)=v; R16(0x1D82)=v; }
/* our own death metal: a bar is 16 steps. a..: the lowest string held with the hand; A..: a chord; 1..: a high, fast one; #: the bad chord; -: silence. Letters go up in half tones */
typedef struct { const char *gt,*dr; } Bar; /* k both feet, s snare, c crash, b foot and cymbal, x snare and cymbal, h cymbal */
static const Bar RIFF[4][8]={
 {{"A.......B.......","c.k.k.k.s.k.k.k."},{"#.......A...G.F.","k.k.k.k.s.k.k.k."},{"A.......B.......","c.k.k.k.s.k.k.k."},{"D.......#.......","k.k.k.k.s.kkkkss"},{"aaaaaaaabbbbdddd","ckkkxkkkkkkkxkkk"},{"aaaaaaaaeeeebbbb","kkkkxkkkkkkkxkkk"},{"A...............","c..............."},{"A.B.#...E.D.B...","c.k.x.k.c.k.xsss"}},
 {{"aAaaBaaaDaaaBaab","ckkkskkkkkkkskkk"},{"aAaaBaaaGaaaFaaa","kkkkskkkkkkkskkk"},{"aAaaBaaaDaaaBaab","ckkkskkkkkkkskkk"},{"a#aaa#aaE.D.B.#.","kkkkskkkkkkksss."},{"6666777799997777","xbxbxbxbxbxbxbxb"},{"6666777744443333","xbxbxbxbxbxbxbxb"},{"A...............","c..............."},{"aAaaBaaaE.D.B.#.","ckkkskkkc.k.xsss"}},
 {{"a.....d.....f...","h..hh..hh..hh..h"},{"g.....f.....d...","h..hh..hh..hh..h"},{"a.....d.....g...","h..hh..hh..hh..h"},{"h.....e.........","h..hh.h.k.s.c..."},{"................","................"},{"................","................"},{"................","................"},{"aaaaaaaaaaaaaaaa","kkkkkkkkkkkkkkkk"}},
 {{"1111111122221111","cbxbxbxbxbxbxbxb"},{"1111111155554444","xbxbxbxbxbxbxbxb"},{"1111111122221111","cbxbxbxbxbxbxbxb"},{"7777666644442222","xbxbxbxbxbxbssss"},{"A...a.aaB...b.bb","c.kkx.kkc.kkx.kk"},{"#...a.aaE.D.B...","c.kkx.kkc.k.xsss"},{"A.aaaaa#.aaaaaB.","c.kkkkkc.kkkkkc."},{"aaaabbbbddddeeee","kkkkxkkkkkkkxsss"}}};
static int cd_ok; static void hit(int v,int s,int p,int vol) { if (cd_ok&&song) vol=vol*EFFECT/100; key(v,s,p,vol,vol,0x80FF,0x1FC0); }
#define P16 1486 /* 16000 a second */
static int half(int n) { return P16*pitch(48+n)/4096; }
static void chugs(int c) { static int side; int s,n,l=0x2100; if (c=='-') { SPU(0,0)=SPU(0,2)=SPU(1,0)=SPU(1,2)=0; return; } if (c>='a'&&c<='z') s=0,n=c-'a'; else if (c>='A'&&c<='Z') s=1,n=c-'A'; else if (c=='#') s=2,n=0; else s=3,n=c-'1',l=0x1C00; int p=half(n); side^=1; key(0,s,p,l,0x0300,0x80FF,0x1FC0); key(1,s,p*1009/1000,0x0300,l,0x80FF,0x1FC0); key(2,8,pitch(s==3?21+n:9+n)*3/5,s?0x0D00:0x1000,s?0x0D00:0x1000,s==1||s==2?0x80C4:0x80C2,0x9FC6); }
static void music(void) { if (cd_ok) { beat=step*unit*8/60; return; } if (!song) return; int s=beat++; if (s&1) return; s>>=1; int bar=s>>4,q=s&15; const Bar* b=&RIFF[song-1][bar&7]; int g=b->gt[q],d=b->dr[q]; if (g!='.') chugs(g);
	if (d=='k'||d=='b'||d=='c') hit(5,4,P16,0x2A00); if (d=='s'||d=='x') hit(6,5,P16+(rnd2()&31),0x2300); if (d=='h'||d=='b'||d=='x') hit(7,6,P16+(q&3)*40,d=='h'?0x1000:0x0B00); if (d=='c') { key(8,7,P16,0x1C00,0x1200,0x80FF,0x1FC0); }
	if (song!=3) { if (q==0&&(bar&7)==(song==4?0:4)) hit(9,10,P16*3/4,0x3000); if ((bar&7)==5&&q==8) hit(9,10,P16*5/8,0x2C00); /* it clears its throat */ if ((bar&7)==6) { if (q==2) chugs('-'); if (q==5) hit(9,10,P16*7/4,0x2200); if (q==9) hit(9,10,P16*3/2,0x2600); } } }
/* the music: track 2 of the disc. The single file has no disc: there the riffs above are played by the sound unit itself */
#define CD(r) (*(volatile u8*)(0x1F801800+(r)))
static u8 answer[8];
static int cd_wait(void) { for (int n=0;n<240;n++) { u32 t=lines(); while (lines()-t<66) { CD(0)=1; int i=CD(3)&7; if (i) { for (int k=0;k<8&&CD(0)&0x20;k++) answer[k]=CD(1); int s=answer[0]; CD(0)=1; CD(3)=0x1F; for (volatile int k=0;k<200;k++); return i==5?-1:s<<4|i; } } } return -1; }
static int cd(int c,int n,int a,int b,int e) { for (int k=0;k<20000&&CD(0)&0x80;k++); CD(0)=1; CD(3)=0x5F; CD(2)=0; CD(0)=0; if (n>0) CD(2)=a; if (n>1) CD(2)=b; if (n>2) CD(2)=e; CD(1)=c; return cd_wait(); }
static int cd_ready(void) { cd(0x0A,0,0,0,0); if (cd_wait()<0) return 0; if (cd(0x0E,1,0x03,0,0)<0) return 0; cd(0x0C,0,0,0,0); CD(0)=2; CD(2)=0x80; CD(3)=0; CD(0)=3; CD(1)=0x80; CD(2)=0; CD(3)=0x20; R16(0x1DB0)=0x7FFF; R16(0x1DB2)=0x7FFF; if (cd(0x13,0,0,0,0)<0||answer[2]!=2) return 0; /* a disc with two tracks? Some emulators answer without any disc */ if (cd(0x14,1,2,0,0)<0) return 0; if (cd(0x02,3,answer[1],answer[2],0)<0||cd(0x16,0,0,0,0)<0) return 0; cd_wait(); return 1; } /* stands at the start of the track */
static void boom(int v) { static int n; if (cd_ok) v=v*EFFECT/100; n=n+1&3; key(18+n,15,0x0700+(rnd()&0x3FF),v,v,0x80FF,0x1FC0); }

/* ---- what all scenes share ---- */
typedef struct { s32 x,y,z; s16 a,v,ph,t,k,hit,vx,vy,vz,b; } Act; static Act act[7+MORE(48)]; static int nact; static u32 ch,ck;
typedef struct { s32 x,y,z; s16 vx,vy,vz,life; u32 c; } Spark; static Spark spk[MORE(400)]; static int nspk;
static void burst(s32 x,s32 y,s32 z,int n,u32 c,int v) { static int at; for (;n--;) { Spark* p=&spk[at]; at=at+1<nspk?at+1:0; p->x=x; p->y=y; p->z=z; p->vx=(rnd()&127)-64; p->vy=-(s32)(rnd()&127)+20; p->vz=(rnd()&127)-64; p->life=20+(rnd()&31); p->c=c; } boom(v); }
static void sparks(int floor,int size) { for (int i=0;i<nspk;i++) { Spark* p=&spk[i]; if (p->life<=0) continue; if (rate==2) { p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; p->vy+=5; p->life--; } else { p->x+=p->vx>>1; p->y+=p->vy>>1; p->z+=p->vz>>1; if (!half_) { p->vy+=5; p->life--; } } if (p->y>floor) { p->y=floor; p->vy=-p->vy*5/8; } int l=p->life>31?31:p->life; u32 c=p->c; sprite(p->x,p->y,p->z,size+(32-l)*2,7,((c&255)*l>>5)|((c>>8&255)*l>>5)<<8|((c>>16&255)*l>>5)<<16,1); } }
#define GOLD 0x206880
#define BONE 0x647278
#define PINKT 0x463870
#define DIMT 0x504050
static void large_text(int x,int y,u32 c,const char* t) { for (;*t;t++,x+=11) { int q=*t-32; if (q<=0||q>63) continue; u32 v=192+(q>>5)*10<<8|(q&31)<<3,X=x<<wide,W=11<<wide; int e=q%32==31?7:8; u32* p=pk; p[1]=0x2C000000|c; p[2]=y<<16|X; p[3]=FONT|v; p[4]=y<<16|X+W; p[5]=TP(0)|v+e; p[6]=y+16<<16|X; p[7]=v+(10<<8); p[8]=y+16<<16|X+W; p[9]=v+(10<<8)+e; LINK(2,9); } }
static void centre(int y,u32 c,const char* t) { int n=0; while (t[n]) n++; text(160-n*4,y,c,t); }
static void say(int a,int b,const char* t) { if (step<a||step>=b) return; centre(206,BONE,t); int n=0; while (t[n]) n++; for (int i=0;i<4;i++) text(160-n*4+(i&1?1:-1),206+(i&2?1:-1),0x181018,t); }
static void hud(const char* n) { text(16,14,GOLD,n); box(3,236,17,68,6,0x60100818); box(2,237,18,1+step*66/STEPS[sc],4,0x6040D0FF); mode(3,10); }
#include "draw.h"
#include "scenes.h"

/* the next film picture goes to the picture unit between two pictures of the scene, when that is idle, 30 times a second */
static void film_show(void) { film_new=0; while (CHCR(1)&0x01000000); for (int x=0;x<10;x++) load(832+x*16,256+wallv,16,112,picture+x*896); film_go(++shown>>1&15); }
/* ---- the run ---- */
static const int unitn[4]={1,1,1,1};
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static int fps[4],low[4];
static void page(u32 c) { begin(); u32* p=pk; p[1]=0x02000000|c; p[2]=fby()<<16; p[3]=240<<16|WD; LINK(OTN-2,3); }
static u32 total; static void scene(int k) { u32 t0,from,t; int worst=999; rate=2; for (int i=0;i<2;i++) { page(0); end(); } sc=k; u32 first=lines(); unit=k<2?1:2; memset(act,0,sizeof act); memset(spk,0,sizeof spk); rs=k*7919+1; step=0; cx=cy=cz=0; beat=0; song=k+1; rs2=k; volume(cd_ok?LEVEL:LEVEL*ALONE[k]/100);
	if (k==0) flight_in(); else if (k==1) race_in(); else if (k==2) crowd_in(); else battle_in(); rate=1; t0=from=lines();
	int n=0; for (;step<STEPS[k];step++) { static Act was[7+MORE(48)],is[7+MORE(48)]; if (k>1) memcpy(was,act,sizeof act); T(9); if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle(); T(0); if (k>1) { memcpy(is,act,sizeof act); for (int i=0;i<nact;i++) { Act *a=&act[i],*b=&was[i]; a->x=a->x+b->x>>1; a->y=a->y+b->y>>1; a->z=a->z+b->z>>1; a->a=b->a+(((a->a-b->a+512&1023)-512)>>1); } }
		for (int p=0;p<unit;p++) { half_=k>1?!p:step&1; now=k>1?step*2+p:step; if (k>1&&p) memcpy(act,is,sizeof act); begin(); T(9); film_step(); if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); end(); if (++n%60==0) { t=lines(); int f=(60*15780+(t-from)/2)/(t-from); if (f<worst) worst=f; from=t; } } }
	fps[k]=(600*15780u*10+(lines()-t0)/2)/(lines()-t0); low[k]=worst; for (int i=0;i<nact;i++) { Act* a=&act[i]; ch=(ch<<1|ch>>31)^a->x; ck=(ck<<1|ck>>31)+a->y+ch; ch+=a->z*31+a->a; ck^=ch<<3; } ck+=rs; rate=2; if (PART>=0) return; while (lines()-first<165207u-200) { page(0); end(); } total+=lines()-first; }
static void screen(void) { wide=0; CT(24,160<<16<<wide); CT(25,120<<16); CT(26,256); farz=12700; GP1=0x03000001; GP1=0x08000001|wide<<1; rate=2; for (int i=0;i<2;i++) { page(0); end(); } GP1=0x03000000; }
static u32 v; static char* secs(char* e,u32 l,int per) { return num(e,(l/16*160+per/2)/per,1); } /* lines of the television as seconds: 15734 are one */
static void result(void) { char b[16]; begin(); mouth(); { u32* p=pk; mode(3,2<<5|10); p=pk; p[1]=0x62686868; p[2]=XY(38<<wide,6); p[3]=228<<16|244<<wide; LINK(3,3); p=pk; p[1]=0x62686868; p[2]=XY(38<<wide,6); p[3]=228<<16|244<<wide; LINK(3,3); mode(3,2<<5|10); } large_text(39,12,GOLD,"YOU HAVE BEEN MEASURED"); text(56,40,DIMT,"SCENE     PS1 FPS   LOWEST"); for (int i=0;i<4;i++) { int y=54+i*12; text(56,y,BONE,NAME[i]); char* p=num(b+16,fps[i],1); text(192-(int)(b+15-p)*8,y,BONE,p); p=num(b+16,low[i],0); text(264-(int)(b+15-p)*8,y,BONE,p); }
	text(56,112,BONE,"FULL SPEED"); text(264-(int)4*8,112,GOLD,secs(b+16,total,15734)); text(144,112,DIMT,"SECONDS"); { char* p=num(b+16,(total/16*1600+7867)/15734,0); text(56,126,BONE,"YOUR SPEED"); text(144,126,GOLD,p); text(144+(int)(b+15-p)*8,126,GOLD," / SECONDS"); }
	text(56,148,BONE,"SAME RUN CHECK"); for (int i=0;i<8;i++) { int q=v>>(28-i*4)&15; b[i]=q<10?'0'+q:'A'+q-10; } b[8]=0; text(200,148,v==EXPECT?0x286864:0x2828A0,b); text(56,160,v==EXPECT?0x286864:0x2828A0,v==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); centre(186,PINKT,"THAT IS ALL OF YOU."); text(56,214,DIMT,"PLAYSTATION"); text(56+17*8,214,DIMT,"VERSION " VERSION); mode(2,10);
#ifdef DEBUG
	for (int i=0;i<4;i++) { text(100+i*50,200,0x808080,num(b+16,us[i],0)); text(100+i*50,172,0x808080,num(b+16,ug[i],0)); }
#endif
	end(); }
int main(void) { R32(0x1074)=0; R32(0x1070)=0; R32(0x10F0)=0x0FEDCBA9; GP1=0; GP1=0x08000001; GP1=0x06C60260; GP1=0x07040010; GP1=0x04000002; R16(0x1114)=0x100; last=R16(0x1110); GP0=0xE6000000; GP0=0x02000000; GP0=0; GP0=479<<16|1008;
	load(640,192,64,64,letters); load(704,0,128,256,sky_pic); load(832,0,192,256,large); load(640,256,192,256,large2); load(320,480,256,1,large_pal); { static u16 c[256] __attribute__((aligned(4))); for (int i=0;i<128;i++) c[i]=large_pal[256+i]; for (int i=0;i<16;i++) c[128+i]=font_pal[i]; load(320,481,256,1,c); } load(320,482,256,1,sky_pal); sound(); volume(LEVEL); buf=0;
	for (int i=0;i<2;i++) { page(0); end(); } screen(); film_in(); film_go(0);
	if (PART>=0) for (;;) scene(PART);
	cd_ok=cd_ready(); last=R16(0x1110); if (cd_ok) cd(0x03,0,0,0,0); flip=lines(); hit(9,12,P16*2/3,0x2000); rate=1; for (now=0;now<240;now++) { step=now>>1; half_=now&1; begin(); title(); end(); }
	screen(); total=0; ch=ck=0; for (int k=0;k<4;k++) scene(k); v=ch^(ck<<7|ck>>25); song=0; volume(LEVEL); for (int i=0;i<18;i++) if (i!=8) SPU(i,0)=SPU(i,2)=0; hit(9,11,P16*2/3,0x2400); rate=1; now=0; for (;;) { step=now>>1; result(); if (++now>16383) now-=4096; } }
