/* plat.c : colours and sound of the Commodore 65 */
#include "plat.h"
#define REG(a) (*(volatile u8*)(a))
/* the colours of each scene, a field is 8 lines high: so many fields, colour of the paper, colour of the points (red, green, blue, 4 bits each) */
static const u16 BANDS[5][25]={
 {4,0x24A,0xFFF, 2,0x46C,0xFFF, 2,0x69E,0xFFF, 3,0x9CE,0x030, 3,0x360,0xBE5, 6,0x240,0x9D3, 2,0,0xFD4, 0},
 {3,0x24A,0xFFF, 2,0x46C,0x031, 3,0x9CE,0x042, 2,0x250,0xBD6, 10,0x140,0x8D3, 2,0,0xFD4, 0},
 {4,0x219,0xFD8, 2,0x42B,0xFE8, 3,0x74D,0xFFF, 3,0xA7E,0xFFF, 6,0x035,0x7EF, 2,0x400,0xE95, 2,0,0xFD4, 0},
 {4,0x002,0xCCF, 3,0x112,0xCCF, 3,0x313,0xFC8, 3,0x413,0xFA5, 3,0x212,0xFC8, 4,0x111,0xCCD, 2,0,0xFD4, 0},
 {2,0x24A,0xFD4, 20,0,0xFFF, 0} };
extern volatile u8 shown; extern u8 hidden; void copy_out(void);
#pragma zpsym("gc")
void show(void) { u8 t; copy_out(); shown=hidden?0xF8:0x70; t=(u8)now(); while (t==(u8)now()); hidden^=1; }
void blank(void) { clear_to(PH+HUDH); show(); clear_to(PH+HUDH); }
static void colour(u8 i,u16 c) { REG(0xD100+i)=c>>8; REG(0xD200+i)=(u8)c>>4; REG(0xD300+i)=(u8)c&15; }
void look(u8 k) { const u16* b=BANDS[k>4?4:k]; u8* p=(u8*)0x5C00; u8 n,i,c=0x21; while (*b) { colour(c&15,b[1]); colour(c>>4,b[2]); for (n=(u8)*b;n;--n) { for (i=4;i<36;++i) p[i]=p[0x2000+i]=c; p+=40; } b+=3; c+=0x22; } }
/* 92.5 a second for note 0 */
static const u16 FREQ[52]={1518,1608,1703,1805,1912,2026,2146,2274,2409,2552,2704,2865,3035,3216,3407,3609,3824,4051,4292,4547,4818,5104,5408,5729,6070,6431,6814,7219,7648,8103,8585,9095,9636,10209,10816,11459,12140,12862,13627,14437,15296,16205,17169,18190,19271,20417,21631,22918,24280,25724,27254,28874};
static u8 was[3]; static const u8 AT_[3]={0,7,14};
static void sid(u8 r,u8 v) { REG(0xD400+r)=v; REG(0xD440+r)=v; }	/* both sides */
void voice(u8 n,u8 note,u8 loud) { u16 f; u8 o=AT_[n]; if (note==255) { sid(4+o,0x40); sid(6+o,0); was[n]=0; return; } if (loud>was[n]) sid(4+o,0x40); was[n]=loud; f=FREQ[note>51?51:note]; sid(o,(u8)f); sid(1+o,f>>8); sid(6+o,loud<<4); sid(4+o,0x41); }
void drum(u8 a) { if (a) { sid(14,0); sid(15,60); sid(20,0xE0); sid(18,0x81); was[2]=0; } else sid(18,0x40); }
void setup(void) { u8 i; for (i=0;i<25;++i) sid(i,0); sid(3,8); sid(10,4); sid(17,6); sid(24,15); colour(0,0); }
