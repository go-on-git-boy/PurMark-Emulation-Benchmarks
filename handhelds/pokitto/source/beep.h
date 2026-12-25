/* beep.h : the sound of the small game: note(v) once a step (0 nothing, 1 to 23 a note, from 24 on a bang), beep() gives the next point, FS points a second */
#ifndef FS
#define FS 11025
#endif
static const u16 HZS[24]={0,262,277,294,311,330,349,370,392,415,440,466,494,523,554,587,622,659,698,740,784,831,880,932};
static u32 pa,pb,pc,sa,sb,sc3,noise_r=1; static s32 va,vb,vn; static int bangs;
static void note(u8 v) { if (!v) { va=vb=vn=0; return; } if (v<24) { sa=(u32)HZS[v]*(0xffffffffu/FS); sb=sa/4; sc3=sa+(sa>>8); va=5200*16; if (++bangs&1) vb=6000*16; vn=0; } else { vn=(v>60?60:v)*150*16; } }
static s16 beep(void) { pa+=sa; pb+=sb; pc+=sc3; va-=va>>11; vb-=vb>>12; vn-=vn>>10; if (!(pb&3)) noise_r=noise_r*1103515245u+12345u; noise_r=noise_r*1103515245u+12345u; s32 o=0,a=va>>4,b=vb>>4,n=vn>>4;
	o+=(pa>>31)?a:-a; o+=((pc>>30)==3)?a:-a/3; { s32 t=(s32)(pb>>16)-32768; t=t<0?-t:t; o+=(t-16384)*b>>14; } o+=(s32)((noise_r>>16)&255)*n/128-n; return (s16)(o>32767?32767:o<-32767?-32767:o); }
