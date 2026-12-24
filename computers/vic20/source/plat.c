/* plat.c : screen and sound of the Commodore VIC-20 */
#include "plat.h"
#include <string.h>
#define VIC(n) (*(volatile u8*)(0x9000+(n)))
#define SIGNS ((u8*)0x1E00)
#define TINT ((u8*)0x9600)
/* the colour of the points for each row of letters, and the paper */
static const u8 ROW[5][11]={ {1,1,1,1,5,5,5,5,5,5,1},{3,3,3,3,5,5,5,5,5,5,1},{1,3,3,3,3,3,7,7,7,7,1},{6,6,3,3,3,3,7,7,7,7,1},{1,1,1,1,1,1,1,1,1,1,1} };
static const u8 PAPER[5]={0x08,0x08,0x08,0x08,0x6E};
void blank(void) { memset(TINT,0,220); VIC(0x0F)=8; memset((u8*)0x1000,0,3520); }
void look(u8 k) { u8 i; for (i=0;i<11;++i) memset(TINT+(u8)(i*20),ROW[k][i],20); VIC(0x0F)=PAPER[k]; }
static const u8 TONE[52]={127,127,127,127,127,127,127,125,118,111,105,99,94,88,83,79,74,70,66,62,59,56,53,50,47,44,42,39,37,35,33,31,29,28,26,25,23,22,21,20,19,18,17,16,15,14,13,12,12,11,10,10};
void voice(u8 n,u8 note,u8 loud) { if (note==255) { VIC(0x0C-n)=0; return; } VIC(0x0C-n)=255-(TONE[note>51?51:note]>>n); if (!n) VIC(0x0E)=loud; }
void drum(u8 a) { VIC(0x0D)=a?0xE8:0; }
void setup(void) { u8 i; blank(); for (i=0;i<220;++i) SIGNS[i]=i; VIC(0)=14; VIC(1)=40; VIC(2)=0x80|20; VIC(3)=11<<1|1; VIC(5)=0xFC; VIC(0x0E)=0; }
