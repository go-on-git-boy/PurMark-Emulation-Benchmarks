/* stage.c : Sega Model 2A: i960KB at 25 MHz, the geometry and drawing chips, own work. With HOST the same file writes down on a PC which models, tints and haze the game is going to need */
#include "g.h"
#include "keys.h"
typedef volatile u16 vu16; typedef volatile u32 vu32;
static int tex,state,first=1; static struct { u32 c; float from,to; int dark; } fog; static float light[4]={0,1,0,.42f}; static u32 background,lights=1;
void stage_light(float x,float y,float z,float soft) { light[0]=x; light[1]=y; light[2]=z; light[3]=soft; ++lights; }
void stage_fog(u32 c,float from,float to) { fog.c=c; fog.from=from; fog.to=to; fog.dark=(c&255)<60; }
void stage_state(int id,int how) { tex=id; state=how; } void stage_order(int f) { first=f; } void stage_clear(u32 c) { background=c; }
static float misty(float z) { float f; if (state&NOFOG) return 0; f=(z-fog.from)/(fog.to-fog.from+.001f); return f<0?0:f>1?1:f; }
static int haze(float z) { float f; int i=0; if (fog.dark||(state&NOFOG)||z<=fog.from) return 0; f=misty(z); while (i<HAZES-1&&f>(HAZE[i]+HAZE[i+1])*.5f) ++i; return i; }
static s32 whole(float v) { return (s32)(v+(v<0?-.5f:.5f)); }
#define FX (FOCUS*496/640)
#define FY (FOCUS*384/480)
#ifdef HOST
#include "host.h"
#else
#define R32(a) (*(vu32*)(a))
#define R16(a) (*(vu16*)(a))
#define DATA 0x02000000u
#define T16(a) (*(const u16*)(DATA+(a)))
#define T32(a) ((const u32*)(DATA+(a)))
#define BITS(f) (((union { float a; u32 b; }){f}).b)
/* ---- time: the interrupt counts the pictures of the screen, a timer at 25 MHz measures between them. 57.5 pictures a second */
#define PICTURE 17384u
static volatile u32 beats,frames,lastframe; static u32 nmodel=1;
void beat(void) { u32 f; R32(0xE80000)=~1u; R32(0xF00000)=0xFFFFF; ++beats; f=R32(0x98000C)&4; if (f!=lastframe) { lastframe=f; ++frames; } }
u32 stage_time(void) { u32 b,c; do { b=beats; c=0xFFFFF-(R32(0xF00000)&0xFFFFF); } while (b!=beats); c/=25; return b*PICTURE+(c<PICTURE?c:PICTURE-1); }
void stage_idle(void) { } const char* stage_name(void) { return "MODEL 2"; }
/* ---- the lists of orders for the geometry chip: 128 KB, half of it is written while the other half is shown. One list for each layer, in pieces of 1 KB, tied together at the end: each layer is drawn over the ones before it */
#define LIST 0x900000u
#define PIECE 256
#define PIECES 64
#define LAYERS 9
static struct { u32 *p,*end,*start; u32 light; } layer[LAYERS],*now; static int which,pieces; static u32 points; u32 lost,mostpieces;
static u32* piece(void) { u32* p; if (pieces>=PIECES) return 0; p=(u32*)(LIST+which*0x10000)+pieces++*PIECE; return p; }
static int room(int n) { u32* q; if (now->p+n<now->end) return 1; q=piece(); if (!q) { ++lost; return 0; } *now->p=0x80000000u|((u32)q&0x1FFFF); now->p=q; now->end=q+PIECE-1; return 1; }
#define OP(n) ((n)<<23)
static void setlayer(int n) { u32* p; int i; now=layer+n; if (now->start) return; p=piece(); if (!p) { ++lost; p=now->end-20; } now->start=p; now->end=p+PIECE-1; now->light=0; *p++=OP(3); *p++=8<<16|90; *p++=504<<16|474; for (i=0;i<4;++i) *p++=256<<16|282; now->p=p; }
/* layer 0 behind everything, 1 to 7 as the game says (7 first), 8 on top */
static void uselayer(void) { int n=(state&NODEPTH)?(tex==9?8:0):8-first; if (now!=layer+n||!now->start) setlayer(n); }
static void open_list(void) { int i; pieces=0; points=which<<15; now=0; for (i=0;i<LAYERS;++i) layer[i].start=0; setlayer(0); { u32* p=now->p; *p++=OP(7); *p++=0; *p++=OP(8); *p++=0x3D000000; *p++=OP(9); *p++=BITS(FX); *p++=BITS(FY); *p++=OP(0x16); *p++=BITS(COEF); *p++=OP(6); *p++=0; *p++=32; for (i=0;i<32;++i) { *p++=(i?(i-1)*255/30:0)<<8; *p++=T32(AT_FAR)[i]; } now->p=p; } }
static u32 key(int t,int h,int f) { u32 k=T16(AT_KEY(t,h,f)); int i; for (i=1;!k&&i<HAZES;++i) { if (f+i<HAZES) k=T16(AT_KEY(t,h,f+i)); if (!k&&f>=i) k=T16(AT_KEY(t,h,f-i)); } return HEADS+(k?k:T16(AT_KEY(t,0777,0)))*8; }
static void need(int t,int h,int f) { }
/* one polygon with three or four corners as the eye sees them */
static void polygon(const V* const* q,int n,float l,float far,int hue,int f,int glass) { u32 *p,at=0; int i,L; uselayer(); if (!room(40)) return; p=now->p;
	for (i=0;i<n;++i) { float s=q[i]->s,t=q[i]->t; if (s==1) at|=1<<i*2; else if (s!=0) break; if (t==1) at|=2<<i*2; else if (t!=0) break; } if (i==n) at*=8; else { at=0x800000|points; *p++=OP(4); *p++=at; *p++=n*2; for (i=0;i<n;++i) { *p++=whole(q[i]->t*2048); *p++=whole(q[i]->s*2048); } points+=8; }
	*p++=OP(2); *p++=at; *p++=key(tex,hue,f)+(glass?4:0); for (i=1;i>=0;--i) { *p++=BITS(q[i]->x*FX); *p++=BITS(q[i]->y*FY); *p++=BITS(q[i]->z); } L=whole(l); *p++=(n==4?1:2)|2<<8|1<<10|1<<17; *p++=(L>255?255:L)<<23; *p++=BITS(far); for (i=2;i<n;++i) { *p++=BITS(q[i]->x*FX); *p++=BITS(q[i]->y*FY); *p++=BITS(q[i]->z); } *p++=0; now->p=p; }
