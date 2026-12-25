/* plat.c : screen and time of the ZX80 */
#include "plat.h"
#define DFILE ((u8*)0x7B80)	/* a line of the picture ends with 76, and one 76 comes before the first */
u16 tick; static u8 scene; void copy_out(void); void field(void);
static const u8 WORK[4]={T_FLIGHT-FIELDS,T_RACE-FIELDS,T_CROWD-FIELDS,T_BATTLE-FIELDS};
u16 now(void) { field(); return ++tick; }
static u8* place(u8 y) { return DFILE+1+(u16)y*33; }
void look(u8 k) { u8 y; u8* p=DFILE; scene=k; *p++=0x76; for (y=24;y;--y) { memset(p,0,32); p+=32; *p++=0x76; } }
void show(void) { copy_out(); tick+=WORK[scene]; }
void type(u8 x,u8 y,const char* t) { u8* d=place(y)+x; u8 c; while ((c=*t++)) *d++=c>='A'?c-'A'+38:c>='0'&&c<='9'?c-'0'+28:c=='.'?27:c==','?26:c==':'?14:c=='='?22:c=='/'?21:0; }
void gauge(u8 n) { u8* d=place(23)+15; ++n; while (n--) *d++=128; }
