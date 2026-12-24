/* main.c: CD-i engine benchmark. Own start program for the 68070, the MCD212 picture chip and the CD interface's sound memory.
   Plane A (in front): moving things, drawn by the processor. Plane B (behind): landscapes, moved line by line by the picture chip. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32; typedef short s16; typedef long s32;
#include "data.h"
extern const u8 pack_data[], pack_end[];
void draw_rows(const u8*,u8*,s32,s32); void clear_rect(u8*,s32,s32,s32); void run_rows(const u8*,const u32*,u8*,s32); void vbl_entry(void);
#define PA ((u8*)0)
#define PB ((u8*)0x200000)
#define W32(a) (*(volatile u32*)(a))
#define W16(a) (*(volatile u16*)(a))
#define W8(a) (*(volatile u8*)(a))
#define PITCH 512
#define BUF(n) (PA+0xF000+(n)*0x1E400L)        /* two pictures of plane A, 512 by 240, the middle 384 are seen */
#define SPR (PA+0x4D000)
#define BLACK (PB+0x1000)                       /* one line of plane B */
#define BLACKA (PA+0xA00)                       /* one line of plane A */
#define BG (PB+0x10000)
static volatile u32 vcount; static volatile u8 tall; static u16 nblock, nbuf; static u8 sound_on;
static u16 back; static u8 *cur; static u32 target, late, shown, hash; static u16 off;
static struct{u8*a; s16 l,r;} dirty[2][160]; static s16 nd[2];
static u32 *icaA, *icaB, *dcpA, *dcpB, *vsrA, *vsrB, *wA, *wB, *clut;
static u32 seed; static u16 weight;
static s16 S(s16 a){return sn[a&255];}
static u16 rnd(void){seed=seed*5+0x3619; return (u16)(seed>>9);}
static u16 dv(u32 a,u16 b){__asm__("divu.w %1,%0":"+d"(a):"d"(b)); return a;}
static s16 sdv(s32 a,s16 b){__asm__("divs.w %1,%0":"+d"(a):"d"(b)); return a;}
static s32 mu(s16 a,s16 b){return (s32)a*b;}
static void mix(u32 v){hash=(((hash<<5)|(hash>>27))^v)+0x9E37;}
void *memset(void*p,int v,unsigned long n){u8*q=p; while(n--)*q++=v; return p;}
void *memcpy(void*p,const void*s,unsigned long n){u8*q=p;const u8*r=s; while(n--)*q++=*r++; return p;}
/* ---- sound: 4 bits a step, two buffers in the memory of the CD interface */
static void fill(u16 b){
  volatile u32*d=(volatile u32*)(0x300000L+(b?0x3200:0x2800)); const u32*s=(const u32*)(pack_data+D_MUSIC)+nblock*576L; u16 i;
  *d++=0x00000002; *d++=0x01016404; *d++=0x01016404;
  for(i=0;i<72;i++){*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;}
  if(++nblock==BLOCKS)nblock=0;
}
void vbl(void){
  u8 st=W8(0x4FFFE1);
  if(st&2)tall=1;
  if(st&4){ vcount++; if(sound_on&&(W16(0x303FF4)&0x8000)){fill(nbuf); nbuf^=1;} }
}
/* ---- picture */
static u8*dcaA(u16 n){return PA+0x6000+n*0x4600L;}
static u8*dcaB(u16 n){return PB+0x2000+n*0x4600L;}
static u32 a0A; static u32 first[2];
static void lineB(u16 n,s16 y,u32 a,u32 mode){ /* line y of plane B starts at a */
  s16 i=y+off-1; u32*p; a&=0x1FFFFF;
  if(i<0){first[n]=a; return;}
  p=(u32*)(dcaB(n)+((s32)i<<6)); p[0]=0x40000000L|a; p[1]=0x78000000L|mode;
}
static void lists(void){ /* the fixed lists of plane A, and black above and below */
  s16 n,i,t=tall?280:240; 
  for(n=0;n<2;n++)for(i=0;i<280;i++){
    u32*a=(u32*)(dcaA(n)+((s32)i<<6)),*b=(u32*)(dcaB(n)+((s32)i<<6)); s16 y=i+1-off;
    a[0]=0x40000000L|(y>=0&&y<240?(u32)BUF(n)+64+((u32)y<<9):(u32)BLACKA); a[1]=0; b[0]=0x40000000L|((u32)BLACK&0x1FFFFF); b[1]=0x78000000L; b[2]=0;
  }
  first[0]=first[1]=(u32)BLACK&0x1FFFFF; (void)t;
}
static void ica(void){
  u32*p=(u32*)(PA+0x400); u16 i,k;
  icaA=p; *p++=0x60000000; *p++=0xC0000303; *p++=0xC1800801; *p++=0xC2000000; *p++=0xC4FC00FC; *p++=0xC7000000; *p++=0xD8000000; *p++=0xCE000000; *p++=0xD9000000; wA=p; *p++=0xDB00003F; *p++=0x78000000;
  *p++=0x40000C00; /* go on where the colours are: 0xC00 to 0x1018 */
  p=(u32*)(PA+0xC00);
  clut=p; for(k=0;k<4;k++){*p++=0xC3000000L|k; for(i=0;i<64;i++)*p++=(0x80000000L+((u32)i<<24));}
  dcpA=p; *p++=0x20000000L|(u32)dcaA(0); vsrA=p; *p++=0x50000000L|(u32)BLACKA;
  p=(u32*)(PB+0x400); icaB=p; *p++=0xC6000000; *p++=0xC9000000; *p++=0xDA000000; wB=p; *p++=0xDC00003F; *p++=0x78000000; dcpB=p; *p++=0x20000000L|((u32)dcaB(0)&0x1FFFFF); vsrB=p; *p++=0x50000000L|((u32)BLACK&0x1FFFFF);
}
static void colours(const u8*pal){ /* 128 for plane A, 128 for plane B */
  u16 i; const u32*s=(const u32*)pal; u32*p=clut; 
  for(i=0;i<256;i++){ if((i&63)==0)p++; *p++=(0x80000000L+((u32)(i&63)<<24))|s[i]; }
}
static void waitv(u32 t){while((s32)(vcount-t)<0);}
static void point(u16 n){
  *dcpA=0x20000000L|(u32)dcaA(n); *vsrA=0x50000000L|(off?(u32)BLACKA:(u32)BUF(n)+64);
  *dcpB=0x20000000L|((u32)dcaB(n)&0x1FFFFF); *vsrB=0x50000000L|first[n];
}
static void show(u16 step){ /* the finished picture is seen from the next start of a picture on, at the earliest at its fixed time */
  u32 v=vcount+1;
  while((s32)(target-1-vcount)>0); 
  v=vcount+1; point(back); *wA=0xDB00003F; *wB=0xDC000000L|weight; waitv(v);
  if((s32)(vcount-target)>0){late+=vcount-target; target=vcount;}
  target+=step; shown++; back^=1; cur=BUF(back)+64;
}
static void wipe(void){ s16 i; for(i=nd[back]-1;i>=0;i--)clear_rect(dirty[back][i].a,dirty[back][i].l,dirty[back][i].r,PITCH); nd[back]=0; }
static void spr(u16 id,s16 x,s16 y){
  const u8*p=SPR+((u32*)SPR)[id]; const s16*h=(const s16*)p; s16 w=h[0],n=h[1],y0=0; const u16*ro=(const u16*)(h+4); const u8*d=(const u8*)(ro+n); u8*o; s16 k;
  x=(x&~1)+h[2]; y+=h[3];
  if(x<=-w||x>=384||y>=240||y+n<=0)return;
  if(y<0){y0=-y;} if(y+n>240)n=240-y; n-=y0; y+=y0;
  o=cur+x+((s32)y<<9); draw_rows(d+ro[y0],o,n,PITCH);
  k=nd[back]; if(k<160){dirty[back][k].a=o; dirty[back][k].l=(w+3)>>2; dirty[back][k].r=n; nd[back]=k+1;}
}
/* unpack: groups of plain bytes and repeats */
static void unpack(u8*d,const u8*s){
  u32 n=*(const u32*)s; u8*e=d+n; s+=4;
  for(;;){ u8 t=*s++,b; u16 l=t>>4; const u8*q;
    if(l==15)do{b=*s++;l+=b;}while(b==255);
    while(l>=8){*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;*d++=*s++;l-=8;} while(l){*d++=*s++;l--;}
    if(d>=e)return;
    { u16 hi=*(volatile const u8*)s++, lo=*(volatile const u8*)s++; q=d-(u16)(hi<<8|lo); } /* byte by byte: the place may be odd */ l=(t&15)+4;
    if((t&15)==15)do{b=*s++;l+=b;}while(b==255);
    while(l>=8){*d++=*q++;*d++=*q++;*d++=*q++;*d++=*q++;*d++=*q++;*d++=*q++;*d++=*q++;*d++=*q++;l-=8;} while(l){*d++=*q++;l--;}
  }
}
#define DATA(n) (pack_data+(n))
static void number(u16 base,u16 v,s16 x,s16 y,s16 dig){ s16 i; for(i=dig-1;i>=0;i--){u16 q=dv(v,10); spr(base+v-q*10,x+i*8,y); v=q;} }
static void hud(u16 name,u16 n0,u16 k,u16 all){ spr(name,52,6); number(n0,k,316,8,3); spr(n0+10,340,8); number(n0,all,348,8,3); }
static void text(u16 f,s16 x,s16 y,const char*t){ s16 w=f==TITLE_BIG?12:6; for(;*t;t++,x+=w)if(*t!=' ')spr(f+*t-32,x+w*8/6-((w==6)?0:0),y); }
static s16 len(const char*t){s16 n=0; while(*t++)n++; return n;}
static void mid(u16 f,s16 y,const char*t){ text(f,192-(len(t)*(f==TITLE_BIG?12:6)>>1),y,t); }
static void clearA(void){ u32*p=(u32*)(PA+0xEE00); u32*e=(u32*)(PA+0x4CE00); while(p<e){*p++=0;*p++=0;*p++=0;*p++=0;} nd[0]=nd[1]=0; }
static void blackout(void){ *wA=0xDB000000; *wB=0xDC000000; } /* both planes with weight 0: black until show() */
static void dark(void){ blackout(); waitv(vcount+2); }
static void begin(u16 step){ back=0; cur=BUF(0)+64; target=vcount+step+1; seed=0x1234567; }
/* near things bigger: 8 sizes */
static const u16 sz[SIZES]={10,14,20,28,40,56,78,108};
static s16 size(s16 p){ s16 i; for(i=0;i<SIZES-1;i++)if(p*2<sz[i]+sz[i+1])break; return i; }
/* ==== 1 FLIGHT: ground drawn by the processor, line by line, over a moving landscape */
#define TEX (PB+0x25000)
#define FLOOR(n) (PB+0x3D000+(n)*0x7000L)
#define CODE (PB+0x4B000)
#define FR 140
static void flight(void){
  u16 t,i; s16 r,k; static u32 st[FR]; static s16 zr[FR]; u16*c=(u16*)CODE;
  dark(); unpack(SPR,DATA(D_FLIGHT_SPR)); unpack(BG,DATA(D_FLIGHT_PAN)); unpack(FLOOR(0),DATA(D_FLIGHT_TEX));
  { u32*s=(u32*)FLOOR(0),*d=(u32*)TEX; for(i=0;i<384;i++){ for(k=0;k<32;k++){d[k]=d[k+32]=s[k];} s+=32; d+=64; } }
  for(r=0;r<FR;r++){ s32 q=r<4?4:r, st1=dv(3200,q), x=-96*st1+(128L<<14); st1<<=0; for(i=0;i<192;i++){*c++=0x12E8; *c++=(u16)(x>>6)&127; x+=st1;} *c++=0x4ED3; c++; zr[r]=dv(16000,q); }
  colours(DATA(D_FLIGHT_PAL)); lists(); clearA();
  for(k=0;k<2;k++)for(r=0;r<FR;r++)lineB(k,100+r,(u32)FLOOR(k)+mu(r,192),3);
  begin(4);
  for(t=0;t<158;t++){
    s16 cx=mu(S(t*2+(t>>1)),90)>>6, hy=mu(S(t*4+40),10)>>7; u16 go=t*14; u32 pan=(u32)BG+192+(cx>>1);
    wipe();
    for(r=0;r<100;r++)lineB(back,r,pan+mu(r+10,768),0);
    for(r=0;r<FR;r++){ u16 v=(u16)(zr[r]+go)>>2; st[r]=(u32)TEX+(r<12?0x10000L:r<25?0x8000L:0)+((u32)(v&127)<<8)+((cx>>2)&127); }
    run_rows(CODE,st,FLOOR(back),FR);
    for(i=0;i<18;i++){ /* far to near */
      u16 zz=(u16)((17-i)*64-(go&63)); u16 id=(u16)((go>>6)+17-i); s16 z=zz+130,s,x,y,X; u16 kind=id%3;
      X=(s16)((id*77)&255)-128; if(kind==2)X=((id>>1)&1)?X-150:X+150; else X=mu(S((id*37)),70)>>6;
      s=dv(16000,z); x=192+sdv(mu(X-cx,160),z); k=size(s);
      if(kind==2)y=100+dv(16000,z); else y=100+hy-sdv(mu(((id*29)&31)-24,160),z);
      spr((kind==0?FLIGHT_RING:kind==1?FLIGHT_SAUCER:FLIGHT_TREE)+k,x,y); mix(x*31L+y+k);
    }
    k=S(t*2+(t>>1)+64); spr(FLIGHT_PLAYER+(k<-50?0:k>50?2:1),192+(S(t*2+(t>>1))>>2),188+hy);
    hud(FLIGHT_NAME,FLIGHT_N0,t+1,158); show(4);
  }
}
/* ==== 2 RACE: the picture chip bends the road line by line */
#define ROAD (PB+0x40000)
static void race(void){
  static s16 xo[128],zz[128]; u16 t,i; s16 k,y,j; s16 bend=0; s32 turn=0; s16 pos=0; struct{s16 z,x;u8 c;}car[7];
  dark(); unpack(SPR,DATA(D_RACE_SPR)); unpack(BG,DATA(D_RACE_PAN)); unpack(ROAD,DATA(D_RACE_ROAD));
  for(j=0;j<128;j++)zz[j]=dv(4096,j+3);
  for(i=0;i<7;i++){car[i].z=120+i*140; car[i].x=((i*5)%3-1)*38; car[i].c=i%3;}
  colours(DATA(D_RACE_PAL)); lists(); clearA(); begin(2);
  for(t=0;t<315;t++){
    s16 yh=106+(S(t*2)>>4),goal=S(t+(t>>1))+(S(t*3)>>1),px=S(t*3+20)>>1; s32 a; u16 d; u32 pan;
    bend+=(goal-bend)>>3; turn+=bend>>4; pos+=9; 
    wipe();
    { s32 q=192+(turn>>1); if(q<0)q=0; if(q>384)q=384; pan=(u32)BG+q; }
    for(j=0;j<128;j++){ s16 w=127-j; s32 o=(mu(bend,(s16)(mu(w,w)>>7))>>7)-(mu(px,j+3)>>7); if(o>186)o=186; if(o<-186)o=-186; xo[j]=o; }
    { u32 p=pan+mu(120-yh,768); u32*l=(u32*)(dcaB(back)+((s32)(off)<<6)-64); if(off==0){first[back]=p&0x1FFFFF; }else *l=0x40000000L|(p&0x1FFFFF),l[1]=0x78000000L; for(y=1;y<yh;y++){l+=16;p+=768; l[0]=0x40000000L|(p&0x1FFFFF); l[1]=0x78000000L;}
      d=dv(128L<<8,240-yh); a=0; for(;y<=240;y++){ if(y==240)break; j=a>>8; if(j>127)j=127; a+=d; l+=16; { u16 ph=((zz[j]+pos)>>5)&1; u32 r=(u32)ROAD+mu(j,384)+(ph?0xC000L:0)+96-(xo[j]>>1); l[0]=0x40000000L|(r&0x1FFFFF); l[1]=0x78000003L; } } }
    #define ON(z) j=dv(4096,z)-3; if(j<0)j=0; if(j>127)j=127; y=yh+(s16)(mu(j,240-yh)>>7); k=size((s16)(mu(j+3,100)>>7));
    for(i=0;i<20;i++){ u16 w=(u16)((19-i)*52)+(51-(u16)pos%52); u16 id=(u16)(pos/52)+(19-i); s16 X=(id&1)?-1:1,x; ON(w+33); 
      x=192+xo[j]+X*(s16)(mu(190+((id*53)&63),j+3)>>7); spr((id%5==0?RACE_LAMP:id&2?RACE_TREE:RACE_PINE)+k,x,y); mix(x*17L+y); }
    { s16 q[7]; for(i=0;i<7;i++){ car[i].z-=4+(i&1); if(car[i].z<34)car[i].z+=980; q[i]=i; } for(i=1;i<7;i++){ s16 v=q[i]; k=i-1; while(k>=0&&car[q[k]].z<car[v].z){q[k+1]=q[k];k--;} q[k+1]=v; }
      for(i=0;i<7;i++){ s16 v=q[i],x; ON(car[v].z); x=192+xo[j]+(s16)(mu(car[v].x*2+(S(t*4+v*40)>>4),j+3)>>7); spr(RACE_CAR_BLUE+car[v].c*SIZES+k,x,y); mix(x*13L+y+v); } }
    k=goal-bend; spr(RACE_PLAYER+(k<-14?0:k>14?2:1),192,232+(t&1)); hud(RACE_NAME,RACE_N0,t+1,315); show(2);
  }
}
/* ==== 3 CROWD: 64 figures, all drawn by the processor, sorted by depth */
#define NC 64
static void crowd(void){
  static struct{s16 x,y,dx,dy;u8 k,p;}w[NC]; static u8 o[NC]; u16 t; s16 i,k,y;
  dark(); unpack(SPR,DATA(D_CROWD_SPR)); unpack(BG,DATA(D_CROWD_BACK));
  colours(DATA(D_CROWD_PAL)); lists(); clearA(); begin(4);
  for(i=0;i<NC;i++){ w[i].x=(20+rnd()%470)<<4; w[i].y=(40+rnd()%196)<<4; w[i].dx=(rnd()%36)-18; w[i].dx+=w[i].dx<0?-16:16; w[i].dy=(rnd()%24)-12; w[i].k=i%7; w[i].p=rnd()&15; o[i]=i; }
  for(t=0;t<158;t++){ s16 cam=64+(S(t*2)>>1); u32 p=(u32)BG+cam;
    wipe(); for(y=0;y<240;y++,p+=512)lineB(back,y,p,0);
    for(i=0;i<NC;i++){ s16 j; w[i].x+=w[i].dx; w[i].y+=w[i].dy; if(w[i].x<200||w[i].x>7900)w[i].dx=-w[i].dx; if(w[i].y<620||w[i].y>3780)w[i].dy=-w[i].dy; j=(i*7+t)&63; if((w[i].x-w[j].x+96)>0&&(w[i].x-w[j].x)<96&&(w[i].y-w[j].y+48)>0&&(w[i].y-w[j].y)<48&&i!=j)w[i].dx=-w[i].dx; }
    for(i=1;i<NC;i++){ u8 v=o[i]; s16 yy=w[v].y; k=i-1; while(k>=0&&w[o[k]].y>yy){o[k+1]=o[k];k--;} o[k+1]=v; }
    for(i=0;i<NC;i++){ s16 v=o[i],f=((t+w[v].p)>>1)&3; k=w[v].k; k=(k<5?CROWD_W_RED_L+k*8:CROWD_B_GREEN_L+(k-5)*8)+(w[v].dx>0?4:0)+f; spr(k,(w[v].x>>4)-cam,w[v].y>>4); mix(w[v].x*3L+w[v].y); }
    hud(CROWD_NAME,CROWD_N0,t+1,158); show(4);
  }
}
/* ==== 4 BATTLE: waves, shots, hits; the sky ripples, one start for every line */
#define NF 24
#define NS 20
#define NX 14
static void battle(void){
  static struct{s16 x,y,dead;}f[NF]; static struct{s16 x,y;u8 on;}s[NS],e[NS]; static struct{s16 x,y;u8 on,big;}b[NX]; u16 t; s16 i,j,y,k,nb=0,bx,by,life=12;
  dark(); unpack(SPR,DATA(D_BATTLE_SPR)); unpack(BG,DATA(D_BATTLE_BACK)); colours(DATA(D_BATTLE_PAL)); lists(); clearA(); begin(2);
  for(i=0;i<NF;i++)f[i].dead=0; for(i=0;i<NS;i++)s[i].on=e[i].on=0; for(i=0;i<NX;i++)b[i].on=0;
  for(t=0;t<315;t++){ s16 px=192+S(t*3),sy=t<40?t-40:0; u32 base=(u32)BG+64; 
    wipe(); { s16 ph=t*5; u16 row=-t*2; u32*l=(u32*)(dcaB(back)+((s32)off<<6)-64); u8 q=ph,r=row;
      for(y=0;y<240;y++){ u32 p=(base+((u32)r<<9)+(sn[q]>>4))&0x1FFFFF; if(y==0&&off==0)first[back]=p; else l[0]=0x40000000L|p; l+=16; q+=3; r++; } }
    #define BOOM(X,Y,B) {b[nb].x=X;b[nb].y=Y;b[nb].on=1;b[nb].big=B; if(++nb==NX)nb=0;}
    if(t%4==0){ j=(t>>2)%10; s[j].x=px-14; s[j].y=196; s[j].on=1; s[j+10].x=px+14; s[j+10].y=196; s[j+10].on=1; }
    bx=192+(S(t*2+30)>>1); by=t<150?-60:t<200?-60+(t-150)*2:40;
    for(i=0;i<NF;i++){ s16 c=i&7,r=i>>3; f[i].x=40+c*42+(S(t*3+r*50)>>3); f[i].y=36+r*34+sy*3+(S(t*4+c*20)>>4)+(t>150?20:0); if(f[i].dead)f[i].dead--; }
    for(i=0;i<NS;i++)if(s[i].on){ s[i].y-=9; if(s[i].y<-8)s[i].on=0; 
      if(life>0&&t>190&&s[i].x>bx-50&&s[i].x<bx+50&&s[i].y<by+10){s[i].on=0; BOOM(s[i].x,s[i].y,0); if(--life==0){BOOM(bx,by,1) BOOM(bx-30,by+8,1) BOOM(bx+34,by-6,1)} continue;}
      for(j=0;j<NF;j++)if(!f[j].dead&&s[i].x>f[j].x-20&&s[i].x<f[j].x+20&&s[i].y>f[j].y-12&&s[i].y<f[j].y+12){f[j].dead=60; s[i].on=0; BOOM(f[j].x,f[j].y,0) break;} }
    if(t%5==2)for(k=0;k<2;k++){ j=rnd()%NF; if(!f[j].dead){ i=(t/5*2+k)%NS; e[i].x=f[j].x; e[i].y=f[j].y+10; e[i].on=1; } }
    if(t>190)spr(BATTLE_BOSS,bx,life>0?by:-200);
    for(i=0;i<NF;i++){ if(!f[i].dead)spr((i<8?BATTLE_FOE2:BATTLE_FOE)+((t>>1)+i)%3,f[i].x,f[i].y); mix(f[i].x*5L+f[i].y+f[i].dead); }
    for(i=0;i<NS;i++){ if(s[i].on)spr(BATTLE_SHOT,s[i].x,s[i].y); if(e[i].on){e[i].y+=5; if(e[i].y>250)e[i].on=0; else spr(BATTLE_FOESHOT,e[i].x,e[i].y);} mix(s[i].y*3L+e[i].y); }
    spr(BATTLE_PLAYER,px,214+(S(t*7)>>6));
    for(i=0;i<NX;i++)if(b[i].on){ spr((b[i].big?BATTLE_BIG:BATTLE_BOOM)+((b[i].on-1)>>1),b[i].x,b[i].y); if(++b[i].on>12)b[i].on=0; }
    weight=48+(S(t*5)>>4); hud(BATTLE_NAME,BATTLE_N0,t+1,315); show(2);
  }
  weight=63;
}
static void page(void){ s16 y,k; dark(); unpack(SPR,DATA(D_TITLE_SPR)); unpack(BG,DATA(D_TITLE_BACK)); colours(DATA(D_TITLE_PAL)); lists(); clearA(); for(k=0;k<2;k++)for(y=0;y<240;y++)lineB(k,y,(u32)BG+mu(y,384),0); }
static char*hex(char*p,u32 v){s16 i; for(i=28;i>=0;i-=4){u8 d=(v>>i)&15; *p++=d<10?'0'+d:'A'+d-10;} *p=0; return p;}
static char*dec(char*p,u32 v){char b[8];s16 n=0; if(v>65535)v=65535; do{u16 q=dv(v,10); b[n++]='0'+(u16)v-q*10; v=q;}while(v); while(n)*p++=b[--n]; *p=0; return p;}
static char*put(char*p,const char*s){while(*s)*p++=*s++; *p=0; return p;}
int main(void){
  u16 i; u32 v0,v1,t1; char line[64],*p;
  { u32*q=(u32*)0x1100; while(q<(u32*)0x5000)*q++=0; }
  for(i=57;i<64;i++)W32(i*4)=(u32)vbl_entry;
  W32(26*4)=W32(27*4)=W32(28*4)=W32(29*4)=W32(30*4)=(u32)vbl_entry;
  for(i=0;i<384;i++){BLACK[i]=0; BLACKA[i]=127;} 
  weight=63; hash=0x43444931; ica(); lists(); clearA(); colours(DATA(D_TITLE_PAL));
  *(u32*)(dcaB(0)+250L*64)=0x60000000; first[0]=(u32)BLACK&0x1FFFFF; point(0); blackout();
  W8(0x80001001)=0x60;
  W16(0x4FFFF0)=0; W16(0x4FFFE0)=0; W16(0x4FFFF8)=0; W16(0x4FFFE8)=0; W16(0x4FFFE2)=0x0300; W16(0x4FFFF2)=0xE300;
  __asm__ volatile("move.w #0x2500,%sr");
  waitv(3); *(u32*)(dcaB(0)+250L*64)=0; off=tall?20:0;
  page(); fill(0); fill(1); sound_on=1; W16(0x303FFA)=0x2800;
  begin(0); wipe();
  mid(TITLE_BIG,26,"CD-I ENGINE BENCHMARK"); mid(TITLE_FONT,54,"VERSION 1   FOUR SCENES, ALWAYS THE SAME"); mid(TITLE_FONT,68,"FLIGHT   RACE   CROWD   BATTLE");
  spr(TITLE_SHIP,86,122); spr(TITLE_CAR,296,166); spr(TITLE_ROBOT,190,158);
  mid(TITLE_FONT,212,"STARTS BY ITSELF. NO BUTTONS NEEDED."); mid(TITLE_FONT,224,"ALL PICTURES, MUSIC AND CODE MADE FOR THIS TEST.");
  target=vcount+1; show(1); waitv(vcount+240);
  shown=late=0; v0=vcount;
  flight(); race(); crowd(); battle();
  v1=vcount-v0; t1=dv(v1*10,60); { u32 s=shown,l=late; sound_on=0; W16(0x303FFA)=0; /* the tune ends with the run */
  page(); begin(0); wipe();
  mid(TITLE_BIG,18,"RESULT"); mid(TITLE_FONT,46,"CHECK NUMBER"); hex(line,hash); mid(TITLE_BIG,60,line);
  p=put(line,"PICTURES "); p=dec(p,s); put(p," OF 946"); mid(TITLE_FONT,92,line);
  p=put(line,"TURNS THE CONSOLE CAME TOO LATE: "); dec(p,l); mid(TITLE_FONT,106,line);
  p=put(line,"THE CONSOLE'S OWN CLOCK: "); p=dec(p,dv(t1,10)); *p++='.'; *p++='0'+(u16)(t1%10); put(p," SECONDS"); mid(TITLE_FONT,120,line); }
  mid(TITLE_FONT,146,"THE CONSOLE CAN'T SEE HOW FAST THE EMULATOR IS."); mid(TITLE_FONT,160,"TIME THE RUN WITH A WATCH, FROM THE FIRST PICTURE"); mid(TITLE_FONT,172,"OF FLIGHT TO THIS PAGE. AS LONG AS THE CONSOLE'S"); mid(TITLE_FONT,184,"OWN CLOCK SAYS = FULL SPEED.");
  mid(TITLE_FONT,212,"SAME CHECK NUMBER = SAME RUN.");
  target=vcount+1; show(1); for(;;);
}
