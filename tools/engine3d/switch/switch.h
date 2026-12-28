/* switch.h : the Switch's way to do what base.h and the Dreamcast's chips do, under the same names, so that scenes.h needs no change.
   The processor turns and lights every point, as the Dreamcast's does; OpenGL draws the triangles with their depth, so pictures on them lie right.
   One picture is kept as a list and drawn in this order: solid things that take shadows, the shadows, the other solid things, then the see-through things from far to near (the Dreamcast's chip sorts those itself).
   The picture is the Dreamcast's 640 by 480 shape, drawn with 960 by 720 points in the middle of the Switch's 1280 by 720. */
#include <glad/glad.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#include <malloc.h>
#include <stddef.h>
#include "plat.h"
typedef uint32_t u32; typedef uint16_t u16; typedef uint8_t u8; typedef int16_t s16; typedef volatile u32 vu32;
#include "font.h"
#define APART __attribute__((noinline))
static float fsin(float x) { /* period 1 */
	x-=(int)x; if (x<0) x+=1; float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x;
	return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float fcos(float x) { return fsin(x+.25f); }
static float fabsf_(float x) { return x<0?-x:x; }
static float fsqrt_(float x) { if (x<=0) return 0; return __builtin_sqrtf(x); }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }
typedef union { u32 u; float f; } U;
static inline float unhi(u32 uv) { U a; a.u=uv&0xffff0000; return a.f; }
static inline float unlo(u32 uv) { U a; a.u=uv<<16; return a.f; }
/* ---- textures: all calculated at the start. A "place" is a number times 0x8000, as the Dreamcast's addresses are places ---- */
#define TX(i) ((u32)(i)*0x8000u)
#define TX_SKY(i) TX(i)
#define TX_WALL   TX(4)
#define TX_SKIN(i) TX(8+(i))
#define TX_AMP    TX(16)
#define TX_TONGUE TX(17)
#define TX_FLOOR  TX(18)
#define TX_MAP    TX(19)
#define TX_GLOW   TX(20)
#define TX_FONT   TX(21)
#define TX_FIRE   TX(22)   /* two of 64x128 */
#define TX_LIVE(i) TX(24+(i))
#define TX_SMOKE  TX(28)
#define TX_LID    TX(29)
#define TX_LITTLE TX(30)
#define NTEX 31
#define T565(a) (0x10000u|((a)/0x8000u))
#define T4444(a) (0x20000u|((a)/0x8000u))
typedef struct { int w,h,alpha; u16* px; GLuint id; } Tex; static Tex tex[NTEX];
static void tex_new(int i,int w,int h,int alpha) { Tex* t=tex+i; t->w=w; t->h=h; t->alpha=alpha; t->px=calloc(w*h,2); glGenTextures(1,&t->id); glBindTexture(GL_TEXTURE_2D,t->id);
	glTexImage2D(GL_TEXTURE_2D,0,alpha?GL_RGBA8:GL_RGB8,w,h,0,alpha?GL_RGBA:GL_RGB,alpha?GL_UNSIGNED_BYTE:GL_UNSIGNED_SHORT_5_6_5,0); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR); }
static void textures_new(void) { for (int i=0;i<4;i++) tex_new(i,256,256,0); tex_new(4,256,256,0); for (int i=8;i<20;i++) tex_new(i,256,256,0); tex_new(20,128,128,1); tex_new(21,128,128,1); tex_new(22,64,128,1); tex_new(23,64,128,1); for (int i=24;i<28;i++) tex_new(i,256,256,0); tex_new(28,128,128,1); tex_new(29,128,128,1); tex_new(30,128,128,1); }
static u16* pixels(u32 place) { return tex[place/0x8000u].px; }
static void put16(u32 place,int x,int y,u32 c) { Tex* t=tex+place/0x8000u; t->px[y*t->w+x]=c; }
static void changed(u32 place,int y0,int rows) { static u8 rgba[256*256*4]; Tex* t=tex+place/0x8000u; const u16* s=t->px+y0*t->w; glBindTexture(GL_TEXTURE_2D,t->id); glPixelStorei(GL_UNPACK_ALIGNMENT,1);
	if (!t->alpha) glTexSubImage2D(GL_TEXTURE_2D,0,0,y0,t->w,rows,GL_RGB,GL_UNSIGNED_SHORT_5_6_5,s);
	else { for (int i=0;i<rows*t->w;i++) { u32 c=s[i]; rgba[i*4]=(c>>8&15)*17; rgba[i*4+1]=(c>>4&15)*17; rgba[i*4+2]=(c&15)*17; rgba[i*4+3]=(c>>12)*17; } glTexSubImage2D(GL_TEXTURE_2D,0,0,y0,t->w,rows,GL_RGBA,GL_UNSIGNED_BYTE,rgba); } }
