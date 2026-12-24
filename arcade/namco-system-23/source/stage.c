/* stage.c : Namco System 23: R4650 at 166 MHz, the 3D chips C435 and C404, own work. With HOST the same file writes down on a PC which models, tints and haze the game is going to need */
#include "g.h"
#include "keys.h"
typedef volatile u16 vu16; typedef volatile u32 vu32;
static int tex,state,first=1,tex0; static float back; static struct { u32 c; float from,to; int dark; } fog; static float light[4]={0,1,0,.42f}; static u32 background;
void stage_light(float x,float y,float z,float soft) { light[0]=x; light[1]=y; light[2]=z; light[3]=soft; }
void stage_fog(u32 c,float from,float to) { fog.c=c; fog.from=from; fog.to=to; fog.dark=(c&255)<60; }
void stage_state(int id,int how) { tex=id; state=how; } void stage_order(int f,float b) { first=f; back=b; } void stage_clear(u32 c) { background=c; }
static float misty(float z) { float f; if (state&NOFOG) return 0; f=(z-fog.from)/(fog.to-fog.from+.001f); return f<0?0:f>1?1:f; }
static int haze(float z) { float f; if (fog.dark) return 0; f=misty(z); { int i=0; while (i<HAZES-1&&f>(HAZE[i]+HAZE[i+1])*.5f) ++i; return i; } }
static s32 clip(s32 v,s32 a,s32 b) { return v<a?a:v>b?b:v; }
static s32 whole(float v) { return (s32)(v+(v<0?-.5f:.5f)); }
static int nmodel=1,nland;
#ifdef HOST
#include "host.h"
#else
#define R16(a) (*(vu16*)(0xA0000000u|(a)))
#define R32(a) (*(vu32*)(0xA0000000u|(a)))
#define DATA 0xA8000000u
#define PALETTE(t,h,f) (*(vu16*)(DATA+AT_PALETTE(t,h,f)))
#define MODEL(m,h,f) (*(vu16*)(DATA+AT_MODEL(m,h,f)))
#define LAND(m,f) (*(vu16*)(DATA+AT_LAND(m,f)))
/* ---- time: the interrupt counts the pictures of the screen, the processor's clock measures between them. 59.9 pictures a second */
#define PICTURE 16693u
static u32 count(void) { u32 v; __asm__ volatile("mfc0 %0,$9;nop;nop":"=r"(v)); return v; }
static volatile u32 beats,beatat,showing,showlen,ground; static float percount; static u32 shown;
static void say(void);
/* the 3D chip forgets everything with each picture of the screen, so it gets the finished list anew every time */
void beat(void) { R16(0x0D00000A)=0; beatat=count(); ++beats; if (showlen) { u32 c=ground; R16(0x06A08010)=c&255; R16(0x06A08012)=c>>8&255; R16(0x06A08014)=c>>16&255; R32(0x01000060)=0; R32(0x0100001C)=showing; R32(0x01000020)=showlen; R32(0x01000024)=1; } }
u32 stage_time(void) { u32 b,at,c; do { b=beats; at=beatat; c=count()-at; } while (b!=beats); c=(u32)(s32)((float)(s32)c*percount); return b*PICTURE+(c<PICTURE?c:PICTURE-1); }
void stage_idle(void) { } const char* stage_name(void) { return "C435"; }
/* ---- the list of orders for the 3D chip */
#define ROOM 0x80000u
static u32 lists[2][ROOM/4]; static int which; static vu16* p; static vu16* start; static int things,nowfirst;
static void w32(s32 v) { p[0]=v>>16; p[1]=v; p+=2; }
/* the chip's broken numbers: 16 bits with sign, and an exponent where 32 and 4000 (hex) mean one */
static void broken(float v) { int e=32; s32 m; if (v==0) { w32(0); return; } while (v>=1.99f||v<=-1.99f) { v*=.5f; ++e; } while (v<.99f&&v>-.99f) { v*=2; --e; } m=whole(v*16384); w32(e<<16|(m&0xFFFF)); }
static void open_list(void) { static const float C[3][8]={{1,0,-320/FOCUS,0,-1,0,-320/FOCUS,0},{0,1,-240/FOCUS,0,0,-1,-240/FOCUS,0},{0,0,-1,NEAR,0,0,0,FOCUS}}; int i,k; start=p=(vu16*)((u32)lists[which]&0x1FFFFFFF|0xA0000000u); things=0; nowfirst=-1;
	for (i=0;i<3;++i) { *p++=0x4F12; *p++=0xC8; *p++=i; for (k=0;k<8;++k) broken(C[i][k]); } *p++=0x4F0E; *p++=0x46; for (k=0;k<13;++k) *p++=0; }
