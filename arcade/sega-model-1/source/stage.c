/* stage.c : Sega Model 1: V60 at 16 MHz, the 3D chips that read a list of orders, the plane of letters. Own work. With HOST the same file writes down on a PC which models, tints and haze the game is going to need */
#include "g.h"
#include "keys.h"
static int tex,state,first=1; static struct { u32 c; float from,to,k; int dark; } fog; static float sun[4]={0,1,0,.42f}; static u32 background,lights=1;
void stage_light(float x,float y,float z,float soft) { sun[0]=x; sun[1]=y; sun[2]=z; sun[3]=soft; ++lights; }
void stage_fog(u32 c,float from,float to) { fog.c=c; fog.from=from; fog.to=to; fog.k=1/(to-from); fog.dark=(c&255)<60; }
void stage_state(int id,int how) { tex=id; state=how; } void stage_clear(u32 c) { background=c; }
static float misty(float z) { float f; if (state&NOFOG) return 0; f=(z-fog.from)*fog.k; return f<0?0:f>1?1:f; }
static const u8 STEP[33]={0,0,1,1,1,1,1,2,2,2,2,2,3,3,3,3,3,3,4,4,4,4,4,5,5,5,5,5,5,5,5,5,5}; static int haze(float z) { s32 i; if (z<=fog.from||fog.dark||(state&NOFOG)) return 0; i=(s32)((z-fog.from)*fog.k*32); return STEP[i>32?32:i]; }
static s32 whole(float v) { return (s32)(v+(v<0?-.5f:.5f)); }
#define FX (FOCUS*496/640)
#define FY (FOCUS*384/480)
#ifdef HOST
void stage_order(int f) { }
#include "host.h"
#else
typedef volatile u16 vu16; typedef volatile u32 vu32; typedef volatile u8 vu8;
#define R32(a) (*(vu32*)(a))
#define R16(a) (*(vu16*)(a))
#define R8(a) (*(vu8*)(a))
#define DATA 0x00200000u
#define T16(a) (*(const u16*)(DATA+(a)))
#define T32(a) ((const u32*)(DATA+(a)))
#define BITS(f) (((union { float a; u32 b; }){f}).b)
/* many halves of words at once */
static inline void copy(void* d,const void* s,u32 n) { asm volatile("movch %0,%1,%2"::"r"(s),"r"(d),"r"(n):"s11","t3","memory"); }
/* ---- time: the interrupt counts the pictures of the screen (57.5 a second), a timer of 2048 / 16 MHz measures */
static volatile u32 beats; static u32 nmodel=1; void beat(void) { R8(0xE00000)=0x20; ++beats; }
static int still; /* older versions of MAME don't have the timer */
u32 stage_time(void) { static u32 last,sum; if (still) return beats*17384; u32 t=R16(0xE0000C); s32 d=last-t; if (d<0) d+=0xFFFF; last=t; sum+=d; return sum*128; }
void stage_idle(void) { } const char* stage_name(void) { return "MODEL 1"; }
/* ---- the list of orders for the 3D chips: 64 KB, one is written while the other is shown */
#define LISTEND 0xFE00
static u32 *p_,*end_; static int which; static u32 known; u32 lost,mostwords;
static void view(void) { u32* p=p_; p[0]=3; p[1]=0; p[2]=248; p[3]=230; p[4]=0; p[5]=38; p[6]=495; p[7]=422; p_=p+8; }
static void open_list(void) { u32* p=(u32*)(0x600000+which*0x10000); end_=(u32*)((u32)p+LISTEND); p[0]=9; p[1]=BITS(FX/4); p[2]=BITS(FY/4); p[3]=6; p[4]=1; p[5]=1; p[6]=255-107|107<<8; p_=p+7; known=0; first=0; view(); }
/* what comes after this is drawn over all before */ void stage_order(int n) { if (first&&n!=first) view(); first=n; }
static u32 key(int t,int h,int f) { u32 k=T16(AT_KEY(t,h,f)); int i; for (i=1;!k&&i<HAZES;++i) { if (f+i<HAZES) k=T16(AT_KEY(t,h,f+i)); if (!k&&f>=i) k=T16(AT_KEY(t,h,f-i)); } if (!k) k=T16(AT_KEY(t,0777,0)); return 0x40000+k*8; }
static void need(int t,int h,int f) { }
static void lamp(void) { u32* p=p_; known=lights; p[0]=0xA; p[1]=BITS(sun[0]); p[2]=BITS(sun[1]); p[3]=BITS(sun[2]); p_=p+4; }
int stage_model(const P3* P,const u16* I,int ni,u32 solid) { return nmodel++; }
void stage_mesh(int id,const float* m,u32 c) { int L,h=tint(c,&L),f; u32* p; u32 v; if (p_>end_) { ++lost; return; } f=haze(m[11]); if (fog.dark) L=(s32)(L*(1-misty(m[11]))); else if (f) L+=(255-L)*(s32)(HAZE[f]*256)>>8; if (known!=lights) lamp(); p=p_; v=(s32)(sun[3]*256)*L>>8; p[0]=6; p[1]=0; p[2]=1; p[3]=(L-v)|v<<8; p[4]=0xB; copy(p+5,m,24); p[17]=1; p[18]=key(id,h,f); p[19]=*T32(AT_MODEL(id)); p[20]=0; p_=p+21; }
void stage_put(int id,const float* m) { const u32* t=T32(AT_LAND(id)); u32* p; int f; if (p_>end_) { ++lost; return; } f=haze(m[11]); if (f>(int)t[3]) f=t[3]; if (known!=lights) lamp(); p=p_; p[0]=0xB; copy(p+1,m,24); p[13]=1; p[14]=t[1]+f*t[2]; p[15]=t[0]; p[16]=0; p_=p+17; }
/* smoke and fire: eight corners on the screen, or four when small */
static void disc(float x,float y,float z,float w,float h,int l,int hue,int f,int half) { u32* p=p_; u32 L=(u32)(l>>1)<<24,F=1|2<<8|(half?1<<13:0),Z=BITS(z); float k=1/z,a,b,X0,X1,X2,X3; if (p>end_) { ++lost; return; } x*=k*FX; y*=k*FY; w*=k*FX; h*=k*FY; if (w>400) w=400; if (h>400) h=400; p[0]=2; p[1]=key(CARDS,hue,f); p[2]=0; p[5]=Z; p[6]=0; p[9]=Z;
	if (w<4) { p[3]=BITS(x-w); p[4]=BITS(y); p[7]=BITS(x); p[8]=BITS(y-h); p[10]=F; p[11]=L; p[12]=0; p[13]=BITS(x); p[14]=BITS(y+h); p[15]=Z; p[16]=Z; p[17]=BITS(x+w); p[18]=BITS(y); p[19]=Z; p[20]=0; p_=p+21; return; }
	a=w*.4f; b=h*.4f; { u32 A=BITS(x-w),B=BITS(x-a),C=BITS(x+a),D=BITS(x+w),Y0=BITS(y+h),Y1=BITS(y+b),Y2=BITS(y-b),Y3=BITS(y-h);
	p[3]=A; p[4]=Y1; p[7]=A; p[8]=Y2; p[10]=F; p[11]=L; p[12]=0; p[13]=B; p[14]=Y0; p[15]=Z; p[16]=Z; p[17]=B; p[18]=Y3; p[19]=Z; p[20]=F; p[21]=L; p[22]=0; p[23]=C; p[24]=Y0; p[25]=Z; p[26]=Z; p[27]=C; p[28]=Y3; p[29]=Z; p[30]=F; p[31]=L; p[32]=0; p[33]=D; p[34]=Y1; p[35]=Z; p[36]=Z; p[37]=D; p[38]=Y2; p[39]=Z; p[40]=0; p_=p+41; } }
