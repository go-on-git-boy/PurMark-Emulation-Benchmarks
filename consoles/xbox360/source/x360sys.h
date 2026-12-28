/* x360sys.h : the console's own system as the game sees it, and the few things of a C library the game needs, our own (nothing of Microsoft's is used to build) */
typedef unsigned char U8; typedef unsigned U32; typedef unsigned long long U64; typedef int i32; typedef __SIZE_TYPE__ size_t;
typedef unsigned char u8,uint8_t; typedef unsigned short u16; typedef unsigned u32; typedef short s16; typedef int int32_t; typedef volatile u32 vu32;
void DbgPrint(const char*,...); int KeDelayExecutionThread(int,int,const long long*); void* MmAllocatePhysicalMemoryEx(int,u32,u32,u32,u32,u32); u32 MmGetPhysicalAddress(const void*); void VdEnableRingBufferRPtrWriteBack(u32,int); int VdInitializeEngines(u32,void*,void*,void*,void*); void VdInitializeRingBuffer(u32,int); int VdSetDisplayMode(u32); void VdSetGraphicsInterruptCallback(void*,void*); int XAudioRegisterRenderDriverClient(const void*,u32*); int XAudioSubmitRenderDriverFrame(u32,const void*); u32 KeQueryPerformanceFrequency(void); void KeQuerySystemTime(u32*);
int NtClose(u32); int NtReadFile(u32,u32,u32,u32,void*,void*,u32,void*); int NtWriteFile(u32,u32,u32,u32,void*,const void*,u32,void*);
void swap_(void*,const u32*,void*,void*,void*,const u32*,const u32*,const u32*,const u32*,const u32*); int create_(u32*,u32,void*,void*,void*,u32,u32,u32,u32);
#define BARRIER __asm__ volatile("sync":::"memory")
static inline u32 ticks(void) { u32 v; __asm__ volatile("mftb %0":"=r"(v)); return v; }
static void nap(int us) { long long t=-10ll*us; KeDelayExecutionThread(0,0,&t); }
void* memcpy(void* d,const void* s,size_t n) { u8* a=d; const u8* b=s; if (!(((size_t)a|(size_t)b)&3)) for (;n>3;n-=4,a+=4,b+=4) *(u32*)a=*(const u32*)b; while (n--) *a++=*b++; return d; }
void* memset(void* d,int c,size_t n) { u8* a=d; u32 v=(c&255)*0x01010101u; for (;n&&(size_t)a&3;n--) *a++=c; for (;n>3;n-=4,a+=4) *(u32*)a=v; while (n--) *a++=c; return d; }
size_t strlen(const char* s) { size_t n=0; while (s[n]) n++; return n; }
/* just enough for the game's lines: %u and %08X */
static int snprintf(char* s,size_t n,const char* f,...) { __builtin_va_list a; __builtin_va_start(a,f); size_t at=0; for (;*f;f++) { char d[12]; int k=0; if (*f!='%') d[k++]=*f; else { while (f[1]>='0'&&f[1]<='9') f++; f++; u32 v=__builtin_va_arg(a,u32); if (*f=='X') for (int i=0;i<8;i++) d[k++]="0123456789ABCDEF"[v>>(i*4)&15]; else do { d[k++]='0'+v%10; v/=10; } while (v); } while (k) if (at+1<n) s[at++]=d[--k]; else k=0; } if (n) s[at]=0; __builtin_va_end(a); return (int)at; }
static void sift(u32* a,int i,int n,int (*cmp)(const void*,const void*)) { for (;;) { int k=i*2+1; if (k>=n) return; if (k+1<n&&cmp(a+k,a+k+1)<0) k++; if (cmp(a+i,a+k)>=0) return; u32 t=a[i]; a[i]=a[k]; a[k]=t; i=k; } }
/* sorts numbers of 4 bytes, which is all the game sorts */
static void qsort(void* p,size_t n,size_t size,int (*cmp)(const void*,const void*)) { (void)size; u32* a=p; for (int i=(int)n/2-1;i>=0;i--) sift(a,i,n,cmp); for (int m=(int)n-1;m>0;m--) { u32 t=a[0]; a[0]=a[m]; a[m]=t; sift(a,0,m,cmp); } }
/* memory the picture chip can see, in whole pages; nothing is ever given back. The same memory serves the game's own lists */
static void* gpu(u32 n) { static u8 *at,*end; n=(n+4095)&~4095u; if (at+n>end) { u32 k=n>(8<<20)?n:8<<20; at=MmAllocatePhysicalMemoryEx(0,k,4|0x400|0x20000000,0,~0u,4096); if (!at) { DbgPrint("NO MEMORY\n"); for (;;) nap(100000); } end=at+k; } u8* r=at; at+=n; return r; }
static void* calloc(size_t n,size_t m) { void* p=gpu(n*m); memset(p,0,n*m); return p; }
