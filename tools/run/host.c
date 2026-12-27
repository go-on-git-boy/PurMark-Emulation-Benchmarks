/* host.c : runs a game in a libretro core without a window, as fast as the computer can. Also works on the handheld itself (any Linux with a C compiler).
   host CORE.so ROM OUT SECONDS [SYSTEM_FOLDER]    writes OUT.rgb (pictures), OUT.pcm (sound, 16 bit stereo), OUT.ram (the console's memory at the end), OUT.log (one line a picture: number, hash of picture, hash of sound, processor time in millionths of a second)
   NOVIDEO=1: only the log and the memory. OPT="name=value;name=value": core options. Prints one line of facts. gcc -O2 host.c -o host -ldl */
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
static bool env(u32 c,void* d) { switch (c&0xffff) { case 3: *(bool*)d=true; return true; case 10: fmt=*(int*)d; return true; case 9: case 30: case 31: *(const char**)d=sys; return true; case 27: *(void**)d=(void*)logf_; return true; case 17: *(bool*)d=false; return true;
	case 15: { Var* v=d; const char* o=getenv("OPT"); size_t n=strlen(v->key); static char val[64]; v->value=NULL; while (o&&*o) { const char* e=strchr(o,';'); size_t l=e?(size_t)(e-o):strlen(o); if (l>n&&!strncmp(o,v->key,n)&&o[n]=='=') { l-=n+1; if (l>63) l=63; memcpy(val,o+n+1,l); val[l]=0; v->value=val; return true; } o=e?e+1:NULL; } for (int i=0;i<ndefs;i++) if (!strcmp(defs[i].k,v->key)) { v->value=defs[i].v; return true; } return false; }
	case 16: for (const Var* v=d;v&&v->key&&v->value&&ndefs<512;v++) { const char* a=strstr(v->value,"; "); if (!a) continue; a+=2; snprintf(defs[ndefs].k,96,"%s",v->key); snprintf(defs[ndefs].v,160,"%.*s",(int)strcspn(a,"|"),a); ndefs++; } return true; case 36: { struct { const Desc* d; u32 n; } *m=d; for (nmaps=0;nmaps<m->n&&nmaps<64;nmaps++) maps[nmaps]=m->d[nmaps]; return true; } default: return false; } }
static void video(const void* p,u32 w,u32 h,size_t pitch) { if (!p||p==(void*)-1) return; shown=1; hv=0xcbf29ce484222325ull; int b=fmt==1?4:2; for (u32 y=0;y<h;y++) hv=mix(hv,(const char*)p+y*pitch,w*b); if (novideo) return;
	if (!W) { W=w; H=h; pic=malloc(W*H*3); } for (u32 y=0;y<H;y++) { const uint8_t* r=(const uint8_t*)p+(y*h/H)*pitch; uint8_t* o=pic+y*W*3; for (u32 x=0;x<W;x++,o+=3) { u32 X=x*w/W; if (fmt==1) { u32 v=((const u32*)r)[X]; o[0]=v>>16; o[1]=v>>8; o[2]=v; } else { u32 v=((const uint16_t*)r)[X]; if (fmt==2) { o[0]=(v>>11)*255/31; o[1]=(v>>5&63)*255/63; } else { o[0]=(v>>10&31)*255/31; o[1]=(v>>5&31)*255/31; } o[2]=(v&31)*255/31; } } } }
static size_t many(const int16_t* d,size_t n) { ha=mix(ha,d,n*4); samples+=n; if (fa) fwrite(d,4,n,fa); return n; }
static void single(int16_t l,int16_t r) { int16_t d[2]={l,r}; many(d,1); }
static void poll(void) {} static int16_t state(u32 a,u32 b,u32 c,u32 d) { return 0; }
int main(int c,char** v) { if (c<5) { fprintf(stderr,"host CORE.so ROM OUT SECONDS [SYSTEM_FOLDER]\n"); return 2; } if (c>5) sys=v[5]; novideo=getenv("NOVIDEO")!=NULL;
	void* so=dlopen(v[1],RTLD_NOW); if (!so) { fprintf(stderr,"%s\n",dlerror()); return 2; }
	#define F(r,n,...) r (*n)(__VA_ARGS__)=dlsym(so,"retro_"#n); if (!n) return 2
	F(void,set_environment,void*); F(void,set_video_refresh,void*); F(void,set_audio_sample,void*); F(void,set_audio_sample_batch,void*); F(void,set_input_poll,void*); F(void,set_input_state,void*); F(void,init,void); F(void,get_system_info,Info*); F(bool,load_game,Game*); F(void,get_system_av_info,Av*); F(void,run,void); F(void*,get_memory_data,u32); F(size_t,get_memory_size,u32);
	set_environment(env); set_video_refresh(video); set_audio_sample(single); set_audio_sample_batch(many); set_input_poll(poll); set_input_state(state); init(); Info in={0}; get_system_info(&in);
	Game g={v[2]}; if (!in.full) { FILE* f=fopen(v[2],"rb"); if (!f) { fprintf(stderr,"no file %s\n",v[2]); return 2; } fseek(f,0,2); g.size=ftell(f); rewind(f); void* d=malloc(g.size); if (fread(d,1,g.size,f)!=g.size) return 2; g.data=d; fclose(f); }
	if (!load_game(&g)) { fprintf(stderr,"%s doesn't take this file\n",in.name); return 3; } Av av={0}; get_system_av_info(&av); char n[1000];
	if (!novideo) { snprintf(n,1000,"%s.rgb",v[3]); fv=fopen(n,"wb"); snprintf(n,1000,"%s.pcm",v[3]); fa=fopen(n,"wb"); } snprintf(n,1000,"%s.log",v[3]); fl=fopen(n,"w"); if (!fl) return 2;
	int total=atof(v[4])*av.t.fps+.5,skip=0; double all=0; for (int i=0;i<total;i++) { struct timespec a,b; ha=0; clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&a); run(); clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&b); double us=(b.tv_sec-a.tv_sec)*1e6+(b.tv_nsec-a.tv_nsec)/1e3; all+=us; fprintf(fl,"%d %016llx %016llx %.0f\n",i,(unsigned long long)hv,(unsigned long long)ha,us); if (fv) { if (W) { for (;skip;skip--) fwrite(pic,1,W*H*3,fv); fwrite(pic,1,W*H*3,fv); } else skip++; } }
	void* m=get_memory_data(2); size_t ms=get_memory_size(2); snprintf(n,1000,"%s.ram",v[3]); FILE* f=fopen(n,"wb"); if (m&&ms) fwrite(m,1,ms,f); else for (u32 i=0;i<nmaps;i++) if (maps[i].ptr&&!(maps[i].flags&1)&&maps[i].len<=1<<20) { fwrite((char*)maps[i].ptr+maps[i].offset,1,maps[i].len,f); ms+=maps[i].len; } /* flag 1: can't be written, so not memory */ fclose(f);
	printf("core=%s %s;fps=%.5f;rate=%.2f;w=%u;h=%u;pictures=%d;us=%.1f;ram=%zu\n",in.name,in.version,av.t.fps,av.t.rate,W,H,total,all/total,ms); fflush(NULL); _Exit(shown?0:4); }
