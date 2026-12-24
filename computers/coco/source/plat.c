/* plat.c : screen and sound of the Tandy Color Computer and Dragon */
#include "plat.h"
#define VDG (*(u8*)0xFF22)
#define PIC ((u8*)0x400)
extern const u8 font8[]; extern u16 tone; void copy_out(void);
u8 buf[5504]; u8 mens[7680]; void shifts(void);
void blank(void) { u16* p; for (p=(u16*)PIC;p!=(u16*)(PIC+6144);++p) *p=0; }
void show(void) { copy_out(); }
void look(u8 k) { clear_to(PH+HUDH); copy_out(); }
static void eight(u8* d,char t) { const u8* f; u8 i; if (t>='a') t-=32; f=font8+(u16)(u8)(t-32)*8; for (i=0;i<8;++i) { *d=*f++; d+=STRIDE; } }
void letter(u8 x,u8 y,u8 c,char t) { eight(buf+(u16)y*320+32+x,t); }
void hudtext(const char* t) { u8* d=buf+162*32; while (*t) eight(d++,*t++); }
static const u16 HALF[52]={302,285,269,254,240,226,214,201,191,180,170,160,151,142,134,127,120,114,106,101,95,89,85,80,75,72,67,64,60,56,54,50,47,45,42,40,38,36,34,32,30,29,27,25,24,22,21,20,19,18,18,18};
void voice(u8 n,u8 note,u8 loud) { if (note==255) { tone=0; return; } if (note>51) note=51; tone=HALF[note]; }
void drum(u8 a) { }
void draw_init(void) { shifts(); }
void pc_main(void) { tone=0; blank(); VDG=0xF8; draw_init(); main_(); }
