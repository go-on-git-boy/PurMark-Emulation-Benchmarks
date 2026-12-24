/* plat.c : screen and sound of the Commodore Plus/4 */
#include "plat.h"
#include <string.h>
#define TED(n) (*(volatile u8*)(0xFF00+(n)))
#define LIGHT ((u8*)0xB800)
#define TINT ((u8*)0xBC00)
/* the colours stay in their places, for each row of letters: how light (dots in the lower half, paper in the upper one), and which colour (paper in the lower half) */
static const u8 HOW[5][3]={ {0x37,0x05,0x05},{0x67,0x06,0x06},{0x60,0x40,0x07},{0x05,0x07,0x05},{0x17,0x17,0x17} };
static const u8 WHICH[5][3]={ {0x16,0x50,0x50},{0x16,0x50,0x50},{0x06,0x0E,0x70},{0x60,0x10,0x80},{0x16,0x16,0x16} };
static const u8 TURN[5][2]={ {8,9},{8,9},{8,12},{8,12},{20,20} };
static void both(u8 v) { memset(LIGHT,0,1000); memset(TINT,v,1000); }
void blank(void) { both(0); memset((u8*)0xC000,0,8000); }
void look(u8 k) { u8 i,j; u16 a; memset(LIGHT,0,1000); memset(TINT,0,1000); for (i=0;i<22;++i) { j=i<TURN[k][0]?0:i<TURN[k][1]?1:2; a=(u16)(i+1)*40+4; if (i>=20&&k<4) { memset(LIGHT+a,0x07,32); memset(TINT+a,0x10,32); } else { memset(LIGHT+a,HOW[k][j],32); memset(TINT+a,WHICH[k][j],32); } } }
static const u16 TONE[52]={0,0,0,7,64,118,169,217,262,305,345,383,419,453,485,516,544,571,596,620,643,664,685,704,722,739,755,770,784,798,810,822,834,844,854,864,873,881,889,897,904,911,917,923,929,934,939,944,948,953,957,960};
static u8 r11=0x30,on2;
void voice(u8 n,u8 note,u8 loud) { u16 p; if (n==1) return; if (note==255) { r11&=n?0x9F:0xEF; TED(0x11)=r11; if (n) on2=0; return; } p=TONE[note>51?51:note]; if (!n) { TED(0x0E)=p; TED(0x12)=(TED(0x12)&0xFC)|(p>>8); r11=(r11&0xF0)|0x10|(loud>>2)+3; } else { TED(0x0F)=p; TED(0x10)=p>>8; r11=(r11&0xBF)|0x20; on2=1; } TED(0x11)=r11; }
void drum(u8 a) { if (a) { TED(0x0F)=0xC0; TED(0x10)=3; r11=(r11&0xDF)|0x40; } else r11=(r11&0xBF)|(on2?0x20:0); TED(0x11)=r11; }
void setup(void) { blank(); men_init(); TED(0x06)=0x3B; TED(0x07)=0x08; TED(0x12)=0x30; TED(0x14)=0xB8; TED(0x15)=0; TED(0x19)=0; TED(0x11)=0; }