static u16 tw[256]; static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
	#define H(p,q) hash((p)&(m-1),(q)&(m-1))
	return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
#undef H
static u32 c565(float r,float g,float b) { int R=r*31,G=g*63,B=b*31; if (R>31)R=31; if (G>63)G=63; if (B>31)B=31; if(R<0)R=0; if(G<0)G=0; if(B<0)B=0; return (R<<11)|(G<<5)|B; }

/* ---- the list of one picture ---- */
typedef struct { float x,y,z,u,v; u32 c; } Point;
typedef struct { u32 tex; u8 blend,write,clamp,fog,shadowed,glass; u16 n; u32 first; float far_; } Strip;
#define MAXPOINT 200000
#define MAXSTRIP 40000
#define MAXSHADOW (160*36)
enum { BL_NONE,BL_ALPHA,BL_ADD };
enum { OPAQUE=0, SEETHROUGH=2, CUTOUT=4 };
static Point point[MAXPOINT]; static u32 npoint; static Strip strip_[MAXSTRIP]; static u32 nstrip; static Strip now; static u32 first_; static float fog_from,fog_to; static u32 fog_rgb;
static float sh_[MAXSHADOW][3]; static int nsh;
static u32 npoly,npts;
static void state(u32 t,int blend,int write,int clamp,int fog,int shadowed,int glass_) { now.tex=t; now.blend=blend; now.write=write; now.clamp=clamp; now.fog=fog; now.shadowed=shadowed; now.glass=glass_; }
/* The Dreamcast sends everything to its chip through two small queues in turn, 32 bytes a time. Its see-through sheets (mist, smoke, drool) send a point's two picture places
   packed into one word while the chip was told to expect two numbers, so the second number is whatever that queue held before. That gives the Dreamcast's sheets their ripples.
   This console has no such queues: what they would hold is kept here, so that the sheets look as they do on the Dreamcast. */
static float held[2]; static int turn_,packed;
static void sent(void) { turn_^=1; }
static void sent_v(float v) { held[turn_]=v; turn_^=1; }
static void qflush(void) { sent_v(0); }
static void hdr(int list,int src,int dst,int depth,int write,u32 tcw,int us,int vs,int cull) { packed=0; sent_v(0); state(tcw,list==OPAQUE?BL_NONE:dst==1?BL_ADD:BL_ALPHA,write,!!(us&(3<<12)),0,0,list!=OPAQUE); }
/* a point as the Dreamcast gives it: place on a screen of 640 by 480 and 1/depth */
static inline void vert(float x,float y,float iz,float u,float v,u32 c,int end) { if (npoint<MAXPOINT) { Point* p=point+npoint++; p->x=x; p->y=y; p->z=iz; p->u=u; p->v=v; p->c=c<<8|c>>24; }
	if (end) { if (npoint-first_>2&&nstrip<MAXSTRIP) { Strip* s=strip_+nstrip++; *s=now; s->first=first_; s->n=npoint-first_; float d=0; for (u32 i=first_;i<npoint;i++) d+=point[i].z; s->far_=d/s->n; } else npoint=first_; first_=npoint; } }
static void vtx(float x,float y,float z,float u,float v,u32 c,int end) { sent_v(v); vert(x,y,z,u,v,c,end); }
static void quad(float x,float y,float w,float h,float z,float u0,float v0,float u1,float v1,u32 a,u32 b) {
	vtx(x,y+h,z,u0,v1,b,0); vtx(x,y,z,u0,v0,a,0); vtx(x+w,y+h,z,u1,v1,b,0); vtx(x+w,y,z,u1,v0,a,1); npoly+=2; }
