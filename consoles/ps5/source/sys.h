/* sys.h : what we call in the console's own system */
int sceKernelAllocateDirectMemory(i64,i64,size_t,size_t,int,i64*),sceKernelMapDirectMemory(void**,size_t,int,int,i64,size_t),sceKernelUsleep(U32),scePthreadCreate(void**,void*,void*(*)(void*),void*,const char*);
size_t sceKernelGetDirectMemorySize(void);
int sceVideoOutOpen(int,int,int,void*),sceVideoOutRegisterBuffers2(int,int,int,const void*,int,const void*,int,void*),sceVideoOutIsFlipPending(int),sceVideoOutSetFlipRate(int,int),sceVideoOutGetVblankStatus(int,void*); void sceVideoOutSetBufferAttribute2(void*,U64,U32,U32,U32,U64,U32,U64);
int sceAgcInit(void*,U32),sceAgcSuspendPoint(void),sceAgcDriverSubmitDcb(const void*); U32* sceAgcDcbSetFlip(void*,int,int,int,i64);
int sceAudioOutInit(void),sceAudioOutOpen(int,int,int,U32,U32,int),sceAudioOutOutput(int,const void*);
typedef struct { float x,y,z; } V3f; static float clock_(void),shadereach(void),cornerreach(void),roughness(void); static int part_is(int);
