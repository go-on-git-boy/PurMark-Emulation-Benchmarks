/* plat.c : screen and time of the Poly-88 */
#include "plat.h"
#define SCREEN ((u8*)0xF800)
extern u16 tick; extern u8 old_[SB*H]; void copy_out(void); void poll(void);
static u8 scene,*p; static u16 n;
u16 now(void) { poll(); return tick; }
void look(u8 k) { scene=k; p=SCREEN; for (n=0;n<1024;++n) { *p++=k<4&&n<896?0x3F:0xA0; if (!((u8)n&31)) poll(); } p=old_; for (n=0;n<SB*H;++n) *p++=0; poll(); }
void show(void) { copy_out(); }
void type(u8 x,u8 y,const char* t) { if (scene==4&&x>21) x+=5; p=SCREEN+((u16)(scene<4?14:y+4)<<6)+x+(scene<4?2:4); while (*t) *p++=*t++|0x80; poll(); }
void gauge(u8 a) { if (a<16) { p=SCREEN+14*64+24+a+a; *p=p[1]=0x2D; } }
void song(u8 on) { on; }
void hush(void) { }
