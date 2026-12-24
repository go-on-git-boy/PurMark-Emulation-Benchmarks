/* plat.c : screen and sound of the Fujitsu FM-7 */
#include "plat.h"
extern const u8 font8[]; void copy_out(void); void sub_start(void); void sub_bands(const u8* b);
#define COLOUR ((u8*)0xFD38)
#define PSGC (*(u8*)0xFD0D)
#define PSGD (*(u8*)0xFD0E)
u8 buf[5504]; u8 mens[7680]; void shifts(void);
/* four pairs of colours for each scene (points * 16 + paper; 0 black, 1 blue, 2 red, 3 violet, 4 green, 5 cyan, 6 yellow, 7 white), then for how many lines which pair. The first pair is also what lies beside the picture */
static const u8 PAIRS[20]={ 0x70,0x71,0x40,0x70, 0x70,0x25,0x40,0x64, 0x70,0x71,0x60,0x20, 0x70,0x50,0x60,0x70, 0x70,0x61,0x71,0x70 };
static const u8 BANDS[50]={ 68,1,92,2,12,0,0,0,0,0, 64,1,32,2,64,3,12,0,0,0, 96,1,48,2,16,3,12,0,0,0, 30,1,90,0,40,2,12,0,0,0, 12,1,160,2,0,0,0,0,0,0 };
void blank(void) { u8 i; for (i=0;i<8;++i) COLOUR[i]=0; }
void show(void) { copy_out(); }
void look(u8 k) { const u8* p=PAIRS+(u16)k*4; u8 i; blank(); clear_to(PH+HUDH); copy_out(); sub_bands(BANDS+(u16)k*10); copy_out(); for (i=0;i<4;++i) { COLOUR[i]=p[i]&7; COLOUR[i+4]=p[i]>>4; } }
static void eight(u8* d,char t) { const u8* f; u8 i; if (t>='a') t-=32; f=font8+(u16)(u8)(t-32)*8; for (i=0;i<8;++i) { *d=*f++; d+=STRIDE; } }
void letter(u8 x,u8 y,u8 c,char t) { eight(buf+(u16)y*320+32+x,t); }
void hudtext(const char* t) { u8* d=buf+162*32; while (*t) eight(d++,*t++); }
/* the periods of the notes for the sound chip, which gets 1228800 beats a second */
static const u16 PERIOD[52]={1174,1108,1046,987,932,880,830,784,740,698,659,622,587,554,523,494,466,440,415,392,370,349,329,311,294,277,262,247,233,220,208,196,185,175,165,156,147,139,131,123,116,110,104,98,92,87,82,78,73,69,65,62};
static void ay(u8 r,u8 v) { PSGD=r; PSGC=3; PSGC=0; PSGD=v; PSGC=2; PSGC=0; }
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { ay(8+n,0); return; } if (note>51) note=51; p=PERIOD[note]; ay(n*2,(u8)p); ay(n*2+1,(u8)(p>>8)); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x1C); ay(10,14); } else ay(7,0x38); }
void draw_init(void) { shifts(); }
void pc_main(void) { u8 i; blank(); for (i=0;i<11;++i) ay(i,0); ay(7,0x38); sub_start(); draw_init(); main_(); }
