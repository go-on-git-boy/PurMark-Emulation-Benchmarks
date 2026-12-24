/* x86.h : a PC with a 386 in its 16 bit mode. The picture is put together in the memory at fs, 320 points a line, a byte a point */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32; typedef s16 pos;
#define CONST const
#include "sprites.h"
#define SOLID
#define PW 320
#define PH 180
#define HUDH 20
#define NS 160
#define RL 108
#define COLS 13
#define ROWS 9
#define NMEN 72
#define NEAR 78
#define STRIDE 320
#define X(v) ((s16)((s16)(v)*5>>2))
#define Y(v) ((s16)((s16)(v)*9>>3))
#define HILLSTEP(i) ((u16)(i)*8/5)
typedef __seg_fs u8* VP; typedef __seg_fs u16* VP16;
#define AT(y) ((VP)(u32)((u16)(y)*320u))
static inline void FILLB(VP p,u8 c,s16 n) { u32 v=c*0x01010101ul,k; u16 d=(u16)(u32)p; if (n<=0) return; 
	__asm__ volatile("pushw %%es; pushw %%fs; popw %%es; 1: testw $3,%%di; jz 2f; stosb; decw %%dx; jnz 1b; 2: movw %%dx,%%cx; shrw $2,%%cx; rep stosl; movw %%dx,%%cx; andw $3,%%cx; rep stosb; popw %%es":"+D"(d),"+d"(n),"=&c"(k):"a"(v):"memory","cc"); }
extern pos gx0,gx1,gy,gy1; extern u8 gc,gstrip; void row(void); void span(void); void strip_(void); void line_(void); void sprite(u8,s16,s16,u8); void letter(u8,u8,u8,char); u16 pixels(void); void hudtext(const char*);
void draw_init(void);
#define strip(c) (gc=(c),strip_())
#define line(c) (gc=(c),line_())
#define SPR(n,x,y) sprite(n,x,y,0x22)
#define SPRC(n,x,y,c) sprite(n,x,y,"\x22\x44\x33\x55\xEE\xFF\x99\x11\x11"[c])
extern volatile u16 tick;
#define now() tick
void show(void); void look(u8); void blank(void); void song(u8); void hush(void);
#define IDLE __asm__ volatile("hlt")
#include "solid.h"
#define VOICES 3
void drum(u8); void voice(u8 n,u8 note,u8 loud);
