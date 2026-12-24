/* plat.c : screen, clock and sound of the SAM Coupe */
#include "plat.h"
#define ATTR ((u8*)0xA000)
volatile u16 tick;
void draw_init(void); void copy_out(void); void saa(u8 r,u8 v); void clut(u8 n,u8 v);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* sixteen colours of the scene, 0 to 7 and the brighter 8 to 15. A value: green, red, blue high (64 32 16), half bright (8), green, red, blue low (4 2 1) */
#define RGB(r,g,b) (((g)&2)<<5|((r)&2)<<4|((b)&2)<<3|((g)&1)<<2|((r)&1)<<1|((b)&1))
static const u8 COLS_[16]={0,RGB(0,0,2),RGB(2,0,0),RGB(2,0,2),RGB(0,2,0),RGB(0,2,3),RGB(2,2,0),RGB(2,2,2), 0,RGB(1,1,3),RGB(3,1,1),RGB(3,1,3),RGB(1,3,1),RGB(1,3,3),RGB(3,3,1),RGB(3,3,3)};
/* paper and ink for each eight lines */
static const u8 SKYC[4][22]={ {0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x46,0x46,0x44,0x44,0x44,0x44,0x04,0x04,0x04,0x04,0x04,0x04, 0x47,0x47}, {0x68,0x68,0x68,0x68,0x68,0x68,0x68,0x68,0x04,0x04,0x04,0x04,0x04,0x44,0x44,0x44,0x44,0x44,0x44,0x44, 0x47,0x47}, {0x68,0x68,0x68,0x68,0x68,0x68,0x68,0x68,0x60,0x60,0x60,0x60,0x46,0x46,0x46,0x46,0x47,0x47,0x44,0x42, 0x47,0x47}, {0x41,0x41,0x41,0x45,0x45,0x47,0x47,0x47,0x47,0x47,0x47,0x47,0x47,0x46,0x46,0x46,0x46,0x46,0x46,0x46, 0x47,0x47} };
void blank(void) { memset(ATTR,0,6144); memset((u8*)0x8000,0,6144); }
void look(u8 k) { u8 i; memset(ATTR,0,6144); for (i=0;i<22;++i) memset(ATTR+320+i*256,k<4?SKYC[k][i]:i<3?0x4E:0x4F,i==21?128:256); }
void show(void) { copy_out(); }
/* the SAA1099: 31250 << octave / (511-f) / 2 Hz */
extern const u8 FREQ[52],OCT[52]; static u8 oct[3];
void voice(u8 n,u8 note,u8 loud) { if (note==255) { saa(n,0); return; } if (note>51) note=51; saa(8+n,FREQ[note]); oct[n]=OCT[note]; if (n<2) saa(0x10,oct[1]<<4|oct[0]); else saa(0x11,oct[2]); saa(n,loud<<4|loud); }
void drum(u8 a) { saa(3,a?0xCC:0); }
void setup(void) { u8 i; draw_init(); blank(); for (i=0;i<16;++i) clut(i,COLS_[i]); for (i=0;i<32;++i) saa(i,0); saa(0x1C,2); saa(0x1C,1); saa(0x14,7); saa(0x15,8); saa(0x16,1); }
