/* pages.c: title and results */
#pragma codeseg B4
#pragma constseg B4
#include "game.h"
#include "tables-4.h"
static void begin(void); static void stepf(void);
void jumps4(void) __naked { __asm
    jp _begin
    jp _stepf
__endasm; }
static const u8* const PICS[]={P_ufo,P_foe,P_cloud,P_car0,P_man0,P_man1,P_ship};
enum{UFO,FOE,CLOUD,CAR0,MAN0,MAN1,SHIP};
static const u8 LPAGE[]={K(0,0),K(0,6),180};
static const u8* const NAMES[4]={T_0,T_1,T_2,T_3};
static void begin(void){
    pics=PICS; if(scene==4) return;
    show(LPAGE); cols(K(14,5),K(0,7)); at(UFO,24,4); at(FOE,120,4); at(CLOUD,68,3); mid(18,T_NAME,3); mid(30,T_BENCH,2); mid(48,T_A,1); mid(60,T_B,1); at(CAR0,20,78); at(MAN0,60,79); at(MAN1,92,79); at(SHIP,124,76);
}
static void stepf(void){ /* the results */
    u8 i,b=1,ok; show(LPAGE); cols(K(14,5),K(0,7)); mid(b,T_RES,2);
    for(i=0;i<4;i++){ b+=11; text(0,b,NAMES[i],1); if(fi[i]>9) num(18,b,fi[i]/10,3); num(20,b,fi[i]%10,3);
        SCR[(u16)(b+6)*40+22]=0x3C; SCR[(u16)(b+5)*40+22]=0x3C; num(24,b,fd[i],3); text(28,b,T_FPS,1); }
    b+=11; num(0,b,c0>>4,3); num(2,b,c0&15,3); num(4,b,c1>>4,3); num(6,b,c1&15,3); num(8,b,c2>>4,3); num(10,b,c2&15,3); num(12,b,c3>>4,3); num(14,b,c3&15,3);
    ok=c0==E0&&c1==E1&&c2==E2&&c3==E3; text(20,b,ok?T_OK:T_NO,2);
    b+=11; mid(b,T_FULL,1); b+=11; mid(b,T_42,3);
}
