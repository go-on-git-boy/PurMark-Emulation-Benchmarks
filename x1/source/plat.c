/* plat.c : screen and sound of the Sharp X1 */
#include "plat.h"
#include "bands.h"
volatile u16 tick;
void draw_init(void); void copy_out(void); void ay(u8 r,u8 v); void outp(u16 port,u16 v); void plane(u16 at,u16 v); void wide(void); void rowfill(u16 at,u16 v);
void poll(void); u16 now(void) { poll(); return tick; }
static void palette(u8 k) { u8 g,n,b,c; for (g=0;g<3;++g) { b=0; for (n=0;n<8;++n) { c=k>4?0:n<4?PAPER[k][n]:INK[k][n-4]; if (c>>g&1) b|=1<<n; } outp(0x1000+((u16)g<<8),b); } }
void blank(void) { palette(9); }
void look(u8 k) { const u8* p=BANDS[k]; u8 y=14,n; memset(buf,0,172*32); copy_out();
	while ((n=*p++)) { for (;n;--n,++y) { u16 a=((u16)(y&7)<<11)+(u16)(y>>3)*40+4; poll(); rowfill(0x4000+a,*p&1?255:0); rowfill(0x8000+a,*p&2?255:0); } ++p; } palette(k); }
void show(void) { copy_out(); }
extern const u16 PERIOD[52];
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { ay(8+n,0); return; } if (note>51) note=51; p=PERIOD[note]; ay(n*2,p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x1C); ay(10,14); } else ay(7,0x38); }
void setup(void) { draw_init(); wide(); blank(); plane(0x4000,0); plane(0x8000,0); plane(0xC000,0); ay(7,0x38); }
