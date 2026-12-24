/* gles1.h : the names of OpenGL ES 1.1 that the game uses, by its public description */
typedef unsigned int GLuint; typedef int GLint; typedef float GLfloat; typedef unsigned char GLubyte;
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
void glEnable(int); void glDisable(int); void glEnableClientState(int); void glDisableClientState(int); void glGenTextures(int,GLuint*); void glBindTexture(int,GLuint); void glTexParameteri(int,int,int);
void glTexImage2D(int,int,int,int,int,int,int,int,const void*); void glTexSubImage2D(int,int,int,int,int,int,int,int,const void*); void glCopyTexSubImage2D(int,int,int,int,int,int,int,int); void glTexEnvi(int,int,int);
void glGenBuffers(int,GLuint*); void glBindBuffer(int,GLuint); void glBufferData(int,long,const void*,int); void glVertexPointer(int,int,int,const void*); void glColorPointer(int,int,int,const void*); void glTexCoordPointer(int,int,int,const void*); void glNormalPointer(int,int,const void*);
void glDrawElements(int,int,int,const void*); void glDrawArrays(int,int,int); void glLoadMatrixf(const float*); void glLoadIdentity(void); void glMatrixMode(int); void glFrustumf(float,float,float,float,float,float); void glOrthof(float,float,float,float,float,float);
void glDepthMask(GLubyte); void glDepthFunc(int); void glBlendFunc(int,int); void glShadeModel(int); void glLightfv(int,int,const float*); void glLightModelfv(int,const float*); void glFogf(int,float); void glFogfv(int,const float*); void glColor4ub(GLubyte,GLubyte,GLubyte,GLubyte);
void glViewport(int,int,int,int); void glClear(int); void glClearColor(float,float,float,float); int glGetError(void);
void glGenFramebuffersOES(int,GLuint*); void glBindFramebufferOES(int,GLuint); void glGenRenderbuffersOES(int,GLuint*); void glBindRenderbufferOES(int,GLuint); void glRenderbufferStorageOES(int,int,int,int); void glFramebufferRenderbufferOES(int,int,int,GLuint);
