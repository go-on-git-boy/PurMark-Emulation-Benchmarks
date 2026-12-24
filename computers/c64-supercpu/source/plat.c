/* plat.c : colours and sound of the C64 */
#include "plat.h"
#define REG(a) (*(volatile u8*)(a))
/* the colours of each scene, a field is 8 lines high: so many fields, colour of the points * 16 + colour of the paper (0 black, 1 white, 2 red, 3 light blue, 4 violet, 5 green, 6 blue, 7 yellow, 8 orange, 9 brown, 10 pink, 11 to 15: dark grey, grey, light green, blue, light grey) */
static const u8 BANDS[5][17]={ {4,0x16, 4,0x1E, 3,0x03, 9,0xD5, 2,0x70, 0}, {4,0x16, 4,0x5E, 4,0xDB, 8,0xDB, 2,0x70, 0}, {4,0x16, 5,0x14, 3,0x74, 6,0xE6, 2,0x7B, 2,0x70, 0}, {4,0xE0, 5,0x1B, 6,0x7B, 5,0xF0, 2,0x70, 0}, {2,0x76, 20,0x10, 0} };
extern volatile u8 shown; extern u8 hidden; void copy_out(void);
#pragma zpsym("gc")
void show(void) { u8 t; copy_out(); shown=hidden?0xF8:0x70; t=(u8)now(); while (t==(u8)now()); hidden^=1; }
void blank(void) { clear_to(PH+HUDH); show(); clear_to(PH+HUDH); }
void look(u8 k) { const u8* b=BANDS[k>4?4:k]; u8* p=(u8*)0x5C00; u8 n,i,c; while (*b) { c=b[1]; for (n=*b;n;--n) { for (i=4;i<36;++i) p[i]=p[0x2000+i]=c; p+=40; } b+=2; } }
/* 92.5 a second for note 0 */
static const u16 FREQ[52]={1575,1669,1768,1873,1985,2103,2228,2360,2500,2649,2807,2973,3150,3337,3536,3746,3969,4205,4455,4720,5001,5298,5613,5947,6300,6675,7072,7492,7938,8410,8910,9440,10001,10596,11226,11893,12601,13350,14144,14985,15876,16820,17820,18879,20002,21192,22452,23787,25201,26700,28287,29970};
static u8 was[3]; static const u8 AT_[3]={0,7,14};
#define SID(r) REG(0xD400+(r))
void voice(u8 n,u8 note,u8 loud) { u16 f; u8 o=AT_[n]; if (note==255) { SID(4+o)=0x40; SID(6+o)=0; was[n]=0; return; } if (loud>was[n]) SID(4+o)=0x40; was[n]=loud; f=FREQ[note>51?51:note]; SID(o)=(u8)f; SID(1+o)=f>>8; SID(6+o)=loud<<4; SID(4+o)=0x41; }
void drum(u8 a) { if (a) { SID(14)=0; SID(15)=60; SID(20)=0xE0; SID(18)=0x81; was[2]=0; } else SID(18)=0x40; }
void setup(void) { u8 i; for (i=0;i<25;++i) SID(i)=0; SID(3)=8; SID(10)=4; SID(17)=6; SID(24)=15; }
