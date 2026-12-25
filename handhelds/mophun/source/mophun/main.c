/* main.c : "Mophun Benchmark" for the phones with mophun, the game system of 2002 (Sony Ericsson T300, T610 and others): a picture of 640 x 480 points, which is what the emulator
   MoRePhun shows, in 256 colours. The processor draws it alone into the picture of one large sprite; of the system only the functions below are used. No library at all. */
#include <stddef.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed short s16; typedef signed int s32;
#define HOT
/* ---- the system: these calls are put in by rv2pip.py ---- */
#define SYS __attribute__((naked,noipa,used))
#define BODY { __asm__ volatile("ret"); }
SYS u32 sys_vGetTickCount(void) BODY
SYS void sys_vClearScreen(s32 colour) BODY
SYS void sys_vFlipScreen(s32 wait) BODY
SYS void sys_vSpriteInit(int n) BODY
SYS void sys_vSpriteSet(int slot,void* s,int x,int y) BODY
SYS void sys_vUpdateSprite(void) BODY
SYS void sys_SYSSET(void* d,int v,u32 n) BODY
SYS void sys_SYSCPY(void* d,const void* s,u32 n) BODY
SYS void sys_SLEEP(void) BODY
u32 pip_room[8]; /* for rv2pip.py */
/* these are commands of the processor */
#define memcpy(d,s,n) sys_SYSCPY(d,s,n)
#define SPAN(p,n,c) sys_SYSSET(p,c,(u32)(n))
#define DIRECT
#include "../colour.h"
u32 __udivsi3(u32 a,u32 b) { u32 q=0,n=1; if (!b) return 0; if (a>=b) { while (b<=a>>1) b<<=1,n<<=1; for (;n;n>>=1,b>>=1) if (a>=b) { a-=b; q|=n; } } return q; }
s32 __divsi3(s32 a,s32 b) { u32 q=__udivsi3(a<0?-(u32)a:(u32)a,b<0?-(u32)b:(u32)b); return (a^b)<0?-(s32)q:(s32)q; }
/* the sprite is square, because MoRePhun takes its height for the length of a line; its last 160 lines are below the screen */
#define SIDE 640
_Static_assert(PW==SIDE,"");
static struct __attribute__((packed)) { u8 head[2]; u8 palette,format; s16 cx,cy; u16 w,h; u8 dots[SIDE*SIDE]; } sprite __attribute__((aligned(4)));
static void tone_(u8 v) { (void)v; } static void quiet_(void) { } static void begun(int s) { (void)s; } /* the emulator has no sound */
static u32 began,beats;
static void halt_(void) { u32 n; while (!(n=(sys_vGetTickCount()-began)*4/125-beats)) sys_SLEEP(); beats+=n; n+=tick; tick=n>255?255:n; }
static void flip_(void) { sys_vClearScreen(0); sys_vSpriteSet(0,&sprite.palette,0,0); sys_vUpdateSprite(); sys_vFlipScreen(1); }
void begin(void) { sprite.format=7; sprite.w=SIDE; sprite.h=SIDE; pix=sprite.dots; sys_vSpriteInit(1); began=sys_vGetTickCount(); main_(); for (;;) halt_(); }
__attribute__((section(".text.entry"),naked)) void start(void) { __asm__ volatile("andi sp,sp,-16\n jal ra,begin"); }
