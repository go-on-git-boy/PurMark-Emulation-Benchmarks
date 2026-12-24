/* pc.c : the four scenes on an ordinary computer without a window, only to look at them while building. pc PREFIX step... or pc check */
#define GL_GLEXT_PROTOTYPES
#include <EGL/egl.h>
#include <GL/gl.h>
#include <GL/glext.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef short i16; typedef int i32; typedef unsigned char U8; typedef unsigned short U16; typedef unsigned U32;
#include CONSOLE
#ifndef PART
#define PART -1
#endif
typedef struct { i16 p[4]; U8 n[4]; i16 t[2]; } Vert; typedef struct { Vert* v; int nv; float s,rad; U32 id; } Mesh; typedef struct { float mvp[4][4],lamp[3][3],lcol[3][3],amb[3],env[2][3],solid,fog[2],eye[3],world[3][4],lampw[3][3],eyew[3],za,zb,ahead[3]; int kind,shade; U32 fogc; } Draw; typedef struct { float p[4],t[2]; U32 c; } Quad;
#define QCOL(d,s) d=s
#define QUADS 1024
#undef P_ZGL
#define P_ZGL
static U32 vb; static int nodraw; static GLuint gtex[256],nm[64],vbuf,prog,qprog,fbo,rb,ct,flat; enum { SW=P_SW,SH=P_SH };
static void* be_alloc(size_t n) { return malloc(n); } static void be_mesh(Mesh* m) { if (nodraw) return; glGenBuffers(1,&m->id); glBindBuffer(GL_ARRAY_BUFFER,m->id); glBufferData(GL_ARRAY_BUFFER,m->nv*sizeof(Vert),m->v,GL_STATIC_DRAW); }
static void up(GLuint id,const U32* d,int rep) { glBindTexture(GL_TEXTURE_2D,id); glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,TS,TS,0,GL_RGBA,GL_UNSIGNED_BYTE,d); glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR); }
static void be_tex(int n,const U32* d,int t) { if (nodraw) return; glGenTextures(1,&gtex[n]); up(gtex[n],d,1); } static void be_texup(int n,const U32* d) { if (!nodraw) up(gtex[n],d,1); } static void be_norm(int t,const U32* d) { if (nodraw) return; glGenTextures(1,&nm[t]); up(nm[t],d,1); }
static int curr; static void be_state(int t,int mode,int holes,int test,int zw,int r) { if (nodraw) return; curr=r; glActiveTexture(GL_TEXTURE1); glBindTexture(GL_TEXTURE_2D,r>=0?nm[r]:flat); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D,t<0?0:gtex[t]); if (mode) glEnable(GL_BLEND); else glDisable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA,mode==2?GL_ONE:GL_ONE_MINUS_SRC_ALPHA); glEnable(GL_DEPTH_TEST); glDepthFunc(test?GL_LEQUAL:GL_ALWAYS); glDepthMask(zw); glUseProgram(prog); glUniform1i(20,holes); glUseProgram(qprog); glUniform1i(1,t>=0); }
static void be_draw(const Mesh* m,const Draw* d) { if (nodraw) return; glUseProgram(prog); glUniformMatrix4fv(0,1,GL_TRUE,&d->mvp[0][0]); glUniform3fv(4,3,&d->lamp[0][0]); glUniform3fv(7,3,&d->lcol[0][0]); glUniform3fv(10,1,d->amb); glUniform3fv(11,2,&d->env[0][0]); glUniform4f(13,d->solid,d->fog[0],d->fog[1],d->kind); glUniform3f(14,(d->fogc&255)/255.f,(d->fogc>>8&255)/255.f,(d->fogc>>16&255)/255.f); glUniform1i(21,curr>=0); glUniform3fv(22,1,d->eye);
	glBindBuffer(GL_ARRAY_BUFFER,m->id); glVertexAttribPointer(0,4,GL_SHORT,0,16,(void*)0); glVertexAttribPointer(1,4,GL_UNSIGNED_BYTE,1,16,(void*)8); glVertexAttribPointer(2,2,GL_SHORT,0,16,(void*)12); for (int i=0;i<3;i++) glEnableVertexAttribArray(i); glDrawArrays(GL_TRIANGLE_STRIP,0,m->nv); }
