/* plat_switch.c : the Switch's picture, clock and sound (libnx, OpenGL) */
#include "bench.h"
#include <switch.h>
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <glad/glad.h>
#include <stdio.h>
#include <stdlib.h>
#include <malloc.h>
#include <string.h>
#ifndef SAME
#define SAME "????????"
#endif
const char p_name[]="SWITCH BENCHMARK"; const int p_clock=1; const char p_same[]=SAME; const char* const p_info[]={"1280 BY 720, FULL SPEED IS 60 FPS","","THE FPS ARE MEASURED IN REAL TIME, SO A SLOW","EMULATOR SHOWS LESS THAN 60. LEAVE ITS SPEED","LIMIT ON.",0}; unsigned gl_screen;
static EGLDisplay ed; static EGLSurface es; static EGLContext ec; static uint32_t shown; static u64 t0; static int run=1;
uint32_t p_vblanks(void) { return (uint32_t)((armTicksToNs(armGetSystemTick())-t0)*3/50000000ull); } uint64_t p_usec(void) { return armTicksToNs(armGetSystemTick())/1000; }
void p_text(const char* s) { svcOutputDebugString(s,strlen(s)); }
void gl_show(void) { eglSwapBuffers(ed,es); shown++; if (!appletMainLoop()) { run=0; audoutStopAudioOut(); audoutExit(); eglMakeCurrent(ed,0,0,0); eglTerminate(ed); exit(0); } }
#define N 960
static AudioOutBuffer ab[4]; static void sound(void* x) { while (run) { AudioOutBuffer* b; u32 n; if (R_FAILED(audoutWaitPlayFinish(&b,&n,100000000ull))||!n) { svcSleepThread(1000000); continue; } snd_fill(b->buffer,N); armDCacheFlush(b->buffer,N*4); audoutAppendAudioOutBuffer(b); } }
static Thread th;
int main(void) { t0=armTicksToNs(armGetSystemTick()); ed=eglGetDisplay(EGL_DEFAULT_DISPLAY); eglInitialize(ed,0,0); eglBindAPI(EGL_OPENGL_API); EGLConfig c; EGLint n; static const EGLint ca[]={EGL_RENDERABLE_TYPE,EGL_OPENGL_BIT,EGL_RED_SIZE,8,EGL_GREEN_SIZE,8,EGL_BLUE_SIZE,8,EGL_ALPHA_SIZE,8,EGL_NONE},xa[]={EGL_CONTEXT_OPENGL_PROFILE_MASK_KHR,EGL_CONTEXT_OPENGL_CORE_PROFILE_BIT_KHR,EGL_CONTEXT_MAJOR_VERSION_KHR,4,EGL_CONTEXT_MINOR_VERSION_KHR,3,EGL_NONE}; eglChooseConfig(ed,ca,&c,1,&n); nwindowSetDimensions(nwindowGetDefault(),1280,720); es=eglCreateWindowSurface(ed,c,nwindowGetDefault(),0); ec=eglCreateContext(ed,c,EGL_NO_CONTEXT,xa); eglMakeCurrent(ed,es,es,ec); gladLoadGL(); eglSwapInterval(ed,1); GLint f; glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING,&f); gl_screen=f;
	appletSetMediaPlaybackState(true); if (R_SUCCEEDED(audoutInitialize())) { audoutStartAudioOut(); for (int i=0;i<4;i++) { ab[i].next=0; ab[i].buffer=memalign(4096,4096); memset(ab[i].buffer,0,4096); armDCacheFlush(ab[i].buffer,4096); ab[i].buffer_size=N*4; ab[i].data_size=N*4; ab[i].data_offset=0; audoutAppendAudioOutBuffer(&ab[i]); } threadCreate(&th,sound,0,0,0x10000,0x2b,1); threadStart(&th); }
	bench(); }
