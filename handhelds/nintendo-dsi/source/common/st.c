#include <stdio.h>
#include <stdlib.h>
#define N_SHIP 14
#define N_CAR 14
#define N_MAN 12
#define N_BALL 20
#define N_SPARK 48
#define N_FIRE 7
#define N_BEAM 3
#define FAR0 (22*ONE)
#define FAR1 (24*ONE)
#define FAR2 (20*ONE)
#define HOUSESTEP 2
#define TREES 1000
#define BALLN 5
#define SEEW F(.80)
#define SEEH F(.60)
#define ROUGH (12*ONE)
#define W 320
#define H 240
#define FOCAL 215
#define MAXPOLY 3000
#define RGB16(r,g,b) ((u16)((r)>>3<<11|(g)>>3<<6|(b)>>3<<1))
#include "sim.h"
#include "draw.h"
#include "soft.h"
#include <time.h>
static u16 pic[W*H]; int main(void){ sines(); models(); world(); forest(); ready(); picture=pic; clock_t t=0; for (int s=0;s<4;s++) { begin(s); mostpoly=0; for (int i=0;i<600;i++) { tick(); clock_t a=clock(); if (i%2==0) draw3d(); t+=clock()-a; if (i%200==150) { char n[99]; sprintf(n,"/tmp/o/st-%d%d.ppm",s,i/200); FILE* f=fopen(n,"wb"); fprintf(f,"P6 %d %d 255\n",W,H); for (int k=0;k<W*H;k++) { u16 c=pic[k]; fputc((c>>11)*255/31,f); fputc((c>>6&31)*255/31,f); fputc((c>>1&31)*255/31,f); } fclose(f); } } printf("%d poly %d mat %d uniq %d\n",s,mostpoly,nmat,ufirst[M_COUNT]); } printf("check %08X %.2f ms a picture\n",check,t*1000./CLOCKS_PER_SEC/1200); }
