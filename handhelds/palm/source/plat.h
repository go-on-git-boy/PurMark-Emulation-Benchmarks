/* plat.h : Palm with 160 by 160 points and Palm OS 2 to 4, two shades. It asks the system for everything: memory, picture, clock, sound */
#ifndef PLAT
#define PLAT
#define MACHINE "PALM"
#include "m68.h"
#undef now
u16 now(void);
#include "sprites.h"
#define SOLID
#define PAGES20
#define HZ 100
#define PW 160
#define PH 148
#define HUDH 12
#define WB 20
#define NS 20
#define HILLSTEP(i) (u8)((i)*13)
#define RL 88
#define COLS 13
#define ROWS 9
#define NMEN 72
#define NEAR 78
#define X(v) ((s16)((v)*5)>>3)
#define Y(v) ((s16)((v)*59)>>6)
#ifndef T_FLIGHT
#define T_FLIGHT 7
#define T_RACE 3
#define T_CROWD 4
#define T_BATTLE 3
#endif
extern pos gx0,gx1,gy,gy1; extern u8 gc,gstrip; extern u8* scr; void draw_init(void); void row(void); void span(void); void strip_(void); void line_(void); void sprite(u8,s16,s16); void letter(u8,u8,u8,char); u16 pixels(void); void hudtext(const char*);
#define strip(c) (gc=(c),strip_())
#define line(c) (gc=(c),line_())
#define SPR(n,x,y) sprite(n,x,y)
#define SPRC(n,x,y,c) sprite(n,x,y)
void show(void); void look(u8); void blank(void); void song(u8); void hush(void); void main_(void); void music(void); void idle(void);
#define IDLE idle()
#include "mono.h"
#ifndef EXPECT
#define EXPECT 0xD893A3BEUL   /* the right check number of version 2 */
#endif
#define VOICES 1
void drum(u8); void voice(u8 n,u8 note,u8 loud);
#endif
