/* test tool only: Play!'s libretro core replaces a waiting block of sound when a second one comes before it is collected. This hands the waiting one out first, by changing the core's table of functions once it is loaded. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <string.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
typedef void (*W)(void*,short*,unsigned,unsigned); typedef void (*P)(void*); static W orig; static P give;
static void keep_(void* self,short* b,unsigned n,unsigned rate) { give(self); orig(self,b,n,rate); }
void* dlopen(const char* f,int mode) { static void* (*real)(const char*,int); if (!real) real=dlsym(RTLD_NEXT,"dlopen"); void* h=real(f,mode);
	if (h&&f&&strstr(f,"play_libretro")&&!orig) { void** v=dlsym(h,"_ZTV14CSH_LibreAudio"); orig=(W)dlsym(h,"_ZN14CSH_LibreAudio5WriteEPsjj"); give=(P)dlsym(h,"_ZN14CSH_LibreAudio13ProcessBufferEv");
		if (v&&orig&&give) for (int i=0;i<16;i++) if (v[i]==(void*)orig) { mprotect((void*)((uintptr_t)(v+i)&~4095ul),8192,PROT_READ|PROT_WRITE); v[i]=(void*)keep_; } }
	return h; }
