/* draw1z.h : a bit a point, for the Z80 (z80.s) */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16; typedef unsigned long u32; typedef long s32; typedef u8 pos;
#define CONST const
#ifndef PW
#include "size256.h"
#endif
#define STRIDE (PW/8)
extern u8 buf[]; extern u8 gc,gx0,gx1,gy,gy1,gstrip; extern u16 rowtab[PH+HUDH]; extern CONST u8 font8[512];
void span(void); void row(void); void strip_(void); void line_(void); void spr(u8 id,s16 x,s16 y); void letter(u8 x,u8 y,u8 c,char t); void clear_to(u8 lines); u16 pixels(void);
#define line(c) line_()
#define strip(c) (gc=(c),strip_())
#define SPR(i,x,y) spr(i,x,y)
#define SPRC(i,x,y,c) spr(i,x,y)
enum { C_BLACK,C_WHITE,P25,P50,P75,PH1,PH2,P12 };
#define C_AIR C_BLACK
u16 mulu(u8 a,u8 b); s16 mul8(s8 a,s8 b); u16 scale(u16 w,u16 b); void squares(void);
#define MULU(a,b) mulu(a,b)
#define MUL(a,b) mul8(a,b)
#define SCALE(a,b) scale(a,b)
