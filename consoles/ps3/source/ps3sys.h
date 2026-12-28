/* ps3sys.h : the console's own system as the game sees it, and the few things of a C library the game needs, our own (nothing of Sony's is used to build) */
typedef unsigned char U8; typedef unsigned short U16; typedef unsigned U32; typedef unsigned long long U64; typedef int i32; typedef unsigned long size_t;
typedef unsigned char u8,uint8_t; typedef unsigned short u16; typedef unsigned u32; typedef short s16; typedef int int32_t; typedef volatile u32 vu32;
#define PTR(a) ((void*)(size_t)(U32)(a))
#define ADR(p) ((U32)(size_t)(p))
#define SYNC __asm__ volatile("sync":::"memory")
static inline long sc8(long n,long a,long b,long c,long d,long e,long f) { register long r11 __asm__("11")=n,r3 __asm__("3")=a,r4 __asm__("4")=b,r5 __asm__("5")=c,r6 __asm__("6")=d,r7 __asm__("7")=e,r8 __asm__("8")=f; __asm__ volatile("sc":"+r"(r3),"+r"(r11),"+r"(r4),"+r"(r5),"+r"(r6),"+r"(r7),"+r"(r8)::"0","9","10","12","cr0","ctr","lr","memory"); return r3; }
static inline U64 ticks(void) { U64 t; do __asm__ volatile("mftb %0":"=r"(t)); while (!(U32)t); return t; } /* 79 800 000 a second */
static void say(const char* s) { int n=0; static U32 w; while (s[n]) n++; sc8(403,0,(long)s,n,(long)&w,0,0); }
static void rest(U32 us) { sc8(141,us,0,0,0,0,0); }
void* memcpy(void* d,const void* s,size_t n) { U8* a=d; const U8* b=s; if (!(((size_t)a|(size_t)b)&7)) for (;n>7;n-=8,a+=8,b+=8) *(U64*)a=*(const U64*)b; else if (!(((size_t)a|(size_t)b)&3)) for (;n>3;n-=4,a+=4,b+=4) *(U32*)a=*(const U32*)b; while (n--) *a++=*b++; return d; }
void* memset(void* d,int c,size_t n) { U8* a=d; U64 v=(c&255)*0x0101010101010101ull; for (;n&&(size_t)a&7;n--) *a++=c; for (;n>7;n-=8,a+=8) *(U64*)a=v; while (n--) *a++=c; return d; }
size_t strlen(const char* s) { size_t n=0; while (s[n]) n++; return n; }
/* just enough for the game's lines: %u and %08X */
static int snprintf(char* s,size_t n,const char* f,...) { __builtin_va_list a; __builtin_va_start(a,f); size_t at=0; for (;*f;f++) { char d[12]; int k=0; if (*f!='%') d[k++]=*f; else { while (f[1]>='0'&&f[1]<='9') f++; f++; u32 v=__builtin_va_arg(a,u32); if (*f=='X') for (int i=0;i<8;i++) d[k++]="0123456789ABCDEF"[v>>(i*4)&15]; else do { d[k++]='0'+v%10; v/=10; } while (v); } while (k) if (at+1<n) s[at++]=d[--k]; else k=0; } if (n) s[at]=0; __builtin_va_end(a); return (int)at; }
static void sift(u32* a,int i,int n,int (*cmp)(const void*,const void*)) { for (;;) { int k=i*2+1; if (k>=n) return; if (k+1<n&&cmp(a+k,a+k+1)<0) k++; if (cmp(a+i,a+k)>=0) return; u32 t=a[i]; a[i]=a[k]; a[k]=t; i=k; } }
/* sorts numbers of 4 bytes, which is all the game sorts */
static void qsort(void* p,size_t n,size_t size,int (*cmp)(const void*,const void*)) { (void)size; u32* a=p; for (int i=(int)n/2-1;i>=0;i--) sift(a,i,n,cmp); for (int m=(int)n-1;m>0;m--) { u32 t=a[0]; a[0]=a[m]; a[m]=t; sift(a,0,m,cmp); } }
/* memory, in pieces of a million bytes from the system; nothing is ever given back */
static void* pages(U32 bytes) { static U32 a; a=0; bytes=(bytes+0xFFFFF)&~0xFFFFFu; if (sc8(348,bytes,0x400,(long)&a,0,0,0)) { say("no memory\n"); for (;;) rest(100000); } return PTR(a); }
static void* malloc(size_t n) { static u8 *at,*end; n=(n+127)&~127ul; if (at+n>end) { size_t k=n>(16<<20)?n:16<<20; at=pages(k); end=at+k; } u8* r=at; at+=n; return r; }
static void* calloc(size_t n,size_t m) { void* p=malloc(n*m); memset(p,0,n*m); return p; }
int _cellGcmInitBody(U32*,U32,U32,U32); void cellGcmGetConfiguration(U32*); U32 cellGcmGetControlRegister(void); void cellGcmSetFlipMode(U32); int cellGcmSetDisplayBuffer(U32,U32,U32,U32,U32); int cellGcmSetPrepareFlip(void*,U32); U64 cellGcmGetVBlankCount(void); void cellGcmSetWaitFlip(void*);
int cellVideoOutConfigure(U32,void*,U32,U32); int cellAudioInit(void); int cellAudioPortOpen(void*,U32*); int cellAudioPortStart(U32); int cellAudioGetPortConfig(U32,void*); int sys_ppu_thread_create(U64*,U32,U64,int,U32,U64,const char*);
/* a function as the system wants it named: two 32-bit numbers */
static U32 fnbox[4][2]; static int fnboxes; static U32 fnaddr(void* f) { U64* d=f; U32* b=fnbox[fnboxes++]; b[0]=d[0]; b[1]=d[1]; return ADR(b); }
