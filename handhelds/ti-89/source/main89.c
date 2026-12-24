/* The TI-89's side of the game: display and clock. g.c comes from ti.py */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define ROWB 20
#define PAGE0 0x4C00
#define PAGE1 0x5C00
#define IO(a) (*(volatile u16*)(0x600000+(a)))
static u32 field[480]; /* 160 by 96 points; the display reads 240 points a line, 160 of them can be seen, and 100 lines: two stay empty above and below */
#define screen ((u8*)field)
static u8 *shown, *to; static const u8 *from; volatile u8 tick; static u8 eight; static u32 sum16; static u8 o_;
#define at(y,x) (to=screen+(u16)((y)*ROWB)+(u8)(x))
#define put(v) (*to++=(v))
#define get() (*from++)
#define skip(n) (to+=(n))
#define src(t,h,l) (from=(t)+((u32)(h)<<8|(u8)(l)))
#define mulh(a,b) ((u8)((u16)((u16)(u8)(a)*(u16)(u8)(b))>>8))
#define neg(v) ((u8)(v)&128)
#define add2(h,l,dh,dl) do{sum16=((h)<<8|(l))+((dh)<<8|(dl)); (h)=(u8)(sum16>>8); (l)=(u8)sum16;}while(0)
u8 spr_(u8 x,u8 y,u8 p);
#define tone_(v) ((void)(v)) /* no loudspeaker in there */
#define quiet_() ((void)0)
#define clear_() ((void)0)
#define ready_() ((void)0)
#define start_() (tick=0,sc_=0)
#define ticks_() (tick)
#define tick0_() (tick=0)
#define halt_() __asm__ volatile("stop #0x2000")
static void flip_(void); static void marks_(void); static void ray_(void); static void maze__(void); static void fill_(u8 y,u8 n,u8 v); static void land_(void); static void floor__(void);
extern const u8 BIG[] __attribute__((aligned(4)));
#include "g.c"

/* x and y (the lowest line) come with 32 added; for every line the points it covers and those that are black */
static void line(u8 *q,int b,u32 cover,u32 ink,int sh){ /* b: the byte where the 32 points begin, sh: how many points further */
    int k; u32 c=cover>>sh, i=ink>>sh; u8 c4=sh?(u8)(cover<<(8-sh)):0, i4=sh?(u8)(ink<<(8-sh)):0;
    if(b>=0&&b<BW-4&&!(b&1)){ u16 *w=(u16*)(q+b); w[0]=(w[0]&~(c>>16))|(i>>16); w[1]=(w[1]&~c)|(u16)i; q[b+4]=(q[b+4]&~c4)|i4; return; }
    for(k=0;k<4;k++,b++,c<<=8,i<<=8) if(b>=0&&b<BW) q[b]=(q[b]&~(c>>24))|(i>>24);
    if(b>=0&&b<BW) q[b]=(q[b]&~c4)|i4;
}
u8 spr_(u8 x8,u8 y8,u8 p){
    int x=x8-32,y=y8-32,n,sh,b; u8*q;
    if(p>=NSMALL){
        const u32*s=(const u32*)BIG+(p-NSMALL)*64; x-=16; y-=31; if(x<=-32||x>=W) return 0;
        n=32; if(y<0){ n+=y; s-=2*y; y=0; } if(y+n>H) n=H-y;
        b=x>>3; sh=x&7; q=screen+y*ROWB; for(;n>0;n--,s+=2,q+=ROWB) if(s[0]) line(q,b,s[0],s[1],sh);
    }else{
        const u8*s=PICS+p*64; x-=8; y-=15; if(x<=-16||x>=W) return 0;
        n=16; if(y<0){ n+=y; s-=4*y; y=0; } if(y+n>H) n=H-y;
        b=x>>3; sh=x&7; q=screen+y*ROWB; for(;n>0;n--,s+=4,q+=ROWB) if(s[0]|s[2]) line(q,b,(u32)s[0]<<24|(u32)s[2]<<16,(u32)s[1]<<24|(u32)s[3]<<16,sh);
    }
    return 0;
}
/* BATTLE: a copy of the maze that also knows where the robots stand */
static u8 cells[256], was[NB];
static void marks_(void){
    int k;
    if(!step_) for(k=0;k<256;k++) cells[k]=MAZE[k];
    else for(k=0;k<NB;k++) cells[was[k]]=MAZE[was[k]];
    for(k=0;k<NB;k++){ was[k]=rob_[k]; cells[was[k]]=2; }
}

