/* plat.c : screen, clock and sound of a Palm, all through calls of its system */
#include "plat.h"
extern u32 ticks_(void); extern void draw_(const void* bitmap,u16 x,u16 y); extern void sound_(void* channel,void* command,u16 no_wait); extern void awake_(void); extern void event_(void* e,s32 wait); extern u8 handle_(void* e); extern void leave(void);
static struct { s16 w,h; u16 line,flags; u8 bits,version; u16 next,rest[2]; u32 mem[(PH+HUDH)*WB/4]; } pic;	/* a picture as Palm OS wants it, a set bit is dark */
static struct { u8 cmd,rest; s32 freq; u16 time,loud; } snd; static u32 buf[(PH+HUDH)*WB/4]; static u8 was;
static u16 old;
/* the tune follows the clock whenever somebody looks at it */
u16 now(void) { u16 t=ticks_(); if ((u16)(t-old)>=2) { old+=2; if ((u16)(t-old)>50) old=t; music(); } return t; }
void show(void) { s16 i; const u32* s=buf; u32* d=pic.mem; for (i=(PH+HUDH)*WB/4;i;--i) *d++=~*s++; draw_(&pic,0,0); awake_(); }
void blank(void) { s16 i; for (i=0;i<(PH+HUDH)*WB/4;++i) buf[i]=0; show(); }
void look(u8 k) { (void)k; }
static const u16 PITCH[12]={262,277,294,311,330,349,370,392,415,440,466,494};
void voice(u8 n,u8 note,u8 loud) { u8 o=1; if (n) return; if (note==255) { if (was==255) return; was=255; snd.cmd=3; snd.freq=0; snd.time=snd.loud=0; } else { if (note==was) return; was=note; while (note>=12) { note-=12; ++o; } snd.cmd=2; snd.freq=(PITCH[note]<<o)>>1; snd.time=400; snd.loud=loud*4; } sound_(0,&snd,1); }
void drum(u8 a) { (void)a; }
/* the result page stays until the person leaves it in the way of every Palm program */
void idle(void) { static u16 e[16]; event_(e,100); if (e[0]==22) leave(); if (e[0]) handle_(e); awake_(); }
void pc_main(void) { pic.w=PW; pic.h=PH+HUDH; pic.line=WB; pic.bits=1; pic.version=1; was=255; old=ticks_(); scr=(u8*)buf; draw_init(); blank(); main_(); }
