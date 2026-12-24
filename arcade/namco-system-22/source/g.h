/* what the game and the part for the board know of each other */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
#ifndef HOST
#include "fixed.h" /* the processor has no broken numbers of its own, on the board all of them are 16.16 */
#define RAW(x) ((x).v)
#else
#define RAW(x) ((s32)((x)*65536.f))
#define RAWF(x) ((x)/65536.f)
#endif
#define F(x) ((float)(x))
#define FOCUS 420
#define NEAR F(.3)
enum { NOFOG=8, NODEPTH=16, BOTHSIDES=32, LIT=128 };
#define TEXTURES 11
/* the stage does this */
void stage_state(int id,int how); void stage_clear(u32 c); void stage_fog(u32 c,int from,int to);
void stage_finish(void); void stage_show(void); /* waits until the last picture has had its time */ u32 stage_time(void); /* millionths of a second */ void stage_idle(void); const char* stage_name(void);
void stage_noise(int loud); void stage_quiet(void); void stage_play(void);
void stage_eye(const float* m); /* right, up, forward, place of the eye in the world: the 3D chip does the turning */ void stage_light(int plain); /* 1: everything as bright from all sides */
/* models lie around their middle; m: right, up, forward and place in the world. The maker makes them, the board gets only numbers */
void stage_mesh(int id,const float* m,u32 c,int bright); /* bright: 16 is as it is */ void stage_put(int id,const float* m,int s); /* its own colours; s: which of its pictures */ void stage_order(int first); /* 7 is drawn first, 1 last */
void stage_card(float x,float y,float z,float w,float h,int mirrored,u32 c); /* a picture that faces the eye, as the eye sees it: right, up, forward */ void stage_area(int x,int y,int w,int h,u32 c); void stage_letter(int n,int x,int y,int k,u32 c);
/* tables that the maker works out: 0 sine 16.16, 1 sine 4.12, 2 heights, 3 the way of the road */
const void* stage_table(int n);
/* the game does this */
void game(void);
#ifdef HOST
typedef struct { float x,y,z,s,t; u32 c; } V; typedef struct { float x,y,z,nx,ny,nz,s,t; } P3; /* points of models */
int stage_model(const P3* p,const u16* i,int ni,u32 solid); int stage_land(const V* v,const u16* i,int ni); void host_picture(int id,const u32* p); void host_table(int n,const void* p,int bytes); void stage_tune(const s16* tune,int n,const s16* boom,int m); /* pairs, 22050 a second, and a noise */
#else
extern "C" { void* memset(void* d,int c,__SIZE_TYPE__ n); void* memcpy(void* d,const void* s,__SIZE_TYPE__ n); }
#endif
