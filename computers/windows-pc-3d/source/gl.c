/* the drawing part with OpenGL 1.1, the version every Windows since 95 (OSR2) has */
typedef unsigned int GLu; typedef int GLi; typedef float GLf; typedef double GLd;
#ifdef _WIN32
#define GLAPI __declspec(dllimport) void __stdcall
#define GLSTR __declspec(dllimport) const char* __stdcall
#else
#define GLAPI void
#define GLSTR const char*
#endif
GLAPI glEnable(GLu); GLAPI glDisable(GLu); GLAPI glBlendFunc(GLu,GLu); GLAPI glAlphaFunc(GLu,GLf); GLAPI glDepthFunc(GLu); GLAPI glDepthMask(unsigned char); GLAPI glCullFace(GLu); GLAPI glFrontFace(GLu); GLAPI glClear(GLu); GLAPI glClearColor(GLf,GLf,GLf,GLf); GLAPI glFogi(GLu,GLi); GLAPI glFogf(GLu,GLf); GLAPI glFogfv(GLu,const GLf*); GLAPI glHint(GLu,GLu); GLAPI glMatrixMode(GLu); GLAPI glLoadIdentity(void); GLAPI glFrustum(GLd,GLd,GLd,GLd,GLd,GLd); GLAPI glScalef(GLf,GLf,GLf); GLAPI glViewport(GLi,GLi,GLi,GLi); GLAPI glFinish(void);
GLAPI glEnableClientState(GLu); GLAPI glVertexPointer(GLi,GLu,GLi,const void*); GLAPI glTexCoordPointer(GLi,GLu,GLi,const void*); GLAPI glColorPointer(GLi,GLu,GLi,const void*); GLAPI glDrawElements(GLu,GLi,GLu,const void*); GLAPI glGenTextures(GLi,GLu*); GLAPI glBindTexture(GLu,GLu); GLAPI glTexParameteri(GLu,GLu,GLi); GLAPI glTexEnvi(GLu,GLu,GLi); GLAPI glTexImage2D(GLu,GLi,GLi,GLi,GLi,GLi,GLu,GLu,const void*); GLAPI glPixelStorei(GLu,GLi); GLSTR glGetString(GLu);
static GLu names[TEXTURES]; static u32 four_bytes[65536]; static int how_now=-1;
static void gl_open(void) { static const GLf n=.25f; glViewport(0,0,640,480); glMatrixMode(0x1701); glLoadIdentity(); glFrustum(-320/FOCUS*n,320/FOCUS*n,-240/FOCUS*n,240/FOCUS*n,n,400); glMatrixMode(0x1700); glLoadIdentity(); glScalef(1,1,-1); /* forward is plus here */ glFrontFace(0x900); glEnable(0xDE1); glTexEnvi(0x2300,0x2200,0x2100); glPixelStorei(0xCF5,1); glEnableClientState(0x8074); glEnableClientState(0x8076); glEnableClientState(0x8078); glFogi(0xB65,0x2601); glHint(0xC54,0x1102); glAlphaFunc(0x204,.5f); glDepthFunc(0x203); glHint(0xC50,0x1102); glGenTextures(TEXTURES,names); }
void stage_texture(int id,int kind,const u16* p) { int l,i,w; glBindTexture(0xDE1,names[id]); glTexParameteri(0xDE1,0x2801,0x2703); glTexParameteri(0xDE1,0x2800,0x2601); glTexParameteri(0xDE1,0x2802,0x2901); glTexParameteri(0xDE1,0x2803,0x2901); /* 1.1 knows no 16 bit pictures, so they are widened */
	for (l=0,w=256;w;w>>=1,++l) { for (i=0;i<w*w;++i) { u32 c=*p++; four_bytes[i]=kind?(c>>8&15)*17|(c>>4&15)*17<<8|(c&15)*17<<16|(c>>12)*17<<24:(c>>11)*255/31|(c>>5&63)*255/63<<8|(c&31)*255/31<<16|0xFF000000u; } glTexImage2D(0xDE1,l,kind?0x8056:0x8050,w,w,0,0x1908,0x1401,four_bytes); } how_now=-1; }
#define SWITCH(bit,on,what) if (how_now<0||(change&(bit))) { if (on) glEnable(what); else glDisable(what); }
void stage_state(int id,int how) { int change=how^how_now; glBindTexture(0xDE1,names[id]); SWITCH(HOLES,how&HOLES,0xBC0) SWITCH(GLASS|GLOW,how&(GLASS|GLOW),0xBE2) SWITCH(NOFOG,!(how&NOFOG),0xB60) SWITCH(NODEPTH,!(how&NODEPTH),0xB71) SWITCH(BOTHSIDES,!(how&BOTHSIDES),0xB44) glDepthMask(!(how&(NOWRITE|NODEPTH))); if (how&GLASS) glBlendFunc(0x302,0x303); if (how&GLOW) glBlendFunc(0x302,1); how_now=how; }
void stage_draw(const V* v,int nv,const u16* i,int ni) { (void)nv; glVertexPointer(3,0x1406,sizeof *v,&v->x); glTexCoordPointer(2,0x1406,sizeof *v,&v->s); glColorPointer(4,0x1401,sizeof *v,&v->c); glDrawElements(4,ni,0x1403,i); }
void stage_clear(u32 c) { glDepthMask(1); how_now=-1; glClearColor((c&255)/255.f,(c>>8&255)/255.f,(c>>16&255)/255.f,1); glClear(0x4100); }
void stage_fog(u32 c,float from,float to) { GLf f[4]; f[0]=(c&255)/255.f; f[1]=(c>>8&255)/255.f; f[2]=(c>>16&255)/255.f; f[3]=1; glFogfv(0xB66,f); glFogf(0xB63,from); glFogf(0xB64,to); glDepthMask(1); how_now=-1; }
void stage_finish(void) { glFinish(); }
