typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef unsigned char u8;
#include "font.h"
#define R(a) (*(vu32*)(a))
#define P(a) R(0xA05F8000+(a))
#define APART __attribute__((noinline)) /* one very large function made the compiler (gcc 13.3) mix up places on the stack */
int main(void);
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }

/* start, and an interrupt handler that counts vertical blanks and finished pictures like the console's own library */
__asm__(".section .text.start\n.globl _start\n_start:\n mov.l 1f,r15\n mov.l 4f,r0\n ldc r0,sr\n mov.l 2f,r0\n lds r0,fpscr\n mov.l 5f,r0\n ldc r0,vbr\n mov.l 3f,r0\n jmp @r0\n nop\n.align 2\n"
"1: .long 0x8cff0000\n2: .long 0x00040001\n3: .long main\n4: .long 0x400000f0\n5: .long vbase\n"
".align 8\nvbase:\n .org vbase+0x100\n bra .\n nop\n .org vbase+0x400\n bra .\n nop\n .org vbase+0x600\n"
#ifdef ELAN
" mov.l 10f,r0\n mov.l @r0,r1\n mov.l r1,@r0\n" /* Naomi 2: the second picture chip reports the ends of lists too, else the interrupt never ends */
#endif
" mov.l 6f,r0\n mov.l @r0,r1\n mov.l r1,@r0\n mov.l 7f,r2\n mov.l @r2,r3\n or r1,r3\n mov.l r3,@r2\n mov #8,r3\n tst r3,r1\n bt 8f\n mov.l 9f,r2\n mov.l @r2,r3\n add #1,r3\n mov.l r3,@r2\n8: rte\n nop\n"
".align 2\n6: .long 0xA05F6900\n7: .long irqs\n9: .long ticks\n"
#ifdef ELAN
"10: .long 0xA25F6900\n"
#endif
".text\n");
volatile u32 irqs, ticks;
static vu32* sq = (vu32*)0xE0000000;
typedef union { u32 u[8]; float f[8]; } W;

static float fsin(float x) { /* period 1 */
	x-=(int)x; if (x<0) x+=1; float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x;
	return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float fcos(float x) { return fsin(x+.25f); }
static float fabsf_(float x) { return x<0?-x:x; }
static float fsqrt_(float x) { return __builtin_sqrtf(x); }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }

/* ---- tile accelerator ---- */
static u32 npoly,npts;
/* Naomi 2: what goes to the picture chip goes through the geometry chip. The frame is written as a list into that chip's memory, then one command runs it */
#ifdef ELAN
#define NEXTSQ ((vu32*)((u32)sq+32))
static u32 elist,ending=0x80;
#define LIST(n) (ending=(n)==4?0x200000u:0x80u<<(n))
#else
#define NEXTSQ ((vu32*)(0xE0000000|(((u32)sq+32)&0x3f)))
#define LIST(n) (void)0
#endif
static inline void send(const u32* d) { for (int i=0;i<8;i++) sq[i]=d[i]; __asm__ volatile("pref @%0"::"r"(sq)); sq=NEXTSQ; }
enum { OPAQUE=0, SEETHROUGH=2, CUTOUT=4 };
static void hdr(int list,int src,int dst,int depth,int write,u32 tcw,int us,int vs,int cull) {
	LIST(list); W w; w.u[0]=0x80000002|(list<<24)|(tcw?8:0); w.u[1]=((u32)depth<<29)|(cull<<27)|(write?0:1<<26);
	w.u[2]=((u32)src<<29)|(dst<<26)|(2<<22)|(list!=OPAQUE?1<<20:0)|(1<<13)|((list==OPAQUE?1:3)<<6)|(us<<3)|vs; w.u[3]=tcw; w.u[4]=w.u[5]=w.u[6]=w.u[7]=0; send(w.u); }
static void vtx(float x,float y,float z,float u,float v,u32 c,int end) { W w; w.u[0]=end?0xF0000000:0xE0000000; w.f[1]=x;w.f[2]=y;w.f[3]=z;w.f[4]=u;w.f[5]=v;w.u[6]=c;w.u[7]=0; send(w.u); }
static void quad(float x,float y,float w,float h,float z,float u0,float v0,float u1,float v1,u32 a,u32 b) {
	vtx(x,y+h,z,u0,v1,b,0); vtx(x,y,z,u0,v0,a,0); vtx(x+w,y+h,z,u1,v1,b,0); vtx(x+w,y,z,u1,v0,a,1); npoly+=2; }
static void eol(void) { W w={{0}}; send(w.u);
#ifdef ELAN
	w.u[0]=0x08000E00; w.u[3]=ending; send(w.u); /* the chip waits here until the picture chip has the whole list */
#endif
}
#ifdef ELAN
static void ebegin(int b) { elist=b*0x400000; sq=(vu32*)(0xE2000000+elist); }
static void ekick(void) { u32 n=((u32)sq-0xE2000000)-elist; vu32* c=(vu32*)0xA9000000; c[0]=0x08000F00; c[1]=elist; c[2]=0x09000000; c[3]=n; c[4]=c[5]=c[6]=0; c[7]=0; }
#endif

/* ---- textures: all calculated at the start ---- */
#define VR 0xA4000000u /* 64-bit area */
#define TX_SKY(i) (0x400000u+(i)*0x20000u) /* four of 256x256, one for every scene */
#define TX_WALL   0x480000u
#define TX_SKIN(i) (0x600000u+(i)*0x20000u) /* eight cats: fur, eye and 24 other colors */
#define TX_AMP    0x4A0000u
#define TX_TONGUE 0x4C0000u
#define TX_FLOOR  0x4E0000u
#define TX_MAP    0x500000u /* the color picture of the public domain models */
#define TX_GLOW   0x520000u
#define TX_FONT   0x528000u
#define TX_FIRE   0x540000u /* two of 128x128, calculated new for every picture */
#define TX_LIVE(i) (0x560000u+(i)*0x20000u) /* two times two of 256x256, new for every picture */
#define TX_SMOKE  0x5E0000u
#define TX_LID    0x5E8000u /* the big eyes: lids with a hole, and a whole small eye */
#define TX_LITTLE 0x5F8000u
#define T565(a) ((1u<<27)|((a)>>3))
#define T4444(a) ((2u<<27)|((a)>>3))
static u16 tw[256]; static u32 twid(int x,int y) { return tw[y]|(tw[x]<<1); }
static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
	#define H(p,q) hash((p)&(m-1),(q)&(m-1))
	return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
static u32 c565(float r,float g,float b) { int R=r*31,G=g*63,B=b*31; if (R>31)R=31; if (G>63)G=63; if (B>31)B=31; if(R<0)R=0; if(G<0)G=0; if(B<0)B=0; return (R<<11)|(G<<5)|B; }
static void put16(u32 t,int x,int y,u32 c) { *(volatile u16*)(VR+t+twid(x,y)*2)=c; }
