/* Konami Viper: PowerPC MPC8240, 3dfx Voodoo 3, own work */
#include "g.h"
#include "voodoo3.h"
static void conf(u32 r,u32 v) { out32(0xFEC00000,0x80000000u|12<<11|r); out32(0xFEE00000,v); }
extern volatile u32 beats; void sound_open(void); void sound_tune(const s16* t,int n,const s16* b,int m); extern volatile int playing,hit[2]; extern volatile u32 at[2];
static inline u32 count(void) { u32 v; __asm__ volatile("mftb %0":"=r"(v)); return v; }
/* the processor's clock is measured against the sound: 256 pairs of 44,100 a second for each beat */
static u32 perbeat=1<<30; /* counts in 64 beats, 371,519 millionths of a second */
u32 stage_time(void) { static u32 last,us; static unsigned long long rest; u32 c=count(),d; d=c-last; last=c; rest+=(unsigned long long)d*371519u; { u32 q=0,p=perbeat; int s; for (s=21;s>=0;--s) if (rest>=(unsigned long long)p<<s) { rest-=(unsigned long long)p<<s; q+=1u<<s; } us+=q; } return us; }
void stage_idle(void) { }
const char* stage_name(void) { return "THE BOARD'S VOODOO 3"; }
void stage_tune(const s16* tune,int n,const s16* boom,int m) { sound_tune(tune,n,boom,m); playing=1; }
void stage_noise(int loud) { static int k; k^=1; hit[k]=0; at[k]=0; hit[k]=loud; }
void stage_quiet(void) { playing=0; }
void stage_show(void) { swap(); }
float sqrtf(float x) { double y,h=x*.5; if (x<=0) return 0; __asm__("frsqrte %0,%1":"=d"(y):"d"((double)x)); y*=1.5-h*y*y; y*=1.5-h*y*y; y*=1.5-h*y*y; y*=1.5-h*y*y; return (float)(x*y); }
void board_main(void) { u32 b,t; conf(0x10,0x82000000); conf(0x14,0x84000000); conf(0x18,0x800001); conf(4,3); sound_open();
	b=beats; while (beats==b); b=beats; t=count(); while (beats-b<64); perbeat=count()-t; stage_time(); card_open(); game(); for (;;) stage_idle(); }