static void square(float x,float y,float z,float w,float h,int mirrored,float l,int hue,int f,int glass) { u32 *p,Z=BITS(z),X0,X1,Y0,Y1; int L=whole(l); uselayer(); if (!room(20)) return; p=now->p; X0=BITS((x-w)*FX); X1=BITS((x+w)*FX); Y0=BITS((y-h)*FY); Y1=BITS((y+h)*FY); *p++=OP(2); *p++=mirrored?(1|4|2|128)*8:(2|16|64|128)*8; *p++=key(tex,hue,f)+(glass?4:0); *p++=X0; *p++=Y1; *p++=Z; *p++=X0; *p++=Y0; *p++=Z; *p++=1|2<<8|1<<10|1<<17; *p++=(L>255?255:L)<<23; *p++=BITS(z*3); *p++=X1; *p++=Y1; *p++=Z; *p++=X1; *p++=Y0; *p++=Z; *p++=0; now->p=p; }
static u32* place(u32* p,const float* m) { const u32* s=(const u32*)m; int i; *p++=OP(0xB); for (i=0;i<12;i+=4) { p[0]=s[0]; p[1]=s[1]; p[2]=s[2]; p[3]=s[3]; p+=4; s+=4; } return p; }
int stage_model(const P3* P,const u16* I,int ni,u32 solid) { return nmodel++; }
static u32 lands_=0; int stage_land(const V* v,const u16* I,int ni) { return lands_++; }
void stage_mesh(int id,const float* m,u32 c) { int L,h=tint(c,&L),f=haze(m[11]); float l=L; const u32* t=T32(AT_MODEL(id)); u32* p; if (fog.dark) l*=1-misty(m[11]); else l+=(255-l)*HAZE[f]; uselayer(); if (!room(32)) return; p=now->p;
	if (now->light!=lights) { now->light=lights; *p++=OP(0xA); *p++=BITS(-light[0]); *p++=BITS(-light[1]); *p++=BITS(-light[2]); } p=place(p,m); *p++=OP(6); *p++=0; *p++=1; *p++=(u32)whole((1-light[3])*l)|(u32)whole(light[3]*l)<<8; *p++=0; *p++=OP(1); *p++=t[1]; *p++=key(t[3],h,f); *p++=t[0]; *p++=t[2]; now->p=p; }
void stage_put(int id,const float* m,int s) { const u32* t=T32(AT_LAND(id)); u32* p; int f=haze(m[11]); if (!t[2]) return; uselayer(); if (!room(32)) return; p=now->p; if (t[6]) { if (now->light!=lights) { now->light=lights; *p++=OP(0xA); *p++=BITS(-light[0]); *p++=BITS(-light[1]); *p++=BITS(-light[2]); } *p++=OP(6); *p++=0; *p++=1; *p++=(u32)whole((1-light[3])*255)|(u32)whole(light[3]*255)<<8; *p++=0; } p=place(p,m); *p++=OP(1); *p++=t[1]+s*t[3]; *p++=t[4]+f*t[5]; *p++=t[0]; *p++=t[2]; now->p=p; }
void stage_finish(void) { }
void stage_show(void) { int i; u32 b,*end=0; static u32 ground; uselayer(); if (background!=ground) { ground=background; *(vu16*)0x1800000=(ground>>3&31)|(ground>>11&31)<<5|(ground>>19&31)<<10; } for (i=0;i<LAYERS;++i) if (layer[i].start) { if (end) *end=0x80000000u|((u32)layer[i].start&0x1FFFF); end=layer[i].p; } *end=OP(0xF); if ((u32)pieces>mostpieces) mostpieces=pieces;
	b=frames; R32(0x803008)=which*0x10000; if (frames!=b) b=frames; while (frames==b); which^=1; open_list(); }
