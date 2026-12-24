/* scene2.c: CROWD, three floors of walkers */
#pragma codeseg B2
#pragma constseg B2
#include "game.h"
#include "tables-2.h"
static void begin(void); static void stepf(void);
void jumps2(void) __naked { __asm
    jp _begin
    jp _stepf
__endasm; }
#include "logic-2.h"
static const u8* const PICS[]={P_man0,P_man1,P_fan};
enum{MAN0,MAN1,FAN};
static const u8 LCROWD[]={K(4,0),K(12,4),62, K(3,1),K(20,4),106, K(2,1),K(29,4),150, K(5,1),K(9,4),180};
static void things(void){
    u8 i; for(i=0;i<CN;i++){ if(h[i]==14&&!(i&3)) bang=5; put(i,vy[i]&8?MAN0:MAN1,x[i],((i%3)*22)+20-HOPT[h[i]]); }
}
static void begin(void){
    u8 l; pics=PICS; cols(K(8,5),K(0,6)); crowd_start(); bar(28,2,0xAA); bar(50,2,0xAA); bar(72,2,0xAA); for(l=0;l<152;l+=8) at(FAN,l+(l&8?4:0),80+(l&8?0:2));
    text(0,1,T_2,3); things(); show(LCROWD);
}
static void stepf(void){ crowd_step(); things(); }
