/* plat.c : screen, clock and sound of the Hector */
#include "plat.h"
volatile u16 tick; extern u16 half; extern volatile u8 two; extern u8 lines[172]; static u8 page;
#define A (*(volatile u8*)0x1000)	/* colour 0, colour 2 */
#define B (*(volatile u8*)0x1800)	/* colour 1, colour 3 */
#define SCREEN ((u8*)0xC000)
#define LEFT ((u8*)0xFB00)
void draw_init(void); void copy_out(void); void tone(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* the three colours of the scene (1 red, 2 green, 3 yellow, 4 blue, 5 violet, 6 light blue, 7 white), then how many lines and the masks */
static const u8 LOOK[5][12]={ {6,3,2, 64,0x55,24,0xAA,72,0xFF,12,0x55,0}, {6,3,2, 64,0x55,60,0xFF,36,0xAA,12,0x55,0}, {6,3,1, 56,0x55,88,0xAA,16,0xFF,12,0x55,0}, {6,3,7, 56,0x55,44,0xFF,60,0xAA,12,0xFF,0}, {6,3,7, 172,0xFF,0} };
void blank(void) { memset(SCREEN,0,14592); }
void look(u8 k) { const u8* p=LOOK[k]; u8 y=0,n; page=0; blank(); A=p[1]<<3; B=two=p[0]|p[2]<<3; p+=3; while ((n=*p)) { while (n--) lines[y++]=p[1]; p+=2; } }
static u16 note_;
void show(void) { if (!page) copy_out(); half=note_; tone(); }	/* the loudspeaker needs the processor: a short piece of the tune after every picture */
static const u16 PERIOD[12]={1472,1390,1312,1238,1169,1103,1041,983,928,876,826,780};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (n) return; if (note==255||loud<8) { note_=0; return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; note_=p; }
void drum(u8 a) { a; }
void paper(void) { page=1; }
/* a letter in 8 points, 30 of them in a line: two bytes for each of the 8 lines */
void type(u8 x,u8 y,const char* t) { const u8* f; u8* d; u8 i,c; for (;(c=*t);++t,++x) { if (c>='a') c-=32; f=font8+(u16)(u8)(c-32)*8; d=SCREEN+64*30+1+(u16)y*704+(u8)(x-1)*2; for (i=0;i<8;++i) { c=*f++; d[0]=LEFT[c]; d[1]=LEFT[256+c]; d+=64; } } }
void setup(void) { u8 i=0,k,a,b; do { a=b=0; for (k=0;k<4;++k) { if (i&(u8)(128>>k)) a|=(u8)(3<<k*2); if (i&(u8)(8>>k)) b|=(u8)(3<<k*2); } LEFT[i]=a; LEFT[256+i]=b; } while (++i); draw_init(); }
