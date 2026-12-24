/* plat4.h : sizes for the 320 by 200 screens with 16 colours of the 68000 computers */
#include "m68.h"
#include "sprites.h"
#define SOLID
#define FLIP
#define HZ 50
#define PW 320
#define PH 180
#define HUDH 20
#define NS 40
#define RL 108
#define COLS 13
#define ROWS 9
#define NMEN 72
#define NEAR 78
#define X(v) ((s16)((s16)(v)*5>>2))
#define Y(v) ((s16)((s16)(v)*9>>3))
#define HILLSTEP(i) ((u16)(i)*32/5)
#ifndef T_FLIGHT
#define T_FLIGHT 10
#define T_RACE 10
#define T_CROWD 10
#define T_BATTLE 10
#endif
extern pos gx0,gx1,gy,gy1; extern u8 gc,gstrip; extern u16* scr; void draw_init(void); void row(void); void span(void); void strip_(void); void line_(void); void sprite(u8,s16,s16,u8); void letter(u8,u8,u8,char); u16 pixels(void); void hudtext(const char*);
#define strip(c) (gc=(c),strip_())
#define line(c) (gc=(c),line_())
#define SPR(n,x,y) sprite(n,x,y,2)
#define SPRC(n,x,y,c) sprite(n,x,y,"\2\4\3\5\16\17\11\1\1"[c])
void show(void); void look(u8); void blank(void); void song(u8); void hush(void); void main_(void); void music(void);
#define IDLE
#define VOICES 3
void drum(u8); void voice(u8 n,u8 note,u8 loud);
/* fast4.s */
void spans(s16,s16,u8); void rows(s16,s16,u8);
#define SPANS spans
#define ROWS_(a,b) rows(a,b,gc)
#define FILL_(a,b,c) rows(a,b,c)
#include "solid.h"
