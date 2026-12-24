/* m68.h : for the computers with a 68000 */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32; typedef s16 pos;
#define CONST const
static inline s16 DIVS(s32 a,s16 b) { __asm__("divs.w %1,%0":"+d"(a):"d"(b):"cc"); return a; }
static inline u32 MULU_(u16 a,u16 b) { u32 r=a; __asm__("mulu.w %1,%0":"+d"(r):"d"(b):"cc"); return r; }
static inline s32 MULS_(s16 a,s16 b) { s32 r=a; __asm__("muls.w %1,%0":"+d"(r):"d"(b):"cc"); return r; }
#define MUL(a,b) MULS_(a,b)
#define MULU(a,b) MULU_(a,b)
#define SCALE(w,b) ((u16)(MULU_(w,b)>>8))
static inline s32 SLOPE(s16 a,s16 b) { s16 n=a<0?-a:a; if (n>>6<b) return (s32)DIVS((s32)a<<8,b)<<8; return (s32)DIVS(a,b)<<16; }
static inline s32 FAR(s32 d,s16 n) { return MULS_(d>>8,n)<<8; }
extern volatile u16 tick;
#define now() tick
