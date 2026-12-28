/* game.c : PurMark for the PocketStation. Every picture is put together here from the small figures of art.py, at the
   places the Dreamcast version has them (tables in gen.h). With -DHOST the same code runs on the computer that builds
   the game, which is how the check number is known before the console has made it. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef unsigned int u32;
typedef struct { u8 w,h; u16 at; } Spr;
#include "gen.h"

static u32 scr[32];            /* bit 31 is the point at the left */
static u32 check;              /* nothing here may start with a value: the console loads none */

/* ---------------------------------------------------------------- drawing */
static u32 shift(u32 v,int x){ return x>=32||x<=-32?0:x>=0?v>>x:v<<-x; }
static void blit(int id,int x,int y){
    const Spr*s=&SPRITES[id]; const u32*d=BITS+s->at;
    for(int r=0;r<s->h;r++,y++,d+=2) if(y>=0&&y<32) scr[y]=(scr[y]&~shift(d[0],x))|shift(d[1],x);
}
static void mid(int id,int x,int y){ blit(id,x-SPRITES[id].w/2,y-SPRITES[id].h/2); }
static void dot(int x,int y,int v){ if(x>=0&&x<32&&y>=0&&y<32){ u32 b=0x80000000u>>x; scr[y]=v?scr[y]|b:scr[y]&~b; } }
static void rect(int x0,int y0,int x1,int y1,int v){ for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++) dot(x,y,v); }
static int absi(int v){ return v<0?-v:v; }
static void line(int x0,int y0,int x1,int y1,int v,int gap){
    int dx=absi(x1-x0),dy=-absi(y1-y0),sx=x0<x1?1:-1,sy=y0<y1?1:-1,e=dx+dy,n=0;
    for(;;){ if(!gap||(n+gap)%3) dot(x0,y0,v); n++; if(x0==x1&&y0==y1) break; int t=2*e; if(t>=dy){e+=dy;x0+=sx;} if(t<=dx){e+=dx;y0+=sy;} }
}
static void letter(int c,int x,int y){ for(int r=0;r<5;r++) for(int i=0;i<3;i++) if(FONT[c*5+r]>>(2-i)&1) dot(x+i,y+r,1); }
static void text(const u8*t,int x,int y){ for(;*t!=255;t++,x+=4) letter(*t,x,y); }
static void number(int v,int x,int y){ letter(DIGIT0+v/10%10,x,y); letter(DIGIT0+v%10,x+4,y); }
/* how far the scene is, at the top right, as on the Dreamcast */
static void bar(int n){ int w=1+n*8/SCENE_PICS; rect(22,0,31,3,0); for(int x=23;x<31;x++) dot(x,x<23+w?1:2,1); if(w>0) for(int x=23;x<23+w&&x<31;x++) dot(x,2,1); }

/* ---------------------------------------------------------------- title: the name, and a cat that is measured */
static void title(int n){
    int beat=n>>3, sway=(n/32)&1;
    blit(S_logo,1,2); blit(S_logoears,13,0);
    blit(n>=74&&n<80?S_catshut:S_cat,6+sway,8);
    for(int x=1;x<18;x++) if(!((x+beat)&1)) dot(6+sway+x,11,1);      /* the marks on the tape move round */
    int w=beat&1;                                                    /* whiskers, the low one on the right is the thick one */
    for(int k=0;k<3;k++){ int y=13+2*k; line(0,y+(k-1)*(1+w),5+sway,y,1,0); line(31,y+(k-1)*(1+w),26+sway,y,1,0); }
    line(25+sway,16,31,19-w,1,0);
    text(T_POCKET,4,21); text(T_STATION,2,27);
}

