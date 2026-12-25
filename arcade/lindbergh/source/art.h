/* art.h : textures and models, all made by formula when the game starts */
#ifndef ART_H
#define ART_H
#include "bench.h"
#include <math.h>
enum { T_WHITE, T_GRASS, T_ROCK, T_SAND, T_ROAD, T_WALL, T_WALL2, T_WALL3, T_METAL, T_CLOTH, T_LEAF, T_BARK, T_PLAZA, T_WATER, T_CLOUD, T_PANEL, T_WINDOW, T_SHINE, NTEX };
extern int tex[NTEX];
typedef struct { BVtx* v; uint16_t* i; int nv,ni,mv,mi; uint8_t col[4]; int bone; float us; } Build;
void b_new(Build* b,int mv,int mi); int b_end(Build* b); /* gives the mesh */
void b_col(Build* b,float r,float g,float bl);
void b_box(Build* b,float x0,float y0,float z0,float x1,float y1,float z1);
void b_wedge(Build* b,float x0,float y0,float z0,float x1,float y1,float z1,float tx,float tz); /* a box with a smaller top */
void b_tube(Build* b,const float* a,const float* c,float ra,float rc,int n,int cap);
void b_ball(Build* b,float x,float y,float z,float rx,float ry,float rz,int n,int m);
void b_quad(Build* b,const float p[4][3],const float* n,float us,float vs);
float frand(uint32_t* s);
void art_letters(void); void art_textures(void);
typedef struct { int mesh; float x,y,z,r; int tex,flags; } Block; /* a part of the scenery that stands still */
#define MAXBLOCK 1400
extern Block blocks[4][MAXBLOCK]; extern int nblocks[4];
extern int m_plane[3],m_car[4],m_wheel,m_man[8],m_mech[2],m_drone[2],m_sky[4],m_water,m_lamp,m_prop;
void art_models(void);
#endif