static void shadow_point(float x,float y,float iz) { if (nsh<MAXSHADOW) { sh_[nsh][0]=x; sh_[nsh][1]=y; sh_[nsh][2]=iz; nsh++; } }
static void new_picture(void) { npoint=nstrip=first_=0; nsh=0; }

/* ---- the screen ---- */
#define W 960
#define H 720
static GLuint prog,vao,vbo,fbo,u_tex,u_fog,u_fogc,u_zero; static GLint screen_fbo;
typedef struct { float x,y,iz,u,v; u8 c[4]; } GV;
#define MAXGV (MAXPOINT*3+MAXSHADOW+64)
static GV* gv; static int ngv;
static const char* VS="#version 330 core\nlayout(location=0) in vec3 p; layout(location=1) in vec2 t; layout(location=2) in vec4 c; out vec2 vt; out vec4 vc; out float vw;\n"
 "void main() { float iz=p.z>1e-6?p.z:1e-6; float w=1.0/iz; vec2 n=vec2(p.x/320.0-1.0,1.0-p.y/240.0); gl_Position=vec4(n*w,(p.z/128.0)*w,w); vt=t; vc=c; vw=w; }\n";
static const char* FS="#version 330 core\nin vec2 vt; in vec4 vc; in float vw; out vec4 o; uniform sampler2D s; uniform int use; uniform vec2 fog; uniform vec3 fogc; uniform int zero;\n"
 "void main() { vec4 c=vc; if (use!=0) c*=texture(s,vt); if (fog.y>0.0) { float k=clamp((fog.x-vw)*fog.y,0.0,1.0); c.rgb=mix(fogc,c.rgb,k); } o=c; }\n";
static GLuint shader(GLenum k,const char* s) { GLuint h=glCreateShader(k); glShaderSource(h,1,&s,0); glCompileShader(h); GLint ok; glGetShaderiv(h,GL_COMPILE_STATUS,&ok); if (!ok) { char e[512]; glGetShaderInfoLog(h,512,0,e); p_text(e); } return h; }
static void start(void) { p_init(); gv=malloc(sizeof(GV)*MAXGV); glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING,&screen_fbo);
	prog=glCreateProgram(); glAttachShader(prog,shader(GL_VERTEX_SHADER,VS)); glAttachShader(prog,shader(GL_FRAGMENT_SHADER,FS)); glLinkProgram(prog); glUseProgram(prog); u_tex=glGetUniformLocation(prog,"use"); u_fog=glGetUniformLocation(prog,"fog"); u_fogc=glGetUniformLocation(prog,"fogc"); glUniform1i(glGetUniformLocation(prog,"s"),0);
	glGenVertexArrays(1,&vao); glBindVertexArray(vao); glGenBuffers(1,&vbo); glBindBuffer(GL_ARRAY_BUFFER,vbo);
	for (int i=0;i<3;i++) glEnableVertexAttribArray(i);
	glVertexAttribPointer(0,3,GL_FLOAT,0,sizeof(GV),(void*)0); glVertexAttribPointer(1,2,GL_FLOAT,0,sizeof(GV),(void*)offsetof(GV,u)); glVertexAttribPointer(2,4,GL_UNSIGNED_BYTE,1,sizeof(GV),(void*)offsetof(GV,c));
	GLuint rb[2]; glGenFramebuffers(1,&fbo); glBindFramebuffer(GL_FRAMEBUFFER,fbo); glGenRenderbuffers(2,rb); glBindRenderbuffer(GL_RENDERBUFFER,rb[0]); glRenderbufferStorage(GL_RENDERBUFFER,GL_RGBA8,W,H); glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_RENDERBUFFER,rb[0]);
	glBindRenderbuffer(GL_RENDERBUFFER,rb[1]); glRenderbufferStorage(GL_RENDERBUFFER,GL_DEPTH32F_STENCIL8,W,H); glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_DEPTH_STENCIL_ATTACHMENT,GL_RENDERBUFFER,rb[1]);
	if (glCheckFramebufferStatus(GL_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE) p_text("no framebuffer");
	if (!p_depth()) p_text("no clip control"); textures_new(); }
