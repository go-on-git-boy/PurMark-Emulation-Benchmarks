/* bench.h : what the shared game and the drawing part of each console know of each other */
#ifndef BENCH_H
#define BENCH_H
#include <stdint.h>
#include <stddef.h>
typedef uint8_t u8_; typedef uint16_t u16_; typedef uint32_t u32_; typedef uint64_t u64_;

/* D: how much is in the scenes. 1 GameCube and Triforce, 2 Wii, 3 Wii U, 4 Switch */
#ifndef D
#define D 1
#endif
#define PICK(a,b,c,d) (D==1?(a):D==2?(b):D==3?(c):(d))
#define NPLANE PICK(14,18,40,48)
#define NCAR   PICK(12,16,28,32)
#define NMAN   PICK(110,160,560,640)
#define NMECH  PICK(8,12,28,32)
#define NDRONE PICK(28,44,130,150)
#define NSHOT  PICK(64,96,256,320)
#define NPART  PICK(500,800,3200,4000)
#define STEPS  630 /* steps of a scene, 10.5 seconds at 60 a second */

/* ---- sim.c : the moves, whole numbers only, so every console gets the same ---- */
/* places are in 1/256, turns are 0..4095 */
typedef struct { int32_t x,y,z,vx,vy,vz,yaw,roll,phase,kind,hp,aim; } Thing;
typedef struct { int32_t x,y,z,vx,vy,vz,age,life,kind; } Part;
extern Thing things[]; extern int nthings, nmechs;
extern Part shots[NSHOT], parts[NPART];
extern int32_t cam_t; /* step inside the scene */
extern uint32_t check; /* SAME RUN CHECK */
extern int hit_now; /* something was hit in this step, for the sound */
int32_t isin(int32_t a); /* 4096 = 1 */
static inline int32_t icos(int32_t a) { return isin(a+1024); }
uint32_t ihash(int32_t x,int32_t y);
int32_t land(int32_t x,int32_t z); /* height of the island, in and out in 1/256 */
int32_t canyon(int32_t x,int32_t z);
void road(int32_t a,int32_t* x,int32_t* z,int32_t* yaw); /* a: 0..65535 once around */
void sim_start(int scene); void sim_step(int scene);

/* ---- the drawing part ---- */
typedef struct { float x,y,z; int8_t nx,ny,nz; uint8_t bone; float u,v; uint8_t c[4]; } BVtx; /* 28 bytes */
typedef struct { float m[3][4]; } Mtx34;
enum { F_ADD=1, F_ALPHA=2, F_NOLIGHT=4, F_WATER=8, F_CUT=16, F_CAST=32, F_SHINY=64, F_LAND=128, F_NOFOG=256, F_NODEPTH=512, F_CLAMP=1024, F_SHADOWONLY=65536 };
typedef struct { int16_t mesh,tex; int32_t flags; int32_t first,n; /* matrices */ uint8_t tint[4]; } Draw;
typedef struct { float x,y,z,size; uint8_t c[4]; } Spr; /* always turned to the viewer */
typedef struct { float x,y,w,h,u0,v0,u1,v1; uint8_t c[4]; } Quad; /* on a screen of 640 by 480 */
typedef struct {
	Mtx34 view; float eye[3], right[3], up[3], fov_y; float sun[3]; /* towards the sun */
	float suncol[3], sky[3], ground[3], fog[3], fogdens, near_, far_;
	float shx,shy,shz,shsize; /* middle and half width of the place with shadows */
	float glow, time;
} Env;
#define MAXDRAW 6000
#define MAXMTX 24000
#define MAXSPR (NPART+2000)
#define MAXQUAD 1200
extern Env env; extern Draw draws[MAXDRAW]; extern int ndraws; extern Mtx34 mtx[MAXMTX]; extern int nmtx;
extern Spr sprs[MAXSPR]; extern int nsprs; extern Quad quads[MAXQUAD]; extern int nquads;
extern int show3d; /* 0: a page with text only */
int r_tex(int size,const uint32_t* rgba,int flags); /* square, bytes r g b a in memory; F_CUT: has holes; F_CLAMP: letters, no smaller copies */
int r_mesh(const BVtx* v,int nv,const uint16_t* idx,int ni);
void r_picture(void); /* draws everything in the lists and shows it at the next picture change */
extern int tex_font, tex_glow; /* letters and the round glow, used by sprites */

/* ---- the console ---- */
extern const char p_name[]; extern const int p_clock; /* 1: p_usec follows real time even in a slow emulator */
extern const char* const p_info[]; extern const char p_same[]; /* the number a right emulator shows */
void p_init(void); uint32_t p_vblanks(void); uint64_t p_usec(void); void p_text(const char* s); /* p_text: for logs */
void snd_fill(int16_t* lr,int n); /* n pairs at 48000 a second, called from the console's sound part */
void snd_scene(int s); void snd_hit(int kind);
void bench(void);
#endif
