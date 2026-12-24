/* scene3.c: BATTLE, a walk through a maze */
#pragma codeseg B3
#pragma constseg B3
#include "game.h"
#include "tables-3.h"
static void begin(void); static void stepf(void);
void jumps3(void) __naked { __asm
    jp _begin
    jp _stepf
__endasm; }
#include "logic-3.h"
static const u8 LBAT[]={K(0,0),K(0,5),20, K(1,1),K(30,5),60,K(1,2),K(30,5),100, K(11,1),K(30,5),130, K(11,2),K(30,5),180};
#define rx_ oy
#define rh_ op
static void robot(u8 i){
    const u8 *p; u8 v=seen(i),hr,w,c,k,t; rh_[i]=0; if(v==255) return;
    t=dp>100?200:dp<<1; t=TALL[t]; hr=t-(t>>3); if(hr<5) return;
    v+=(v>>1)+(v>>4); p=hr>=13?P_rob0:hr>=7?P_rob1:P_rob2; w=p[0]; zh=p[1]; p+=2; 
    c=right?80+v:80-v; c=(c>>2)-(w>>1); if(c>40-w) return;
    rx_[i]=c; rh_[i]=hr; zw=hr; zn=w;
    for(k=0;k<w;k++,c++) if(t>=hh[c]){ z1=SCR+(u16)(50+t-(t>>3)-hr+1)*40+c; z2=p+k; rcol(); }
}
static void battle_draw(void){
    u8 i,k,c,a,b,nh,np,o; const u8 *px,*py;
    for(i=1;i<=NR;i++) if(rh_[i]){ c=rx_[i]; for(k=0;k<4&&c+k<40;k++) seg(c+k,50,51+rh_[i]); }
    a=(yaw&7); px=dirx+(u16)a*NRAY; py=diry+(u16)a*NRAY; b=yaw>>3;
    sdx=((u16)ph[0]<<8)|pl[0]; sdy=(((u16)qh[0]<<8)|ql[0])<<4;
    for(c=0;c<NRAY;c++,px++,py++){
        switch(b){ case 0: zx=*px; zy=*py; break; case 1: zx=-*py; zy=*px; break; case 2: zx=-*px; zy=-*py; break; default: zx=*py; zy=-*px; }
        ray(); np=rt!=1?3:zn; nh=TALL[rd]; o=hh[c]; 
        if(np!=pt[c]){ hh[c]=nh; pt[c]=np; if(o<nh) o=nh; seg(c,50-o,50+o); }
        else if(nh>o){ hh[c]=nh; seg(c,50-nh,50-o); seg(c,50+o,50+nh); }
        else if(nh<o){ hh[c]=nh; seg(c,50-o,50-nh); seg(c,50+nh,50+o); }
    }
    for(i=NR;i;i--) robot(i);
}
static void begin(void){ u8 l; cols(K(28,3),K(0,7)); battle_start(); for(l=0;l<NRAY;l++){ hh[l]=0; pt[l]=1; } for(l=0;l<=NR;l++) rh_[l]=0; text(0,1,T_3,3); battle_draw(); show(LBAT); }
static void stepf(void){ battle_step(); battle_draw(); }
