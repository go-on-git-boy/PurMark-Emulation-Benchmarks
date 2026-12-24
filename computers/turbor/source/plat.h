/* plat.h : MSX turbo R: picture of 256 by 212 with 256 colours (screen 8), two of them. Everything is drawn in memory first, then what changed is sent to the V9958, processor R800 */
#ifndef PLAT
#define PLAT
#define MACHINE "TURBO R"
#ifdef __SDCC
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32; typedef s16 pos;
#define CONST const
#else			/* the same game on a PC, for checking the number */
#include "m68.h"
#undef SLOPE
#undef FAR
#undef SCALE
#undef MULU
#undef MUL
#endif
#define HZ 60
#define T_FLIGHT 40
#define T_RACE 23
#define T_CROWD 20
#define T_BATTLE 21
#define EXPECT 0x371CA258UL   /* the right check number of version 1 */
#include "sprites.h"
#define SOLID
#define PW 256
#define PH 180
#define HUDH 12
#define NS 64
#define RL 108
#define COLS 7
#define ROWS 6
#define NMEN 24
#define NEAR 78
#define STRIDE 256
#define X(v) (v)
#define Y(v) ((s16)((s16)(v)*9>>3))
#ifdef __SDCC
u8* at_(u8 y);			/* brings the line into 0000 to 3FFF */
#define AT(y) at_(y)
#define SCALE(w,b) scale(w,b)
u16 scale(u16 w,u8 b);
#define MULU(a,b) ((u16)(u8)(a)*(u8)(b))
#else
extern u8* scr;
#define AT(y) (scr+(y)*256)
#define SCALE(w,b) ((u16)(((u32)(w)*(b))>>8))
#define FILLB(p,c,n) fillb(p,c,n)
typedef u8* VP; typedef u16* VP16;
static void fillb(u8* p,u8 c,s16 n) { while (n-->0) *p++=c; }
#endif
extern pos gx0,gx1,gy,gy1; extern u8 gc,gstrip; void row(void); void span(void); void strip_(void); void line_(void); void sprite(u8,s16,s16,u8); void letter(u8,u8,u8,char); u16 pixels(void); void hudtext(const char*); void draw_init(void);
#define strip(c) (gc=(c),strip_())
#define line(c) (gc=(c),line_())
#define SPR(n,x,y) sprite(n,x,y,0x22)
#define SPRC(n,x,y,c) sprite(n,x,y,"\x22\x44\x33\x55\xEE\xFF\x99\x11\x11"[c])
#ifdef __SDCC
extern volatile u16 tick; u16 now(void);
#endif
void show(void); void look(u8); void blank(void); void song(u8); void hush(void);
#define IDLE
#include "solid.h"
extern const u8 RGB[16][3];
#define VOICES 3
void drum(u8); void voice(u8 n,u8 note,u8 loud);
#endif
