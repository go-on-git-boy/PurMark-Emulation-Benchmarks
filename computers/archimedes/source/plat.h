/* plat.h : Acorn Archimedes, mode 13 (320 by 256, 256 colours), two screens, everything through RISC OS */
#ifndef PLAT
#define PLAT
#define MACHINE "ARCHIMEDES"
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned u32; typedef int s32; typedef int pos;
#define CONST const
#define HZ 100
#define T_FLIGHT 12
#define T_RACE 8
#define T_CROWD 8
#define T_BATTLE 12
#define EXPECT 0xC1DB4BDFUL   /* the right check number of version 1 */
#include "sprites.h"
#define SOLID
#define PW 320
#define PH 240
#define HUDH 16
#define NS 160
#define RL 144
#define COLS 9
#define ROWS 7
#define NMEN 24
#define NEAR 78
#define STRIDE 320
#define FLIP
#define X(v) ((s16)((s16)(v)*5>>2))
#define Y(v) ((s16)((s16)(v)*3>>1))
#define HILLSTEP(i) ((u16)(i)*8/5)
#define SCALE(w,b) ((u16)(((u32)(w)*(b))>>8))
#define AT(y) (scr+(y)*320)
extern u8* scr; extern const u8 cm[256];
extern pos gx0,gx1,gy,gy1; extern u8 gc,gstrip; void row(void); void span(void); void strip_(void); void line_(void); void sprite(u8,s16,s16,u8); void letter(u8,u8,u8,char); u16 pixels(void); void hudtext(const char*); void draw_init(void);
#define strip(c) (gc=(c),strip_())
#define line(c) (gc=(c),line_())
#define SPR(n,x,y) sprite(n,x,y,0x22)
#define SPRC(n,x,y,c) sprite(n,x,y,"\x22\x44\x33\x55\xEE\xFF\x99\x11\x11"[c])
u16 ticks(void);
#define now() ticks()
void show(void); void look(u8); void blank(void); void song(u8); void hush(void);
#define IDLE ticks()
#include "solid.h"
#define VOICES 3
void drum(u8); void voice(u8 n,u8 note,u8 loud);
#endif
