/* plat.c : screen and clock of the ZX81 */
#include "plat.h"
#define FRAMES (*(volatile u16*)0x4034)
#define DFILE (*(u8* volatile*)0x400C)
extern u8 buf[]; void copy_out(u8* to);
u16 now(void) { u16 a; do a=FRAMES; while (a!=FRAMES); return (u16)(0-a)&0x7FFF; }
static u8* place(u8 y) { return DFILE+1+(u16)y*33; }
void look(u8 k) { u8 y; k; for (y=0;y<24;++y) memset(place(y),0,32); }
void show(void) { copy_out(DFILE+1); }
void type(u8 x,u8 y,const char* t) { u8* d=place(y)+x; u8 c; while ((c=*t++)) *d++=c>='A'?c-'A'+38:c>='0'&&c<='9'?c-'0'+28:c=='.'?27:c==','?26:c==':'?14:c=='='?20:c=='/'?24:0; }
void gauge(u8 n) { u8* d=place(23)+15; ++n; while (n--) *d++=128; }
/* tables: the signs for 2 by 4 blocks, and a byte for each place of the maze */
#define SIGNS ((u8*)0x7800)
#define CELLS ((u8*)0x77C0)
extern const u8 MAZE[8];
static u8 sign(u8 a) { return a&8?a^0x8F:a; }
void setup(void) { u8 i=0,a; u8* p=SIGNS; do { a=0; if (i&0x80) a|=1; if (i&0x40) a|=2; if (i&8) a|=4; if (i&4) a|=8; *p=sign(a); a=0; if (i&0x20) a|=1; if (i&0x10) a|=2; if (i&2) a|=4; if (i&1) a|=8; p[256]=sign(a); ++p; } while (++i); p=CELLS; for (i=0;i<64;++i) *p++=MAZE[i>>3]>>(i&7)&1; }
