/* plat.c : screen of the Heathkit H11, everything goes to the terminal. The beginning, the clock and the queue of the line are in start.asm */
#include "plat.h"
#include "draw.h"
u16 tick; u8 ob; u8 old_[SB*H]; void out_(void); void copy_out(void);
#define ANSI
#define COLS 40
#include "term.h"
static const u8 SHAPE[8]={0x20,0x5F,0x2D,0x3D,0x27,0x3A,0x22,0x23};	/* nothing, below, middle, both, above, above and below, upper two, all */
/* only what has changed: groups of eight letters, each to its end or to the last change */
void copy_out(void) { static u8 g,r,a,b,c,m,lines,col; static u8 *q,*o; q=buf; o=old_; HOMES; OUT(10); OUT(10); lines=0; col=0;
	for (r=0;r<H/3;++r) { for (g=0;g<8;++g) { a=q[0]; b=q[8]; c=q[16]; m=o[0]^a|o[8]^b|o[16]^c; if (m) { o[0]=a; o[8]=b; o[16]=c;
		if (lines) { OUT(13); while (lines) { OUT(10); --lines; } col=0; } while (col<=g) { OUT(9); ++col; }
		i=8; while (m) { OUT(SHAPE[(a&128?4:0)|(b&128?2:0)|(c&128?1:0)]); a<<=1; b<<=1; c<<=1; m<<=1; --i; } if (!i) ++col; } ++q; ++o; } q+=16; o+=16; ++lines; } }
