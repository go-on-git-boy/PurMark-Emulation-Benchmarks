/* plat.h : Sharp X68000, 256 by 256 points in 256 colours, 1 MB of memory */
#ifndef PLAT
#define PLAT
#define MACHINE "X68000"
#include "m68.h"
#include "sprites.h"
#define SOLID
#define FLIP
#define HZ 55
#define PW 256
#define PH 200
#define HUDH 24
#define NS 64
#define RL 120
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define STRIDE 512
#define X(v) ((s16)(v))
#define Y(v) ((s16)((s16)(v)*5>>2))
#ifndef T_FLIGHT
#define T_FLIGHT 14
#define T_RACE 12
#define T_CROWD 12
#define T_BATTLE 11
#endif
extern pos gx0,gx1,gy,gy1; extern u8 gc,gstrip; extern u16* scr; void row(void); void span(void); void strip_(void); void line_(void); void sprite(u8,s16,s16,u8); void letter(u8,u8,u8,char); u16 pixels(void); void hudtext(const char*);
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
#define EXPECT 0x6D3ADFE4UL   /* the right check number of version 1 */
#endif