static void rank(int f) { if (f!=nowfirst) { nowfirst=f; *p++=0x4101; *p++=f; } }
static void need(int id,int hue,int f) { } static void need_land(int id,int f) { }
/* one polygon with four corners as the eye sees them */
static void polygon(const V* const* q,const int* L,s32 s,s32 t,int hue,int f,int glass) { int i,h=HOLE[tex]>=0; u32 pal=PALETTE(tex,hue,f),z; if (things>=3900) return; ++things; if (!pal) pal=PALETTE(tex,0777,0); --pal; rank((state&NODEPTH)?(tex==9?0:7):first); z=(state&NODEPTH)?1<<21|1:(u32)(back*FIX)&0xFFFF;
	*p++=0x4F38; *p++=0; *p++=0x34A0; w32(0x202|(glass?0x400:0)|(h?0x800:0)); w32(pal<<8); w32(z); for (i=0;i<4;++i) w32(L[i]); { s32 u0=h?HOLE[tex]*256:0,v0=h?LAST*4096:tex*4096; for (i=0;i<4;++i) { w32(u0+whole(q[i]->s*256)-s); w32(v0+whole(q[i]->t*256)-t); } } for (i=0;i<4;++i) { w32(whole(q[i]->x*FIX)); w32(whole(q[i]->y*FIX)); w32(whole(q[i]->z*FIX)); } }
static void place(const float* m) { int i,k; *p++=0x004A; *p++=1; for (k=0;k<3;++k) for (i=0;i<3;++i) *p++=clip(whole(m[i*3+k]*16384),-32768,32767); *p++=0x0057; *p++=1; for (k=0;k<3;++k) w32(whole(m[9+k]*FIX)&0xFFFFFF); }
int stage_model(const P3* P,const u16* I,int ni,u32 solid) { return nmodel++; } int stage_land(const V* v,const u16* I,int ni) { return nland++; }
static void model(int id,const float* m,int hue,int f,float L) { u32 n=MODEL(id,hue,f); int i; if (!n) n=MODEL(id,0777,0); if (!n||things>=3900) return; ++things; rank(first); place(m);
	*p++=0x0057; *p++=0x8000; for (i=0;i<3;++i) w32(whole((m[i*3]*light[0]+m[i*3+1]*light[1]+m[i*3+2]*light[2])*16000)&0xFFFFFF); *p++=0x4701; *p++=whole((1-light[3])*64*L); *p++=0x4801; *p++=whole(light[3]*64*L); *p++=0x8003; *p++=n; *p++=1; *p++=1; }
static void land(int id,const float* m,int f,int s,int t) { u32 n=LAND(id,f); if (!n) n=LAND(id,0); if (!n||things>=3900) return; ++things; rank(first); place(m); if (s|t) { *p++=0x4201; *p++=s; *p++=0x4301; *p++=t; } *p++=(s|t)?0x8203:0x8003; *p++=n; *p++=1; *p++=1; }
void stage_finish(void) { }
void stage_show(void) { u32 b; *p++=0xC000; b=(u32)start&0x1FFFFFFF; while (beats-shown<2); __asm__ volatile("mfc0 $8,$12;nop;li $9,-2;and $9,$8,$9;mtc0 $9,$12;nop;nop;nop":::"$8","$9"); showing=b; showlen=(u32)p-(u32)start; ground=background; __asm__ volatile("mfc0 $8,$12;nop;ori $8,1;mtc0 $8,$12;nop;nop;nop":::"$8"); b=beats; shown=b; while (beats==b); which^=1; open_list(); }
/* ---- sound: 32 voices (C352), served by a small processor. It takes pairs of register and value from the memory both can see */
#define SH(a) R16(0x04400000|(a))
static u32 sput; static void cw(int r,int v) { SH(0x100+sput)=r; SH(0x102+sput)=v; sput=(sput+4)&0xFFF; SH(0)=sput; }
static void voice(int v,int bank,int end,int freq,int left,int right,int loop) { int b=v*16; cw(b+6,0x2000); cw(0x404,1); cw(b,left<<8|right); cw(b+2,left<<8|right); cw(b+4,freq); cw(b+8,bank); cw(b+10,0); cw(b+12,end); cw(b+14,0); cw(b+6,0x4000|8|(loop?2:0)); cw(0x404,1); }
void stage_tune(const s16* t,int n,const s16* b,int m) { int i; for (i=0;i<2;++i) { voice(i*2,0,0xFFFF,11413,255,0,1); voice(i*2+1,1,0xFFFF,11413,0,255,1); } }
void stage_noise(int loud) { static int v; v=(v+1)%6; voice(8+v,2,11999,loud>150?16384:22000,loud*(v&1?1:.8f),loud*(v&1?.8f:1),0); }
void stage_quiet(void) { int i; for (i=0;i<4;++i) cw(i*16+6,0x2000); cw(0x404,1); }
/* ---- the start */
void board_main(void) { u32 i,k,b,t; R16(0x06A08000)=0x100; R16(0x06A08002)=0x100; R16(0x06A08004)=0x100; R16(0x06A0801E)=0; R16(0x06A08020)=0; R16(0x06A08022)=0; R16(0x06A0802A)=0; R16(0x06A08032)=0; R16(0x06A08034)=1; R16(0x06A0803E)=1;
	b=*(vu16*)DATA; for (i=0;i<b;++i) for (k=0;k<256;++k) { int j; for (j=0;j<3;++j) R16(0x06A10000+j*0x10000+i*512+k*2)=*(volatile u8*)(DATA+2+i*768+k*3+j); }
	R16(0x0C000012)=0x20; R16(0x0C000010)=0; for (i=0;i<0x20000;++i) R16(0x0C000014)=i<0x4000?*(vu16*)(DATA+AT_HOLES+i*2):0;
	SH(0)=0; SH(2)=1; R16(0x04C3FF0A)=0; R16(0x04C3FF0A)=1; for (i=0;i<3000000&&SH(2);++i); sput=0; for (i=0;i<32;++i) for (k=0;k<16;k+=2) { cw(i*16+k,k==6?0x2000:0); if (!sput) { for (t=0;t<200000;++t) __asm__ volatile("nop"); } } cw(0x400,0); cw(0x404,1); for (t=0;t<200000;++t) __asm__ volatile("nop");
	open_list(); R16(0x0D00000A)=0; __asm__ volatile("mfc0 $8,$12;nop;ori $8,0x401;mtc0 $8,$12;nop;nop;nop":::"$8"); b=beats; while (beats==b); b=beats; t=beatat; while (beats-b<16); percount=PICTURE*16.f/(float)(s32)(beatat-t);
	/* MAME 0.289 leaves the kind of colours open for polygons that come without a model, and takes what the memory held: so every place is first filled once with a model, out of sight */
	{ static const float M[12]={1,0,0,0,1,0,0,0,1,0,-375,20}; stage_order(7,0); for (i=0;i<600;++i) { ++things; place(M); *p++=0x8003; *p++=*(vu16*)(DATA+0x1FFFE); *p++=1; *p++=1; } stage_clear(0xFF000000u); stage_show(); } game(); for (;;); }
