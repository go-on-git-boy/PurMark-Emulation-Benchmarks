/* plat.c : screen, clock and sound of the Samsung SPC-1000 */
#include "plat.h"
volatile u16 tick;
void draw_init(void); void copy_out(void); void empty(void); void mode(u8 v);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void blank(void) { empty(); }
void look(u8 k) { k; blank(); }
void show(void) { copy_out(); }
extern const u16 PERIOD[52]; void ay(u8 r,u8 v);
void voice(u8 n,u8 note,u8 loud) { if (note==255) { ay(8+n,0); return; } if (note>51) note=51; { u16 p=PERIOD[note]; p+=p>>3; ay(n*2,p); ay(n*2+1,p>>8); ay(7,0xB8); ay(8+n,loud); } }	/* 2 MHz */
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x9C); ay(10,14); } else ay(7,0xB8); }
void setup(void) { blank(); mode(0x8E); ay(7,0xB8); draw_init(); }	/* 256 by 192 points in black and white */
