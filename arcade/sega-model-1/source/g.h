/* what the game and the part for the board know of each other */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
typedef struct { float x,y,z,s,t; u32 c; } V; /* as the eye sees it: right, up, forward. Colour: red lowest, then green, blue, how solid */
#define FOCUS 420.f
#define NEAR .3f
enum { SOLID=0, HOLES=1, GLASS=2, GLOW=4, NOFOG=8, NODEPTH=16, BOTHSIDES=32, NOWRITE=64, LIT=128 };
#define TEXTURES 12
/* the stage does this */
void stage_state(int id,int how); void stage_clear(u32 c); void stage_fog(u32 c,float from,float to);
void stage_finish(void); void stage_show(void); /* waits until the last picture has had its time */ u32 stage_time(void); /* millionths of a second */ void stage_idle(void); const char* stage_name(void);
void stage_tune(const s16* tune,int n,const s16* boom,int m); /* pairs, 22050 a second, and a noise */ void stage_noise(int loud); void stage_quiet(void);
typedef struct { float x,y,z,nx,ny,nz,s,t; } P3; /* a point of a model */
int stage_model(const P3* p,const u16* i,int ni,u32 solid); void stage_mesh(int id,const float* m,u32 c); /* right, up, forward, place as the eye sees them */ void stage_light(float x,float y,float z,float soft);
/* models with their own colours, made by the maker: the chip gets only the place. They lie around their middle */
int stage_land(const V* v,const u16* i,int ni); void stage_put(int id,const float* m); void stage_card(float x,float y,float z,float w,float h,u32 c); /* a round spot that faces the eye */ void stage_order(int n); /* what follows another number is drawn over all before */
/* letters and areas in points of the screen, 496 by 384, they stay until stage_wipe */
void stage_text(int x,int y,const char* t,int c); void stage_area(int x,int y,int w,int h,int c); void stage_wipe(void);
enum { WHITE=1,YELLOW=3,BLUE=5,GREY=7,GREEN=9,RED=11,PANEL=13,DIM=14 };
/* the game does this */
void game(void);
#ifndef HOST
void* memset(void* d,int c,unsigned n); void* memcpy(void* d,const void* s,unsigned n);
#endif
#ifdef HOST
void host_picture(int id,const u32* p); void host_join(void);
#endif
