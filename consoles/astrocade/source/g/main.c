/* PurMark Emulation Benchmarks, Bally Astrocade: the show. hot.s has the interrupts and the player */
typedef unsigned char u8; typedef unsigned int u16;
extern volatile u16 tick; extern const u8 *strm; extern const u8 *volatile pal; extern u16 ck[2]; extern volatile u8 bank; extern volatile u8 quiet;
void play(void); void sums(void); void clear(void);
#include "tables.h"
static u16 fps[4]; static u8 low[4];
static u16 now(void){ u16 a,b; do { a=tick; b=tick; } while(a!=b); return a; }
static void until(u16 t){ while(now()<t); }
static void at(u8 k){ bank=START[k][0]; strm=(const u8*)(START[k][1]|(u16)START[k][2]<<8); }
static u8 ink;
static void digit(u8 row,u8 col,u8 v){ const u8 *f=FONT[v]; volatile u8 *d=(volatile u8*)0x4000+(u16)row*40+col; u8 k; for(k=7;k;k--){ d[0]=*f++*ink; d[1]=*f++*ink; d+=40; } }
static void number(u8 row,u8 col,u16 v,u8 dot){ u8 n=0; do { digit(row,col,v%10); v/=10; col-=2; if(dot&&!n){ digit(row,col,16); col-=2; } n++; } while(v||(dot&&n<2)); }
static void scene(u8 k){
    u16 S=240+(u16)k*630+30, start, last, t; u16 p, due=S; u8 n=0, worst=255;
    pal=BLACK; until(now()+2); clear(); at(k+1); play(); sums();
    until(S-1); pal=PALS[k+1]; until(S);
    start=last=now(); 
    for(p=1;p<PICS;p++){
        play(); sums(); due+=STEP; until(due);
        if(++n==60/STEP){ n=0; t=now(); { u8 f=(u8)((3600+((t-last)>>1))/(t-last)*(60/STEP)/60); if(f<worst) worst=f; } last=t; }
    }
    until(S+600); t=now()-start; 
    fps[k]=(u16)(((unsigned long)PICS*600+(t>>1))/t); low[k]=worst;
}
void main(void){
    u8 k; ink=1; at(0); play(); tick=0; quiet=0; pal=PALS[0];
    until(240);
    for(k=0;k<4;k++){ scene(k); until(240+(u16)(k+1)*630); }
    pal=BLACK; until(now()+2); clear(); at(5); play();
    for(k=0;k<4;k++){ number(ROWS[k],24,fps[k],1); number(ROWS[k],33,low[k],0); }
    ink=3; { u8 *c=(u8*)ck+3; for(k=0;k<8;k+=2,c--){ digit(ROWS[4],23+k*2,*c>>4); digit(ROWS[4],25+k*2,*c&15); } }
    at(ck[1]==(u16)(EXPECT>>16)&&ck[0]==(u16)(EXPECT&0xFFFF)?6:7); play();
    pal=PALS[5]; for(;;);
}