static void ray_(void){
    u16 g=gh_<<8|gl_, i=ih_<<8|il_, dg=dh_<<8|dl_, di=eh_<<8|el_; u8 n=0,m; int k;
    for(;;){
        g+=dg; i+=di; m=((i>>8)&0xF0)|g>>12;
        if(cells[m]){
            if(cells[m]==1) break;
            for(k=0;k<NB;k++) if(rob_[k]==m&&seen_[k]==255){ seen_[k]=n; at_c_[k]=c_; }
        }
        if(++n>=DEEP) break;
    }
    n_=n; gh_=g>>8; o_=(u8)((u16)(g-dg)>>8)&0xF0;
}
static u8 mzy,mzl,mzr; static u8 *spot;
static void part4(u8 till){ /* down to this line; mzl, mzr: 0 sky, 1 floor, 2 and more a wall */
    u8 y,v,four[4];
    if(till<=mzy) return;
    for(y=0;y<4;y++){
        v=0;
        if(mzl==1) v=FLOORA[y]&0xF0; else if(mzl) v=((y&1)?WALLA:WALLB)[mzl-2]&0xF0;
        if(mzr==1) v|=FLOORA[y]&15; else if(mzr) v|=((y&1)?WALLA:WALLB)[mzr-2]&15;
        four[y]=v;
    }
    for(y=mzy;y<till;y++,spot+=ROWB) *spot=four[y&3];
    mzy=till;
}
static void maze__(void){
    u8 c,l,r,wl,wr; const u8 *h=hh_,*w=how_;
    for(c=0;c<BW;c++){
        l=*h++; r=*h++; wl=2+*w++; wr=2+*w++; spot=screen+c; mzy=0; mzl=mzr=0;
        if(l>=r){ part4(MID-l); mzl=wl; part4(MID-r); mzr=wr; part4(MID+r); mzr=1; part4(MID+l); mzl=1; part4(H); }
        else{ part4(MID-r); mzr=wr; part4(MID-l); mzl=wl; part4(MID+l); mzl=1; part4(MID+r); mzr=1; part4(H); }
    }
}
static void fill_(u8 y,u8 n,u8 v){
    u32 l=v|v<<8, *p=(u32*)(screen+y*ROWB); l|=l<<16;
    for(;n;n--,p+=5) p[0]=p[1]=p[2]=p[3]=p[4]=l;
}
static void land_(void){ /* sky, hills, land in perspective: every line takes its pattern from its distance */
    u8 r,b,d,ph=(cam_>>1)&7; const u8*h; const u32*s; u32*p; u32 m;
    fill_(0,HZ-HILL,0); at(HZ-HILL,0);
    for(r=0;r<HILL;r++){ h=HILLS+(r<<LOGW); for(b=0;b<BW;b++) *to++=h[(b+hx_)&(WAVE-1)]; }
    p=(u32*)to; s=(const u32*)(LAND+ph*32);
    for(d=0;d<GROUND;d++,p+=5,s+=64){
        m=(d&1)?0x22222222:0x88888888;
        if((u8)(FAR[d]+pos_)&8){ p[0]=s[0]&m; p[1]=s[1]&m; p[2]=s[2]&m; p[3]=s[3]&m; p[4]=s[4]&m; }
        else{ p[0]=~s[0]&m; p[1]=~s[1]&m; p[2]=~s[2]&m; p[3]=~s[3]&m; p[4]=~s[4]&m; }
    }
}
static void floor__(void){ u8 r; for(r=0;r<H;r++) fill_(r,1,FLOOR[((r+k_)&7)|t_]); }
static void flip_(void){ /* into the page that isn't shown, then show it */
    const u32*s=field; u16*p; int n;
    shown=(u8*)(shown==(u8*)PAGE0?PAGE1:PAGE0); p=(u16*)(shown+60);
    for(n=96;n;n--,s+=5,p+=15){ *(u32*)(p)=s[0]; *(u32*)(p+2)=s[1]; *(u32*)(p+4)=s[2]; *(u32*)(p+6)=s[3]; *(u32*)(p+8)=s[4]; }
    IO(0x10)=(u32)shown>>3;
}
void clock(void) __attribute__((interrupt_handler));
void clock(void){ if(!(++eight&7)&&tick<255) tick++; } /* 256 times a second, every eighth counts */
void none(void) __attribute__((interrupt_handler));
void none(void){}
void start(void){
    u32 *p; extern char _bss_end[]; int k;
    for(p=(u32*)PAGE0;p<(u32*)_bss_end;p++) *p=0;
    for(k=2;k<64;k++) ((void(*volatile*)(void))0)[k]=none;
    ((void(*volatile*)(void))0)[25]=clock;
    IO(0x00)=0; IO(0x1C)=0x0008; IO(0x12)=0x3180; IO(0x14)=0x0002; /* display on, clock on */
    shown=(u8*)PAGE1; IO(0x10)=PAGE1>>3;
    __asm__ volatile("move.w #0x2000,%sr");
    main_(); for(;;) halt_();
}