static void be_quads(const Quad* q,int n) { if (nodraw) return; static Quad t[QUADS*6]; for (int i=0;i<n;i++) for (int k=0;k<6;k++) t[i*6+k]=q[i*4+(k<3?k:k==3?0:k-2)]; glUseProgram(qprog); glBindBuffer(GL_ARRAY_BUFFER,vbuf); glBufferData(GL_ARRAY_BUFFER,n*6*sizeof(Quad),t,GL_STREAM_DRAW); glVertexAttribPointer(0,4,GL_FLOAT,0,28,(void*)0); glVertexAttribPointer(1,2,GL_FLOAT,0,28,(void*)16); glVertexAttribPointer(2,4,GL_UNSIGNED_BYTE,1,28,(void*)24); for (int i=0;i<3;i++) glEnableVertexAttribArray(i); glDrawArrays(GL_TRIANGLES,0,n*6); }
static void be_view(float x,float y,float w,float h) { if (nodraw) return; int X=x*SW/P_WIDE,Y=(448-y-h)*SH/448; glViewport(X,Y,w*SW/P_WIDE,h*SH/448); glScissor(X,Y,w*SW/P_WIDE,h*SH/448); glEnable(GL_SCISSOR_TEST); }
static void be_clear(float x,float y,float w,float h,U32 c) { be_view(x,y,w,h); glClearColor((c&255)/255.f,(c>>8&255)/255.f,(c>>16&255)/255.f,1); glDepthMask(1); glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); }
static void be_begin(int c) { if (nodraw) return; be_view(0,0,P_WIDE,448); glDepthMask(1); glClearColor(0,0,0,1); glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); }
static void be_point(float x,float y,float z,float reach,U32 c,float k) { } static void be_glow(int limit,int k) { } static char* want_; static char* pre; static int partnow(void);
static void be_end(void) {} static void be_rest(void) { vb++; } static void be_idle(void) { exit(0); } static void sound_start(void) {}
#include "core.h"
static const U32 EXPECT=P_EXPECT;
#include "scenes.h"
#include "run.h"
#include "mixer.h"
static GLuint sh(int k,const char* s) { GLuint o=glCreateShader(k); glShaderSource(o,1,&s,0); glCompileShader(o); int ok; glGetShaderiv(o,GL_COMPILE_STATUS,&ok); if (!ok) { char b[2000]; glGetShaderInfoLog(o,2000,0,b); puts(b); exit(1); } return o; }
static void save(const char* f) { static U8 b[SW*SH*3]; glPixelStorei(GL_PACK_ALIGNMENT,1); glReadPixels(0,0,SW,SH,GL_RGB,GL_UNSIGNED_BYTE,b); FILE* o=fopen(f,"wb"); fprintf(o,"P6 %d %d 255\n",SW,SH); for (int y=SH-1;y>=0;y--) fwrite(b+y*SW*3,3,SW,o); fclose(o); }
int main(int n,char** a) { if (!strcmp(a[1],"sound")) { mix_open(); static i16 b[MB*2]; FILE* o=fopen(a[2],"wb"); while (mixf<TITLE+4*TICKS+600) { mix_block(b); fwrite(b,4,MB,o); } fclose(o); return 0; }
	if (!strcmp(a[1],"check")) { nodraw=1; for (int p=0;p<4;p++) { SC[p].init(); for (int s=0;s<STEPS;s++) SC[p].sim(s); } printf("0x%08Xu\n",check); return 0; }
	EGLDisplay d=eglGetDisplay(EGL_DEFAULT_DISPLAY); eglInitialize(d,0,0); eglBindAPI(EGL_OPENGL_API); EGLConfig cf; EGLint k,ca[]={EGL_SURFACE_TYPE,EGL_PBUFFER_BIT,EGL_RENDERABLE_TYPE,EGL_OPENGL_BIT,EGL_NONE},xa[]={EGL_CONTEXT_MAJOR_VERSION,4,EGL_CONTEXT_MINOR_VERSION,5,EGL_NONE}; eglChooseConfig(d,ca,&cf,1,&k); eglMakeCurrent(d,0,0,eglCreateContext(d,cf,0,xa));
	GLuint va; glGenVertexArrays(1,&va); glBindVertexArray(va); glGenBuffers(1,&vbuf); glGenFramebuffers(1,&fbo); glBindFramebuffer(GL_FRAMEBUFFER,fbo); glGenRenderbuffers(1,&rb); glBindRenderbuffer(GL_RENDERBUFFER,rb); glRenderbufferStorage(GL_RENDERBUFFER,GL_DEPTH_COMPONENT24,SW,SH); glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_DEPTH_ATTACHMENT,GL_RENDERBUFFER,rb); glGenRenderbuffers(1,&ct); glBindRenderbuffer(GL_RENDERBUFFER,ct); glRenderbufferStorage(GL_RENDERBUFFER,GL_RGBA8,SW,SH); glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_RENDERBUFFER,ct);
	{ U32 f=0xFFFF8080; glGenTextures(1,&flat); glBindTexture(GL_TEXTURE_2D,flat); glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1,1,0,GL_RGBA,GL_UNSIGNED_BYTE,&f); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST); }
	#define V "#version 450\n"
	prog=glCreateProgram(); glAttachShader(prog,sh(GL_VERTEX_SHADER,V "layout(location=0) in vec4 p; layout(location=1) in vec4 n; layout(location=2) in vec2 t; layout(location=0) uniform mat4 m; layout(location=4) uniform vec3 l[3]; layout(location=7) uniform vec3 lc[3]; layout(location=10) uniform vec3 am; layout(location=11) uniform vec3 env[2]; layout(location=13) uniform vec4 k; out vec2 uv; out vec4 c; out vec3 lt; out vec3 l0; out float f;"
		"void main() { vec4 q=vec4(p.xyz,1)*m; q=m*vec4(p.xyz,1); gl_Position=q; vec3 N=(n.xyz*255-128)/127; uv=k.w==1?vec2(dot(N,env[0]),dot(N,env[1]))+.5:t/4096; float b=k.w==2?1:n.w; c.rgb=(am+max(dot(N,l[1]),0)*lc[1]+max(dot(N,l[2]),0)*lc[2])*b; l0=lc[0]*b; c.a=k.w==2?n.w*k.x:k.x; vec3 T=normalize(cross(N,vec3(.3,.1,.95))),B=cross(N,T); lt=vec3(dot(T,l[0]),dot(B,l[0]),dot(N,l[0])); f=clamp(q.w*k.y+k.z,0,1); }"));
	glAttachShader(prog,sh(GL_FRAGMENT_SHADER,V "in vec2 uv; in vec4 c; in vec3 lt; in vec3 l0; in float f; layout(binding=0) uniform sampler2D a; layout(binding=1) uniform sampler2D nm; layout(location=14) uniform vec3 fc; layout(location=20) uniform int holes; layout(location=21) uniform int r; out vec4 o; void main() { vec4 t=texture(a,uv); if (holes==1&&t.a<.5) discard; vec3 n=r==1?texture(nm,uv).xyz*2-1:vec3(0,0,1); vec3 s=t.rgb*2*clamp(c.rgb+l0*max(dot(n,normalize(lt)),0),0,1); o=vec4(mix(fc,s,f),t.a*c.a*2); }")); glLinkProgram(prog);
	qprog=glCreateProgram(); glAttachShader(qprog,sh(GL_VERTEX_SHADER,V "layout(location=0) in vec4 p; layout(location=1) in vec2 t; layout(location=2) in vec4 c; out vec2 uv; out vec4 k; void main() { gl_Position=p; uv=t; k=c; }")); glAttachShader(qprog,sh(GL_FRAGMENT_SHADER,V "in vec2 uv; in vec4 k; layout(binding=0) uniform sampler2D a; layout(location=1) uniform int h; out vec4 o; void main() { o=k*2*(h==1?texture(a,uv):vec4(1)); }")); glLinkProgram(qprog);
	textures(); meshes(); trackmeshes(); { extern int printf(const char*,...); printf("textures %d\n",texs); }
	/* pc PREFIX scene:step ... */ for (int i=2;i<n;i++) { int p,s; sscanf(a[i],"%d:%d",&p,&s); part=p; char f[300]; sprintf(f,"%s-%d-%03d.ppm",a[1],p,s); if (p<4) { check=0x811C9DC5u; SC[p].init(); be_view(0,0,W,H); mirrored=0; for (step=0;step<s;) SC[p].sim(step++); tris=0; be_begin(1); SC[p].draw(s); hud(s); printf("scene %d step %d points %d\n",p,s,tris); } else { be_begin(1); backdrop(); qflush(); } save(f); } return 0; }
