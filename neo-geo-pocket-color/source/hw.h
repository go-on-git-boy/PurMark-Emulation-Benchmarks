/* hw.h : the console's own part, in C. start.s has the beginning, the interrupt and the copying */
#define RAM16(a) (*(volatile u16*)(a))
#define RAM8(a) (*(volatile u8*)(a))
u16 mul8(u8 a,u8 b); /* one instruction here: tlcs.py */
#define mul8(a,b) mul8((u8)(a),(u8)(b))
extern void copy_words(void); u16 c_hi,c_from,c_to,c_n;
u8 every,song,bang,first_; volatile u16 tick; static volatile u16 shown_; static volatile u8 ready; u8 lines_on; u16 lines_at;
static u8 back; static u8 lines[2][(H+1)*2]; static u8* lp; static u8 sc; static u8 ns; static u16 sat[128]; static u8 satp[64]; static u16 wmap[(H/8-1)*NC];
#define SPR 0x8800
#define SPRP 0x8C00
#define MAP1 0x9000
#define MAP2 0x9800
#define TILES 0xA000
static u16 fgat; /* number of the first square of the things in front */
static void copy(u16 from,u16 to,u16 n) { c_hi=0; c_from=from; c_to=to; c_n=n; copy_words(); }
static void load_(u8 bank,u16 at,u16 n,u16 to) { c_hi=0x21+bank; c_from=at; c_to=to; c_n=(n+1)>>1; copy_words(); }
#define load(...) load_(__VA_ARGS__)
#define FGA_(b,a,n) ((n)/16)
#define FGA(...) FGA_(__VA_ARGS__)
void put_ent(u8 x,u8 y,u16 e) { u16 a=(((u16)y<<5)+x)<<1; RAM16(MAP1+a)=e; }
void put(u8 x,u8 y,u8 t) { put_ent(x,y,t); }
void obj_begin(void) { ns=0; lp=lines[back]; }
static void fill_(u8 a,u8 b,u8 x) { u8 n=b-a; lp=lines[back]+((u16)a<<1); do { *lp++=x; *lp++=0; } while (--n); }
static void cell(s16 x,s16 y,u8 t,u8 a,u8 f) { u16* o; if (ns>=64) return; o=sat+((u16)ns<<1); o[0]=(t+fgat)|(f?0x9800:0x1800); o[1]=(u8)x|(u16)(u8)y<<8; satp[ns]=a; ns++; }
#define CELL_FAST { u16* o=sat+((u16)ns<<1); u8* q=satp+ns; u16 at=fgat|(flip?0x9800:0x1800); u8 x0=(u8)x,y0=(u8)y; if (ns+n>64) return; ns+=n; if (flip) { x0+=w; do { *o++=at+p[2]; *(u8*)o=x0-p[0]; *((u8*)o+1)=y0+p[1]; o++; *q++=a; p+=3; } while (--n); } else do { *o++=at+p[2]; *(u8*)o=x0+p[0]; *((u8*)o+1)=y0+p[1]; o++; *q++=a; p+=3; } while (--n); }
static void show(void) { ready=1; while (ready); }
static void off(void) { obj_begin(); fill_(0,H,0); every=1; sc=9; while (ns<64) { sat[(u16)ns<<1]=0; ns++; } show(); fill_(0,H,0); RAM8(0x8003)=H; { u16 s=tick; while (s==tick); } } /* the window that shows the picture is moved away while everything changes */
/* colours: 16 lists for each of the three parts, or 2 with 8 greys */
#ifdef COLOR
#define PALB(b,a,n) (load_(b,a,n,0x8280),RAM16(0x83E0)=RAM16(0x8280))
#define PALF(b,a,n) load_(b,a,n,0x8200)
#define PALX(b,a,n) load_(b,a,n,0x8300)
#else
#define GREYS(b,a,n,to) (load_(b,a,n,(u16)gr),bytes_(gr,to,n))
static u8 gr[16];
static void bytes_(const u8* p,u16 to,u8 n) { do RAM8(to++)=*p++; while (--n); }
#define PALB(b,a,n) (GREYS(b,a,n,0x8108),RAM8(0x8118)=0x80|gr[0])
#define PALF(b,a,n) GREYS(b,a,n,0x8100)
#define PALX(b,a,n) GREYS(b,a,n,0x8110)
#endif
#define PB(...) PALB(__VA_ARGS__)
#define PF(...) PALF(__VA_ARGS__)
#define PX(...) PALX(__VA_ARGS__)
static void clear(void) { u16 a; for (a=MAP1;a!=MAP2+0x800;a+=2) RAM16(a)=0; }
void scene_load(u8 n) { off(); clear();
#define SCENE(n) load(BG##n,TILES); load(BGX##n,TILES+FRONTAT##n*16); fgat=FRONTAT##n+FGA(BGX##n); load(FG##n,TILES+fgat*16); PB(PALB##n); PF(PALF##n); PX(PALX##n); load(MAPX##n,MAP2);
	if (n==0) { SCENE(0) load(MAPA0,MAP1); load(MAPB0,MAP1+20*64); } else if (n==1) { SCENE(1) load(MAPA1,MAP1); load(MAPB1,MAP1+20*64); } else if (n==2) { SCENE(2) load(MAPA2,MAP1); } else { SCENE(3) } }
