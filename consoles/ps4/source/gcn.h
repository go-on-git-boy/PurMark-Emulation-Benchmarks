/* gcn.h : what the picture chip's programs need from the chip itself */
typedef unsigned U32; typedef float f2 __attribute__((ext_vector_type(2))); typedef float f3 __attribute__((ext_vector_type(3))); typedef float f4 __attribute__((ext_vector_type(4))); typedef U32 u4 __attribute__((ext_vector_type(4))); typedef U32 u8_ __attribute__((ext_vector_type(8)));
#define CP const __constant
#define FN __attribute__((always_inline))
extern f4 g_sample(u8_ t,u4 s,float u,float v); extern f4 g_samplel(u8_ t,u4 s,float u,float v,float l); extern float g_shade(u8_ t,u4 s,float z,float u,float v); extern f4 g_load(u8_ t,U32 x,U32 y);
extern void g_store(u8_ t,U32 x,U32 y,f4 c); extern u4 g_vertex(u4 b,U32 i); extern f4 g_const(u4 b,U32 at); extern void g_exp(U32 to,f4 v,U32 done); extern void g_out(f4 c); extern void g_kill(bool keep);
extern float g_sqrt(float); extern float g_exp2(float); extern float g_log2(float); extern float g_floor(float); extern float g_fract(float); extern float g_min(float,float); extern float g_max(float,float); extern float g_sin(float); extern float g_abs(float); extern float g_rsq(float);