void stage_finish(void) { }
static u32 shown; static void flip(void) { u32 b=beats; *p_=0xF; if (b-shown<2) b=shown+1; while (beats==b||(s32)(beats-b)<0); shown=beats; R16(0x680000)=which*8; which^=1; open_list(); }
void stage_show(void) { static u32 ground=1; u32 n=(u32)p_&0xFFFF; if (n>mostwords) mostwords=n; if (background!=ground) { ground=background; R16(0x900000)=0x8000|(ground>>3&31)|(ground>>11&31)<<5|(ground>>19&31)<<10; } flip(); }
/* ---- letters: a plane of 62 by 48 squares, each with its own 8 by 8 points of 16 colours */
#define CHARS 0x781000u /* square 128 and on */
static void point(int x,int y,int c) { vu16* w; int s; if ((u32)x>495||(u32)y>383) return; w=(vu16*)(CHARS+((y>>3)*62+(x>>3))*32+(y&7)*4+(x>>1&2)); s=(3-(x&3))*4; *w=(*w&~(15<<s))|c<<s; }
void stage_wipe(void) { *(vu32*)CHARS=0; copy((void*)(CHARS+4),(void*)CHARS,62*48*16-2); }
void stage_area(int x,int y,int w,int h,int c) { int i,j; for (j=0;j<h;++j) for (i=0;i<w;++i) point(x+i,y+j,c); }
void stage_text(int x,int y,const char* t,int c) { int i,j; for (;*t;++t,x+=12) { const u32* q=T32(AT_LETTERS+((*t-32)&63)*72); if (*t!=' ') for (j=0;j<18;++j) { u32 r=*q++; for (i=0;r;r>>=2,++i) if (r&3) point(x+i,y+j,(r&3)==2?c:c+1); } } }
/* ---- sound: the sound board has its own processor and tune, it only gets signs */
static void say(u32 c) { int i; for (i=0;i<20000&&!(R8(0xC40002)&1);++i); R8(0xC40000)=c; }
void stage_tune(const s16* t,int n,const s16* b,int m) { say(0x81); } void stage_noise(int loud) { say(loud>150?0x91:0x90); } void stage_quiet(void) { say(0x80); }
/* ---- the start */
void board_main(void) { u32 i,k,n; R8(0xE00002)=0xFF; R8(0xE00000)=0x10; R16(0xE00006)=0; R16(0xE00008)=0xFFFF;
	for (i=0;i<0x10000;i+=4) R32(0x700000+i)=0; for (i=0;i<0x1000;i+=4) R32(0x780000+i)=0; stage_wipe(); for (k=0;k<48;++k) for (i=0;i<62;++i) R16(0x700000+(k*64+i)*2)=0x8000|(128+k*62+i); R16(0x70A00A)=0x8000; /* the plane beside it is off */
	{ static const u16 T[16]={0x8000,0xFFFF,0xCE73,0xA39F,0x9A10,0xFEEA,0xBDC8,0xD674,0xB18C,0xB38C,0x9E48,0xA95F,0x9CB0,0x9063,0x94AA,0x8000}; for (i=0;i<256;++i) for (k=0;k<16;++k) R16(0x900000+(i*16+k)*2)=T[k]; } for (i=0;i<1024;++i) R16(0x902000+i*2)=T16(AT_COLOURS+i*2);
	for (k=0;k<3;++k) for (n=0;n<32;++n) for (i=0;i<64;++i) R16(0x910000+(k*0x2000+n*256+i)*2)=(n*i+31)/63<<3;
	{ vu8* c=(vu8*)0xC40002; *c=0; *c=0; *c=0; *c=0x40; *c=0x4E; *c=0x37; }
	R32(0x600000)=0xF; R32(0x610000)=0xF; R16(0x680000)=0; R16(0x680002)=0x1F; R8(0xE00002)=0xFD; asm volatile("ints on"); which=1; open_list();
	/* the lists of colours go to the 3D chips' own memory, 15000 with each picture */ n=*T32(AT_LISTS); for (i=0;i<n;i+=k) { u32* p=(u32*)(0x600000+which*0x10000); u32 a=i*4; R16(0xE00004)=1|(a>>20)<<4; k=n-i; if (k>15000) k=15000; if (k>(0x100000-(a&0xFFFFF))/4) k=(0x100000-(a&0xFFFFF))/4; p[0]=4; p[1]=0x40000+i; p[2]=k-1; copy(p+3,(void*)(0x100000+(a&0xFFFFF)),k*2); p_=p+3+k; flip(); }
	k=beats; i=R16(0xE0000C); while (beats-k<20); if (R16(0xE0000C)==(u16)i) still=1; say(0x80); game(); for (;;); }
#endif
/* ---- the same for both */
void stage_card(float x,float y,float z,float w,float h,u32 c) { int H,f,l; float r=z*.8f+w,a=x<0?-x:x; if (a>r) return; H=tint(c,&l); f=haze(z); need(CARDS,H,f); if (fog.dark) l=(s32)(l*(1-misty(z))); else if (f) l+=(255-l)*(s32)(HAZE[f]*256)>>8; disc(x,y,z,w,h,l,H,f,c>>24<0xF0||(state&GLOW)); }
