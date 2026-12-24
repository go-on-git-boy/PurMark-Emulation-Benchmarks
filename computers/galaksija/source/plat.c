/* plat.c : screen of the Galaksija */
#include "plat.h"
#define SCREEN ((u8*)0x2800)
void look(u8 k) { k; memset(SCREEN,32,512); }
void type(u8 x,u8 y,const char* t) { u8* d=SCREEN+(u16)y*32+x; while (*t) *d++=*t++; }
void gauge(u8 n) { do SCREEN[15*32+14+n]=0xBF; while (n--); }
