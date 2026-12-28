/* ps4sys.h : the console's own system, and the few things of a C library the game needs, our own (nothing of the console maker's is used to build) */
typedef signed char int8_t; typedef short int16_t; typedef int int32_t; typedef long int64_t; typedef unsigned char uint8_t; typedef unsigned short uint16_t; typedef unsigned int uint32_t; typedef unsigned long uint64_t; typedef unsigned long size_t;
typedef int8_t s8; typedef uint32_t u32; typedef uint16_t u16; typedef uint8_t u8; typedef int16_t s16; typedef uint64_t u64; typedef volatile u32 vu32; typedef u32 U32;
int sceKernelAllocateDirectMemory(long,long,size_t,size_t,int,long*),sceKernelMapDirectMemory(void**,size_t,int,int,long,size_t),sceKernelUsleep(u32),scePthreadCreate(void**,void*,void*(*)(void*),void*,const char*);
size_t sceKernelGetDirectMemorySize(void); u64 sceKernelGetProcessTime(void);
int sceKernelOpen(const char*,int,int); long sceKernelRead(int,void*,size_t),sceKernelWrite(int,const void*,size_t); int sceKernelClose(int);
int sceVideoOutOpen(int,int,int,void*),sceVideoOutRegisterBuffers(int,int,void**,int,void*),sceVideoOutIsFlipPending(int),sceVideoOutSetFlipRate(int,int),sceVideoOutGetVblankStatus(int,void*); void sceVideoOutSetBufferAttribute(void*,u32,u32,u32,u32,u32,u32);
int sceGnmSubmitDone(void),sceGnmSubmitAndFlipCommandBuffers(u32,const u32**,u32*,const u32**,u32*,u32,u32,u32,long); u32 sceGnmDrawInitDefaultHardwareState350(u32*,u32);
int sceAudioOutInit(void),sceAudioOutOpen(int,int,int,u32,u32,int),sceAudioOutOutput(int,const void*);

void* memcpy(void* d,const void* s,size_t n) { u8* a=d; const u8* b=s; if (!(((size_t)a|(size_t)b)&7)) for (;n>7;n-=8,a+=8,b+=8) *(u64*)a=*(const u64*)b; else if (!(((size_t)a|(size_t)b)&3)) for (;n>3;n-=4,a+=4,b+=4) *(u32*)a=*(const u32*)b; while (n--) *a++=*b++; return d; }
void* memset(void* d,int c,size_t n) { u8* a=d; u64 v=(c&255)*0x0101010101010101ull; for (;n&&(size_t)a&7;n--) *a++=c; for (;n>7;n-=8,a+=8) *(u64*)a=v; while (n--) *a++=c; return d; }
size_t strlen(const char* s) { size_t n=0; while (s[n]) n++; return n; }
/* just enough for the game's lines: %u and %08X */
static int snprintf(char* s,size_t n,const char* f,...) { __builtin_va_list a; __builtin_va_start(a,f); size_t at=0; for (;*f;f++) { char d[12]; int k=0; if (*f!='%') d[k++]=*f; else { while (f[1]>='0'&&f[1]<='9') f++; f++; u32 v=__builtin_va_arg(a,u32); if (*f=='X') for (int i=0;i<8;i++) d[k++]="0123456789ABCDEF"[v>>(i*4)&15]; else do { d[k++]='0'+v%10; v/=10; } while (v); } while (k) if (at+1<n) s[at++]=d[--k]; else k=0; } if (n) s[at]=0; __builtin_va_end(a); return (int)at; }
static void sift(u32* a,int i,int n,int (*cmp)(const void*,const void*)) { for (;;) { int k=i*2+1; if (k>=n) return; if (k+1<n&&cmp(a+k,a+k+1)<0) k++; if (cmp(a+i,a+k)>=0) return; u32 t=a[i]; a[i]=a[k]; a[k]=t; i=k; } }
/* sorts numbers of 4 bytes, which is all the game sorts */
static void qsort(void* p,size_t n,size_t size,int (*cmp)(const void*,const void*)) { (void)size; u32* a=p; for (int i=(int)n/2-1;i>=0;i--) sift(a,i,n,cmp); for (int m=(int)n-1;m>0;m--) { u32 t=a[0]; a[0]=a[m]; a[m]=t; sift(a,0,m,cmp); } }

/* memory: one kind for the processor, one for the graphics chip */
static void* ask_memory(size_t n,int kind) { n=(n+0x1FFFFF)&~0x1FFFFFul; long at=0; void* p=0; if (sceKernelAllocateDirectMemory(0,sceKernelGetDirectMemorySize(),n,0x200000,kind,&at)<0||sceKernelMapDirectMemory(&p,n,0x33,0,at,0x200000)<0) for (;;) sceKernelUsleep(100000); return p; }
static void* malloc(size_t n) { static u8 *at,*end; n=(n+255)&~255ul; if (at+n>end) { size_t k=n>(64<<20)?n:64<<20; at=ask_memory(k,0); end=at+k; } u8* r=at; at+=n; return r; }
static void* calloc(size_t n,size_t m) { void* p=malloc(n*m); memset(p,0,n*m); return p; }
static void* chipmem(size_t n) { static u8 *at,*end; n=(n+255)&~255ul; if (at+n>end) { size_t k=n>(256<<20)?n:256<<20; at=ask_memory(k,3); end=at+k; } u8* r=at; at+=n; return r; }
