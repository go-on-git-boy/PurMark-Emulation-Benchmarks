/* sound7.c : the small processor's program. It takes the notes that the large one leaves in shared memory and gives them to the sound
   channels, and it calculates a string section by itself: 12 voices of three tones, each with a filter that opens and closes, then a room of
   eight echoes. The result runs in two rings of 2048 numbers in main memory, played by the last two channels. */
#include "regs.h"
__asm__(".section .start,\"ax\"\n.arm\n.global _start\n_start: mov r0,#0x4000000\nstr r0,[r0,#0x208]\nmsr cpsr_c,#0xD2\nldr sp,=0x380FF80\nmsr cpsr_c,#0xDF\nldr sp,=0x380FE00\nldr r0,=main\nbx r0\n.pool\n"
	/* the picture's end: takes the flag back and notes that it came, for this program and for the console's own */
	"picture: mov r0,#0x4000000\nldr r1,[r0,#0x214]\nstr r1,[r0,#0x214]\nldr r2,=0x380FFF8\nldr r3,[r2]\norr r3,r3,r1\nstr r3,[r2]\nldr r2,=came\nstr r1,[r2]\nbx lr\n.pool\n.text\n");
extern u8 picture[]; volatile u32 came;
#define CNT(v) R32(0x4000400+(v)*16)
#define SAD(v) R32(0x4000404+(v)*16)
#define TMR(v) R16(0x4000408+(v)*16)
#define PNT(v) R16(0x400040A+(v)*16)
#define LEN(v) R32(0x400040C+(v)*16)
#define RING 2048
#define PLACE 0x2390000
#define ring(k) ((volatile s16*)PLACE+(k)*RING)
#define FAST __attribute__((target("arm"),noinline))
typedef struct { u32 a,b,c,step; s32 low,band,now,want,open; } Voice7; static Voice7 vo[12];
FAST static void allow(void) { __asm__ volatile("mrs r0,cpsr\nbic r0,r0,#0x80\nmsr cpsr_c,r0":::"r0"); }
#define BLOCK 64
static s32 left_[BLOCK], right_[BLOCK]; static u32 slow; static s16 lp[8]; static u16 at[8];
static const u16 size[8]={1117,1277,1423,1557,1187,1361,1493,1613}; static s16 room[8][1616];
FAST static void voice(Voice7* v,s32* o,int n) { u32 a=v->a,b=v->b,c=v->c,s=v->step,s2=s+(s>>8),s3=s-(s>>8); s32 low=v->low,band=v->band,now=v->now,f=v->open; do { a+=s; b+=s2; c+=s3; s32 x=((s32)a>>20)+((s32)b>>20)+((s32)c>>20); now+=(v->want-now)>>9; low+=band*f>>12; s32 h=x-low-(band-(band>>2)); band+=h*f>>12; *o+++=low*(now>>8)>>10; } while (--n); v->a=a; v->b=b; v->c=c; v->low=low; v->band=band; v->now=now; }
FAST static void echoes(int k,s32* io,int n) { /* four echoes for one side, one after another */ s32 sum[BLOCK]; for (int i=0;i<n;i++) sum[i]=io[i]*2; for (int e=k*4;e<k*4+4;e++) { s16* r=room[e]; u32 p=at[e],z=size[e]; s32 l=lp[e]; for (int i=0;i<n;i++) { s32 d=r[p]; l+=(d-l)*5>>3; r[p]=(s16)((io[i]>>2)+(l*26>>5)); if (++p==z) p=0; sum[i]+=d; } at[e]=(u16)p; lp[e]=(s16)l; } for (int i=0;i<n;i++) io[i]=sum[i]>>1; }
static s32 wave7(u32 a) { a&=1023; s32 x=(s32)(a&511); x=x*(512-x)>>6; return a&512?-x:x; } /* -1024 to 1024 */
static void render(u32 from,int n) { slow++; for (int i=0;i<n;i++) left_[i]=right_[i]=0; for (int i=0;i<12;i++) { vo[i].open=900+(i>>2)*500+wave7(slow+(u32)i*85)*5/8; voice(&vo[i],i&1?left_:right_,n); } echoes(0,left_,n); echoes(1,right_,n); for (int i=0;i<n;i++) { u32 p=(from+(u32)i)&(RING-1); s32 a=left_[i],b=right_[i]; a=a>32767?32767:a<-32767?-32767:a; b=b>32767?32767:b<-32767?-32767:b; ring(0)[p]=(s16)a; ring(1)[p]=(s16)b; } }
int main(void) {
	Shared* s=SHARED; R16(0x4000304)=1; R16(0x4000504)=0x200; R16(0x4000500)=0x807F; for (int i=0;i<16;i++) CNT(i)=0; u32 used=0;
	for (int i=0;i<12;i++) { vo[i].a=vo[i].b=vo[i].c=vo[i].step=0; vo[i].low=vo[i].band=vo[i].now=vo[i].want=0; } for (int i=0;i<8;i++) { lp[i]=0; at[i]=0; for (int j=0;j<1616;j++) room[i][j]=0; } slow=0; for (int i=0;i<RING*2;i++) ring(0)[i]=0;
	/* the interrupt of the picture's end wakes this processor. It is really answered: an emulator may not wake a processor whose interrupts are off */
	R32(0x4000210)=0; s->busy7=0; s->awake=0x37; int on=0; u32 made=0,played=0; u16 last=0;
	for (;;) { while (R16(0x4000006)>=192) ; while (R16(0x4000006)<192) ; u16 t0=R16(0x4000100);
		if (s->awake==0x38&&!on) { on=1; for (int k=0;k<2;k++) { SAD(14+k)=PLACE+(u32)k*RING*2; TMR(14+k)=(u16)-1024; PNT(14+k)=0; LEN(14+k)=RING/2; CNT(14+k)=44u|(k?112u:16u)<<16|1u<<27|1u<<29|1u<<31; } R16(0x4000102)=0; R16(0x4000100)=0; R16(0x4000102)=0x83; last=0; made=700; t0=0; }
		while (s->awake==0x38&&s->read!=s->write) { u32 r=s->read&63,v=s->ev[r].voice&31,w=s->ev[r].wave&15,loud=s->ev[r].loud,side=s->ev[r].side; u32 c=loud|side<<16;
			if (v>=16) { v-=16; if (v<12) { if (s->ev[r].timer) vo[v].step=s->ev[r].timer; vo[v].want=(s32)(loud<<14); } }
			else if (!loud) { CNT(v)=0; used&=~(1u<<v); } else if (w<3&&(used>>v&1)&&(CNT(v)>>31)) { TMR(v)=(u16)-s->ev[r].timer; CNT(v)=c|1u<<27|0u<<29|1u<<31; }
			else { CNT(v)=0; SAD(v)=s->wave[w]; TMR(v)=(u16)-s->ev[r].timer; PNT(v)=0; LEN(v)=s->len[w]/4; CNT(v)=c|(w<3?1u:2u)<<27|1u<<31; if (w<3) used|=1u<<v; else used&=~(1u<<v); }
			s->read=s->read+1; }
		if (on) { u16 now=R16(0x4000100); played+=(u16)(now-last); last=now; /* two of these are one number played */ if ((s32)(made-played/2)<64) made=played/2+64; for (int k=0;k<6&&(s32)(made-played/2)<900;k++) { render(made,BLOCK); made+=BLOCK; } s->busy7=(s->busy7*7+(u32)(u16)(R16(0x4000100)-t0)*100/547)/8; } } }
