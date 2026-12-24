/* plat.c : screen and sound of the Thomson MO5 */
#include "plat.h"
#define PORT (*(u8*)0xA7C0)
extern const u8 font8[]; extern u16 tone; void copy_out(void);
u8 buf[5504]; u8 mens[7680]; void shifts(void);
/* the colours for each scene: how many lines, then points and paper (0 black, 1 red, 2 green, 3 yellow, 4 blue, 5 violet, 6 cyan, 7 white, 8 to 15 the same lighter, 15 orange) */
static const u8 BANDS[50]={ 68,0x74,92,0x20,12,0x70,0,0,0,0, 64,0x46,32,0x20,64,0xA0,12,0x70,0,0, 96,0x74,48,0xB0,16,0xF0,12,0x70,0,0, 30,0x60,90,0x70,40,0x30,12,0x70,0,0, 12,0x34,160,0x74,0,0,0,0,0,0 };
void blank(void) { u8* p; PORT=0; for (p=(u8*)0;p!=(u8*)0x2000;++p) *p=0; PORT=1; }
void show(void) { copy_out(); }
void look(u8 k) { const u8* b=BANDS+(u16)k*10; u8 n,i,c; u8* p=(u8*)(14*40+4); clear_to(PH+HUDH); copy_out(); PORT=0; while (*b) { n=b[0]; c=b[1]; b+=2; for (;n;--n) { for (i=0;i<32;++i) *p++=c; p+=8; } } PORT=1; }
static void eight(u8* d,char t) { const u8* f; u8 i; if (t>='a') t-=32; f=font8+(u16)(u8)(t-32)*8; for (i=0;i<8;++i) { *d=*f++; d+=STRIDE; } }
void letter(u8 x,u8 y,u8 c,char t) { eight(buf+(u16)y*320+32+x,t); }
void hudtext(const char* t) { u8* d=buf+162*32; while (*t) eight(d++,*t++); }
static const u16 HALF[52]={338,319,301,284,268,253,239,225,213,201,190,179,169,159,150,142,134,127,119,113,106,100,95,89,84,80,75,71,67,63,60,56,53,50,47,45,42,40,38,36,34,32,30,28,27,25,24,22,21,20,20,20};
void voice(u8 n,u8 note,u8 loud) { if (note==255) { tone=0; return; } if (note>51) note=51; tone=HALF[note]; }
void drum(u8 a) { }
void draw_init(void) { shifts(); }
void pc_main(void) { PORT=1; tone=0; blank(); draw_init(); main_(); }
