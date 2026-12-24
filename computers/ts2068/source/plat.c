/* plat.c : screen, clock and sound of the Timex Sinclair 2068 */
#include "plat.h"
volatile u16 tick;
void draw_init(void); void copy_out(void); void lines(const u8*);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* this computer can give every line two colours of its own. How many lines, then the colours: bright*64 + paper*8 + ink (0 black, 1 blue, 2 red, 3 violet, 4 green, 5 light blue, 6 yellow, 7 white) */
static const u8 COLOURS[5][44]={
	{16,0x4F,16,0x0F,10,0x4F,3,0x2F,3,0x6F,3,0x7D, 9,0x46,4,0x06, 6,0x07,10,0x05,14,0x45,20,0x04,46,0x44, 12,0x47,0},
	{12,0x68,12,0x28,12,0x68,10,0x28,8,0x68,6,0x70, 4,0x04, 8,0x44,8,0x04,10,0x44,12,0x04,14,0x44,16,0x04,28,0x44, 12,0x47,0},
	{20,0x68,20,0x28,14,0x68,10,0x70, 32,0x60, 14,0x46, 4,0x42, 18,0x47, 4,0x42, 16,0x44,8,0x42, 12,0x47,0},
	{8,0x01,8,0x41,8,0x03,8,0x43,10,0x42,12,0x46,40,0x47,12,0x46,14,0x45,14,0x05,14,0x44,12,0x04, 12,0x47,0},
	{26,0x4E,64,0x4F,30,0x4D,52,0x4F,0} };
void blank(void) { memset((u8*)0x6000,0,6144); memset((u8*)0x4000,0,6144); }
void look(u8 k) { lines(COLOURS[k]); }
void show(void) { copy_out(); }
extern const u16 PERIOD[52]; void ay(u8 r,u8 v);
void voice(u8 n,u8 note,u8 loud) { if (note==255) { ay(8+n,0); return; } if (note>51) note=51; { u16 p=PERIOD[note]; ay(n*2,p); ay(n*2+1,p>>8); ay(7,0x38); ay(8+n,loud); } }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x1C); ay(10,14); } else ay(7,0x38); }
void setup(void) { blank(); draw_init(); }
