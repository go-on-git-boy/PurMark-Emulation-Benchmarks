/* host.c : runs a game in a libretro core without a window, as fast as the computer can. Also works on the handheld itself (any Linux with a C compiler).
   host CORE.so ROM OUT SECONDS [SYSTEM_FOLDER]    writes OUT.rgb (pictures), OUT.pcm (sound, 16 bit stereo), OUT.ram (the console's memory at the end), OUT.log (one line a picture: number, hash of picture, hash of sound, processor time in millionths of a second)
   PACE=1: not faster than the console's own picture rate (for cores whose game runs on its own clock). SHRINK=2: pictures written at half size. UNIQUE=1: a picture is written only when it is new. STOP=file: end as soon as that file is there. CROP43=1: only the middle of the picture, 4 wide by 3 high. NOVIDEO=1: only the log and the memory. OPT="name=value;name=value": core options. Prints one line of facts. gcc -O2 host.c -o host -ldl (cores that draw with Vulkan: add -DVK -lvulkan, see host_vk.h) */
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>
#include <stdarg.h>
#include <dlfcn.h>
#include <time.h>
typedef unsigned u32; typedef struct { u32 bw,bh,mw,mh; float aspect; } Geo; typedef struct { double fps,rate; } Tim; typedef struct { Geo g; Tim t; } Av;
typedef struct { const char *name,*version,*ext; bool full,block; } Info; typedef struct { const char* path; const void* data; size_t size; const char* meta; } Game; typedef struct { const char *key,*value; } Var;
static int fmt; static u32 W,H; static uint8_t* pic; static FILE *fv,*fa,*fl; static uint64_t hv,ha; static const char* sys="."; static int novideo,shown; static uint64_t samples;
static uint64_t mix(uint64_t h,const void* p,size_t n) { const uint8_t* b=p; while (n>=8) { uint64_t v; memcpy(&v,b,8); h=(h^v)*0x9E3779B97F4A7C15ull; h^=h>>29; b+=8; n-=8; } while (n--) h=(h^*b++)*0x100000001B3ull; return h; }
static void logf_(int l,const char* f,...) { if (l<3||!getenv("CORELOG")) return; va_list a; va_start(a,f); vfprintf(stderr,f,a); va_end(a); }
typedef struct { uint64_t flags; void* ptr; size_t offset,start,select,disconnect,len; const char* space; } Desc; static Desc maps[64]; static u32 nmaps;
static struct { char k[96],v[160]; } defs[512]; static int ndefs; /* what the core offers: "name; first|second|...", the first is the default */
/* cores that draw with a graphics chip: a context without a window (EGL surfaceless, needs libEGL; the handheld has none of the desktop kind, such cores are not run there with this) */
typedef struct { int type; void (*reset)(void); uintptr_t (*fbo)(void); void* (*proc)(const char*); bool depth,stencil,bottom_left; unsigned major,minor; bool cache; void (*destroy)(void); bool debug; } Hw;
static Hw hw; static int use_hw; static unsigned hfbo; static void* (*egl_proc)(const char*);
static void* gl_(const char* n) { void* p=egl_proc(n); if (!p) { fprintf(stderr,"no %s\n",n); exit(2); } return p; }
static uintptr_t get_fbo(void) { return hfbo; }
static void* get_proc(const char* n) { return egl_proc(n); }
static int hw_start(int W_,int H_) { void* l=dlopen("libEGL.so.1",RTLD_NOW|RTLD_GLOBAL); if (!l) return 0; egl_proc=dlsym(l,"eglGetProcAddress");
	void* (*display)(unsigned,void*,const intptr_t*)=(void*)dlsym(l,"eglGetPlatformDisplay"); unsigned (*init)(void*,int*,int*)=(void*)dlsym(l,"eglInitialize"); unsigned (*bind)(unsigned)=(void*)dlsym(l,"eglBindAPI"); unsigned (*choose)(void*,const int*,void**,int,int*)=(void*)dlsym(l,"eglChooseConfig"); void* (*create)(void*,void*,void*,const int*)=(void*)dlsym(l,"eglCreateContext"); unsigned (*current)(void*,void*,void*,void*)=(void*)dlsym(l,"eglMakeCurrent");
	int es=hw.type==2||hw.type==4||hw.type==5,a,b,n=0; void* d=display(0x31DD,0,0),*cf=0; if (!d||!init(d,&a,&b)||!bind(es?0x30A0:0x30A2)) return 0; int want[]={0x3040,es?0x40:0x8,0x3033,0,0x3038}; if (!choose(d,want,&cf,1,&n)||!n) return 0;
	int core[]={0x3098,hw.type==3?(int)hw.major:es?3:3,0x30FB,hw.type==3?(int)hw.minor:es?0:3,0x30FD,hw.type==3?1:2,0x3038}; if (es) core[4]=0x3038; void* c=create(d,cf,0,core); if (!c||!current(d,0,0,c)) return 0;
	void (*gen_f)(int,unsigned*)=gl_("glGenFramebuffers"),(*gen_r)(int,unsigned*)=gl_("glGenRenderbuffers"),(*bind_f)(unsigned,unsigned)=gl_("glBindFramebuffer"),(*bind_r)(unsigned,unsigned)=gl_("glBindRenderbuffer"),(*store)(unsigned,unsigned,int,int)=gl_("glRenderbufferStorage"),(*attach)(unsigned,unsigned,unsigned,unsigned)=gl_("glFramebufferRenderbuffer");
	unsigned r[2]; gen_f(1,&hfbo); gen_r(2,r); bind_f(0x8D40,hfbo); bind_r(0x8D41,r[0]); store(0x8D41,0x8058,W_,H_); attach(0x8D40,0x8CE0,0x8D41,r[0]); bind_r(0x8D41,r[1]); store(0x8D41,0x88F0,W_,H_); attach(0x8D40,0x821A,0x8D41,r[1]); return 1; }
