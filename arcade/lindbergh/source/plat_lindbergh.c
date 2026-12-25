/* plat_lindbergh.c : the window, clock and sound of the Lindbergh board, a 32-bit Linux computer (X11, GLX, the sound library that the board's games bring along) */
#include "bench.h"
#include "gl2.h"
#include <GL/glx.h>
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <dlfcn.h>
#include <pthread.h>
#include <sys/time.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#ifndef SAME
#define SAME "????????"
#endif
#define W 1360
#define H 768
const char p_name[]="LINDBERGH BENCHMARK"; const int p_clock=1; const char p_same[]=SAME;
const char* const p_info[]={"1360 BY 768, FULL SPEED IS 60 FPS","","THE FPS ARE MEASURED IN REAL TIME, SO A SLOW","EMULATOR SHOWS LESS THAN 60","","FREEWARE, NEVER TO BE SOLD",0};
#define F(t,n) PFNGL##t##PROC g_##n;
FUNCS(F)
#undef F
static Display* dp; static Window wi; static uint64_t t0,due;
uint64_t p_usec(void) { struct timeval t; gettimeofday(&t,0); return t.tv_sec*1000000ull+t.tv_usec; }
uint32_t p_vblanks(void) { return (uint32_t)((p_usec()-t0)*60/1000000); } uint32_t p_free(void) { return 0; }
void p_text(const char* s) { fprintf(stderr,"%s\n",s); }
void gl_show(void) { glXSwapBuffers(dp,wi); while (XPending(dp)) { XEvent e; XNextEvent(dp,&e); if (e.type==KeyPress&&XLookupKeysym(&e.xkey,0)==0xff1b) exit(0); }
	/* never faster than 60 a second, where the screen doesn't hold the program back */
	uint64_t n=p_usec(); if (due<n||due>n+100000) due=n; else if (due-n>3000) usleep(due-n-2000); due+=16667; }

/* sound: one round buffer of 8192 pairs that plays without an end, filled a little ahead of the place that sounds */
#define LEN 8192
#define AHEAD 3072
typedef struct { uint32_t priority,rate,format,channels,reserved; void* user; uint32_t size,offset; void* data; } Sound; static int16_t ring[LEN*2];
static void* sound(void* x) { void* l=dlopen("libsegaapi.so",RTLD_NOW); if (!l) l=dlopen("./libsegaapi.so",RTLD_NOW); if (!l) { p_text("no sound library, it plays silent"); return 0; }
	int (*init)(void)=dlsym(l,"SEGAAPI_Init"),(*make)(Sound*,void*,uint32_t,void**)=dlsym(l,"SEGAAPI_CreateBuffer"),(*play)(void*)=dlsym(l,"SEGAAPI_Play"),(*loop)(void*,int)=dlsym(l,"SEGAAPI_SetLoopState"),(*send)(void*,uint32_t,uint32_t,uint32_t)=dlsym(l,"SEGAAPI_SetSendRouting"),(*level)(void*,uint32_t,uint32_t,uint32_t)=dlsym(l,"SEGAAPI_SetSendLevel"),(*vol)(void*,uint32_t,uint32_t)=dlsym(l,"SEGAAPI_SetChannelVolume"),(*iovol)(uint32_t,uint32_t)=dlsym(l,"SEGAAPI_SetIOVolume"),(*fresh)(void*,uint32_t,uint32_t)=dlsym(l,"SEGAAPI_UpdateBuffer"); uint32_t (*place)(void*)=dlsym(l,"SEGAAPI_GetPlaybackPosition"); int (*endl)(void*,uint32_t)=dlsym(l,"SEGAAPI_SetEndLoopOffset"),(*startl)(void*,uint32_t)=dlsym(l,"SEGAAPI_SetStartLoopOffset"),(*end)(void*,uint32_t)=dlsym(l,"SEGAAPI_SetEndOffset");
	if (!init||!make||!play||!loop||!send||!level||!vol||!fresh||!place) { p_text("the sound library lacks something, it plays silent"); return 0; }
	int r=init(); void* h=0; Sound c={0,48000,0x20,2,0,0,sizeof ring,0,ring}; if (r||(r=make(&c,0,2,&h))||!h) { fprintf(stderr,"the sound library answers %x, it plays silent\n",r); return 0; }
	if (iovol) { iovol(0,0xffffffffu); iovol(1,0xffffffffu); } for (int i=0;i<2;i++) { send(h,i,0,i); level(h,i,0,0xffffffffu); vol(h,i,0xffffffffu); } if (startl) startl(h,0); if (endl) endl(h,sizeof ring); if (end) end(h,sizeof ring); loop(h,1); play(h);
	uint32_t at=0; for (;;) { uint32_t now=place(h)/4%LEN,ahead=(at-now)%LEN; if (ahead>LEN*3/4) { at=now; ahead=0; } while (ahead+256<=AHEAD) { snd_fill(ring+at*2,256); fresh(h,at*4,1024); at=(at+256)%LEN; ahead+=256; } usleep(4000); } }

int main(int argc,char** argv) { (void)argc; (void)argv; XInitThreads(); dp=XOpenDisplay(0); if (!dp) { p_text("no screen"); return 1; } int s=DefaultScreen(dp); static int at[]={GLX_RGBA,GLX_DOUBLEBUFFER,GLX_RED_SIZE,8,GLX_GREEN_SIZE,8,GLX_BLUE_SIZE,8,0}; XVisualInfo* v=glXChooseVisual(dp,s,at); if (!v) { p_text("no fitting picture format"); return 1; }
	XSetWindowAttributes a; memset(&a,0,sizeof a); a.colormap=XCreateColormap(dp,RootWindow(dp,s),v->visual,AllocNone); a.event_mask=KeyPressMask|StructureNotifyMask; wi=XCreateWindow(dp,RootWindow(dp,s),0,0,W,H,0,v->depth,InputOutput,v->visual,CWColormap|CWEventMask,&a); XStoreName(dp,wi,"Lindbergh Benchmark"); XMapWindow(dp,wi); GLXContext c=glXCreateContext(dp,v,0,1); glXMakeCurrent(dp,wi,c);
#define F(t,n) if (!(g_##n=(void*)glXGetProcAddressARB((const GLubyte*)"gl" #n))) { p_text("missing in OpenGL: gl" #n); return 1; }
	FUNCS(F)
#undef F
	p_text((const char*)glGetString(GL_RENDERER)); t0=p_usec(); pthread_t t; pthread_create(&t,0,sound,0); bench(); return 0; }