/* ---------------------------------------------------------------- FLIGHT: a chain of cats, each falling upward out of the mouth of the one below */
static const u8 HEADS[4][4]={{S_head0,S_mid0,S_small0,S_tiny},{S_head1,S_mid1,S_small1,S_tiny},{S_head2,S_mid2,S_small2,S_tiny},{S_head3,S_mid3,S_small3,S_tiny}};
static const u8 COAT[6]={0,1,2,3,0,2};
static void neck(int k,int x0,int y0,int x1,int y1){        /* from the mouth below (x0 y0) up to the next cat (x1 y1) */
    int c=COAT[k], len=y0-y1; if(len<=0) return;
    for(int y=y1;y<=y0;y++){
        int x=x0+((x1-x0)*(y0-y)*2+len)/(2*len);
        dot(x-2,y,0); dot(x+2,y,0); dot(x-1,y,1); dot(x+1,y,1);
        dot(x,y,c==3||(c==0&&!(y&1))||(c==1&&(y%3)==0));
    }
}
static void flight(int n){
    int beat=(n>>3)&1, pan=f_pan[n];
    for(int k=0;k<3;k++) dot((k*11+4+64-(n>>4)%32)&31,(k*7+2+(n>>5))%17,1);          /* motes */
    line(1+pan,0,3+pan,17,1,1);                                                        /* a string in the sky */
    blit(S_hill,-1,19); blit(S_hill,23,19);
    int ex=f_ex[n], ey=f_ey[n];
    line(ex-3,0,ex-3,ey-5,1,1); line(ex+3,0,ex+3,ey-5,1,1);
    mid((n%72)>=69?S_eyeshut:(n/48)%3==2?S_eyeleft:S_eye,ex,ey);
    const s8*X[6]={f_x0,f_x1,f_x2,f_x3,f_x4,f_x5},*Y[6]={f_y0,f_y1,f_y2,f_y3,f_y4,f_y5},*Z[6]={f_s0,f_s1,f_s2,f_s3,f_s4,f_s5};
    for(int k=0;k<6;k++){
        int x=X[k][n], y=Y[k][n], sz=Z[k][n]; if(y<-6) break;
        mid(HEADS[COAT[k]][sz],x,y);
        if(k<5){ int h=SPRITES[HEADS[COAT[k+1]][Z[k+1][n]]].h; neck(k+1,x,y-SPRITES[HEADS[COAT[k]][sz]].h/2+(sz<3?2:0),X[k+1][n],Y[k+1][n]+h-h/2-1); }
    }
    /* the land of loudspeakers */
    rect(0,31,31,31,1);
    mid(beat?S_box71:S_box70,2,28); mid(beat?S_box50:S_box51,8,29);
    mid(beat?S_box51:S_box50,23,29); mid(beat?S_box70:S_box71,29,28);
    bar(n);
}

/* ---------------------------------------------------------------- RACE: a road of tongue between teeth, cars driven by smaller cars, a finish line that walks backwards */
static const u8 CARS[5]={S_car3,S_car5,S_car7,S_car9,S_car11};
static const u8 DRV[5]={0,0,S_drv3,S_drv5,S_drv7};
static const u8 TOOTH[4]={S_tooth0,S_tooth1,S_tooth2,S_tooth3};
static void race(int n){
    int fx=r_fx[n], top=15;
    /* the road's two edges */
    int lx=fx-5, rx=fx+5;
    for(int y=top;y<32;y++){
        int d=y-top, a=lx-d*(lx+2)/16, b=rx+d*(30-rx)/16;
        dot(a,y,1); dot(b,y,1);
        if(d>2&&((y-n/2)&3)==0) for(int x=a+2+((y*5)&3);x<b-1;x+=7) dot(x,y,1);      /* the tongue comes towards us */
    }
    /* teeth on both sides, nearer and larger */
    for(int t=0;t<4;t++){
        int ph=t*16+(n%16), y=top+1+ph*ph*16/(64*64), sz=ph<18?0:ph<34?1:ph<50?2:3, d=y-top;
        int a=lx-d*(lx+2)/16, b=rx+d*(30-rx)/16, w=SPRITES[TOOTH[sz]].w, h=SPRITES[TOOTH[sz]].h;
        blit(TOOTH[sz],a-w,y-h+2); blit(TOOTH[sz],b+1,y-h+2);
    }
    /* the finish: a chequered banner on two legs that walk */
    int fy=r_fy[n], lift=(n>>3)&1;
    for(int side=0;side<2;side++){ int x=fx+(side?6:-6); rect(x-1,fy,x+1,top,0); line(x,fy+1,x,top-(side==lift),1,0); dot(x+(side?1:-1),top-(side==lift),1); }
    rect(fx-7,fy-3,fx+7,fy+1,0);
    for(int x=-6;x<=6;x++) for(int j=0;j<4;j++) dot(fx+x,fy-2+j,!((((x+6)>>1)+(j>>1))&1));
    mid((n%96)>=91?S_screenshut:S_screen,r_ex[n],r_ey[n]);
    /* the cars, the farthest first, each with a smaller one on top that drives it */
    const s8*X[6]={r_x0,r_x1,r_x2,r_x3,r_x4,r_x5},*Y[6]={r_y0,r_y1,r_y2,r_y3,r_y4,r_y5},*Z[6]={r_s0,r_s1,r_s2,r_s3,r_s4,r_s5},*DX[6]={r_dx0,r_dx1,r_dx2,r_dx3,r_dx4,r_dx5};
    for(int i=0;i<6;i++){
        int c=r_order[n*6+i], x=X[c][n], y=Y[c][n], sz=Z[c][n], h=SPRITES[CARS[sz]].h;
        blit(CARS[sz],x-SPRITES[CARS[sz]].w/2,y-h+1);
        if(DRV[sz]){ int w=SPRITES[DRV[sz]].w, hop=((n>>3)+c)%4==0; int ty=y-h+2-SPRITES[DRV[sz]].h+1-hop; if(ty>=12) blit(DRV[sz],x+DX[c][n]-w/2,ty); }
    }
    bar(n);
}

