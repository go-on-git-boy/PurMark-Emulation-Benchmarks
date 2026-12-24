/* plat.c : screen and clock of the BK-0010 */
#include "plat.h"
#include "font.h"
#define REG(a) (*(volatile u16*)(a))
#define SCREEN ((u16*)0x4000)
extern u8 buf[];
u16 now(void) { return (u16)(0xFFFF-REG(0xFFC8))>>2; }
void* memset(void* p,int v,unsigned n) { u8* d=p; while (n--) *d++=v; return p; }
/* two bits a point on the screen: 01 blue, 10 green, 11 red. The colour for each eight lines of blocks */
#define B 0x5555
#define G 0xAAAA
#define R 0xFFFF
static const u16 TINT[4][12]={{R,R,R,R,G,G,G,G,G,G,G,G},{B,B,B,B,G,G,G,G,G,G,G,G},{B,B,B,B,B,B,B,B,R,R,R,G},{B,B,B,B,R,R,R,R,G,G,G,G}};
static const u16 WIDE[16]={0,0xF000,0x0F00,0xFF00,0xF0,0xF0F0,0xFF0,0xFFF0,0xF,0xF00F,0xF0F,0xFF0F,0xFF,0xF0FF,0xFFF,0xFFFF};
static u8 k_; void copy(const u8* from,u16* to,u16 lines,u16 tint);
void look(u8 k) { REG(0xFFB4)=01330; k_=k; memset(SCREEN,0,16384); }
void show(void) { u8 i; const u8* p=buf; u16* d=SCREEN+32*16; for (i=0;i<12;++i) { copy(p,d,8,TINT[k_][i]); p+=128; d+=512; } }
void type(u8 x,u8 y,const char* t) { u16* d=SCREEN+(y==PAGES-1?232:y*14+8)*32+x; while (*t) { const u8* f=font[*t++-32]; u16* q=d++; u8 i,b; for (i=0;i<12;++i) { b=f[i]; { u16 w=0,m=3; while (b) { if (b&1) w|=m; m<<=2; b>>=1; } *q=w&(k_==4&&y==0?R:G); } q+=32; } } }
void gauge(u8 n) { u16* d=SCREEN+236*32+15; u8 i,j; for (i=0;i<=n;++i) for (j=0;j<8;++j) d[i+j*32]=G; }
void copy(const u8* from,u16* to,u16 lines,u16 tint) { do { u8 n=16; do { u8 b=*from++; u16 w=WIDE[b>>4]&tint; to[32]=w; *to++=w; w=WIDE[b&15]&tint; to[32]=w; *to++=w; } while (--n); to+=32; } while (--lines); }
