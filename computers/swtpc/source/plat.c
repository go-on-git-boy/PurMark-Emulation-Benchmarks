/* plat.c : screen and time of the SWTPC 6800, everything goes over the serial line */
#include "plat.h"
#define HOME_ 0x1E
#include "term.h"
u8 buf[SB*H];
