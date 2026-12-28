/* console_cdi.c : PurMark for the Philips CD-i. Our own start program: it sets up the picture chip, reads the disc (each sector says where its bytes go; sound sectors play by themselves),
   and shows the scenes: the lines of plane B point into the background, the figures are drawn into plane A. The screen set-up and the drawing loops are those of the CD-i engine benchmark. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32; typedef short s16; typedef long s32; typedef signed char s8;
#define ZP
#define NB 10
#include "logic.h"
#include "data.h"
void draw_rows(const u8*,u8*,s32,s32); void clear_rect(u8*,s32,s32,s32); void vbl_entry(void); void cd_entry(void);
extern const u8 film[],pals[];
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
static volatile u32 vcount; static volatile u8 tall; static u16 back, off; static u8 *cur; static u16 weight=63;
static struct{u8*a; s16 l,r;} dirty[2][256]; static s16 nd[2];
static u32 *icaA, *icaB, *dcpA, *dcpB, *vsrA, *vsrB, *wA, *wB, *clut; static u32 first[2];
void *memset(void*p,int v,unsigned long n){u8*q=p; while(n--)*q++=v; return p;}
static u8*dcaA(u16 n){return PA+0x6000+n*0x4600L;}
static u8*dcaB(u16 n){return PB+0x2000+n*0x4600L;}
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
static void clearA(void){ u32*p=(u32*)(PA+0xEE00); u32*e=(u32*)(PA+0x4CE00); while(p<e){*p++=0;*p++=0;*p++=0;*p++=0;} nd[0]=nd[1]=0; }
static void blackout(void){ *wA=0xDB000000; *wB=0xDC000000; } /* both planes with weight 0: black until show() */
static void dark(void){ blackout(); waitv(vcount+2); }
/* ---- the disc. Interrupt 4: a sector is in one of the disc chip's buffers */
static volatile long sec; static volatile u32 bad;
void cd_irq(void){
  u16 x=W16(0x303FF6),a=W16(0x303FF4),db=W16(0x303FFE); const u8* b;
  if(!(x&0x8000)||(db&4))return;                  /* a sound sector plays by itself */
  b=(const u8*)(0x300000L+((db&1)?0x0A00:0));
  { u32 m=(b[0]>>4)*10+(b[0]&15), s=(b[1]>>4)*10+(b[1]&15), f=(b[2]>>4)*10+(b[2]&15); sec=(long)(u16)((u16)m*60+s)*75+f-150; }
  { const u32* p=(const u32*)(b+12);
    for(;;){ u32 to=*p++; u16 n; u32* d; if(!to)break; n=(u16)(*p>>16); p++; d=(u32*)to; while(n>=8){*d++=*p++;*d++=*p++;*d++=*p++;*d++=*p++;*d++=*p++;*d++=*p++;*d++=*p++;*d++=*p++;n-=8;} while(n--)*d++=*p++; } }
}
static void cd_start(u32 lba){
  u32 q=lba+150; u8 m=q/4500,s=(q/75)%60,f=q%75;
  W16(0x303C00)=0x2A; W16(0x303C02)=((u16)((m/10)<<4|m%10)<<8)|((s/10)<<4|s%10); W16(0x303C04)=(u16)((f/10)<<4|f%10)<<8;
  W16(0x303C06)=0x0100; W16(0x303C08)=0; W16(0x303C0A)=3; W16(0x303C0C)=2; W16(0x303FFC)=64; W16(0x303FFE)=0xC000;
}
void vbl(void){ u8 st=W8(0x4FFFE1); if(st&2)tall=1; if(st&4)vcount++; }
/* ---- drawing */
static void draw(const u8* p,s16 x,s16 y){
  const s16* h=(const s16*)p; s16 w=h[0],n=h[1],y0=0,k; const u16* ro=(const u16*)(h+4); const u8* d=(const u8*)(ro+n); u8* o;
  if(x<-64||x+w>448||y>=240||y+n<=0)return;
  if(y<0)y0=-y;
  if(y+n>240)n=240-y;
  n-=y0; y+=y0; if(n<=0)return;
  o=cur+x+((s32)y<<9); draw_rows(d+ro[y0],o,n,PITCH);
  k=nd[back]; if(k<256){dirty[back][k].a=(u8*)((u32)o&~3UL); dirty[back][k].l=(w+6)>>2; dirty[back][k].r=n; nd[back]=k+1;}
}
static void wipe(void){ s16 i; for(i=nd[back]-1;i>=0;i--)clear_rect(dirty[back][i].a,dirty[back][i].l,dirty[back][i].r,PITCH); nd[back]=0; }
static void picture(u16 sc,u16 n){
  const u16* p=(const u16*)(film+FILM_AT[sc][n]); u16 bands=*p++,items=*p++,i; s16 y=0; const short* wd=WD[sc];
  wipe();
  for(i=0;i<bands;i++){ u16 l=p[0]; s16 pitch=p[1]; u32 a=*(const u32*)(p+2); s16 bend=p[4]; p+=6;
    for(;l;l--,y++){ u32 q=a; if(bend)q-=((s32)bend*wd[y])>>8; lineB(back,y,q,0); a+=pitch; } }
  for(i=0;i<items;i++,p+=4)draw(*(const u8* const*)p,(s16)p[2],(s16)p[3]);
}
static void show(void){ u32 v=vcount+1; point(back); *wA=0xDB000000|weight; *wB=0xDC000000|weight; while((s32)(vcount-v)<0); back^=1; cur=BUF(back)+64; }
static void black(void){ u32 v=vcount+2; *wA=0xDB000000; *wB=0xDC000000; while((s32)(vcount-v)<0); }
/* ---- the game */
static u16 shown[4],low[4];
static void steps(long t){ u16 want=t<=0?0:t>=750?600:(u16)((u16)t*4/5); while(step<want)logic(); }      /* 60 a second, by the disc */
static void page(u32 at,u16 n){ u16 y; black(); colours(pals+(SCENES+n)*1024L); lists(); clearA(); back=0; cur=BUF(0)+64; for(y=0;y<240;y++)lineB(0,y,at+(u32)y*384,0); }
/* one of our letter pictures: colour c (0 white, 1 yellow, 2 green, 3 pink) of character g of "0123456789ABCDEF." */
static void putg(u16 g,s16 col,s16 row){ draw(film+GLYPH_AT[g],col*10-8,row*8); }
static void number(s16 right,s16 row,u16 v,u16 dot,u16 c){ u16 n=0; for(;;){ putg(c*17+v%10,right--,row); v/=10; n++; if(dot&&n==dot){putg(c*17+16,right--,row);} if(!v&&n>dot)break; } }
static void hex(s16 col,s16 row,u16 v,u16 c){ s16 i; for(i=3;i>=0;i--){ putg(c*17+(v&15),col+i,row); v>>=4; } }
static void result(void){ u16 p; u16 took; u16 good=ch==EXPECT_HI&&ck==EXPECT_LO;
  while(sec<RESULT_SECTOR);
  took=(u16)((sec-SCENE_AT[0])*2/15);   /* tenths of a second */
  page(RESULT_AT,1);
  for(p=0;p<4;p++){ number(24,9+2*p,shown[p],1,1); number(32,9+2*p,low[p],0,0); }
  number(22,19,took,1,0); number(23,21,took*10,0,1);
  hex(24,23,ch,good?2:3); hex(28,23,ck,good?2:3);
  draw(film+GLYPH_AT[68+(good?0:1)],good?118&~1:98,200);
  show();
}
static void scene(u16 sc){
  u16 n=0,second=0,in=0; long t;
  black(); colours(pals+sc*1024L); lists(); clearA(); back=0; cur=BUF(0)+64; logic_start(sc); low[sc]=999;
  for(;;){
    u16 due; t=sec-SCENE_AT[sc]; if(t<0)continue;
    steps(t);
    while(t>=(long)(second+1)*75&&second<10){ if(in<low[sc])low[sc]=in; in=0; second++; }
    if(t>=750)break;
    due=(u16)t*4/15;                     /* 20 pictures a second, by the disc: 3.75 sectors a picture */
    if(due<n)continue;
    picture(sc,due); show(); n=due+1; shown[sc]++; in++;
  }
  black();                             /* half a second of black between the scenes, as on the Dreamcast; the memory is filled anew meanwhile */
  steps(750);
}
int main(void){
  u16 i,sc;
  { u32* q=(u32*)0x1100; while(q<(u32*)0x5000)*q++=0; }
  for(i=57;i<64;i++)W32(i*4)=(u32)vbl_entry;
  for(i=26;i<31;i++)W32(i*4)=(u32)vbl_entry;
  W32(64*4)=(u32)cd_entry; W32(128*4)=(u32)cd_entry;   /* the newer emulators take the number we give the chip, the older one always 128 */
  for(i=0;i<384;i++){BLACK[i]=0; BLACKA[i]=127;}
  ica(); lists(); clearA();
  *(u32*)(dcaB(0)+250L*64)=0x60000000; first[0]=(u32)BLACK&0x1FFFFF; point(0); *wA=0xDB000000; *wB=0xDC000000;
  W8(0x80001001)=0x60;
  W16(0x4FFFF0)=0; W16(0x4FFFE0)=0; W16(0x4FFFF8)=0; W16(0x4FFFE8)=0; W16(0x4FFFE2)=0x0300; W16(0x4FFFF2)=0xE300;
  __asm__ volatile("move.w #0x2300,%sr");
  while(vcount<3); *(u32*)(dcaB(0)+250L*64)=0; off=tall?20:0;
  cd_start(16); ck=0; ch=0;
  while(sec<110);                        /* the title page is on the disc before this */
  page(TITLE_AT,0); show();
  for(sc=0;sc<SCENES;sc++){ while(sec<SCENE_AT[sc]); scene(sc); }
  result();
  for(;;);
}