/* the picture the chip made, as four bytes a point */
static const void* hw_read(unsigned w,unsigned h) { static uint8_t* a,*b; static unsigned n; if (w*h>n) { n=w*h; a=realloc(a,n*4); b=realloc(b,n*4); }
	void (*bind_f)(unsigned,unsigned)=gl_("glBindFramebuffer"),(*store)(unsigned,int)=gl_("glPixelStorei"),(*bind_b)(unsigned,unsigned)=gl_("glBindBuffer"),(*read)(int,int,int,int,unsigned,unsigned,void*)=gl_("glReadPixels"); bind_f(0x8CA8,hfbo); bind_b(0x88EB,0); store(0x0D05,1); store(0x0D02,0); read(0,0,w,h,0x80E1,0x1401,a);
	for (unsigned y=0;y<h;y++) memcpy(b+y*w*4,a+(hw.bottom_left?h-1-y:y)*w*4,w*4); return b; }
#ifdef VK
#include "host_vk.h"
#endif
static bool env(u32 c,void* d) {
#ifdef VK
	switch (c&0xffff) { case 14: { Hw* h=d; if (h->type==6&&!getenv("NOHW")) { hw=*h; use_hw=2; return true; } break; } case 56: *(u32*)d=6; return true; case 43: vk_neg=d; return true; case 41: if (use_hw!=2||!vk_d) return false; *(const void**)d=&vk_if; return true; }
#endif
	switch (c&0xffff) { case 14: { Hw* h=d; if (!getenv("NOHW")&&(h->type==1||h->type==2||h->type==3||h->type==4||h->type==5)) { h->fbo=get_fbo; h->proc=get_proc; hw=*h; use_hw=1; return true; } return false; } case 3: *(bool*)d=true; return true; case 10: fmt=*(int*)d; return true; case 9: case 30: case 31: *(const char**)d=sys; return true; case 27: *(void**)d=(void*)logf_; return true; case 17: *(bool*)d=false; return true;
	case 15: { Var* v=d; const char* o=getenv("OPT"); size_t n=strlen(v->key); static char val[64]; v->value=NULL; while (o&&*o) { const char* e=strchr(o,';'); size_t l=e?(size_t)(e-o):strlen(o); if (l>n&&!strncmp(o,v->key,n)&&o[n]=='=') { l-=n+1; if (l>63) l=63; memcpy(val,o+n+1,l); val[l]=0; v->value=val; return true; } o=e?e+1:NULL; } for (int i=0;i<ndefs;i++) if (!strcmp(defs[i].k,v->key)) { v->value=defs[i].v; return true; } return false; }
	case 16: for (const Var* v=d;v&&v->key&&v->value&&ndefs<512;v++) { const char* a=strstr(v->value,"; "); if (!a) continue; a+=2; snprintf(defs[ndefs].k,96,"%s",v->key); snprintf(defs[ndefs].v,160,"%.*s",(int)strcspn(a,"|"),a); ndefs++; } return true; case 36: { struct { const Desc* d; u32 n; } *m=d; for (nmaps=0;nmaps<m->n&&nmaps<64;nmaps++) maps[nmaps]=m->d[nmaps]; return true; } default: return false; } }
