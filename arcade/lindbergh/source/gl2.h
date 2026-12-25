/* gl2.h : the functions of OpenGL 2.0 and EXT_framebuffer_object, fetched at the start as every Linux program of that time did */
#include <GL/gl.h>
#include <GL/glext.h>
#define FUNCS(F) F(ACTIVETEXTURE,ActiveTexture) F(ATTACHSHADER,AttachShader) F(BINDATTRIBLOCATION,BindAttribLocation) F(BINDBUFFER,BindBuffer) F(BUFFERDATA,BufferData) F(BUFFERSUBDATA,BufferSubData) F(COMPILESHADER,CompileShader) F(CREATEPROGRAM,CreateProgram) F(CREATESHADER,CreateShader) \
	F(DISABLEVERTEXATTRIBARRAY,DisableVertexAttribArray) F(ENABLEVERTEXATTRIBARRAY,EnableVertexAttribArray) F(DRAWBUFFERS,DrawBuffers) F(GENBUFFERS,GenBuffers) F(GETPROGRAMIV,GetProgramiv) F(GETSHADERINFOLOG,GetShaderInfoLog) F(GETSHADERIV,GetShaderiv) F(GETUNIFORMLOCATION,GetUniformLocation) F(LINKPROGRAM,LinkProgram) F(SHADERSOURCE,ShaderSource) \
	F(UNIFORM1F,Uniform1f) F(UNIFORM1I,Uniform1i) F(UNIFORM3F,Uniform3f) F(UNIFORM3FV,Uniform3fv) F(UNIFORM4F,Uniform4f) F(UNIFORM4FV,Uniform4fv) F(UNIFORMMATRIX4FV,UniformMatrix4fv) F(USEPROGRAM,UseProgram) F(VERTEXATTRIBPOINTER,VertexAttribPointer) \
	F(BINDFRAMEBUFFEREXT,BindFramebufferEXT) F(CHECKFRAMEBUFFERSTATUSEXT,CheckFramebufferStatusEXT) F(FRAMEBUFFERTEXTURE2DEXT,FramebufferTexture2DEXT) F(GENFRAMEBUFFERSEXT,GenFramebuffersEXT) F(GENERATEMIPMAPEXT,GenerateMipmapEXT)
#define F(t,n) extern PFNGL##t##PROC g_##n;
FUNCS(F)
#undef F
#define glActiveTexture g_ActiveTexture
#define glAttachShader g_AttachShader
#define glBindAttribLocation g_BindAttribLocation
#define glBindBuffer g_BindBuffer
#define glBufferData g_BufferData
#define glBufferSubData g_BufferSubData
#define glCompileShader g_CompileShader
#define glCreateProgram g_CreateProgram
#define glCreateShader g_CreateShader
#define glDisableVertexAttribArray g_DisableVertexAttribArray
#define glEnableVertexAttribArray g_EnableVertexAttribArray
#define glDrawBuffers g_DrawBuffers
#define glGenBuffers g_GenBuffers
#define glGetProgramiv g_GetProgramiv
#define glGetShaderInfoLog g_GetShaderInfoLog
#define glGetShaderiv g_GetShaderiv
#define glGetUniformLocation g_GetUniformLocation
#define glLinkProgram g_LinkProgram
#define glShaderSource g_ShaderSource
#define glUniform1f g_Uniform1f
#define glUniform1i g_Uniform1i
#define glUniform3f g_Uniform3f
#define glUniform3fv g_Uniform3fv
#define glUniform4f g_Uniform4f
#define glUniform4fv g_Uniform4fv
#define glUniformMatrix4fv g_UniformMatrix4fv
#define glUseProgram g_UseProgram
#define glVertexAttribPointer g_VertexAttribPointer
#define glBindFramebuffer g_BindFramebufferEXT
#define glCheckFramebufferStatus g_CheckFramebufferStatusEXT
#define glFramebufferTexture2D g_FramebufferTexture2DEXT
#define glGenFramebuffers g_GenFramebuffersEXT
#define glGenerateMipmap g_GenerateMipmapEXT
