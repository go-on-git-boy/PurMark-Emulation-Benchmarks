/* Midway Seattle (MIPS R5000, Galileo bridge, Voodoo Graphics) and Midway Vegas (R5000, NEC Vrc5074 bridge, Voodoo 2), own work */
#include "g.h"
#define REG(a) (*(volatile u32*)(a))
#ifdef BOARD_vegas
#define MHZ 125
#define REG16(a) (*(volatile u16*)(a))
/* the bridge shows the cards' settings from 0x10000000 on, one address line for each place; the picture card sits in place 3 */
static void conf(u32 r,u32 v) { REG(0xB1000000+r)=v; } static u32 conf_in(u32 r) { return REG(0xB1000000+r); }
#define ASIC(r) REG16(0xBB400000+(r)*2)
enum { CONTROL=0,ORDER=1,STAT=2 };
#define QUEUE REG(0xBB401000)
#define REST() REG(0xBB007000)=0
#else
#define BRIDGE(r) REG(0xAC000000+(r))
#define MHZ 75
#define VIDEO 8
static void conf(u32 r,u32 v) { BRIDGE(0xCF8)=0x80000000u|VIDEO<<11|r; BRIDGE(0xCFC)=v; } static u32 conf_in(u32 r) { BRIDGE(0xCF8)=0x80000000u|VIDEO<<11|r; return BRIDGE(0xCFC); }
#define ASIC(r) REG(0xB6000000+(r)*4)
enum { STAT=5,ORDER=6,CONTROL=7 };
#define QUEUE REG(0xB3000000)
#define REST() REG(0xB7100000)=0
#endif
static inline u32 count(void) { u32 v; __asm__ volatile("mfc0 %0,$9":"=r"(v)); return v; }
u32 stage_time(void) { static u32 last,us,rest; u32 c=count(),d; d=c-last+rest; last=c; us+=d/MHZ; rest=d%MHZ; return us; }
void stage_idle(void) { REST(); }
const char* stage_name(void) { return "THE BOARD'S VOODOO GRAPHICS"; }
#define FIFO 0
#include "voodoo.h"
/* ---- sound: everything is given to the sound processor once, then it only gets orders */
static int queued; static void give(u32 v) { if (!queued) { while (!(ASIC(STAT)&8)); queued=256; } --queued; QUEUE=v&0xFFFF; }
static void order(u32 v) { int m=100000; while (!(ASIC(STAT)&0x80)&&m--); ASIC(ORDER)=v; }
void stage_tune(const s16* tune,int n,const s16* boom,int m) { int i;
#ifdef BOARD_vegas
	*(volatile u8*)0xBB000000=0x0F;
#else
	REG(0xB7F00000)=2;
#endif
	ASIC(0)=0xE2; ASIC(CONTROL)=0; pause(1000); ASIC(CONTROL)=5; pause(1000); for (i=0;i<184*1024;++i) give(i<n?tune[i]*3/4:0); for (i=0;i<6144;++i) give(i*2<m?boom[i*2]:0); order(0x101); }
void stage_noise(int loud) { order(0x2000|loud*16); }
void stage_quiet(void) { order(0x102); }
void stage_show(void) { swap(); }
void board_main(void) {
#ifdef BOARD_vegas
	*(volatile u8*)0xBB200003=7;
#endif
	conf(0x10,0x08000000); card_open(0xA8000000); game(); for (;;) stage_idle(); }
