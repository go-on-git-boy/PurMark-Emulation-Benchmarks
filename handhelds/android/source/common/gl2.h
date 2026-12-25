/* gl2.h : OpenGL ES 2 with the few old functions of version 1 that the scenes use, made with one small shader program */
typedef unsigned int GLuint; typedef int GLint; typedef unsigned char GLubyte;
#define GL_TRIANGLES 4
#define GL_TRIANGLE_STRIP 5
#define GL_DEPTH_BUFFER_BIT 0x100
#define GL_COLOR_BUFFER_BIT 0x4000
#define GL_ONE 1
#define GL_SRC_ALPHA 0x302
#define GL_ONE_MINUS_SRC_ALPHA 0x303
#define GL_LEQUAL 0x203
#define GL_TEXTURE_2D 0xDE1
#define GL_CULL_FACE 0xB44
#define GL_BLEND 0xBE2
#define GL_DEPTH_TEST 0xB71
#define GL_LIGHTING 0xB50
#define GL_LIGHT0 0x4000
#define GL_COLOR_MATERIAL 0xB57
#define GL_NORMALIZE 0xBA1
#define GL_FOG 0xB60
#define GL_FOG_DENSITY 0xB62
#define GL_FOG_MODE 0xB65
#define GL_FOG_COLOR 0xB66
#define GL_EXP2 0x801
#define GL_LIGHT_MODEL_AMBIENT 0xB53
#define GL_DIFFUSE 0x1201
#define GL_POSITION 0x1203
#define GL_BYTE 0x1400
#define GL_UNSIGNED_BYTE 0x1401
#define GL_UNSIGNED_SHORT 0x1403
#define GL_FLOAT 0x1406
#define GL_MODELVIEW 0x1700
#define GL_PROJECTION 0x1701
#define GL_RGB 0x1907
#define GL_RGBA 0x1908
#define GL_SMOOTH 0x1D01
#define GL_VERTEX_ARRAY 0x8074
#define GL_NORMAL_ARRAY 0x8075
#define GL_COLOR_ARRAY 0x8076
#define GL_TEXTURE_COORD_ARRAY 0x8078
#define GL_TEXTURE_ENV 0x2300
#define GL_TEXTURE_ENV_MODE 0x2200
#define GL_MODULATE 0x2100
#define GL_NEAREST 0x2600
#define GL_LINEAR 0x2601
#define GL_LINEAR_MIPMAP_NEAREST 0x2701
#define GL_TEXTURE_MAG_FILTER 0x2800
#define GL_TEXTURE_MIN_FILTER 0x2801
#define GL_TEXTURE_WRAP_S 0x2802
#define GL_TEXTURE_WRAP_T 0x2803
#define GL_REPEAT 0x2901
#define GL_CLAMP_TO_EDGE 0x812F
#define GL_ARRAY_BUFFER 0x8892
#define GL_ELEMENT_ARRAY_BUFFER 0x8893
#define GL_STATIC_DRAW 0x88E4
#define GL_FRAMEBUFFER_OES 0x8D40
#define GL_RENDERBUFFER_OES 0x8D41
#define GL_DEPTH_COMPONENT16_OES 0x81A5
#define GL_COLOR_ATTACHMENT0_OES 0x8CE0
#define GL_DEPTH_ATTACHMENT_OES 0x8D00
#define GL_VERTEX_SHADER 0x8B31
#define GL_FRAGMENT_SHADER 0x8B30
void glEnable(int); void glDisable(int); void glGenTextures(int,GLuint*); void glBindTexture(int,GLuint); void glTexParameteri(int,int,int); void glTexImage2D(int,int,int,int,int,int,int,int,const void*); void glTexSubImage2D(int,int,int,int,int,int,int,int,const void*); void glCopyTexSubImage2D(int,int,int,int,int,int,int,int);
void glGenBuffers(int,GLuint*); void glBindBuffer(int,GLuint); void glBufferData(int,long,const void*,int); void glDrawElements(int,int,int,const void*); void glDrawArrays(int,int,int); void glDepthMask(GLubyte); void glDepthFunc(int); void glBlendFunc(int,int); void glViewport(int,int,int,int); void glClear(int); void glClearColor(float,float,float,float); int glGetError(void);
GLuint glCreateShader(int); void glShaderSource(GLuint,int,const char* const*,const int*); void glCompileShader(GLuint); GLuint glCreateProgram(void); void glAttachShader(GLuint,GLuint); void glBindAttribLocation(GLuint,GLuint,const char*); void glLinkProgram(GLuint); void glUseProgram(GLuint); int glGetUniformLocation(GLuint,const char*);
void glUniform1f(int,float); void glUniform3f(int,float,float,float); void glUniform4f(int,float,float,float,float); void glUniform1i(int,int); void glUniformMatrix4fv(int,int,GLubyte,const float*); void glVertexAttribPointer(GLuint,int,int,GLubyte,int,const void*); void glEnableVertexAttribArray(GLuint); void glDisableVertexAttribArray(GLuint);
static const char* const vsrc="uniform mat4 P,M; uniform vec4 C; uniform vec3 S; uniform float L,F; attribute vec4 p,c; attribute vec2 u; attribute vec3 n; varying vec4 k; varying vec2 t; varying float h;"
	"void main() { vec4 e=M*p; gl_Position=P*e; t=u; if (L>.5) { float d=max(0.,dot(normalize(mat3(M[0].xyz,M[1].xyz,M[2].xyz)*n),S)); k=vec4(min(vec3(1.),C.rgb*(.42+.62*d)),1.); } else k=c; float g=length(e.xyz)*F; h=exp(-g*g); }";
