/* hw.h : the V.Smile's own part. Picture chip: two layers and 256 things of 8 to 64 points. Behind and in front of all: every line of the picture says for itself where in the cartridge it begins (15 bits a point).
   BATTLE: two layers of squares 8 by 64, the second one half a square further right: 80 slices of wall. All tables are made twice, the picture interrupt changes over. */
#define V 232
#define R(a) (*(volatile u16*)(a))
#define P2_ 0x2800
#define mulh mulh
#define mul8(a,b) ((u16)(u8)(a)*(u8)(b))
#define muls(a,b) ((s16)((s16)(s8)(a)*(s16)(s8)(b)))
u16 tick,shown_; u8 every,song,bang,first_; static u8 sc;
static u8 ready_,mode_; /* what is behind: 0 nothing, 1 lines, 2 walls, 3 a page */
static u16 spr[1024];
static u16 map0[2][256],map1[2][256],at0[2][128],at1[2][128]; /* lines: back, front; walls: left halves, right halves */
static u8 bf; static u16 *m0,*m1,*a0,*a1; static u8 ln;
static const u16* llo; static const u8* lhi;
/* ---- behind */
static u16 wide_(u16 x) { return (u16)((x&255)*5)>>2; }
static void fill_(u8 a,u8 b,u16 x) { const u16* s; const u8* h; u16 *o,*p; u8 y=a; ln=b; x=wide_(x); s=llo+a; h=lhi+a; o=m0+a; p=a0+(a>>1); if (y&1) { *o++=*s+++x; *p=(*p&255)|*h++<<8; p++; y++; }
	while (y+1<b) { *o++=*s+++x; *o++=*s+++x; *p=*h++; *p|=*h++<<8; p++; y+=2; } if (y<b) { *o=*s+x; *p=*h; } }
static void line_(u16 x,u8 b) { u16 s=ln; u8 l=ln; if (b) s+=LH; x=wide_(x); m0[l]=llo[s]+x; if (l&1) a0[l>>1]|=lhi[s]<<8; else a0[l>>1]=lhi[s]; ln=l+1; }
static void front_(const u16* s,const u8* h,u16 x) { u16 *o=m1,*p=a1; u8 y; x=wide_(x); for (y=0;y<232;y+=2) { *o++=*s+++x; *o++=*s+++x; *p=*h++; *p|=*h++<<8; p++; } for (;y<240;y+=2) { *o++=BLACKLO; *o++=BLACKLO; *p++=BLACKHI|BLACKHI<<8; } }
/* ---- in front: a thing's place is that of its middle, seen from the middle of the picture, up is more: 160 and 128 */
#define PX(x,w) ((u16)((x)+((w)>>1)-160))
#define PY(y,h) ((u16)(128-(y)-((h)>>1)))
/* 56 places are for the room and the line at the bottom, the first thing of the game is the foremost and comes last */
static u16 *sp_,*low_;
static void obj_begin(void) { sp_=spr+1020; }
#define obj obj
static void obj(u8 id,s16 x,s16 y,u8 f) { const s16* t=thing_+(u16)id*8; u16* o; s16 p=t[2]; x=((s16)(x*5)>>2)+t[3]; y+=t[4]; if (x<=-p||x>=320||y<=-p||y>=V) return; o=sp_; if (o<spr+56*4) return; sp_=o-4; *o++=t[0]; x+=t[6]; y=t[7]-y; if (f) { *o++=x-t[5]; *o++=y; *o=t[1]|4; } else { *o++=x; *o++=y; *o=t[1]; } }
static void rest_(void) { u16 *o=sp_,*l=low_; low_=o; for (;o>=l;o-=4) *o=0; }
/* ---- walls */
#define TEXU
static u8 tu[NC],lv[NC];
#define FINE n=d>4095?255:0; lv[i]=wallh[d>4095?1023:d>>2];
#define draw_walls draw_walls
static u8 hh[NC],ss[NC];
#define HHSS
#define WALLS static void one_side(u8 i,u16* m,u16* at) { u8 x; for (x=0;x<40;x++) { u8 s=ss[i]>>4,l=lv[i],d=zb[i]>>6; u16 k=(u16)(s>>1)*32+(tu[i]>>3); if (d>2) d=2; if (s&1) d++; d+=(s>>1)*4; \
	if (l>=BIGWALL) { k=k*4+wallat[l]; m[0]=k; m[64]=k+1; m[128]=k+2; m[192]=k+3; } else { k=k*2+wallat[l]; m[0]=0; m[64]=k; m[128]=k+1; m[192]=0; } \
	m++; if (x&1) { u16 v=*at|d<<8; at[0]=v; at[32]=v; at[64]=v; at[96]=v; at++; } else *at=d; i+=2; } } \
	static void draw_walls(void) { one_side(0,m0,a0); one_side(1,m1,a1); }
