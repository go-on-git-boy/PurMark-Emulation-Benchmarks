/* sys.h : the console's system as the game sees it */
typedef unsigned char U8; typedef unsigned short U16; typedef unsigned U32; typedef unsigned long long U64; typedef short i16; typedef int i32; typedef unsigned long size_t;
#define PTR(a) ((void*)(size_t)(U32)(a))
#define ADR(p) ((U32)(size_t)(p))
static inline long sc4(long n,long a,long b,long c,long d) { register long r11 __asm__("11")=n,r3 __asm__("3")=a,r4 __asm__("4")=b,r5 __asm__("5")=c,r6 __asm__("6")=d; __asm__ volatile("sc":"+r"(r3),"+r"(r11),"+r"(r4),"+r"(r5),"+r"(r6)::"0","7","8","9","10","12","cr0","ctr","lr","memory"); return r3; }
static inline U64 ticks(void) { U64 t; do __asm__ volatile("mftb %0":"=r"(t)); while (!(U32)t); return t; } /* 79 800 000 a second */
static void say(const char* s) { int n=0; U32 w; while (s[n]) n++; sc4(403,0,(long)s,n,(long)&w); }
static void sayn(const char* s,U64 v) { char b[80]; int n=0; while (s[n]&&n<50) { b[n]=s[n]; n++; } b[n++]=' '; for (int i=v>>32?60:28;i>=0;i-=4) b[n++]="0123456789ABCDEF"[v>>i&15]; b[n++]='\n'; b[n]=0; say(b); }
static void* ask(U32 bytes) { U32 a=0; bytes=(bytes+0xFFFFF)&~0xFFFFFu; if (sc4(348,bytes,0x400,(long)&a,0)) { say("no memory\n"); return 0; } return PTR(a); }
static void rest(U32 us) { sc4(141,us,0,0,0); }
/* a function as the system wants it named: two 32-bit numbers */
static U32 fnbox[16][2]; static int fnboxes; static U32 fnaddr(void* f) { U64* d=f; U32* b=fnbox[fnboxes++]; b[0]=d[0]; b[1]=d[1]; return ADR(b); }
int _cellGcmInitBody(U32*,U32,U32,U32); void cellGcmGetConfiguration(U32*); U32 cellGcmGetControlRegister(void); void cellGcmSetFlipMode(U32); int cellGcmSetDisplayBuffer(U32,U32,U32,U32,U32); int cellGcmSetPrepareFlip(void*,U32); U32 cellGcmGetFlipStatus(void); void cellGcmResetFlipStatus(void); int cellGcmAddressToOffset(U32,U32*); U64 cellGcmGetVBlankCount(void); int cellGcmMapMainMemory(U32,U32,U32*); U32 cellGcmGetLabelAddress(U32); void cellGcmSetVBlankHandler(U32);
int cellVideoOutConfigure(U32,void*,U32,U32); int cellVideoOutGetState(U32,U32,void*); int cellAudioInit(void); int cellAudioPortOpen(void*,U32*); int cellAudioPortStart(U32); int cellAudioGetPortConfig(U32,void*); int sys_ppu_thread_create(U64*,U32,U64,int,U32,U64,const char*); int cellSysutilCheckCallback(void); int cellSysmoduleLoadModule(U32);
