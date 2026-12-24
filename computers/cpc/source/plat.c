/* plat.c : screen and sound of the Amstrad CPC. Mode 1 with both colours changed five times on the way down the screen */
#include "plat.h"
volatile u16 tick; u8 inks[12];
void draw_init(void); void copy_out(void); void ay(u8 r,u8 v); void crtc(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* paper and ink (numbers of the gate array) for the six parts of 52 lines between two interrupts, from the one after the picture signal on */
#define K 0x54 /* black */
static const u8 LOOK[5][12]={ {K,K, 0x55,0x4B, 0x55,0x4B, K,0x4A, K,0x52, K,0x52}, {K,K, 0x5B,0x44, 0x5B,0x44, K,0x52, K,0x52, K,0x52}, {K,K, 0x5B,0x44, 0x5B,0x4C, 0x59,0x56, K,0x4A, K,0x4A}, {K,K, K,0x57, K,0x5B, K,0x4B, K,0x4E, K,0x4E}, {0x44,0x44, 0x44,0x4A, 0x44,0x4B, 0x44,0x4B, 0x44,0x4B, 0x44,0x4B} };
void blank(void) { memset(inks,K,12); }
void look(u8 k) { memset((u8*)0xC000,0,0x4000); memcpy(inks,LOOK[k],12); }
void show(void) { copy_out(); }
extern const u16 PERIOD[52];
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { ay(8+n,0); return; } if (note>51) note=51; p=PERIOD[note]; ay(n*2,p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x1C); ay(10,14); } else ay(7,0x38); }
void setup(void) { draw_init(); blank(); memset((u8*)0xC000,0,0x4000); crtc(); }
