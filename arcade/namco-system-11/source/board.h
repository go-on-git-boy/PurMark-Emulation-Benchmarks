/* board.h : what the Namco boards have instead of the PlayStation's sound chip: 32 voices that play plain samples (C352), served by a small processor. The game writes pairs of
   register and value into memory both can see; the rise and fall of a note, which the PlayStation's chip does itself, is counted here */
#if BOARD==11
#define SHARED 0x1FA04000
#else
#define SHARED 0x1F080000
#endif
#define SH(a) (*(vu16*)(SHARED|(a)))
static u32 sput; static void cw(int r,int v) { SH(0x100+sput)=r; SH(0x102+sput)=v; sput=sput+4&0xFFF; }
static void sdone(void) { SH(0)=sput; }
typedef struct { s16 l,r,env,up,stay,sus,off; } Voice; static Voice vc[24];
/* how a note goes: rise and fall in each thirtieth of a second, in 4096ths */
static void key(int v,int s,int p,int l,int r,int a1,int a2) { Voice* q=&vc[v]; q->l=l>>5>255?255:l>>5; q->r=r>>5>255?255:r>>5; int loop=s<3; q->env=a1==0xAE8F?300:4096; q->up=a1==0xAE8F?500:0; q->stay=!loop?4096:a1==0xAE8F?4040:a1==0x88C8?3900:3650; q->sus=1; int f=p*8; if (f>0xFFFF) f=0xFFFF; u32 at=wave_at[s],e=wave_at[s+1]-1; int b=v*16;
	cw(b+6,0); cw(b,(q->l*q->env>>12)<<8|q->r*q->env>>12); cw(b+4,f); cw(b+8,WAVEBANK+(at>>16)); cw(b+10,at&0xFFFF); cw(b+12,e&0xFFFF); cw(b+14,at&0xFFFF); cw(b+6,0x4000|(loop?2:0)); cw(0x404,1); }
static void breathe(void) { for (int v=0;v<24;v++) { Voice* q=&vc[v]; if (!q->sus) continue; if (q->up) { q->env+=q->up; if (q->env>=4096) { q->env=4096; q->up=0; } } else if (q->stay==4096) continue; else q->env=q->env*q->stay>>12; if (q->env<24) { q->env=0; q->sus=0; } cw(v*16,(q->l*q->env>>12)<<8|q->r*q->env>>12); } sdone(); }
static void sound(void) { sput=0; SH(0)=0; for (int i=0;i<2000000&&SH(2)!=0;i++); for (int v=0;v<32;v++) for (int r=0;r<16;r+=2) cw(v*16+r,r==6?0x2000:0); cw(0x400,0); cw(0x404,1); sdone(); }
static void volume(int v) { }
static void silence(void) { for (int v=0;v<24;v++) { vc[v].sus=0; cw(v*16,0); } sdone(); }
