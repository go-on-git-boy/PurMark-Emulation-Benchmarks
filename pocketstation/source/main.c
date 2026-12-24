/* The PocketStation's side of the game: display, clock, sound. logic.c comes from ps.py */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define R32(a) (*(volatile u32*)(a))
#define IRQ_ON  R32(0x0A000008)
#define IRQ_OFF R32(0x0A00000C)
#define IRQ_ACK R32(0x0A000010)
#define T0 0x0A800000
#define T1 0x0A800010
#define DAC_ON R32(0x0D800010)
#define DAC    R32(0x0D800014)
#define LCD_MODE R32(0x0D000000)
#define LCD    ((volatile u32*)0x0D000100)

static u8 screen[128]; static u8 *to; static const u8 *from;
static volatile u32 tick; static u32 level, shape; static volatile u32 noisy;

/* what the logic calls */
#define at(y,x) (to=screen+((y)<<2)+(x))
#define put(v) (*to++=(v))
#define get() (*from++)
#define skip(n) (to+=(n))
#define src(t,h,l) (from=(t)+((h)<<8|(l)))
#define mulh(a,b) ((u8)((u32)(u8)(a)*(u8)(b)>>8))
#define neg(v) ((u8)(v)>127)
#define add2(h,l,dh,dl) do{u32 s_=((u32)(h)<<8|(l))+((u32)(dh)<<8|(dl)); (h)=(u8)(s_>>8); (l)=(u8)s_;}while(0)
u8 spr_(u8 x,u8 y,u8 p); u8 tone_(u8 v);
#define clear_() ((void)0)
#define ready_() ((void)0)
#define start_() (tick=0,sc_=0)
#define ticks_() (tick>200?200:(u8)tick)
#define tick0_() (tick=0)
#define halt_() ((void)0)
#define quiet_() tone_(255)
static void flip_(void);
#include "logic.c"

/* x and y (the lowest line) come with 32 added */
u8 spr_(u8 x,u8 y,u8 p){
    const u8*s=PICS+p*16; int bx=x-36, by=y-39, sh, n; 
    if(bx<=-8||bx>=32) return 0;
    for(n=0;n<8;n++,by++,s+=2){
        if(by<0||by>=32) continue;
        u8*q=screen+by*4; u32 w=q[0]<<24|q[1]<<16|q[2]<<8|q[3], keep=(u32)(u8)~s[0]<<24, ink=(u32)s[1]<<24;
        sh=bx;
        if(sh>=0){ keep>>=sh; ink>>=sh; } else { keep<<=-sh; ink<<=-sh; }
        w=(w&~keep)|ink; q[0]=w>>24; q[1]=w>>16; q[2]=w>>8; q[3]=w;
    }
    return 0;
}
static void flip_(void){ /* the display has its leftmost point in the lowest bit */
    const u8*q=screen; int y;
    for(y=0;y<32;y++,q+=4) LCD[y]=MIRROR[q[0]]|MIRROR[q[1]]<<8|MIRROR[q[2]]<<16|(u32)MIRROR[q[3]]<<24;
}
u8 tone_(u8 v){
    u32 p; noisy=0;
    if(v==255){ R32(T1+8)=0; DAC=0; return 0; }
    if(v>=24){ noisy=1; p=1998848/3000; } else p=(PERH[v]<<8|PERL[v])*2;
    if(R32(T1)!=p||!(R32(T1+8)&4)){ R32(T1+8)=0; R32(T1)=p; R32(T1+4)=p; R32(T1+8)=4; }
    return 0;
}
void interrupt(void){
    u32 h=R32(0x0A000000);
    if(h&0x80){ IRQ_ACK=0x80; tick++; }
    if(h&0x100){
        IRQ_ACK=0x100;
        if(noisy){ shape=shape*5+13; level=shape>>8&1; } else level^=1;
        DAC=level?0x3000:0xD000; /* 192 of 511 up and down */
    }
}
int start(void){
    R32(0x0D800008)=0x20; /* the sound part gets power */
    DAC_ON=1; DAC=0; LCD_MODE=(LCD_MODE&~0x7F)|0x40|6;
    R32(T0+8)=0; R32(T0)=124928/32-1; R32(T0+4)=124928/32-1; R32(T0+8)=5; /* 32 times a second out of 3997696 steps, 32 at a time */
    IRQ_ACK=0x180; IRQ_ON=0x180;
    main_(); return 0;
}