/* ---------------------------------------------------------------- CROWD: a microphone tells the jokes, the comedian is its stand */
static const s8 WAVE[8]={0,0,1,1,1,0,-1,-1};
static const u8 EYES[8][3]={{8,4,0},{22,3,4},{7,15,9},{23,17,14},{9,10,19},{22,8,23},{1,5,27},{28,11,31}};
static void crowd(int n){
    int T=n*1000/32;                                                                 /* thousandths of a second */
    for(int y=3;y<22;y+=4) for(int x=8;x<25;x++) if((x+(y>>2)*3)%8<2) dot(x,y,1);    /* bricks, only hinted */
    for(int y=0;y<24;y++){
        int w=WAVE[(y/2+(n>>3))&7];
        for(int i=0;i<6;i++){ int v=i==5||((i+(i?w:0)+4)%3)!=0; dot(i,y,v); dot(31-i,y,v); }
        dot(6,y,0); dot(25,y,0);
    }
    /* the stage */
    rect(7,22,24,22,1); rect(9,23,22,23,1); rect(9,22,22,22,0); dot(8,22,1); dot(23,22,1);
    int c=c_bx[n], m=c_mx[n], my=c_my[n];
    mid(S_comic,c,18);
    line(c-4,19,c-3,14,1,0); line(c+4,19,c+3,14,1,0);                                   /* the paws that hold it up */
    line(c+4,21,c+6,19,1,0); dot(c+6,18,1);                                             /* tail */
    mid(c_mouth[n]==2?S_mic2:c_mouth[n]==1?S_mic1:S_mic0,m,my);
    /* the laughter walks in */
    int l=c_lx[n];
    if(l<40){ blit((n>>3)&1?S_laugh1:S_laugh0,l-4,11+((n>>3)&1)); }
    /* the audience, seen from behind: they laugh, then they all look at you */
    int laugh=(T>3200&&T<3900)||T>9200, look=T>7900;
    if(look) for(int i=0;i<8;i++) if(T>7900+EYES[i][2]*40&&((n+i*17)%50)>3){ int x=EYES[i][0],y=EYES[i][1]; rect(x-1,y-1,x+3,y+1,0); dot(x,y,1); dot(x+2,y,1); }
    for(int k=0;k<5;k++){ int up=laugh&&((n>>2)+k)%2; blit(S_head_b,k*7-2,23-up); }
    for(int k=0;k<5;k++){ int up=laugh&&((n>>2)+k)%2==0; blit(S_head_b,k*7+1,27-up); if(look&&((n+k*19)%60)>2) blit(S_look,k*7+2,29-up); }
    bar(n);
}