static const char* const fsrc="precision mediump float; uniform sampler2D T; varying vec4 k; varying vec2 t; varying float h; void main() { vec4 a=texture2D(T,t)*k; gl_FragColor=vec4(mix(vec3(.78,.88,.98),a.rgb,h),a.a); }";
static GLuint prog; static int uP,uM,uC,uS,uL,uF; static float mats[2][16]; static int whichm,litnow,fognow,changed; static float colnow[4],sunnow[3];
static GLuint shader(int k,const char* s) { GLuint a=glCreateShader(k); glShaderSource(a,1,&s,0); glCompileShader(a); return a; }
static void program(void) { prog=glCreateProgram(); glAttachShader(prog,shader(GL_VERTEX_SHADER,vsrc)); glAttachShader(prog,shader(GL_FRAGMENT_SHADER,fsrc)); glBindAttribLocation(prog,0,"p"); glBindAttribLocation(prog,1,"c"); glBindAttribLocation(prog,2,"u"); glBindAttribLocation(prog,3,"n"); glLinkProgram(prog); glUseProgram(prog); uP=glGetUniformLocation(prog,"P"); uM=glGetUniformLocation(prog,"M"); uC=glGetUniformLocation(prog,"C"); uS=glGetUniformLocation(prog,"S"); uL=glGetUniformLocation(prog,"L"); uF=glGetUniformLocation(prog,"F"); glUniform1i(glGetUniformLocation(prog,"T"),0); }
static void g_ready(void) { if (!changed) return; if (changed&1) glUniformMatrix4fv(uP,1,0,mats[1]); if (changed&2) glUniformMatrix4fv(uM,1,0,mats[0]); if (changed&4) glUniform4f(uC,colnow[0],colnow[1],colnow[2],colnow[3]); if (changed&8) { glUniform1f(uL,(float)litnow); glUniform1f(uF,fognow?.033f:0); glUniform3f(uS,sunnow[0],sunnow[1],sunnow[2]); } changed=0; }
static void g_on(int k,int v) { switch (k) { case GL_LIGHTING: litnow=v; changed|=8; break; case GL_FOG: fognow=v; changed|=8; break; case GL_TEXTURE_2D: case GL_COLOR_MATERIAL: case GL_NORMALIZE: case GL_LIGHT0: break; default: if (v) glEnable(k); else glDisable(k); } }
static void g_array(int k,int v) { GLuint a=k==GL_VERTEX_ARRAY?0:k==GL_COLOR_ARRAY?1:k==GL_TEXTURE_COORD_ARRAY?2:3; if (v) glEnableVertexAttribArray(a); else glDisableVertexAttribArray(a); }
static void g_load(const float* m) { for (int i=0;i<16;i++) mats[whichm][i]=m[i]; changed|=whichm?1:2; }
static void g_one(void) { float m[16]; for (int i=0;i<16;i++) m[i]=i%5==0; g_load(m); }
static void g_frustum(float l,float r,float b,float t,float n,float f) { float m[16]={2*n/(r-l),0,0,0, 0,2*n/(t-b),0,0, (r+l)/(r-l),(t+b)/(t-b),-(f+n)/(f-n),-1, 0,0,-2*f*n/(f-n),0}; g_load(m); }
static void g_ortho(float l,float r,float b,float t,float n,float f) { float m[16]={2/(r-l),0,0,0, 0,2/(t-b),0,0, 0,0,-2/(f-n),0, -(r+l)/(r-l),-(t+b)/(t-b),-(f+n)/(f-n),1}; g_load(m); }
static void g_sun(const float* d) { const float* m=mats[0]; for (int r=0;r<3;r++) sunnow[r]=m[r]*d[0]+m[4+r]*d[1]+m[8+r]*d[2]; changed|=8; }
static void g_colour(int r,int g,int b,int a) { colnow[0]=r/255.f; colnow[1]=g/255.f; colnow[2]=b/255.f; colnow[3]=a/255.f; changed|=4; }
#define glEnable_ glEnable
#define glLoadMatrixf g_load
#define glLoadIdentity g_one
#define glFrustumf g_frustum
#define glOrthof g_ortho
#define glMatrixMode(m) (whichm=(m)==GL_PROJECTION)
#define glLightfv(a,b,d) g_sun(d)
#define glColor4ub g_colour
#define glEnableClientState(k) g_array(k,1)
#define glDisableClientState(k) g_array(k,0)
#define glVertexPointer(n,t,s,p) glVertexAttribPointer(0,n,t,0,s,p)
#define glColorPointer(n,t,s,p) glVertexAttribPointer(1,n,t,1,s,p)
#define glTexCoordPointer(n,t,s,p) glVertexAttribPointer(2,n,t,0,s,p)
#define glNormalPointer(t,s,p) glVertexAttribPointer(3,3,t,1,s,p)
