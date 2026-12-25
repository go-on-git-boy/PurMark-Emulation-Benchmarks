/* plat.c : screen and sound of the Basic Master Level 3 */
#include "plat.h"
#define IO(a) (*(u8*)(0xFF00+(a)))
#define PIC ((u8*)0x400)
extern const u8 font8[]; extern u16 tone; void copy_out(void);
u8 buf[5504]; u8 mens[7680]; void shifts(void); u8 paint[172];
/* the picture chip: 40 letters by 25 rows, 60 pictures a second */
static const u8 CHIP[14]={63,40,51,52,31,6,25,28,0,7,32,0,4,0};
/* for how many lines which colour, for each scene (1 blue, 2 red, 3 violet, 4 green, 5 cyan, 6 yellow, 7 white) */
static const u8 BANDS[50]={ 68,5,92,4,12,7,0,0,0,0, 64,5,96,6,12,7,0,0,0,0, 96,5,48,7,16,4,12,7,0,0, 30,3,90,6,40,3,12,7,0,0, 12,6,160,7,0,0,0,0,0,0 };
void blank(void) { u8* p; u8 i; IO(0xD8)=0x17; for (p=PIC;p!=PIC+16384;++p) *p=0; for (i=0;i<14;++i) { IO(0xC6)=i; IO(0xC7)=CHIP[i]; } IO(0xD6)=0; IO(0xD0)=0; }
void show(void) { copy_out(); }
void look(u8 k) { const u8* b=BANDS+(u16)k*10; u8* p=paint; u8 n; clear_to(PH+HUDH); copy_out(); while (n=*b++) { while (n) { *p++=*b|0x10; --n; } ++b; } copy_out(); }
static void eight(u8* d,char t) { const u8* f; u8 i; if (t>='a') t-=32; f=font8+(u16)(u8)(t-32)*8; for (i=0;i<8;++i) { *d=*f++; d+=STRIDE; } }
void letter(u8 x,u8 y,u8 c,char t) { eight(buf+(u16)y*320+32+x,t); }
void hudtext(const char* t) { u8* d=buf+162*32; while (*t) eight(d++,*t++); }
static const u16 HALF[52]={341,322,304,287,271,255,242,227,216,203,192,181,171,160,151,143,135,129,120,114,107,100,96,90,85,81,76,72,68,63,61,56,53,51,47,45,43,41,38,36,34,33,30,28,27,25,24,23,21,20,20,20};
void voice(u8 n,u8 note,u8 loud) { if (note==255) { tone=0; return; } if (note>51) note=51; tone=HALF[note]; }
void drum(u8 a) { }
void draw_init(void) { shifts(); }
void pc_main(void) { tone=0; blank(); draw_init(); main_(); }