/* ---------------------------------------------------------------- BATTLE: a band plays its own funeral; seven kittens hang on the strings of a giant guitar */
static void battle(int n){
    int sway=b_sway[n], g=16+sway, beat=(n>>3)&1;
    rect(0,3,31,3,1);                                                                /* the frame of lamps */
    for(int x=2;x<31;x+=4) if((((x>>2)+(n>>3))%3)!=0) dot(x+sway,4,1);
    for(int k=0;k<3;k++){ int y=5+k*5; blit((beat+k)&1?S_wall1:S_wall0,sway-1,y); blit((beat+k)&1?S_wall0:S_wall1,28+sway,y); }
    /* four screens in two pairs, a tired eye in each */
    blit((n%83)<4?S_tvs:((n/40)&1)?S_tvl:S_tv,g-11,5); blit((n%67)<4?S_tvs:((n/40)&1)?S_tv:S_tvl,g+3,5);
    /* the giant guitar */
    blit(S_ghead,g-3,-1);
    rect(g-2,3,g+2,22,0); for(int y=3;y<23;y++){ dot(g-1,y,1); dot(g+1,y,1); if(!(y&1)) dot(g,y,1); }
    /* fire at its foot */
    blit((n>>2)&1?S_fire1:S_fire0,g-8,17); blit((n>>2)&1?S_fire0:S_fire1,g+2,17);
    blit(S_gbody,g-4,22);
    const s8*KX[7]={b_kx0,b_kx1,b_kx2,b_kx3,b_kx4,b_kx5,b_kx6},*KY[7]={b_ky0,b_ky1,b_ky2,b_ky3,b_ky4,b_ky5,b_ky6};
    for(int k=0;k<7;k++) mid(((n>>3)+k)%5?S_kit0:S_kit1,KX[k][n]+sway,KY[k][n]);
    /* the band, heads banging; the outer two hold their guitars across */
    static const u8 PX[4]={4,10,22,28};
    for(int k=0;k<4;k++){
        int x=PX[k]+sway, bang=((n>>2)+k)&1;
        mid(bang?S_play1:S_play0,x,24);
        if(k==0||k==3){ int d=k?-1:1; line(x-3*d,23,x+3*d,26,0,0); line(x-3*d,24,x+3*d,27,1,0); }
    }
    rect(0,28,31,28,1);
    for(int k=0;k<4;k++) blit(S_ears,k*8+sway/2,28+((((n>>3)+k)&1)&&beat));
    bar(n);
}

/* ---------------------------------------------------------------- the result: inside the mouth */
static int low[4];
static void results(int n){
    int shut=n<16?3-n/5:0; if(shut<0) shut=0;
    int page=(n/96)%3;
    if(page==0){ text(T_YOU,10,4); text(T_HAVE,8,10); text(T_BEEN,8,16); text(T_MEASURED,0,22); }
    else if(page==1){ for(int k=0;k<4;k++){ text(NAMES_[k],0,4+k*6); number(low[k],25,4+k*6); } }
    else {
        text(check==CHECK?T_RIGHT:T_WRONG,6,6);
        for(int i=0;i<8;i++) letter(DIGIT0+(check>>(28-4*i)&15)<DIGIT0+10?DIGIT0+(check>>(28-4*i)&15):HEXA+(check>>(28-4*i)&15)-10,i*4,15);
        text(T_V3,12,23);
    }
    blit(S_jawup,0,-shut); blit(S_jawdn,0,29+shut);
}

/* one picture of the show */
static void picture(int n){
    for(int y=0;y<32;y++) scr[y]=0;
    if(n<TITLE_PICS){ title(n); return; }
    n-=TITLE_PICS; int part=n/SCENE_PICS; n%=SCENE_PICS;
    if(part==0) flight(n); else if(part==1) race(n); else if(part==2) crowd(n); else battle(n);
}
#define SHOW_PICS (TITLE_PICS+4*SCENE_PICS)

