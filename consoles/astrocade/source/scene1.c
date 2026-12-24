/* scene1.c: RACE, a winding road */
#pragma codeseg B1
#pragma constseg B1
#include "game.h"
#include "tables-1.h"
static void begin(void); static void stepf(void);
void jumps1(void) __naked { __asm
    jp _begin
    jp _stepf
__endasm; }
#include "logic-1.h"
static const u8* const PICS[]={P_car0,P_car1,P_car2,P_car3,P_me,P_tree0,P_tree1,P_tree2,P_cloud};
enum{CAR0,CAR1,CAR2,CAR3,ME,TREE0,TREE1,TREE2,CLOUD};
static const u8 LRACE[]={K(2,2),K(0,5),K(8,3),K(9,4),K(10,5),K(17,3),K(18,4),K(0,2),K(0,3)};
static const u8 PX[4]={0x40,0x10,4,1};
static void edge(u8 *r,u8 a,u8 b){ /* the points from a to b change between grass and road */
    u8 t; if(a>b){ t=a; a=b; b=t; } while(a!=b){ if(a<160) r[a>>2]^=PX[a&3]; a++; }
}
static void road(void){
    u8 l,c,o,w; u16 f,s,dd; u8 *r=SCR+50*40; static u8 last; if(step&&bend==last) return; last=bend;
    /* cen: middle of the road in every line, a curve that starts straight in front of us */
    
    if(bend<128) { dd=(u16)(128-bend)*4; } else dd=(u16)(bend-128)*4;
    s=0; f=0; r+=39*40;
    for(l=39;l!=255;l--){
        c=f>>8; c=bend<128?80-c:80+c; w=RWL[l]; o=cen[l]; cen[l]=c;
        if(o!=c){ edge(r,o-w,c-w); edge(r,o+w,c+w); }
        f+=s; s+=dd>>3; r-=40;
    }
}
static u8 rowx(u8 l,u8 v){ /* side v (128: middle) of the road at line l */
    u8 m=v>=128,w=m?v-128:128-v; w=((u16)w*RWL[l])>>6; return m?cen[l]+w:cen[l]-w;
}
static void things(void){
    u8 i,a,b,p,l;
    road();
        for(i=0;i<NC;i++){ if(h[i]==12) bang=7; l=y[i]>>2; a=63-l; b=RY[a]; p=b>26?CAR0:b>14?CAR1:b>5?CAR2:CAR3; a=rowx(b,x[i]); l=PICS[p][0]<<1; 
            zy=50+b-PICS[p][1]; if(a<l) a=l; a-=l; l=160-(l<<1); if(a>l) a=l; put(i,p,a,zy); }
        for(i=0;i<8;i++){ l=(u8)((i<<5)-pos-(i&1?7:0)); a=63-(l>>2); b=RY[a]; p=b>22?TREE0:b>9?TREE1:TREE2; l=PICS[p][0]<<1; a=RWL[b]+(RWL[b]>>1)+l;
            zy=50+b-PICS[p][1]+1;
            if(i&1) a+=cen[b]; else { if(cen[b]<a){ put(8+i,255,0,0); continue; } a=cen[b]-a; }
            if(a>=160-l||a<l) p=255; put(8+i,p,a-l,zy); }
        
}
static void begin(void){
    u8 l,i; u8 *r; pics=PICS; cols(K(9,5),K(15,6)); race_start();
    r=SCR+50*40; for(l=0;l<40;l++,r+=40){ cen[l]=80; edge(r,80-RWL[l],80+RWL[l]); }
    for(l=0;l<160;l++){ i=HILL[l]; for(;i;i--) SCR[(u16)(50-i)*40+(l>>2)]|=PX[l&3]*3; }
    at(CLOUD,20,14); at(CLOUD,108,20); at(ME,72,79); text(0,1,T_1,3); land(LRACE);
}
static void stepf(void){ land(LRACE); race_step(); things(); }
