/* plat.h : Apple Lisa 2 with 512 KB or more. 640 by 320 points and a line below in the middle of its 720 by 364, black and white; the points are half as high again as they are wide */
#ifndef PLAT
#define PLAT
#define MACHINE "APPLE LISA"
#include "m68.h"
#include "sprites.h"
#define SOLID
#define LESS 1
#define PAGEBAR 5
#define HZ 60
#define PW 640
#define PH 320
#define HUDH 20
#define WB 80
#define NS 80
#define RL 192
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) ((s16)((s16)((s16)(v)*5)>>1))
#define Y(v) ((s16)((s16)(v)*2))
#ifndef T_FLIGHT
#define T_FLIGHT 47
#define T_RACE 29
#define T_CROWD 31
#define T_BATTLE 38
#endif
extern pos gx0,gx1,gy,gy1; extern u8 gc,gstrip; extern u8* scr; void draw_init(void); void row(void); void span(void); void strip_(void); void line_(void); void sprite(u8,s16,s16); void letter(u8,u8,u8,char); u16 pixels(void); void hudtext(const char*);
#define strip(c) (gc=(c),strip_())
#define line(c) (gc=(c),line_())
#define SPR(n,x,y) sprite(n,x,y)
#define SPRC(n,x,y,c) sprite(n,x,y)
void show(void); void look(u8); void blank(void); void song(u8); void hush(void); void main_(void); void music(void);
#define IDLE
#include "mono.h"
#define VOICES 1
void drum(u8); void voice(u8 n,u8 note,u8 loud);
#endif
#ifndef EXPECT
#define EXPECT 0x12183CFBUL
#endif