static void put(float x,float y,float iz,float u,float v,u32 c) { if (ngv<MAXGV) { GV* g_=gv+ngv++; g_->x=x; g_->y=y; g_->iz=iz; g_->u=u; g_->v=v; g_->c[0]=c>>24; g_->c[1]=c>>16; g_->c[2]=c>>8; g_->c[3]=c; } }
/* strips with the same setting go to the graphics chip together */
static int l_tex,l_blend,l_write,l_fog,l_first; static void forget(void) { l_tex=l_blend=l_write=l_fog=-1; }
static void send_(void) { if (ngv>l_first) glDrawArrays(GL_TRIANGLES,l_first,ngv-l_first); l_first=ngv; }
typedef struct { int first,n; Strip s; } Run; static Run run_[MAXSTRIP+8]; static int nrun,apart; /* runs before "apart" take no more strips */
static void one(const Strip* s) { const Point* p=point+s->first; int first=ngv; for (int i=2;i<s->n;i++) { const Point* a=p+i-2,*b=p+i-1,*c=p+i; if (!(a->z>0&&b->z>0&&c->z>0)) continue; put(a->x,a->y,a->z,a->u,a->v,a->c); put(b->x,b->y,b->z,b->u,b->v,b->c); put(c->x,c->y,c->z,c->u,c->v,c->c); }
	if (ngv==first) return; int w=!s->glass&&s->write; if (nrun>apart) { Run* r=run_+nrun-1; if (r->s.tex==s->tex&&r->s.clamp==s->clamp&&r->s.blend==s->blend&&(!r->s.glass&&r->s.write)==w&&r->s.fog==s->fog) { r->n+=ngv-first; return; } }
	run_[nrun].first=first; run_[nrun].n=ngv-first; run_[nrun].s=*s; nrun++; }
static void apply(const Strip* s) { int t=s->tex?(int)((s->tex&0xffff)*2+s->clamp):0; if (t!=l_tex) { l_tex=t; glUniform1i(u_tex,!!s->tex); if (s->tex) { glBindTexture(GL_TEXTURE_2D,tex[s->tex&0xffff].id); GLint wr=s->clamp?GL_CLAMP_TO_EDGE:GL_REPEAT; glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,wr); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,wr); } }
	if (s->blend!=l_blend) { l_blend=s->blend; if (s->blend==BL_NONE) glDisable(GL_BLEND); else { glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA,s->blend==BL_ADD?GL_ONE:GL_ONE_MINUS_SRC_ALPHA); } }
	int w=!s->glass&&s->write; if (w!=l_write) { l_write=w; glDepthMask(w); }
	if (s->fog!=l_fog) { l_fog=s->fog; if (s->fog&&fog_to>fog_from) { glUniform2f(u_fog,fog_to,1/(fog_to-fog_from)); glUniform3f(u_fogc,(fog_rgb>>16&255)/255.f,(fog_rgb>>8&255)/255.f,(fog_rgb&255)/255.f); } else glUniform2f(u_fog,0,0); } }
