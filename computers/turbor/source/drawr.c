/* drawr.c : only for checking the number on a PC (nat.py): the colours as the V9958 stores them */
#define pixels pixels_8
#include "draw8.c"
#undef pixels
#include "rgb.h"
u16 pixels(void) { u16 h=0,x,y; for (y=0;y<PH;++y) for (x=0;x<PW;x+=3) h=(h<<1|h>>15)+mix(AT(y)[x]); return h; }
