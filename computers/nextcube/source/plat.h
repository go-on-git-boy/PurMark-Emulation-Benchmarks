/* plat.h : NeXT computer and NeXTstation. The game draws 512 by 384 points of 256 colours in memory; the grey screens show each as four dots of four greys, the colour screens as one point */
#ifndef PLAT
#define PLAT
#define MACHINE "NEXT"
#include "m68.h"
#include "sprites.h"
#define SOLID
#define HZ 60
#define PW 512
#define PH 360
#define HUDH 24
#define NS 128
#define RL 216
#define COLS 9
#define ROWS 7
#define NMEN 24
#define NEAR 78
#define X(v) ((s16)((s16)(v)*2))
#define Y(v) ((s16)((s16)((s16)(v)*9)>>2))
#ifndef T_FLIGHT
#define T_FLIGHT 17
#define T_RACE 15
#define T_CROWD 16
#define T_BATTLE 16
#endif
extern pos gx0,gx1,gy,gy1; extern u8 gc,gstrip; extern u8* scr; void draw_init(void); void row(void); void span(void); void strip_(void); void line_(void); void sprite(u8,s16,s16,u8); void letter(u8,u8,u8,char); u16 pixels(void); void hudtext(const char*);
#define strip(c) (gc=(c),strip_())
#define line(c) (gc=(c),line_())
#define SPR(n,x,y) sprite(n,x,y,0x22)
#define SPRC(n,x,y,c) sprite(n,x,y,"\x22\x44\x33\x55\xEE\xFF\x99\x11\x11"[c])
void show(void); void look(u8); void blank(void); void song(u8); void hush(void); void main_(void); void music(void);
#define IDLE
#include "solid.h"
#define VOICES 3
void drum(u8); void voice(u8 n,u8 note,u8 loud);
#endif
#ifndef EXPECT
#define EXPECT 0x3649058CUL
#endif