static int done_,skip,getenv_crop;
static void video(const void* p,u32 w,u32 h,size_t pitch) { if (!p) return; if (p==(void*)-1) { if (!use_hw) return;
#ifdef VK
	p=use_hw==2?vk_read(w,h):hw_read(w,h); if (!p) return;
#else
	p=hw_read(w,h);
#endif
	pitch=w*4; fmt=1; } shown=1; hv=0xcbf29ce484222325ull; int b=fmt==1?4:2; for (u32 y=0;y<h;y++) hv=mix(hv,(const char*)p+y*pitch,w*b); if (novideo) return;
	/* a game may set its width only after its start (Jaguar: 320, then 352): begin the film again at the new size */
	if (W && !getenv("SHRINK") && !getenv_crop && (w!=W||h!=H) && done_<120 && fv) { fflush(fv); if (!ftruncate(fileno(fv),0)) rewind(fv); skip=done_; free(pic); W=0; }
	if (!W) { u32 d=getenv("SHRINK")?atoi(getenv("SHRINK")):1; W=w/d; H=h/d; if (getenv("CROP43")) W=H*4/3; pic=malloc(W*H*3); } for (u32 y=0;y<H;y++) { const uint8_t* r=(const uint8_t*)p+(y*h/H)*pitch; uint8_t* o=pic+y*W*3; for (u32 x=0;x<W;x++,o+=3) { u32 X=getenv_crop?(w-h*4/3)/2+x*(h*4/3)/W:x*w/W; if (fmt==1) { u32 v=((const u32*)r)[X]; o[0]=v>>16; o[1]=v>>8; o[2]=v; } else { u32 v=((const uint16_t*)r)[X]; if (fmt==2) { o[0]=(v>>11)*255/31; o[1]=(v>>5&63)*255/63; } else { o[0]=(v>>10&31)*255/31; o[1]=(v>>5&31)*255/31; } o[2]=(v&31)*255/31; } } } }
