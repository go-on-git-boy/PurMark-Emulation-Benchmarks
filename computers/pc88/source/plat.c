/* plat.c : screen and sound of the PC-88 */
#include "plat.h"
#include "bands.h"
volatile u16 tick; __sfr __at(0x44) OPN_R; __sfr __at(0x45) OPN_D;
void draw_init(void); void copy_out(void); void outp(u16 port,u16 v); void rowfill(u16 at,u16 v); void wide(void); void bank(u8 n); void clear3(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void ay(u8 r,u8 v) { OPN_R=r; __asm__("nop\nnop\nnop\nnop"); OPN_D=v; }
static void palette(u8 k) { u8 n; for (n=0;n<8;++n) outp(0x54+n,k>4?0:n<4?PAPER[k][n]:INK[k][n-4]); }
void blank(void) { palette(9); }
void look(u8 k) { const u8* p=BANDS[k]; u8 y=14,n; memset(buf,0,172*32); copy_out();
	while ((n=*p++)) { for (;n;--n,++y) { u16 a=0xC000+(u16)y*80+8; bank(0); rowfill(a,*p&1?255:0); bank(1); rowfill(a,*p&2?255:0); bank(3); } ++p; } palette(k); }
void show(void) { copy_out(); }
extern const u16 PERIOD[52];
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { ay(8+n,0); return; } if (note>51) note=51; p=PERIOD[note]; ay(n*2,p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x1C); ay(10,14); } else ay(7,0x38); }
void setup(void) { u8 i; u8* p=(u8*)0x0C00; for (i=0;;) { u8 l=0,h=0,b; for (b=0;b<4;++b) { if (i&(16<<b)) h|=3<<(b*2); if (i&(1<<b)) l|=3<<(b*2); } p[i]=h; p[256+i]=l; if (!++i) break; } draw_init(); wide(); blank(); clear3(); ay(7,0x38); }
