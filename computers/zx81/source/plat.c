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