#ifdef HOST
#include <stdio.h>
int main(int argc,char**argv){
    check=2166136261u;
    FILE*f=argc>1?fopen(argv[1],"wb"):0;
    for(int n=0;n<SHOW_PICS+3*96;n++){
        if(n<SHOW_PICS) picture(n); else { if(n==SHOW_PICS) for(int k=0;k<4;k++) low[k]=32; for(int y=0;y<32;y++) scr[y]=0; results(n-SHOW_PICS); }
        for(int y=0;y<32;y++){ u32 m=0; for(int x=0;x<32;x++) m|=(scr[y]>>(31-x)&1)<<x; if(n<SHOW_PICS) check=(check^m)*16777619u; if(f) for(int x=0;x<32;x++) fputc(m>>x&1,f); }
    }
    printf("%08X\n",check); return 0;
}
#else
/* ---------------------------------------------------------------- the console: display, clock, sound */
#define R32(a) (*(volatile u32*)(a))
#define IRQ_ON  R32(0x0A000008)
#define IRQ_ACK R32(0x0A000010)
#define T0 0x0A800000
#define T1 0x0A800010
#define DAC_ON R32(0x0D800010)
#define DAC    R32(0x0D800014)
#define LCD_MODE R32(0x0D000000)
#define LCD    ((volatile u32*)0x0D000100)

static volatile u32 tick;
static struct { u32 ph[3],inc[3],amp[3],drum,fart,fph,lfsr,t; } v;
void interrupt(void){
    u32 h=R32(0x0A000000);
    if(h&0x80){ IRQ_ACK=0x80; tick++; }
    if(h&0x100){
        IRQ_ACK=0x100;
        int s=0;
        for(int i=0;i<3;i++){ v.ph[i]+=v.inc[i]; s+=(v.ph[i]&0x8000)?(int)v.amp[i]:-(int)v.amp[i]; }
        if(!(++v.t&1)) v.lfsr=v.lfsr&1?v.lfsr>>1^0xB400:v.lfsr>>1;
        if(v.drum) s+=v.lfsr&1?(int)v.drum:-(int)v.drum;
        if(v.fart){ v.fph+=FART_INC+((v.lfsr&7)<<4); s+=(v.fph&0xC000)==0xC000?(int)v.fart:(v.fph&0x8000)?0:-(int)v.fart; }
        DAC=(u32)(s*64)&0xFFFF;
    }
}
static void notes(int n){
    const u16*s=SONG+n*3; for(int i=0;i<3;i++){ v.inc[i]=s[i]&0x1FFF; v.amp[i]=(s[i]>>13)*AMP_STEP; }
    v.drum=DRUM[n]; v.fart=FART[n];
}
static void show_(void){ for(int y=0;y<32;y++){ u32 m=scr[y]; LCD[y]=(u32)REV[m>>24]|(u32)REV[m>>16&255]<<8|(u32)REV[m>>8&255]<<16|(u32)REV[m&255]<<24; } }
int start(void){
    check=2166136261u; v.lfsr=1;
    R32(0x0D800008)=0x20; DAC_ON=1; DAC=0; LCD_MODE=(LCD_MODE&~0x7F)|0x40|6;
    R32(T0+8)=0; R32(T0)=124928/32-1; R32(T0+4)=124928/32-1; R32(T0+8)=5;             /* 32 times a second */
    R32(T1+8)=0; R32(T1)=249; R32(T1+4)=249; R32(T1+8)=4;                             /* the sound: 7995 times a second */
    IRQ_ACK=0x180; IRQ_ON=0x180;
    u32 last=tick, second=0; int count=0, lowest=99;
    for(int n=0;;n++){
        if(n<SHOW_PICS){
            picture(n);
            int into=n-TITLE_PICS; if(into>=0&&into%SCENE_PICS==0){ lowest=99; count=0; second=tick; }
        } else { for(int y=0;y<32;y++) scr[y]=0; results(n-SHOW_PICS); }
        while(tick==last){} last=tick;                                               /* one picture for every 32nd of a second */
        show_();
        if(n<SHOW_PICS){
            notes(n);
            for(int y=0;y<32;y++) check=(check^LCD[y])*16777619u;                    /* what the display's memory gives back */
            int into=n-TITLE_PICS;
            if(into>=0){
                count++;
                if(tick-second>=32){ int c=(count*32+(int)(tick-second)/2)/(int)(tick-second); if(c<lowest) lowest=c; count=0; second=tick; }
                if(into%SCENE_PICS==SCENE_PICS-1) low[into/SCENE_PICS]=lowest>32?32:lowest;
            }
        } else if(n==SHOW_PICS){ for(int i=0;i<3;i++) v.amp[i]=0; v.drum=v.fart=0; }
    }
}
#endif