#endif
/* ---- the same for both */
void stage_mesh(int id,const float* m,u32 c) { int L,h=tint(c,&L),f=haze(m[11]); float l=L/255.f; need(id,h,f); if (fog.dark) l*=1-misty(m[11]); else l+=(1-l)*HAZE[f]; model(id,m,h,f,l); }
void stage_put(int id,const float* m,int s,int t) { int f=haze(m[11]); need_land(id,f); land(id,m,f,s,t); }
void stage_draw(const V* v,int nv,const u16* I,int ni) { int i,k,n; if (state&GLOW) { tex0=0; }
	for (i=0;i<ni;i+=n==4?6:3) { const u16* q=I+i; const V* c[4]; int L[4],h,f,top,al; u32 r=0,g=0,b=0; float z=0,s,t; n=i+6<=ni&&q[0]==q[3]&&q[2]==q[4]?4:3; c[0]=v+q[0]; c[1]=v+q[1]; c[2]=v+q[2]; c[3]=v+q[n==4?5:2];
		for (k=0;k<n;++k) if (c[k]->z>NEAR*.5f) break; if (k==n) continue; for (k=0;k<n;++k) if (c[k]->x<c[k]->z*.8f+.1f) break; if (k==n) continue; for (k=0;k<n;++k) if (c[k]->x>-c[k]->z*.8f-.1f) break; if (k==n) continue;
		if (!(state&BOTHSIDES)) { float ux=c[1]->x-c[0]->x,uy=c[1]->y-c[0]->y,uz=c[1]->z-c[0]->z,wx=c[2]->x-c[0]->x,wy=c[2]->y-c[0]->y,wz=c[2]->z-c[0]->z; if ((uy*wz-uz*wy)*c[0]->x+(uz*wx-ux*wz)*c[0]->y+(ux*wy-uy*wx)*c[0]->z>0) continue; }
		s=c[0]->s; t=c[0]->t; for (k=0;k<4;++k) { u32 o=c[k]->c; int a=o&255,d=o>>8&255,e=o>>16&255; r+=a; g+=d; b+=e; if (d>a) a=d; if (e>a) a=e; L[k]=a; z+=c[k]->z*.25f; if (c[k]->s<s) s=c[k]->s; if (c[k]->t<t) t=c[k]->t; }
		al=c[0]->c>>24; h=tint((r>>2)|(g>>2)<<8|(b>>2)<<16,&top); f=haze(z); need(-1-tex,h,f);
		for (k=0;k<4;++k) { float l=L[k]*(64/255.f); if (fog.dark) l*=1-misty(c[k]->z); else l+=(64-l)*HAZE[f]; L[k]=clip(whole(l),0,64); }
		polygon(c,L,(s32)(s+4096)*256-4096*256,(s32)(t+4096)*256-4096*256,h,f,al<0xF0||(state&GLOW)); } }
