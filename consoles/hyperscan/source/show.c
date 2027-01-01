/* show.c : the PurMark show on the Mattel HyperScan. Everything happens in the call that comes with every new picture (30 a second); between two calls the processor waits at one place. The film: every picture of the show in codes (pack_hs.cpp), drawn into the hidden picture while the last one shows. The song: one voice of the sound chip plays it out of the memory */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
#define ZP
#define NB 10
#include "logic.h"
#include "data.h"
#define R32(a) (*(volatile u32*)(a))
#ifndef EXPECT
#define EXPECT 0
#endif
extern const u8 datafile[];
u32 report[8]; /* for tests: PMRK, where it is, check number, pictures a second x 10 (two in each), the fewest, late */
static u32 pic_[2][320*240/2]; static u8 hidden_,ready_; static u32 tick;
/* ---- the film */
typedef struct { u32 how; s32 v; } CODE; /* what a code means: where in draw() it is done, and a number for that */
static CODE A_[256+4*256],B_[23*256]; static u32 place_[1201]; static const u32* squares_; static const u8* codes_; static const u16* nums_; static u32 sum_; static u8 turn_;
static const u8* scene_; static u16 pictures_,left_;
static void draw(u32 build) { static const u32 at4[4]={0,8,4*640,4*640+8};
	if (build) { static const void* const HA[]={&&stay,&&cut,&&more_a,&&move_a,&&move_a1}; static const void* const HB[]={&&square,&&two,&&raw,&&four,&&more_b,&&move_b,&&move_b1}; const s32* p=(const s32*)build; const SCENE* s=&scenes[p[0]]; u32 i; p=(const s32*)(datafile+s->a); for (i=0;i<s->na;i++) { A_[i].how=(u32)HA[*p++]; A_[i].v=*p++; } p=(const s32*)(datafile+s->b); for (i=0;i<s->nb;i++) { B_[i].how=(u32)HB[*p++]; B_[i].v=*p++; } return; }
	{ register const u8* c=codes_; register const u16* n=nums_; u32 to=(u32)pic_[hidden_]; register s32 last=(s32)((u32)pic_[hidden_^1]-to); register const u32* pl=place_; register u32 o,q; register const CODE* e; const u32* end=place_+1200; const u32* sq=squares_; u32 k; const u32* off;
#define L4(i) { u32 a=p[0],b=p[1]; ((u32*)q)[(i)*160]=a; ((u32*)q)[(i)*160+1]=b; }
	next_a: if (pl>=end) { codes_=c; nums_=n; goto drawn; } o=to+*pl; e=A_+*c++; go_a: goto *(void*)e->how;
	more_a: e=(const CODE*)((u8*)A_+e->v)+*c++; goto go_a;
	stay: pl=(const u32*)((u8*)pl+e->v); goto next_a;
	move_a: { const u32* p=(const u32*)(o+e->v+last); u32* d=(u32*)o; k=8; do { u32 a=p[0],b=p[1],f=p[2],g=p[3]; d[0]=a; d[1]=b; d[2]=f; d[3]=g; p+=160; d+=160; } while (--k); pl++; goto next_a; }
	move_a1: { const u16* p=(const u16*)(o+e->v+last); u16* d=(u16*)o; k=8; do { u32 a=p[0],b=p[1],f=p[2],g=p[3]; d[0]=a; d[1]=b; d[2]=f; d[3]=g; a=p[4]; b=p[5]; f=p[6]; g=p[7]; d[4]=a; d[5]=b; d[6]=f; d[7]=g; p+=320; d+=320; } while (--k); pl++; goto next_a; }
	cut: off=at4; next_b: q=o+*off++; e=B_+*c++; go_b: goto *(void*)e->how;
#define NEXT_B if (off==at4+4) { pl++; goto next_a; } goto next_b;
	more_b: e=(const CODE*)((u8*)B_+e->v)+*c++; goto go_b;
	square: { const u32* p=(const u32*)((u8*)sq+e->v); L4(0) p+=2; L4(1) p+=2; L4(2) p+=2; L4(3) NEXT_B }
	move_b: { const u32* p=(const u32*)(q+e->v+last); L4(0) p+=160; L4(1) p+=160; L4(2) p+=160; L4(3) NEXT_B }
	move_b1: { const u16* p=(const u16*)(q+e->v+last); u16* d=(u16*)q; k=4; do { u32 a=p[0],b=p[1],f=p[2],g=p[3]; d[0]=a; d[1]=b; d[2]=f; d[3]=g; p+=320; d+=320; } while (--k); NEXT_B }
	raw: { u16* d=(u16*)q; k=4; do { u32 a=n[0],b=n[1],f=n[2],g=n[3]; d[0]=a; d[1]=b; d[2]=f; d[3]=g; n+=4; d+=320; } while (--k); NEXT_B }
	two: { u32 t[4],x=n[0],y=n[1],m=(u32)n[2]<<2; u32* d=(u32*)q; n+=3; t[0]=x|x<<16; t[1]=y|x<<16; t[2]=x|y<<16; t[3]=y|y<<16; k=4; do { u32 a=*(u32*)((u8*)t+(m&12)),b; m>>=2; b=*(u32*)((u8*)t+(m&12)); m>>=2; d[0]=a; d[1]=b; d+=160; } while (--k); NEXT_B }
	four: { u32 m=(u32)n[4]|(u32)n[5]<<16; u16* d=(u16*)q; k=4; do { u32 a=n[m&3],b,f,g; m>>=2; b=n[m&3]; m>>=2; f=n[m&3]; m>>=2; g=n[m&3]; m>>=2; d[0]=a; d[1]=b; d[2]=f; d[3]=g; d+=320; } while (--k); n+=6; NEXT_B }
	drawn: ; }
	{ /* what was really drawn: two points of every line go into the check number */ const u32* p=pic_[hidden_]; u32 s=sum_,x=turn_*7&127,i=240; do { s=(s<<1|s>>31)+p[x]; p+=160; x=(x+13)&127; } while (--i); sum_=s; turn_++; } ready_=1; left_--; }
