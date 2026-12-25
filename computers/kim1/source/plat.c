/* plat.c : screen and time of the KIM-1 */
#include "plat.h"
#include <string.h>
#include "letters.h"
#define SCREEN ((u8*)0x6000)
extern u16 tick;
#pragma zpsym("tick")
void copy_out(void);
static u8 scene,i; static u8* p; static const u8* f;
u16 now(void) { poll(); return tick; }
void look(u8 k) { scene=k; for (p=SCREEN;p!=SCREEN+8192;p+=256) { memset(p,0,256); poll(); } }
void show(void) { copy_out(); }
void type(u8 x,u8 y,const char* t) { p=SCREEN+(scene<4?188*40+4:(u16)y*480+10*40+4)+x; while (*t) { if (*t>32) { f=FONT+((u16)(*t-33)<<3); for (i=0;i<8;++i) { *p=*f++; p+=40; } p-=320; } ++p; ++t; poll(); } }
void gauge(u8 a) { if (a<16) { p=SCREEN+189*40+20+a; for (i=0;i<6;++i) { *p=255; p+=40; } } }
void song(u8 on) { scene=scene; }
void hush(void) { }
