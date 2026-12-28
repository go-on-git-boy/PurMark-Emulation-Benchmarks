/* plat.c : the Switch's picture, clock, sound and files (libnx, OpenGL) */
#include <switch.h>
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <glad/glad.h>
#include <stdio.h>
#include <stdlib.h>
#include <malloc.h>
#include <string.h>
#include <sys/stat.h>
#include "plat.h"
static EGLDisplay ed; static EGLSurface es; static EGLContext ec; static u64 t0; static volatile int run=1;
void p_text(const char* s) { svcOutputDebugString(s,strlen(s)); }
uint32_t p_vblanks(void) { return (uint32_t)((armTicksToNs(armGetSystemTick())-t0)*3/50000000ull); }
uint32_t p_seconds(void) { return (uint32_t)((armTicksToNs(armGetSystemTick())-t0)/1000000000ull); }
void p_init(void) { t0=armTicksToNs(armGetSystemTick()); ed=eglGetDisplay(EGL_DEFAULT_DISPLAY); eglInitialize(ed,0,0); eglBindAPI(EGL_OPENGL_API); EGLConfig c; EGLint n;
	static const EGLint ca[]={EGL_RENDERABLE_TYPE,EGL_OPENGL_BIT,EGL_RED_SIZE,8,EGL_GREEN_SIZE,8,EGL_BLUE_SIZE,8,EGL_ALPHA_SIZE,8,EGL_NONE},xa[]={EGL_CONTEXT_OPENGL_PROFILE_MASK_KHR,EGL_CONTEXT_OPENGL_CORE_PROFILE_BIT_KHR,EGL_CONTEXT_MAJOR_VERSION_KHR,4,EGL_CONTEXT_MINOR_VERSION_KHR,3,EGL_NONE};
	eglChooseConfig(ed,ca,&c,1,&n); nwindowSetDimensions(nwindowGetDefault(),1280,720); es=eglCreateWindowSurface(ed,c,nwindowGetDefault(),0); ec=eglCreateContext(ed,c,EGL_NO_CONTEXT,xa); eglMakeCurrent(ed,es,es,ec); gladLoadGL(); eglSwapInterval(ed,1); appletSetMediaPlaybackState(true); }
int p_depth(void) { void (*f)(unsigned,unsigned)=(void (*)(unsigned,unsigned))eglGetProcAddress("glClipControl"); if (!f) return 0; f(0x8CA1,0x935F); return !glGetError(); }
static void leave(void) { run=0; audoutStopAudioOut(); audoutExit(); eglMakeCurrent(ed,0,0,0); eglTerminate(ed); exit(0); }
void p_show(void) { eglSwapBuffers(ed,es); if (!appletMainLoop()) leave(); }
int p_read(const char* file,void* to,int n) { FILE* f=fopen(file,"rb"); if (!f) return 0; int r=fread(to,1,n,f); fclose(f); return r==n; }
void p_write(const char* file,const void* from,int n) { mkdir("sdmc:/switch",0777); FILE* f=fopen(file,"wb"); if (f) { fwrite(from,1,n,f); fclose(f); } }
#define N 960
static void (*fill_)(int16_t*,int); static AudioOutBuffer ab[4]; static Thread th;
static void sound(void* x) { while (run) { AudioOutBuffer* b; u32 n; if (R_FAILED(audoutWaitPlayFinish(&b,&n,100000000ull))||!n) { svcSleepThread(1000000); continue; } fill_(b->buffer,N); armDCacheFlush(b->buffer,N*4); audoutAppendAudioOutBuffer(b); } }
void p_sound(void (*fill)(int16_t*,int)) { fill_=fill; if (R_FAILED(audoutInitialize())) return; audoutStartAudioOut(); for (int i=0;i<4;i++) { ab[i].next=0; ab[i].buffer=memalign(4096,4096); memset(ab[i].buffer,0,4096); armDCacheFlush(ab[i].buffer,4096); ab[i].buffer_size=4096; ab[i].data_size=N*4; ab[i].data_offset=0; audoutAppendAudioOutBuffer(&ab[i]); } threadCreate(&th,sound,0,0,0x10000,0x2b,1); threadStart(&th); }
#ifdef DUMP
/* for the video: every picture and its sound, as the game made them, onto the memory card */
static FILE* fv; static FILE* fa;
static void open_(void) { if (!fv) { mkdir("sdmc:/pm",0777); fv=fopen("sdmc:/pm/frames.rgb","wb"); fa=fopen("sdmc:/pm/audio.pcm","wb"); setvbuf(fv,0,_IOFBF,1<<20); } }
void p_dump(const uint8_t* s,int w,int h) { static uint8_t line[960*3]; open_(); for (int y=h-1;y>=0;y--) { const uint8_t* q=s+(size_t)y*w*4; for (int i=0;i<w;i++) { line[i*3]=q[i*4]; line[i*3+1]=q[i*4+1]; line[i*3+2]=q[i*4+2]; } fwrite(line,3,w,fv); } }
void p_dump_sound(const int16_t* s,int samples) { open_(); fwrite(s,4,samples,fa); }
void p_end(void) { fclose(fv); fclose(fa); p_text("PMRK END"); leave(); }
#endif
