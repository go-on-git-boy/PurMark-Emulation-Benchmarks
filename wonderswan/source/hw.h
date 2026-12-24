/* hw.h : the console's own part, in C. start.asm has the beginning and the interrupts */
extern void out8(u8 port,u8 v); 
#pragma aux out8 = "out dx,al" parm [dl] [al] modify exact []
extern void outp_(u16 port,u8 v);
#pragma aux outp_ = "out dx,al" parm [dx] [al] modify exact []
extern void outw_(u16 port,u16 v);
#pragma aux outw_ = "out dx,ax" parm [dx] [ax] modify exact []
#define OUT(p,v) outp_((u16)(p),(u8)(v))
extern void copy_(u16 seg,u16 from,u16 to,u16 words); /* out of the cartridge into the memory */
#pragma aux copy_ = "push ds" "mov ds,ax" "xor ax,ax" "mov es,ax" "cld" "rep movsw" "pop ds" parm [ax] [si] [di] [cx] modify [ax es si di cx]
#define RAM16(a) (*(volatile u16 __near*)(a))
#define RAM8(a) (*(volatile u8 __near*)(a))
extern volatile u16 __near tick,__near shown_; extern volatile u8 __near ready,__near back,__near ln; 
extern u8 __near nxt[H+2],__near xl[2][H+2],__near yl[2][H+2],__near lfrom[2],__near maps[2];
u8 every,song,bang,first_; u8 __near *lp,__near *lq; static u8 sc,nt,ns; static u8 __near sat[512];
#define SPR 0x0E00
#define MAP1 0x1000
#define MAP2 0x1800
#ifdef WSC
#define TB 0x8000 /* squares behind, the console's second half */
#define TF 0x4000
#define TSIZE 32
#define ENT0 0x2000
#else
#define TB 0x2000
#define TF 0x2000
#define TSIZE 16
#define ENT0 0
#endif
static u16 fgat; /* number of the first square of the things in front */
static void load_(u8 bank,u16 at,u16 n,u16 to) { copy_(0xC000+((u16)bank<<12),at,to,(n+1)>>1); }
#define load(...) load_(__VA_ARGS__)
void put_ent(u8 x,u8 y,u16 e) { u16 a=(((u16)y<<5)+x)<<1; RAM16(MAP1+a)=e; if (sc==3) RAM16(MAP2+a)=e; else if (sc<2&&y==H/8-1) RAM16(MAP1+a+11*64)=e; }
void put(u8 x,u8 y,u8 t) { put_ent(x,y,t|ENT0); }
static void clear(void) { u16 a; for (a=MAP1;a!=MAP2+0x800;a+=2) RAM16(a)=ENT0; }
void obj_begin(void) { ns=0; lp=xl[back]; lq=yl[back]; }
static void fill_(u8 a,u8 b,u8 x) { u8 n=b-a; lp=xl[back]+a; lq=yl[back]+a; do { *lp++=x; *lq++=0; } while (--n); }
#ifdef WSC
#define PALAT 0
#else
#define PALAT 4 /* lists 12 to 15 are clear where a thing has no colour */
#endif
#define SATT(t,a,f) ((t)+fgat|((u16)((a)+PALAT)<<9)|((f)?0x6000:0x2000))
static void cell(s16 x,s16 y,u8 t,u8 a,u8 f) { u16 __near* o; if (ns>=128) return; o=(u16 __near*)(sat+((u16)ns<<2)); o[0]=SATT(t,a,f); o[1]=(u8)y|(u16)(u8)x<<8; ns++; }
#define CELL_FAST { u16 __near* o=(u16 __near*)(sat+((u16)ns<<2)); u16 at=SATT(0,a,flip); u8 x0=(u8)x,y0=(u8)y; if ((u8)(ns+n)>128) return; ns+=n; if (flip) { x0+=w; do { *o++=at+p[2]; *o++=(u8)(y0+p[1])|(u16)(u8)(x0-p[0])<<8; p+=3; } while (--n); } else do { *o++=at+p[2]; *o++=(u8)(y0+p[1])|(u16)(u8)(x0+p[0])<<8; p+=3; } while (--n); }
static void show(void) { ready=1; while (ready); }
static void off(void) { nt=0; obj_begin(); fill_(0,H,0); lfrom[back]=H; maps[back]=0; every=1; show(); OUT(0,0); }
#ifdef WSC
#define PALB(b,a,n) load_(b,a,n,0xFE00)
#define PALF(b,a,n) load_(b,a,n,0xFF00)
#define SCENEX(n) if (n<3) load(MAPX##n,MAP2); load_x(BGX##n,TB+FRONTAT##n*32); load_x(PALX##n,0xFEE0);
#define load_x(...) load_(__VA_ARGS__)
#define FGA(...) 0
#else
static void pal_(u8 bank,u16 at,u8 n,u8 to) { const u8 __far* p=(const u8 __far*)(((u32)(0xC000+((u16)bank<<12))<<16)|at); if (to==0x20) OUT(1,*p&7); for (;n;n--) OUT(to++,*p++); }
#define PALB(b,a,n) pal_(b,a,n,0x20)
#define PALF(b,a,n) pal_(b,a,n,0x38)
#define SCENEX(n)
#define FGA_(b,a,n) ((n)/TSIZE)
#define FGA(...) FGA_(__VA_ARGS__)
#endif
#define PB(...) PALB(__VA_ARGS__)
#define PF(...) PALF(__VA_ARGS__)
void scene_load(u8 n) { u8 i; off(); sc=n; clear(); for (i=0;i<H+1;i++) nxt[i]=n!=2||i>=BAND3?i+1:i<BAND1?BAND1:i<BAND2?BAND2:BAND3; /* the next line that changes */
#define SCENE(n) load(BG##n,TB); fgat=FGA(BG##n); load(FG##n,TF+fgat*TSIZE); PB(PALB##n); PF(PALF##n); SCENEX(n)
	if (n==0) { SCENE(0) load(MAPA0,MAP1); load(MAPB0,MAP1+20*64); } else if (n==1) { SCENE(1) load(MAPA1,MAP1); load(MAPB1,MAP1+20*64); } else if (n==2) { SCENE(2) load(MAPA2,MAP1); } else { SCENE(3) } }
