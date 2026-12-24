/* plat.h : Sinclair QL with 128 KB. 512 by 224 points and a line below, black and white, green or red for each band of lines. No sound: it needs the second processor and its start file */
#ifndef PLAT
#define PLAT
#define MACHINE "SINCLAIR QL"
#include "m68.h"
#include "sprites.h"
#define SOLID
#define LESS 1
#define PAGEBAR 5
#define HZ 50
#define PW 512
#define PH 224
#define HUDH 16
#define WB 64
#define NS 64
#define RL 134
#define COLS 7
#define ROWS 5
#define NMEN 24
#define NEAR 78
#define X(v) ((s16)((s16)(v)*2))
#define Y(v) ((s16)((s16)((s16)(v)*45)>>5))
#ifndef T_FLIGHT
#define T_FLIGHT 33
#define T_RACE 19
#define T_CROWD 20
#define T_BATTLE 24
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
#define EXPECT 0x7B91BDE0UL
#endif
