/* plat.c : screen and clock of the Apple I */
#include "plat.h"
extern u16 tick; extern u8 left;
#pragma zpsym("tick")
#pragma zpsym("left")
void picture(void); void send(void); extern u8 letter;
#pragma zpsym("letter")
static u8 scene,col,row,i;
u16 now(void) { poll(); return tick; }
static void out(u8 c) { letter=c; send(); }
static void line_(void) { out(13); ++row; col=0; }
void look(u8 k) { scene=k; left=0; row=0; if (k==4) { for (i=0;i<24;++i) line_(); row=0; } else { line_(); line_(); } col=0; }
void show(void) { if (!left) picture(); }
void type(u8 x,u8 y,const char* t) { if (scene<4) { while (*t) out(*t++); out(13); out(13); return; }
	while (row<y) line_(); while (col<x) { out(32); ++col; } while (*t) { out(*t++); ++col; } }	/* the pages are written from the top to the bottom */
void gauge(u8 a) { a; }