void scene_on(void);
#ifdef WSC
#define PAGEAT TB
#else
#define PAGEAT TB
#endif
void page(void) { off(); sc=9; clear(); load(PAGE,PAGEAT); PB(PALP); }
void page_show(void) { OUT(0,1); }
#ifdef WSC
#define WALLE(t) ((t)+(ENT0+WALLBASE))
#else
#define WALLE(t) walle[t]
#endif
static void wall_row(u8 r,const u8* t) { u16 __near* o=(u16 __near*)((nt?MAP1:MAP2)+((u16)r<<6)); const u8 __near* q=(const u8 __near*)(u16)t; u8 i=NC; do *o++=WALLE(*q++); while (--i); }
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
void scene_on(void) { }
void present(void) { while (ns<128) { *(u16 __near*)(sat+((u16)ns<<2)+2)=0xF0F0; ns++; } 
	if (sc==3) { nt^=1; maps[back]=nt?6:5; lfrom[back]=H; xl[back][0]=0; yl[back][0]=0; } else { maps[back]=
#ifdef WSC
	7;
#else
	5;
#endif
	lfrom[back]=sc==2?BAND1:LAND; xl[back][H-8]=0; yl[back][H-8]=0; nxt[H-8]=H; } show(); }
static u8 vols;
static void tone(u8 ch,u8 n,u8 v) { if (n) outw_(0x80+(ch<<1),period[n]); else v=0; OUT(0x88+ch,v|v<<4); }
static void noise(u8 v) { if (v) { OUT(0x8E,0x10|0x02); OUT(0x90,0x8F); OUT(0x8B,(v>15?15:v)*0x11); } else OUT(0x8B,0); }
#ifdef WSC
static u8 fx;
#endif
/* 75 times a second, at the end of the picture; start.asm has taken the new lines before */
void vblank_c(void) { if (ready==2) { copy_(0,(u16)sat,SPR,256); OUT(0,maps[back^1]);
	if (ba) { put_ent(ba,H/8-1,STAT[sc][bt]); ba=0; } shown_=tick; ready=0; }
#ifdef WSC
	fx+=sc==0?3:sc==2?2:1; OUT(0x12,sc<3?fx:0);
#endif
	music(); }
void setup(void) { static const u8 R[][2]={{0x00,0},{0x01,0},{0x02,0},{0x04,SPR>>9},{0x05,0},{0x06,128},{0x07,MAP1>>11|(MAP2>>11)<<4},{0x10,0},{0x11,0},{0x12,0},{0x13,0},{0x14,1},{0x15,0},{0x1C,0x20},{0x1D,0x64},{0x1E,0xA8},{0x1F,0xEC},{0x8F,1},{0x90,0x0F},{0x91,0x09},{0x88,0},{0x89,0},{0x8A,0},{0x8B,0}}; u8 i; 
#ifdef WSC
	OUT(0x60,0xE0);
#endif
	for (i=0;i<sizeof R/2;i++) OUT(R[i][0],R[i][1]); for (i=0;i<16;i++) { RAM8(0x40+i)=i<8?0xCC:0x33; RAM8(0x50+i)=i<4?0xDD:0x22; RAM8(0x60+i)=i<8?(i*2+1)<<4|(i*2):(31-i*2)|(30-i*2)<<4; RAM8(0x70+i)=0x77; } }
void game(void);
void main_c(void) { setup(); OUT(0xB2,0x50); __asm { sti } game(); }