static void load(u8 k) { const SCENE* s=&scenes[k]; s32 a[1]; a[0]=k; draw((u32)a); squares_=(const u32*)(datafile+s->squares); codes_=datafile+s->codes; nums_=(const u16*)(datafile+s->nums); left_=s->n; }
/* ---- words of the result page */
static void letter(u32* fb,u32 x,u32 y,u8 c,u16 v) { const u8* f=chars[c-32]; u16* d=(u16*)fb+y*320+x; u32 i,j; for (i=0;i<8;i++,d+=320) for (j=0;j<8;j++) if (f[i]>>(7-j)&1) d[j]=v; }
static void text(u32 x,u32 y,const char* s,u16 v) { for (;*s;s++,x+=8) letter(pic_[hidden_],TEXT_X+x,TEXT_Y+6+y,(u8)*s,v); }
static char* num(u16 v,u8 pt) { static char s[8]; u8 n=0,i=6; s[7]=0; do { if (pt&&n==1) s[i--]='.'; s[i--]='0'+(u8)(v%10); v/=10; n++; } while (v||(pt&&n<2)); while (n++<3) s[i--]=' '; return s+i+1; }
static char* hex(u16 a,u16 b) { static char s[9]; u8 i,d; for (i=0;i<8;i++) { u16 v=i<4?a:b; d=(u8)(v>>((3-(i&3))*4))&15; s[i]=d<10?'0'+d:'A'-10+d; } s[8]=0; return s; }
#define BONE 0xF739
#define GOLD 0xFE88
#define GREY 0xBD56
static u16 late_[4]; static u8 low_[4],worst_; static u16 miss_,count_;
static void results(void) { static const char* const nm[4]={"FLIGHT","RACE","CROWD","BATTLE"}; u8 k; ch^=(u16)(sum_>>16); ck+=(u16)sum_;
	text(0,0,"YOU HAVE BEEN MEASURED",BONE); text(0,16,"SCENE  PICTURES LOWEST",GREY); for (k=0;k<4;k++) { u16 f=(u16)(90000u/(300+late_[k])); text(0,32+12*k,nm[k],BONE); text(80,32+12*k,num(f,1),GOLD); text(144,32+12*k,num(low_[k],0),GOLD); report[4+(k>>1)]|=(u32)f<<(k&1?0:16); report[6]=report[6]<<8|low_[k]; }
	text(0,88,"FULL SPEED: 42 SECONDS",GOLD); text(0,104,"TAKE THE TIME: FROM",BONE); text(0,116,"FLIGHT TO THIS PAGE.",BONE); text(0,132,"RUN CHECK",BONE); text(80,132,hex(ch,ck),GOLD); text(0,144,(u16)(EXPECT>>16)==ch&&(u16)EXPECT==ck?"AS IT SHOULD BE":"NOT AS IT SHOULD",BONE); text(0,160,"VERSION 2",GREY); report[2]=(u32)ch<<16|ck; }