static size_t many(const int16_t* d,size_t n) { ha=mix(ha,d,n*4); samples+=n; if (fa) fwrite(d,4,n,fa); return n; }
static void single(int16_t l,int16_t r) { int16_t d[2]={l,r}; many(d,1); }
static void poll(void) {} static int16_t state(u32 a,u32 b,u32 c,u32 d) { return 0; }
int main(int c,char** v) { getenv_crop=getenv("CROP43")!=NULL; if (c<5) { fprintf(stderr,"host CORE.so ROM OUT SECONDS [SYSTEM_FOLDER]\n"); return 2; } if (c>5) sys=v[5]; novideo=getenv("NOVIDEO")!=NULL;
	void* so=dlopen(v[1],RTLD_NOW); if (!so) { fprintf(stderr,"%s\n",dlerror()); return 2; }
	#define F(r,n,...) r (*n)(__VA_ARGS__)=dlsym(so,"retro_"#n); if (!n) return 2
	F(void,set_environment,void*); F(void,set_video_refresh,void*); F(void,set_audio_sample,void*); F(void,set_audio_sample_batch,void*); F(void,set_input_poll,void*); F(void,set_input_state,void*); F(void,init,void); F(void,get_system_info,Info*); F(bool,load_game,Game*); F(void,get_system_av_info,Av*); F(void,run,void); F(void*,get_memory_data,u32); F(size_t,get_memory_size,u32);
	set_environment(env); set_video_refresh(video); set_audio_sample(single); set_audio_sample_batch(many); set_input_poll(poll); set_input_state(state); init(); Info in={0}; get_system_info(&in);
	Game g={v[2]}; if (!in.full) { FILE* f=fopen(v[2],"rb"); if (!f) { fprintf(stderr,"no file %s\n",v[2]); return 2; } fseek(f,0,2); g.size=ftell(f); rewind(f); void* d=malloc(g.size); if (fread(d,1,g.size,f)!=g.size) return 2; g.data=d; fclose(f); }
	if (!load_game(&g)) { fprintf(stderr,"%s doesn't take this file\n",in.name); return 3; } Av av={0}; get_system_av_info(&av); char n[1000];
	#ifdef VK
	if (use_hw==2) { vk_start(); hw.reset(); }
#endif
	if (use_hw==1) { if (!hw_start(av.g.mw?av.g.mw:av.g.bw,av.g.mh?av.g.mh:av.g.bh)) { fprintf(stderr,"no graphics context without a window (libEGL, Mesa)\n"); return 2; } hw.reset(); }
	if (!novideo) { snprintf(n,1000,"%s.rgb",v[3]); fv=fopen(n,"wb"); snprintf(n,1000,"%s.pcm",v[3]); fa=fopen(n,"wb"); } snprintf(n,1000,"%s.log",v[3]); fl=fopen(n,"w"); if (!fl) return 2;
	if (getenv("FPS")) av.t.fps=atof(getenv("FPS")); int total=atof(v[4])*av.t.fps+.5; double all=0; for (int i=0;i<total;i++) { struct timespec a,b,a_wall; clock_gettime(CLOCK_MONOTONIC,&a_wall); ha=0; done_=i; clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&a); run(); clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&b); if (i==99&&!getenv("FPS")&&samples>av.t.rate/2) { double real=av.t.rate*100/samples; /* some cores name another rate than they then run at: the sound tells */ if (real>av.t.fps*1.1||real<av.t.fps*.9) { av.t.fps=real; total=atof(v[4])*real+.5; } } if (getenv("PACE")) { static struct timespec due; if (!i) due=a_wall; due.tv_nsec+=(long)(1e9/av.t.fps); if (due.tv_nsec>=1000000000) { due.tv_nsec-=1000000000; due.tv_sec++; } clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&due,0); } double us=(b.tv_sec-a.tv_sec)*1e6+(b.tv_nsec-a.tv_nsec)/1e3; all+=us; fprintf(fl,"%d %016llx %016llx %.0f\n",i,(unsigned long long)hv,(unsigned long long)ha,us); if (getenv("STOP")&&!(i%60)&&!access(getenv("STOP"),F_OK)) { total=i+1; } if (fv) { static uint64_t kept; if (getenv("UNIQUE")) { if (W&&hv!=kept) { kept=hv; fwrite(pic,1,W*H*3,fv); } } else if (W) { for (;skip;skip--) fwrite(pic,1,W*H*3,fv); fwrite(pic,1,W*H*3,fv); } else skip++; } }
	void* m=get_memory_data(2); size_t ms=get_memory_size(2); snprintf(n,1000,"%s.ram",v[3]); FILE* f=fopen(n,"wb"); if (m&&ms) fwrite(m,1,ms,f); else for (u32 i=0;i<nmaps;i++) if (maps[i].ptr&&!(maps[i].flags&1)&&maps[i].len<=1<<20) { fwrite((char*)maps[i].ptr+maps[i].offset,1,maps[i].len,f); ms+=maps[i].len; } /* flag 1: can't be written, so not memory */ fclose(f);
	printf("core=%s %s;fps=%.5f;rate=%.2f;w=%u;h=%u;pictures=%d;us=%.1f;ram=%zu\n",in.name,in.version,av.t.fps,av.t.rate,W,H,total,all/total,ms); fflush(NULL); _Exit(shown?0:4); }
