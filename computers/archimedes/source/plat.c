/* plat.c : screen, clock and sound by calls to RISC OS. The clock runs at 100 a second; the tune goes on at every look at it */
#include "plat.h"
void main_(void); void music(void);
struct regs { s32 r[4]; }; void swi(u32 n,struct regs* r);
static s32 call(u32 n,s32 a,s32 b,s32 c,s32 d) { struct regs r; r.r[0]=a; r.r[1]=b; r.r[2]=c; r.r[3]=d; swi(n,&r); return r.r[0]; }
void* memset(void* d,int c,unsigned n) { u8* p=d; while (n--) { *p++=c; __asm__ volatile(""); } return d; }
void* memcpy(void* d,const void* s,unsigned n) { u8* p=d; const u8* q=s; while (n--) { *p++=*q++; __asm__ volatile(""); } return d; }
static u32 zero,heard; static u8 bank; static u8* at[2];
static void vdu(u8 c) { call(0x00,c,0,0,0); }
static s32 var(s32 n) { static s32 in[2],out[2]; in[0]=n; in[1]=-1; call(0x31,(s32)in,(s32)out,0,0); return out[0]; }
u16 ticks(void) { u32 t=(u32)call(0x42,0,0,0,0)-zero; u8 k=0; while ((s32)(t-heard)>=2) { heard+=2; if (++k<8) music(); } return t; }
void show(void) { call(0x06,113,bank+1,0,0); call(0x06,19,0,0,0); bank^=1; scr=at[bank]; }
void blank(void) { u8 i; for (i=0;i<2;++i) { { u32 *p=(u32*)scr,n=320*256/16; do { p[0]=p[1]=p[2]=p[3]=0; p+=4; } while (--n); } show(); } }
void look(u8 k) { (void)k; }
#define NOTE(n) (0x4000+((s32)(n)-18)*0x1000/12)
void voice(u8 n,u8 note,u8 loud) { static u8 was[3]; if (note==255) { call(0x40189,n+1,0x100,0x4000,1); was[n]=0; return; } call(0x40189,n+1,(loud>was[n]?0x100:0x180)+0x38+loud*4,NOTE(note),5); was[n]=loud>8?0:loud; }
void drum(u8 a) { if (a) call(0x40189,4,0x170,0x4000,2); }
void c_main(void) { u8 i; s32 have; 
	vdu(22); vdu(13); call(0x36,0,0,0,0); have=var(150); if (have<320*256*2) call(0x2A,2,320*256*2-have,0,0); vdu(22); vdu(13); call(0x36,0,0,0,0);
	for (i=0;i<2;++i) { call(0x06,112,i+1,0,0); at[i]=(u8*)var(148); } bank=1; scr=at[1]; call(0x06,113,1,0,0);
	call(0x40140,4,0,0,0); call(0x40185,1,1,0,0); call(0x40185,2,1,0,0); call(0x40185,3,2,0,0); call(0x40185,4,8,0,0);
	zero=call(0x42,0,0,0,0); heard=0; draw_init(); main_(); }