/* ---- the song: a voice with 16 bits a sample; it ends by itself */
#define SPU 0x08050000
static void song(void) { u32 a=((u32)datafile&0xFFFFFF)/2+SONG/2; R32(SPU+0x00)=a&0xFFFF; R32(SPU+0x04)=0x4000|(a>>16&63); R32(SPU+0x08)=a&0xFFFF; R32(SPU+0x0C)=64<<8|127; R32(SPU+0x14)=127; R32(SPU+0x800)=82208; R32(SPU+0x804)=0; R32(SPU+0x1004)=127; R32(SPU+0x102C)=0xFFFF; R32(SPU+0x1000)=1; }
/* ---- the clock of the show: in pictures: title page 120, then four times 15 (the last picture stays) and 300, then 15 and the result page */
static u8 scene_no,stage; static u16 wait_;
static void flip(void) { if (ready_) { R32(0x08090020)=hidden_; hidden_^=1; ready_=0; } }
static void on_picture(void) { R32(0x08010084)=1; tick++;
	switch (stage) {
	case 0: flip(); song(); wait_=119; stage=1; report[1]=1; break;
	case 1: if (--wait_==0) { wait_=15; stage=2; load(scene_no); logic_start(scene_no); worst_=30; miss_=count_=0; } break;
	case 2: if (--wait_==1) draw(0); if (!wait_) { flip(); stage=3; report[1]=2+scene_no; goto step_; } break;
	case 3: flip(); step_: logic(); logic(); if (left_) draw(0); if (R32(0x08010084)&1) { miss_++; late_[scene_no]++; } if (++count_==30) { if (30-miss_<worst_) worst_=30-miss_; miss_=count_=0; }
		if (step==600) { low_[scene_no]=worst_; if (++scene_no<4) { wait_=15; stage=4; } else { wait_=16; stage=5; } } break;
	case 4: load(scene_no); logic_start(scene_no); worst_=30; miss_=count_=0; stage=2; break;
	case 5: --wait_; if (wait_==10) { load(5); draw(0); } if (wait_==5) results(); if (!wait_) { flip(); stage=6; report[1]=9; } break; }
	report[7]=tick; }
void start(void) { u32 i,*p=pic_[0]; report[0]=0x4B524D50; for (i=0;i<320*240;i++) p[i]=0; for (i=0;i<1200;i++) place_[i]=(i/40)*640*8+(i%40)*16; hidden_=0; scene_no=0; load(4); draw(0);
	R32(0x0801002c)=0; R32(0x08010048)=0; R32(0x08010064)=0; R32(0x08010004)=0; R32(0x08010000)=0; R32(0x08070000)=(u32)pic_[0]; R32(0x08070004)=(u32)pic_[1]; R32(0x08090020)=1; R32(0x08030000)=1; R32(0x0803000c)=0; R32(0x08051034)=0xC0;
	R32(0xA00416C0)=(u32)on_picture; R32(0x08010084)=3; R32(0x08010080)=1; }
