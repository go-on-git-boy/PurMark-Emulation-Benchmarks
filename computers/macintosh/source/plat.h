/* plat.h : Macintosh with 1 MB of memory or more, black and white, 512 by 342 points in the middle of its screen. No sound */
#ifndef PLAT
#define PLAT
#define MACHINE "MACINTOSH"
#include "m68.h"
#undef now
u16 now(void);
#include "sprites.h"
#define SOLID
#define HZ 60
#define PW 512
#define PH 320
#define HUDH 22
#define WB 64
#define NS 64
#define RL 192
#define COLS 13
#define ROWS 9
#define NMEN 48
#define NEAR 78
#define X(v) ((s16)((s16)(v)*2))
#define Y(v) ((s16)((s16)(v)*2))
#ifndef T_FLIGHT
#define T_FLIGHT 5
#define T_RACE 4
#define T_CROWD 4
#define T_BATTLE 5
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
#define EXPECT 0xDA3063FCUL   /* the right check number of version 2 */
#endif
