/* main.c : "MRE Phone Benchmark" for phones with MediaTek's MRE (.vxp programs): a picture of 240 x 320 points in 65536 colours, drawn by the processor alone.
   Of the system only the eight functions below are used, found by their names. No library at all, not even the compiler's own. */
#include <string.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed short s16; typedef signed int s32;
#define HOT __attribute__((optimize("O3")))
#define DIRECT
#include "../colour.h"
static int (*vm_layer)(int x,int y,int w,int h,int clear); static u8* (*vm_buffer)(int layer); static int (*vm_flush)(int* layers,int n); static int (*vm_timer)(int ms,void (*f)(int)); static u32 (*vm_ticks)(void); static int (*vm_width)(void),(*vm_height)(void); static int layer;
static void tone_(u8 v) { (void)v; } static void quiet_(void) { } static void begun(int s) { (void)s; } /* its emulators give no sound */

/* ---- dividing, copying and filling. The compiler's own parts are left out: VxpEmu carries out long multiplications and the change between the processor's two languages wrongly, so everything here is in the short one (Thumb) ---- */
#define KEEP __attribute__((used,noinline,optimize("no-tree-loop-distribute-patterns")))
KEEP unsigned long long __aeabi_uidivmod(u32 a,u32 b) { u32 q=0,n=1; if (!b) return 0; if (a>=b) { while (b<=a>>4&&n<1u<<27) b<<=4,n<<=4; while (b<=a>>1) b<<=1,n<<=1; for (;n;n>>=1,b>>=1) if (a>=b) { a-=b; q|=n; } } return (unsigned long long)a<<32|q; }
KEEP u32 __aeabi_uidiv(u32 a,u32 b) { return (u32)__aeabi_uidivmod(a,b); }
KEEP unsigned long long __aeabi_idivmod(s32 a,s32 b) { unsigned long long v=__aeabi_uidivmod(a<0?-(u32)a:(u32)a,b<0?-(u32)b:(u32)b); u32 q=(u32)v,r=(u32)(v>>32); if ((a^b)<0) q=-q; if (a<0) r=-r; return (unsigned long long)r<<32|q; }
KEEP s32 __aeabi_idiv(s32 a,s32 b) { return (s32)(u32)__aeabi_idivmod(a,b); }
KEEP void* memcpy(void* d,const void* s,size_t n) { u8* a=d; const u8* b=s; if (!(((u32)a|(u32)b)&3)) { for (;n>=16;n-=16,a+=16,b+=16) { ((u32*)a)[0]=((const u32*)b)[0]; ((u32*)a)[1]=((const u32*)b)[1]; ((u32*)a)[2]=((const u32*)b)[2]; ((u32*)a)[3]=((const u32*)b)[3]; } } while (n--) *a++=*b++; return d; }
KEEP void* memset(void* d,int v,size_t n) { u8* a=d; for (;n&&((u32)a&3);n--) *a++=(u8)v; u32 w=(u8)v*0x01010101u; for (;n>=4;n-=4,a+=4) *(u32*)a=w; while (n--) *a++=(u8)v; return d; }

/* ---- the system calls the program 30 times a second and wants it to come back. The game has a stack of its own, so that it can stop anywhere and go on there ---- */
static u32 room[2048] __attribute__((aligned(8))); static u32 *mine,*theirs;
__attribute__((naked,noinline)) static void change(u32** save,u32* to) { __asm__ volatile("push {r4-r7,lr}\n mov r4,r8\n mov r5,r9\n mov r6,r10\n mov r7,r11\n push {r4-r7}\n mov r2,sp\n str r2,[r0]\n mov sp,r1\n pop {r4-r7}\n mov r8,r4\n mov r9,r5\n mov r10,r6\n mov r11,r7\n pop {r4-r7,pc}":::"memory"); }
static u32 began,beats;
/* One beat for each call, so that a beat too many counts for the next picture. The phone calls only every 33 thousandths of a second, and without this the game would be 5 per cent too slow */
static void halt_(void) { u32 due=(vm_ticks()-began)*4/125-beats; if (!due) { change(&mine,theirs); return; } u32 n=due>3?due-2:1; beats+=n; tick=tick+n>255?255:tick+n; }
static void flip_(void) { vm_flush(&layer,1); }
static void again(int t) { (void)t; change(&theirs,mine); }
static void whole(void) { main_(); for (;;) halt_(); }
static void happens(int what,int more) { static int up; (void)more; if (up||what!=4) return; up=1; layer=vm_layer((vm_width()-PW)/2,(vm_height()-PH)/2,PW,PH,-1); pix=(PX*)vm_buffer(layer); mine=room+2048-9; room[2047]=(u32)whole; began=vm_ticks(); vm_timer(10,again); }
void start(void* (*find)(const char*)) { vm_layer=(int (*)(int,int,int,int,int))find("vm_graphic_create_layer"); vm_buffer=(u8* (*)(int))find("vm_graphic_get_layer_buffer"); vm_flush=(int (*)(int*,int))find("vm_graphic_flush_layer"); vm_timer=(int (*)(int,void (*)(int)))find("vm_create_timer"); vm_ticks=(u32 (*)(void))find("vm_get_tick_count"); vm_width=(int (*)(void))find("vm_graphic_get_screen_width"); vm_height=(int (*)(void))find("vm_graphic_get_screen_height"); ((int (*)(void (*)(int,int)))find("vm_reg_sysevt_callback"))(happens); }