/* ---- sound: the sound board has its own processor and tune, it only gets signs */
static void say(u32 c) { int i; for (i=0;i<100000&&!(*(volatile u8*)0x1C80002&1);++i); *(volatile u8*)0x1C80000=c; }
void stage_tune(const s16* t,int n,const s16* b,int m) { say(0x81); } void stage_noise(int loud) { say(loud>150?0x91:0x90); } void stage_quiet(void) { say(0x80); }
/* ---- the start */
extern void open_eyes(void);
void board_main(void) { u32 i,k; const u16* s; R32(0xE80004)=0; R32(0x10000000)=0; R32(0x98000C)=1; *(vu16*)0x1040000=-92; *(vu16*)0x1060000=-40; R32(0x181C000)=0xFF;
	for (i=0;i<0x10000;i+=4) R32(0x1000000+i)=0; for (i=0;i<0x80000;i+=4) R32(0x1080000+i)=0; for (i=0;i<0x4000;i+=4) R32(0x1800000+i)=0; for (i=0;i<1024;++i) R16(0x1802000+i*2)=T16(AT_COLOURS+i*2); for (i=0;i<0xC000;i+=2) R16(0x1810000+i)=T16(AT_CURVES+i);
	for (i=0;i<256;++i) { k=(i&127)*64/(i<128?120:112); R32(0x12800000+i*4)=k>64?64:k; }
	for (k=0;k<2;++k) { vu32* d=(vu32*)(0x12000000+k*0x400000); s=(const u16*)(DATA+AT_PICTURES+k*0x100000); for (i=0;i<0x80000;i+=4) { d[0]=s[0]; d[1]=s[1]; d[2]=s[2]; d[3]=s[3]; d+=4; s+=4; } }
	{ volatile u8* c=(volatile u8*)0x1C80002; *c=0; *c=0; *c=0; *c=0x40; *c=0x4E; *c=0x37; }
	R32(0x900000)=OP(0xF); R32(0x910000)=OP(0xF); R32(0x803008)=0; which=1; open_list(); open_eyes(); R32(0xE80000)=0; R32(0xE80004)=1; k=beats; while (beats-k<20); say(0x80); game(); for (;;); }
#endif
/* ---- the same for both */
void stage_card(float x,float y,float z,float w,float h,int mirrored,u32 c) { int H,f,top; float l=z*.8f+w,a=x<0?-x:x; if (a>l) return; H=tint(c,&top); l=top; f=haze(z); need(tex,H,f); if (fog.dark) l*=1-misty(z); else l+=(255-l)*HAZE[f]; square(x,y,z,w,h,mirrored,l,H,f,c>>24<0xF0||(state&GLOW)); }
void stage_draw(const V* v,int nv,const u16* I,int ni) { int i,k,n; for (i=0;i<ni;i+=n==4?6:3) { const u16* q=I+i; const V* c[4]; int h,f,top,al; u32 r=0,g=0,b=0; float z=0,l; n=i+6<=ni&&q[0]==q[3]&&q[2]==q[4]?4:3; c[0]=v+q[0]; c[1]=v+q[1]; c[2]=v+q[2]; c[3]=v+q[5];
		if (!(state&NODEPTH)) { for (k=0;k<n;++k) if (c[k]->z>NEAR*.5f) break; if (k==n) continue; for (k=0;k<n;++k) if (c[k]->x<c[k]->z*.8f+.1f) break; if (k==n) continue; for (k=0;k<n;++k) if (c[k]->x>-c[k]->z*.8f-.1f) break; if (k==n) continue; }
		if (c[0]->c==c[2]->c) { r=c[0]->c; h=tint(r,&top); } else { for (k=0;k<n;++k) { u32 o=c[k]->c; r+=o&255; g+=o>>8&255; b+=o>>16&255; } r/=n; g/=n; b/=n; h=tint(r|g<<8|b<<16,&top); }
		z=(c[0]->z+c[2]->z)*.5f; al=c[0]->c>>24; f=haze(z); need(tex,h,f); l=top; if (fog.dark) l*=1-misty(z); else l+=(255-l)*HAZE[f]; polygon(c,n,l,state&NODEPTH?1e6f:z*3,h,f,al<0xF0||(state&GLOW)); } }
