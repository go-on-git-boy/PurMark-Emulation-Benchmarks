/* scene0.c: FLIGHT, things over a striped land */
#pragma codeseg B0
#pragma constseg B0
#include "game.h"
#include "tables-0.h"
static void begin(void); static void stepf(void);
void jumps0(void) __naked { __asm
    jp _begin
    jp _stepf
__endasm; }
#include "logic-0.h"
static const u8* const PICS[]={P_ufo,P_foe,P_hit,P_cloud,P_ship};
enum{UFO,FOE,HIT,CLOUD,SHIP};
static const u8 LFLY[]={K(30,1),K(26,6),K(30,2),K(29,3),K(28,5),K(18,3),K(19,4),K(26,6),K(26,6)};
static void things(void){
    u8 i,a;
    for(i=0;i<FN;i++){ if(h[i]==6) bang=7; put(i,h[i]?HIT:i%3==2?FOE:UFO,x[i],y[i]+10); }
    a=step>>2; a&=31; if(a&16) a=31-a; put(18,SHIP,64+a,76); put(19,CLOUD,(u8)(step>>1)&127,12); put(20,CLOUD,127-((step>>2)&127),30);
}
static void begin(void){ pics=PICS; cols(K(8,5),K(0,7)); fly_start(); text(0,1,T_0,3); things(); land(LFLY); }
static void stepf(void){ land(LFLY); fly_step(); things(); }
