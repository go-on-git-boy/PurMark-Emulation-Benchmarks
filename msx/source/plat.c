/* plat.c : screen and sound of the MSX */
#include "plat.h"
volatile u16 tick;
void draw_init(void); void copy_out(void); void vreg(u8 r,u8 v); void vfill_(u16 at,u16 n);
#define vfill(a,n,v) (fv=(v),vfill_(a,n))
u8 fv; void ay(u8 r,u8 v); void names(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* two colours for each line of points (point, paper), in pairs of lines from 0 to 171 */
static const u8 FLIGHTC[]={24,0xF4, 24,0xF5, 28,0xF5, 4,0xB1, 8,0xA1, 24,0x31, 24,0x21, 32,0xC1, 12,0xF1, 12,0x11, 0};
static const u8 RACEC[]={48,0xC7, 24,0xE7, 24,0x31, 24,0x21, 48,0x31, 12,0xF1, 12,0x11, 0};
static const u8 CROWDC[]={56,0x17, 24,0x67, 24,0xC3, 8,0xB1, 16,0xF1, 8,0xE1, 16,0xF1, 4,0x31, 4,0xB1, 8,0x96, 12,0xF1, 12,0x11, 0};
static const u8 BATTLEC[]={32,0x51, 24,0x71, 64,0xF1, 24,0xA1, 24,0x91, 12,0xF1, 12,0x11, 0};
static const u8 PAGEC[]={16,0xB4, 156,0xF4, 20,0x44, 0};
static const u8* const LOOK[5]={FLIGHTC,RACEC,CROWDC,BATTLEC,PAGEC};
void blank(void) { vreg(1,0xA2); vfill(0,6144,0); }
void look(u8 k) { const u8* p=LOOK[k]; u8 y=0,n; vreg(1,0xA2); vfill(0,6144,0); vreg(7,k==4?0x44:0x11);
	while ((n=*p++)) { for (;n;n-=4,y+=4) { u8 x; u16 a=0x2000+((u16)(y>>3)<<8)+(y&4); for (x=0;x<32;++x,a+=8) vfill(a,4,*p); } ++p; } vreg(1,0xE2); }
void show(void) { copy_out(); }
extern const u16 PERIOD[52];
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { ay(8+n,0); return; } if (note>51) note=51; p=PERIOD[note]; ay(n*2,p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x9C); ay(10,14); } else ay(7,0xB8); }
void setup(void) { draw_init(); vreg(0,2); vreg(1,0xA2); vreg(2,0x0E); vreg(3,0xFF); vreg(4,3); vreg(5,0x76); vreg(6,3); vreg(7,0x11); names(); }
