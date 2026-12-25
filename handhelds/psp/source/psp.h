/* ---- the system's functions: name of the library, then its functions with their numbers ---- */
#define LIB(tag,name,attr) __asm__(".section .rodata.str,\"a\"\n" tag "_s: .asciz \"" name "\"\n.align 2\n.section .lib.stub,\"a\"\n.word " tag "_s\n.word " attr "\n.word (" tag "_e-" tag "_t)/8<<16|5\n.word " tag "_n\n.word " tag "_t\n.section .rodata.nid." tag ",\"a\"\n" tag "_n:\n.section .sceStub." tag ",\"ax\"\n" tag "_t:\n.text\n");
#define FN(tag,fn,nid) __asm__(".section .rodata.nid." tag ",\"a\"\n.word " nid "\n.section .sceStub." tag ",\"ax\"\n.globl " fn "\n.ent " fn "\n.set noreorder\n" fn ": jr $31\nnop\n.set reorder\n.end " fn "\n.text\n");
#define END(tag) __asm__(".section .sceStub." tag ",\"ax\"\n" tag "_e:\n.text\n");
LIB("thr","ThreadManForUser","0x40010000") FN("thr","sceKernelCreateThread","0x446D8DE6") FN("thr","sceKernelStartThread","0xF475845D") FN("thr","sceKernelSleepThread","0x9ACE131E") FN("thr","sceKernelGetSystemTimeLow","0x369ED59D") FN("thr","sceKernelDelayThread","0xCEADEB47") END("thr")
LIB("iof","IoFileMgrForUser","0x40010000") FN("iof","sceIoOpen","0x109F50BC") FN("iof","sceIoClose","0x810C4BC3") FN("iof","sceIoRead","0x6A638D83") FN("iof","sceIoWrite","0x42EC03AC") FN("iof","sceIoGetstat","0xACE946E8") FN("iof","sceIoMkdir","0x06A70004") END("iof")
int sceIoOpen(const char*,int,int); int sceIoClose(int); int sceIoRead(int,void*,int); int sceIoWrite(int,const void*,int); int sceIoGetstat(const char*,void*); int sceIoMkdir(const char*,int); int sceKernelDelayThread(u32);
LIB("dsp","sceDisplay","0x40010000") FN("dsp","sceDisplaySetMode","0x0E20F177") FN("dsp","sceDisplaySetFrameBuf","0x289D82FE") FN("dsp","sceDisplayWaitVblankStart","0x984C27E7") FN("dsp","sceDisplayGetVcount","0x9C6EAAD7") END("dsp")
LIB("ge","sceGe_user","0x40010000") FN("ge","sceGeEdramGetAddr","0xE47E40E4") FN("ge","sceGeListEnQueue","0xAB49E76A") FN("ge","sceGeDrawSync","0xB287BD61") END("ge")
LIB("ctl","sceCtrl","0x40010000") FN("ctl","sceCtrlPeekBufferPositive","0x3A622550") END("ctl")
LIB("aud","sceAudio","0x40010000") FN("aud","sceAudioChReserve","0x5EC81C55") FN("aud","sceAudioOutputBlocking","0x136CAF51") END("aud")
LIB("utl","UtilsForUser","0x40010000") FN("utl","sceKernelDcacheWritebackAll","0x79D1C3FA") END("utl")
LIB("sas","sceSasCore","0x40010000") FN("sas","sasInit","0x42778A9F") FN("sas","sasCore","0xA3589D81") FN("sas","sasVoice","0x99944089") FN("sas","sasPitch","0xAD84D37F") FN("sas","sasVolume","0x440CA7D8") FN("sas","sasOn","0x76F01ACA") FN("sas","sasOff","0xA0CF2FA4") FN("sas","sasEnv","0xCBCD4F79") FN("sas","sasRevType","0x33D4AB37") FN("sas","sasRevParam","0x267A6DD2") FN("sas","sasRevVon","0xF983B186") FN("sas","sasRevVol","0xD5A229C9") END("sas")
LIB("pow","scePower","0x40010000") FN("pow","scePowerSetClockFrequency","0x737486F2") END("pow")
int sceKernelCreateThread(const char*,int(*)(u32,void*),int,int,u32,void*); int sceKernelStartThread(int,u32,void*); int sceKernelSleepThread(void); u32 sceKernelGetSystemTimeLow(void);
int sceDisplaySetMode(int,int,int); int sceDisplaySetFrameBuf(void*,int,int,int); int sceDisplayWaitVblankStart(void); int sceDisplayGetVcount(void); u8* sceGeEdramGetAddr(void); int sceGeListEnQueue(void*,void*,int,void*); int sceGeDrawSync(int);
int sceCtrlPeekBufferPositive(void*,int); int sceAudioChReserve(int,int,int); int sceAudioOutputBlocking(int,int,void*); void sceKernelDcacheWritebackAll(void); int scePowerSetClockFrequency(int,int,int);
int sasInit(void*,int,int,int,int); int sasCore(void*,void*); int sasVoice(void*,int,void*,int,int); int sasPitch(void*,int,int); int sasVolume(void*,int,int,int,int,int); int sasOn(void*,int); int sasOff(void*,int); int sasEnv(void*,int,u32,u32); int sasRevType(void*,int); int sasRevParam(void*,int,int); int sasRevVon(void*,int,int); int sasRevVol(void*,int,int);
extern char __lib_stub_top[], __lib_stub_bottom[], _gp[];
const struct { u16 attr,ver; char name[28]; void *gp,*ent,*entend,*stub,*stubend; } module_info __attribute__((section(".rodata.sceModuleInfo"),used))={0,0x101,"PSP Benchmark",_gp,0,0,__lib_stub_top,__lib_stub_bottom};
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; if (!(((u32)d|(u32)s|n)&3)) { u32* a=d; const u32* b=s; for (n>>=2;n--;) *a++=*b++; } else while (n--) *p++=*q++; return d; }

