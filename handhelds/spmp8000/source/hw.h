/* hw.h : the console's own part. The program paints what is behind; what is in front is painted by the console's own routine for pictures with a colour that is left out. The console calls nothing by itself: its clock is asked */
typedef signed int s32;
#define COLOR(r,g,b) (u16)((r)<<11|(g)<<6|(b))
extern u32* functions; /* the list of the console's routines */
#define CALL(n) ((u32 (*)())functions[(n)/4])
static u16* fb_;
#define FB_ fb_
static u16 ticks(void) { return (u16)(CALL(0x124)()*3/50); }
#define tick ticks()
/* 320 points: twenty times eight words */
#define COPYLINE(o,p) { u32 n=5; __asm__ volatile("1:\n ldmia %1!,{r3-r10}\n stmia %0!,{r3-r10}\n ldmia %1!,{r3-r10}\n stmia %0!,{r3-r10}\n ldmia %1!,{r3-r10}\n stmia %0!,{r3-r10}\n ldmia %1!,{r3-r10}\n stmia %0!,{r3-r10}\n subs %2,%2,#1\n bne 1b":"+r"(o),"+r"(p),"+r"(n)::"r3","r4","r5","r6","r7","r8","r9","r10","cc","memory"); }
#define ROOMLINE(o,a,b) { u32 n=5; register u32 A __asm__("r3")=a; register u32 B __asm__("r4")=b; __asm__ volatile("mov r5,r3\n mov r6,r4\n mov r7,r3\n mov r8,r4\n mov r9,r3\n mov r10,r4\n1:\n stmia %0!,{r3-r10}\n stmia %0!,{r3-r10}\n stmia %0!,{r3-r10}\n stmia %0!,{r3-r10}\n subs %1,%1,#1\n bne 1b":"+r"(o),"+r"(n):"r"(A),"r"(B):"r5","r6","r7","r8","r9","r10","cc","memory"); }
#define OWN_PAINT
typedef struct { u16 x,y,w,h; } RECT; static u8 image_[96];
#define PAINT(l) { RECT r; s16 at[2]; r.x=r.y=0; r.w=r.h=(u16)thing_[(l->p>>1)*5+2]; at[0]=l->x; at[1]=l->y; CALL(0xB8)((u32)image_[l->p],&r,at); }
static void music_(void);
static void flip_(void) { CALL(0xC8)(); music_(); }
#define OWN_SOUND
#include "fb.h"
/* ---- sound: two tunes as lists of notes for the console's own instruments, and a noise */
typedef struct { u32 at,size; } SOUND; static SOUND tune_[2],noise_; static u8 plays,bang_n;
static void music_(void) { if (song!=plays) { if (plays) CALL(0xE8)(2); plays=song; if (song) CALL(0xDC)(2,1,&tune_[song-1]); } if (bang_n) bang_n--; else if (bang) { CALL(0xDC)(1,1,&noise_); bang_n=9; } bang=0; }
static const struct { char name[16]; u32 at; } LIST[4]={{"tune1.mid",(u32)(datafile+TUNE1)},{"tune2.mid",(u32)(datafile+TUNE2)},{"noise.wav",(u32)(datafile+NOISE)},{"TAEND",0}};
void game(void);
void start(void) { u32 in[8]; u8 i,k; CALL(0x38)(); CALL(0x90)(320,240); fb_=(u16*)CALL(0x94)();
	for (i=0;i<sizeof thing_/4/5;i++) for (k=0;k<2;k++) { in[0]=(u32)(datafile+THINGS+thing_[i*5+k]); in[1]=thing_[i*5+2]*0x10001; in[2]=0; in[3]=0; in[4]=0; in[5]=0; in[6]=0; CALL(0x14)(in,&image_[i*2+k]); }
	CALL(0x3C)(0xCC); CALL(0xD4)(5,LIST); CALL(0xD8)("tune1.mid",&tune_[0]); CALL(0xD8)("tune2.mid",&tune_[1]); CALL(0xD8)("noise.wav",&noise_); game(); }
/* what the compiler asks for; there is no divider */
typedef struct { u32 q,r; } QR;
static QR qr(u32 a,u32 b) { QR o; u32 q=0,k=1; if (!b) { o.q=0; o.r=a; return o; } while (b<a&&!(b>>31)) { b<<=1; k<<=1; } while (k) { if (a>=b) { a-=b; q|=k; } b>>=1; k>>=1; } o.q=q; o.r=a; return o; }
u32 __aeabi_uidiv(u32 a,u32 b) { return qr(a,b).q; }
s32 __aeabi_idiv(s32 a,s32 b) { u32 q=qr(a<0?-a:a,b<0?-b:b).q; return (a^b)<0?-(s32)q:(s32)q; }
unsigned long long __aeabi_uidivmod(u32 a,u32 b) { QR o=qr(a,b); return (unsigned long long)o.r<<32|o.q; }
unsigned long long __aeabi_idivmod(s32 a,s32 b) { QR o=qr(a<0?-a:a,b<0?-b:b); u32 q=(a^b)<0?-o.q:o.q,r=a<0?-o.r:o.r; return (unsigned long long)r<<32|q; }
void __aeabi_memcpy(u8* o,const u8* p,u32 n) { while (n--) *o++=*p++; }
void __aeabi_memcpy4(u8* o,const u8* p,u32 n) { __aeabi_memcpy(o,p,n); }
void __aeabi_memclr(u8* o,u32 n) { while (n--) *o++=0; }
void __aeabi_memclr4(u8* o,u32 n) { __aeabi_memclr(o,n); }