static void draw_runs(int a,int b) { for (int i=a;i<b;i++) { apply(&run_[i].s); glDrawArrays(GL_TRIANGLES,run_[i].first,run_[i].n); } }
static u32 order[MAXSTRIP];
static int farther(const void* a,const void* b) { u32 i=*(const u32*)a,j=*(const u32*)b; float p=strip_[i].far_,q=strip_[j].far_; return p<q?-1:p>q?1:i<j?-1:1; }
static void draw_picture(float zoom_) { (void)zoom_; ngv=0; nrun=0; apart=0;
	int ng=0; for (u32 i=0;i<nstrip;i++) if (strip_[i].glass) order[ng++]=i; else if (strip_[i].shadowed) one(strip_+i);
	int a=nrun; int sv=ngv; for (int i=0;i<nsh;i++) put(sh_[i][0],sh_[i][1],sh_[i][2],0,0,0x000000ff); int ns=ngv-sv; int full=ngv; put(-20,-20,1,0,0,135); put(660,-20,1,0,0,135); put(-20,500,1,0,0,135); put(660,-20,1,0,0,135); put(660,500,1,0,0,135); put(-20,500,1,0,0,135);
	apart=a; for (u32 i=0;i<nstrip;i++) if (!strip_[i].glass&&!strip_[i].shadowed) one(strip_+i);
	apart=nrun; qsort(order,ng,4,farther); for (int i=0;i<ng;i++) one(strip_+order[i]);
	glBindFramebuffer(GL_FRAMEBUFFER,fbo); glViewport(0,0,W,H); glDisable(GL_SCISSOR_TEST); glDisable(GL_CULL_FACE); glColorMask(1,1,1,1); glDepthMask(1); glClearColor(0,0,0,1); glClearDepth(0); glClearStencil(0); glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT|GL_STENCIL_BUFFER_BIT);
	glUseProgram(prog); glBindVertexArray(vao); glBindBuffer(GL_ARRAY_BUFFER,vbo); glBufferData(GL_ARRAY_BUFFER,ngv*sizeof(GV),gv,GL_STREAM_DRAW); glActiveTexture(GL_TEXTURE0);
	glEnable(GL_DEPTH_TEST); glDepthFunc(GL_GEQUAL); forget(); draw_runs(0,a);
	/* shadows, as the Dreamcast makes them with closed solids: faces that look one way count up, the others down, where they are nearer than what is there; where the count is not nothing the place is darkened to 135/255 */
	if (ns) { glDisable(GL_BLEND); glColorMask(0,0,0,0); glDepthMask(0); glEnable(GL_STENCIL_TEST); glStencilFunc(GL_ALWAYS,0,255); glStencilOpSeparate(GL_FRONT,GL_KEEP,GL_KEEP,GL_INCR_WRAP); glStencilOpSeparate(GL_BACK,GL_KEEP,GL_KEEP,GL_DECR_WRAP); glUniform1i(u_tex,0); glUniform2f(u_fog,0,0); glDrawArrays(GL_TRIANGLES,sv,ns);
		glColorMask(1,1,1,1); glDisable(GL_DEPTH_TEST); glStencilFunc(GL_NOTEQUAL,0,255); glStencilOp(GL_KEEP,GL_KEEP,GL_KEEP); glEnable(GL_BLEND); glBlendFunc(GL_ZERO,GL_SRC_ALPHA); glDrawArrays(GL_TRIANGLES,full,6); glDisable(GL_STENCIL_TEST); glEnable(GL_DEPTH_TEST); forget(); }
	draw_runs(a,nrun); glDepthMask(1);
	glBindFramebuffer(GL_READ_FRAMEBUFFER,fbo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER,screen_fbo); glClearColor(0,0,0,1); glClear(GL_COLOR_BUFFER_BIT); glBlitFramebuffer(0,0,W,H,160,0,160+W,H,GL_COLOR_BUFFER_BIT,GL_NEAREST); }
#ifdef DUMP
/* The emulator used here (Ryubing) hands back only a quarter of each line it is asked for, so four times the width is asked for and the picture is its first quarter */
static void grab(void) { static GLuint f,r; static u8 px[W*4*H*4],own[W*H*4]; if (!f) { glGenFramebuffers(1,&f); glGenRenderbuffers(1,&r); glBindRenderbuffer(GL_RENDERBUFFER,r); glRenderbufferStorage(GL_RENDERBUFFER,GL_RGBA8,W*4,H); glBindFramebuffer(GL_FRAMEBUFFER,f); glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_RENDERBUFFER,r); }
	glBindFramebuffer(GL_READ_FRAMEBUFFER,fbo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER,f); glBlitFramebuffer(0,0,W,H,0,0,W,H,GL_COLOR_BUFFER_BIT,GL_NEAREST); glBindFramebuffer(GL_READ_FRAMEBUFFER,f); glReadPixels(0,0,W*4,H,GL_RGBA,GL_UNSIGNED_BYTE,px); glBindFramebuffer(GL_FRAMEBUFFER,screen_fbo);
	for (int y=0;y<H;y++) memcpy(own+y*W*4,px+y*W*16,W*4); p_dump(own,W,H); }
#endif
