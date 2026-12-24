/* cells.h : a picture in front is a list of the console's own small ones; for every console */
#ifndef OWN_CELLS
#ifndef obj
static void obj(u8 id,s16 x,s16 y,u8 flip) { const u8* p; u8 n,a,w; s16 cx,cy; if (y<=-CELL_H*2||y>=H) return;
#ifdef MIRRORED
	p=objl+(flip?objm:objo)[id]; flip=0;
#else
	p=objl+objo[id];
#endif
	n=*p++; a=*p++; w=*p++;
#ifdef CELL_FAST
	if (x>=0&&x<=W-32&&y>=0&&y<=H-32) { CELL_FAST return; }
#endif
	for (;n;n--,p+=3) { cx=x+(flip?w-p[0]:p[0]); cy=y+p[1]; if (cx<=-CELL_W||cx>=W||cy<=-CELL_H||cy>=H) continue; cell((s16)cx,(s16)cy,p[2],a,flip); } }
#endif
/* the line at the bottom: name of the scene and how far it is */
#ifndef stat0
typedef u16 ST;
#else
typedef u8 ST;
#endif
static const ST* const STAT[4]={stat0,stat1,stat2,stat3}; static u8 bar_n;
static void status(u8 n) { u8 i; const ST* s=STAT[n]; sc=n; for (i=0;i<W/8;i++) put_ent(i,H/8-1,s[i<1?1:i<7?i+1:i<W/8-11||i>W/8-2?1:8]); bar_n=0; }
static u8 ba,bt; /* the change to the bar, made when the picture changes */
static void bar(void) { if (bar_n<80) { bar_n+=2; ba=W/8-11+((bar_n-1)>>3); bt=8+(((bar_n-1)&7)+1); } }
#endif
/* ---- music: a step every 7 pictures; called 60 times a second */
#ifndef BEAT
#define BEAT 7
#endif
static u8 beat,step_,noise_;
static void music(void) { if (!song) { u8 i; for (i=0;i<3;i++) tone(i,0,0); noise(0); return; } if (beat==0) { u8 s=step_&31; tone(0,tune1[s],15); tone(1,tune2[song==2?31-s:s],12); tone(2,bassn[s>>1],15); if (!(s&3)) noise_=5; else if (!(s&1)) noise_=2; } else if (beat==4) { tone(0,tune1[step_&31],8); tone(1,tune2[song==2?31-(step_&31):step_&31],6); }
	if (++beat==BEAT) { beat=0; step_++; } if (bang) { bang--; noise(bang+7); } else if (noise_) { noise_--; noise(noise_+4); } else noise(0); }