/* ---- letters are things too */
#define OWNTEXT
#define ATTR(w,h) (0x3F01|(w)<<4|(h)<<6)
static void put_(u16 x,u16 y,u16 t,u16 a) { u16* o=sp_; *o++=t; *o++=PX(x,16); *o++=y; *o=a; sp_-=4; }
static void text(u8 x,u8 y,const char* t) { u16 a=40+x*12,b=PY(18+y*18,16); for (;*t;t++,a+=12) if (*t!=32) put_(a,b,textt[(u8)(*t-32)],ATTR(1,1)); }
static void large_(u8 y,const char* t) { const char* e=t; u16 a; while (*e) e++; a=160-(u16)(e-t)*9; for (;*t;t++,a+=18) if (*t!=32) put_(a,PY(y,32),titlet[(u8)(*t-32)],ATTR(1,2)); }
#define BIG_TITLE large_(22,SYSNAME); large_(54,"BENCHMARK");
/* ---- the line at the bottom */
static u8 bar_n; static const char* const T_[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static void status(u8 n) { const char* t=T_[n]; u16* o=spr; u16 x; u8 i; for (x=8;*t;t++,x+=6) { *o++=smallt[(u8)(*t-32)]; *o++=PX(x,8); *o++=PY(V+1,8); *o++=ATTR(0,0); } for (;o<spr+44;) *o++=0; for (x=152;x<312;x+=8) { *o++=bart[0]; *o++=PX(x,8); *o++=PY(V,8); *o++=ATTR(0,0); } bar_n=0;
	if (n==3) for (i=0;i<10;i+=2) for (x=0;x<320;x+=64) { *o++=roomt[i]; *o++=PX(x,64); *o++=PY((u16)(i>2?i/2-1:i/2)*64,64); *o++=roomt[i+1]<<8|0xF1; } }
static void bar(void) { if (bar_n<80) { u8 a; bar_n+=2; a=bar_n*2-1; spr[44+(a>>3)*4]=bart[(a&7)+1]; } }
/* ---- the picture changes in the interrupt */
static u16 fr_; /* clouds, wires and grass in front of all */
static void front(void) { fr_++; if (sc==0) front_(frontlo0,fronthi0,fr_); else if (sc==1) front_(frontlo1,fronthi1,fr_*3); else front_(frontlo2,fronthi2,fr_<<1); }
static void present(void) { if (mode_==1) front(); rest_(); ready_=1; while (ready_) ; bf^=1; m0=map0[bf]; m1=map1[bf]; a0=at0[bf]; a1=at1[bf]; }
static void off_(void) { u16 i; mode_=0; for (i=0;i<1024;i+=4) spr[i]=0; low_=spr+224; obj_begin(); }
#define scene_load scene_load
static void scene_load(u8 n) { u16 i; sc=n; fr_=0; every=1; off_(); present(); 
	if (n==0) { llo=linelo0; lhi=linehi0; dma_(pal0,0,0x2B00,240); } else if (n==1) { llo=linelo1; lhi=linehi1; dma_(pal1,0,0x2B00,240); } else if (n==2) { llo=linelo2; lhi=linehi2; dma_(pal2,0,0x2B00,240); } else dma_(pal3,0,0x2B00,256);
	if (n<3) dma_(botpal,0,0x2BF0,16); else for (i=0;i<256;i++) { map0[0][i]=map0[1][i]=map1[0][i]=map1[1][i]=0; at0[0][i>>1]=at0[1][i>>1]=at1[0][i>>1]=at1[1][i>>1]=0; }
	if (n<3) { m0[232]=0; for (i=232;i<240;i++) { map0[0][i]=map0[1][i]=BLACKLO; at0[0][i>>1]=at0[1][i>>1]=BLACKHI|BLACKHI<<8; } }
	mode_=n==3?2:1; }
static void scene_on(void) {}
static void page(void) { u16 i; off_(); present(); obj_begin(); dma_(botpal,0,0x2BF0,16); for (i=0;i<240;i++) { map0[0][i]=map0[1][i]=paperlo[i]; } for (i=0;i<120;i++) at0[0][i]=at0[1][i]=paperhi[i*2]|paperhi[i*2+1]<<8; every=1; mode_=3; }
static void page_show(void) { present(); }
/* ---- sound: four of the chip's sixteen voices, waves of our own out of the cartridge */
static void tone(u8 c,u8 n,u8 v) { u16 a=0x3000+c*16; if (v&&n) { u16 p=period[n]; R(a+0x200)=p>>15; R(a+0x204)=p<<1; R(a+3)=0x4000|(u16)v*(c==2?7:c?4:5); } else R(a+3)=0x4000; }
static void noise(u8 v) { R(0x3033)=0x4000|(u16)v*5; }
#define OWN_CELLS
#include "cells.h"
static void picture_irq(void) { R(0x2863)=1; tick++; if (ready_&&(u16)(tick-shown_)>=every) { u8 b=bf; 
		if (mode_==2) { R(0x2812)=0x10C1; R(0x2818)=0x10C1; R(0x2816)=508; R(0x2813)=8; R(0x2819)=8; } else if (mode_) { R(0x2812)=0; R(0x2818)=0x3000; R(0x2816)=0; R(0x2813)=0x89; R(0x2819)=mode_==1?0x89:0; } else { R(0x2813)=0; R(0x2819)=0; }
		R(0x2814)=(u16)map0[b]; R(0x2815)=(u16)at0[b]; R(0x281A)=(u16)map1[b]; R(0x281B)=(u16)at1[b]; dma_(spr,0,0x2C00,1024); shown_=tick; ready_=0; } music(); }
void game(void);
void main(void) { u8 i; irq_off(); R(0x2820)=0; R(0x2821)=0; R(0x2822)=SPRSEG; R(0x2842)=1; R(0x282A)=3; R(0x2810)=0; R(0x2811)=0; R(0x2816)=0; R(0x2817)=0; R(0x2813)=0; R(0x2819)=0; R(0x2830)=0; R(0x283C)=0x20;
	R(0x2820)=WALLSEG; R(0x2821)=WALLSEG; dma_(botpal,0,0x2BF0,16);
	R(0x3401)=0x7F; R(0x340D)=0x40; R(0x3415)=0xFFFF; for (i=0;i<4;i++) { u16 a=0x3000+(u16)i*16; R(a)=wavelo[i]; R(a+1)=0x2000|wavehi[i]<<6|wavehi[i]; R(a+2)=wavelo[i]; R(a+3)=0x4000; R(a+5)=0x7F; } R(0x3230)=0; R(0x3234)=37000; R(0x3400)=15;
	m0=map0[0]; m1=map1[0]; a0=at0[0]; a1=at1[0]; low_=spr+224; every=1; R(0x2863)=7; R(0x2862)=1; irq_on(); game(); }