void scene_on(void) { RAM8(0x8003)=0; }
void page(void) { off(); clear(); load(PAGE,TILES); PB(PALP); }
void page_show(void) { RAM8(0x8034)=0; RAM8(0x8003)=0; }
#define WALLE(t) walle[t]
static void wall_row(u8 r,const u8* t) { u16* o=wmap+(u16)r*NC; u8 i=NC; do *o++=WALLE(*t++); while (--i); }
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
void present(void) { while (ns<64) { sat[(u16)ns<<1]=0; ns++; } show(); }
static void sound(u8 v) { RAM8(0xA0)=v; RAM8(0xA1)=v; }
static u8 vol_[4];
static void loud(u8 ch,u8 v) { if (vol_[ch]!=v) { vol_[ch]=v; sound((0x9F|ch<<5)^v); } }
static void tone(u8 ch,u8 n,u8 v) { if (n) { u16 p=period[n]; sound(0x80|ch<<5|(u8)p&15); sound((u8)(p>>4)); } else v=0; loud(ch,v); }
static void noise(u8 v) { if (v&&!vol_[3]) sound(0xE5); loud(3,v>15?15:v); }
static u8 fx;
/* 60 times a second, at the end of the picture */
void vblank_c(void) { tick++;
	if (ready&&(u8)(tick-shown_)>=every) { copy((u16)sat,SPR,128); copy((u16)satp,SPRP,32);
		if (sc==3) { u16 a=MAP1,f=(u16)wmap; u8 r=H/8-1; do { copy(f,a,NC); f+=NC*2; a+=64; } while (--r); }
		lines_at=(u16)lines[back]; back^=1; lines_on=1;
		if (ba) { put_ent(ba,H/8-1,STAT[sc][bt]); ba=0; } shown_=tick; ready=0; }
	if (sc<3) { fx+=sc==0?3:sc==2?2:1; RAM8(0x8034)=fx; } else RAM8(0x8034)=0;
	music(); }
void setup(void) { u8 i; RAM8(0xB8)=0x55; RAM8(0xB9)=0xAA; for (i=0;i<4;i++) { vol_[i]=1; loud(i,0); } RAM8(0x8000)=0xC0; RAM8(0x8002)=0; RAM8(0x8003)=H; RAM8(0x8004)=W; RAM8(0x8005)=H; RAM8(0x8012)=0; RAM8(0x8020)=0; RAM8(0x8021)=0; RAM8(0x8030)=0x80; RAM8(0x8035)=0;
#ifdef COLOR
	RAM8(0x8118)=0x80; RAM16(0x83F0)=0;
#else
	RAM8(0x8012)=7;
#endif
	}
