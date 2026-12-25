/* main.c : "Pokitto Benchmark" for the Pokitto (LPC11U68, Cortex-M0+ at 72 MHz, 36 KB of memory). The game draws 110 x 88 points of up to 256 colours, each is
   2 x 2 points of the screen of 220 x 176. It runs without PokittoLib. No library but the compiler's own. */
#include <string.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed short s16; typedef signed int s32;
#define HOT __attribute__((optimize("O3")))
#include "../colour.h"
#define REG(a) (*(volatile u32*)(a))
#define SYS(o) REG(0x40048000+(o))
#define T0(o) REG(0x40014000+(o))
#define DIR(p) REG(0xa0002000+4*(p))
#define MASK(p) REG(0xa0002080+4*(p))
#define MPIN(p) REG(0xa0002180+4*(p))
#define SET(p) REG(0xa0002200+4*(p))
#define CLR(p) REG(0xa0002280+4*(p))

/* ---- sound: 11025 points a second, 8 bits, from an interrupt; the lower four bits are pins of port 1, the upper four pins of port 2 ---- */
#include "../beep.h"
static void tone_(u8 v) { note(v); } static void quiet_(void) { note(0); } static void begun(int s) { (void)s; }
static void sound(void) { u32 v=(u32)((beep()>>8)+128)&255; CLR(1)=15u<<28; SET(1)=(v&15)<<28; u32 m=MASK(2); MASK(2)=~(15u<<20); MPIN(2)=(v>>4)<<20; MASK(2)=m; }

/* ---- the clock: 32 beats a second ---- */
static volatile u8 beats; static void beat(void) { T0(0)=1; beats++; }
static void halt_(void) { static u8 seen; if (seen!=beats) { seen++; tick++; } }

/* ---- the screen: 16 pins of port 2 carry a word, a pulse on port 1 takes it over ---- */
#define PULSE() (CLR(1)=1u<<12,SET(1)=1u<<12)
static void lcd(u32 n,u32 v) { CLR(0)=4; MPIN(2)=n<<3; PULSE(); SET(0)=4; MPIN(2)=v<<3; PULSE(); }
HOT static void flip_(void) { lcd(0x20,0); lcd(0x21,0); CLR(0)=4; MPIN(2)=0x22<<3; PULSE(); SET(0)=4; const PX* p=pix; for (int y=0;y<PH;y++,p+=PW) for (int k=0;k<2;k++) for (int x=0;x<PW;x++) { MPIN(2)=(u32)PALETTE[p[x]]<<3; PULSE(); PULSE(); } }

/* The second timer only runs along: while one runs without a goal, PokittoEmu looks at all timers every 128 beats of the processor, otherwise it loses the one for the sound */
int main(void) { SYS(8)=0x25; SYS(0x238)&=~(1u<<7); for (int i=0;i<100000&&!(SYS(0xc)&1);i++) { } SYS(0x70)=3; SYS(0x74)=0; SYS(0x74)=1; SYS(0x80)|=1u<<6|1u<<9|1u<<10|1u<<16;
	DIR(0)|=4|1u<<7; DIR(1)|=1|1u<<12|15u<<28; DIR(2)|=0xffffu<<3|15u<<20; SET(0)=1u<<7; SET(1)=1u<<12; CLR(1)=1; for (volatile int i=0;i<1000;i++) { } SET(1)=1; MASK(2)=~(0xffffu<<3); lcd(3,0x1038); lcd(0x36,175); lcd(0x37,0); lcd(0x38,219); lcd(0x39,0);
	T0(0xc)=71; T0(0x18)=31250; T0(0x14)=3; T0(4)=1; REG(0x40018004)=1; REG(0xe000e100)=1u<<18; while (!beats) { } beats=0; REG(0xe000e014)=6530; REG(0xe000e018)=0; REG(0xe000e010)=7;
	main_(); for (;;) halt_(); }

/* ---- the table the processor starts from ---- */
extern u32 stack_top[],data_from[],data_start[],data_end[],bss_start[],bss_end[];
static void begin_(void) { u32 *s=data_from,*d=data_start; while (d<data_end) *d++=*s++; for (d=bss_start;d<bss_end;) *d++=0; main(); for (;;) { } }
static void stuck(void) { for (;;) { } }
__attribute__((section(".vectors"),used)) static void* const vectors[48]={stack_top,(void*)begin_,(void*)stuck,(void*)stuck,[11]=(void*)stuck,[14]=(void*)stuck,[15]=(void*)sound,[34]=(void*)beat};
