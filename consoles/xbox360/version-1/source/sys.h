/* sys.h : what the console's system gives us, and the clock of the processor */
void DbgPrint(const char*,...); int KeDelayExecutionThread(int,int,const i64*); void* MmAllocatePhysicalMemoryEx(int,U32,U32,U32,U32,U32); U32 MmGetPhysicalAddress(const void*); void VdEnableRingBufferRPtrWriteBack(U32,int); void VdGetSystemCommandBuffer(void*,void*); int VdInitializeEngines(U32,void*,void*,void*,void*); void VdInitializeRingBuffer(U32,int); int VdSetDisplayMode(U32); void VdSetGraphicsInterruptCallback(void*,void*); int XAudioRegisterRenderDriverClient(const void*,U32*); int XAudioSubmitRenderDriverFrame(U32,const void*); void swap_(void*,const U32*,void*,void*,void*,const U32*,const U32*,const U32*,const U32*,const U32*); U32 KeQueryPerformanceFrequency(void);
static inline U32 ticks(void) { U32 v; __asm__ volatile("mftb %0":"=r"(v)); return v; }
static void nap(int us) { i64 t=-10ll*us; KeDelayExecutionThread(0,0,&t); }
#define BARRIER __asm__ volatile("sync":::"memory")
