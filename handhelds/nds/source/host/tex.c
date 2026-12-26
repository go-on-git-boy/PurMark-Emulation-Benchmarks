/* tex.c DIR : the pictures of the Dreamcast version, painted by its own code (art.h), written as plain red, green, blue, cover */
#include <stdio.h>
#include <string.h>
#include <math.h>
typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef unsigned char u8;
#include "font.h"
#define APART
static u8 vram[0x800000]; static u32 dummyq[64];
#define VR ((char*)vram)
#define PREF(q) (void)(q)
static float fsin(float x) { return sinf((x-floorf(x))*6.2831853f); } static float fcos(float x) { return fsin(x+.25f); } static float fabsf_(float x) { return fabsf(x); } static float fsqrt_(float x) { return sqrtf(x); }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
enum { EYE,PINK,TOOTH,DARK,MOUTH,LIP,TONGUE,GOLD,STRING,FLESH,WINE,NECK,METAL,BLACK,GUM,BONE,WOOD,VELVET,NIGHT,BILE,BRUISE,WHITE,RED,SKIN,WOUND,WOUNDG,COLORS,FUR=64 };
#include "tables.h"
#include "colormap.h"
#include "art.h"
static void out(const char* d,const char* n,u32 t,int w,int h,int kind) { char f[300]; sprintf(f,"%s/%s.rgba",d,n); FILE* o=fopen(f,"wb"); for (int y=0;y<h;y++) for (int x=0;x<w;x++) { u16 v=*(u16*)(vram+t+twid(x,y)*2); u8 c[4]; if (kind==0) { c[0]=(v>>11)*255/31; c[1]=(v>>5&63)*255/63; c[2]=(v&31)*255/31; c[3]=255; } else { c[0]=(v>>8&15)*17; c[1]=(v>>4&15)*17; c[2]=(v&15)*17; c[3]=(v>>12)*17; } fwrite(c,1,4,o); } fclose(o); }
int main(int c,char** v) { textures(); char n[20]; for (int i=0;i<4;i++) { sprintf(n,"sky%d",i); out(v[1],n,TX_SKY(i),256,256,0); } for (int i=0;i<8;i++) { sprintf(n,"skin%d",i); out(v[1],n,TX_SKIN(i),256,256,0); }
	out(v[1],"wall",TX_WALL,256,256,0); out(v[1],"amp",TX_AMP,256,256,0); out(v[1],"tongue",TX_TONGUE,256,256,0); out(v[1],"floor",TX_FLOOR,256,256,0); out(v[1],"map",TX_MAP,256,256,0); out(v[1],"glow",TX_GLOW,128,128,1); out(v[1],"lid",TX_LID,128,128,1); out(v[1],"little",TX_LITTLE,128,128,1); out(v[1],"smoke",TX_SMOKE,128,128,1); return 0; }
