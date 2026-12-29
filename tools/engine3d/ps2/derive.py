"""derive.py DREAMCAST_SOURCE OUT : writes shapes.h, art.h and main.c for the PlayStation 2 from the Dreamcast's shapes.h, art.h and benchmark.c. Only what belongs to the Dreamcast's chips is changed.
Stops with an error if a place it changes is no longer there, so a change of the Dreamcast version is never half taken over."""
import re,sys
dc=sys.argv[1]+'/'; out=sys.argv[2]+'/'
def sub(s,a,b,n=1):
    assert s.count(a)>=1,a[:60]; return s.replace(a,b,n)
def between(s,a,b,new):
    i=s.index(a); j=s.index(b,i); return s[:i]+new+s[j:]
s=open(dc+'shapes.h').read()
s=between(s,'#define FTRV(x,y,z,w)','static u32 shorts','')
s,n=re.subn(r'static inline RP moved\(.*?FTRV.*?\n','',s); assert n==1
s=sub(s,'static u32 shorts(float u,float v) { W a,b;','static u32 shorts(float u,float v) { U a,b;')
s=sub(s,'a.f[0]=u; b.f[0]=v; return (a.u[0]&0xffff0000)|b.u[0]>>16;','a.f=u; b.f=v; return (a.u&0xffff0000)|b.u>>16;')
s=between(s,'/* MAME passes over','/* a strip of n pairs', r'''static inline RP moved(float X,float Y,float Z) { const float* m=LP; float w=m[8]*X+m[9]*Y+m[10]*Z+m[11]; RP p; float iz=w>.2f?1/w:-1; p.x=(m[0]*X+m[1]*Y+m[2]*Z+m[3])*iz; p.y=(m[4]*X+m[5]*Y+m[6]*Z+m[7])*iz; p.iz=iz; return p; }
static inline void give(const RP* p,int end) { U t; vert(p->x,p->y,p->iz,unhi(p->uv),unlo(p->uv),p->c,end); }
static u32 fogged=2u<<22; /* 0: into the haze, 2: never */
/* haze from near to far in one color: the chip's own linear haze */
static void haze(float from,float to,u32 color) { fog_from=from; fog_to=to; fog_rgb=color; fogged=0; }
static void solid(u32 tcw,int us,int vs,int shadowed) { state(tcw,BL_NONE,1,0,!fogged,shadowed,0); }
''')
# tubes: the same sums in plain C
a=s.index('		float m[16]; for (int i=0;i<3;i++) { const float* v=LP+i*4; m[i]=')
b=s.index('		if (good) { RP* p=rp[now^1];',a)
s=s[:a]+r'''		float m[16]; for (int i=0;i<3;i++) { const float* v=LP+i*4; m[i]=(v[0]*wx+v[1]*wy+v[2]*wz)*r; m[4+i]=(v[0]*ux+v[1]*uy+v[2]*uz)*r2; m[12+i]=v[0]*px+v[1]*py+v[2]*pz+v[3]; }
		if (m[14]<r*1.2f*fsqrt_(LP[8]*LP[8]+LP[9]*LP[9]+LP[10]*LP[10])+.25f) { good=0; continue; } float l0=wx*LL[0]+wy*LL[1]+wz*LL[2],l1=ux*LL[0]+uy*LL[1]+uz*LL[2];
		RP* q=rp[now]; for (int i=0;i<RING;i+=step) { float x=cc[i],y=ss[i],iz=1/(m[2]*x+m[6]*y+m[14]); q[i].x=(m[0]*x+m[4]*y+m[12])*iz; q[i].y=(m[1]*x+m[5]*y+m[13])*iz; q[i].iz=iz; int s=(int)(l0*x+l1*y+ambient); q[i].c=lit[s<0?0:s>63?63:s]; }
'''+s[b:]
# shadows: the same closed solids, kept for the chip
a=s.index('static void tri3('); b=s.index('/* each shadow is a closed solid',a); s=s[:a]+s[b:]
s=sub(s,'if (bad) continue; for (int i=0;i<12;i++) { if (i==0||i==11) { vu32* h=sq2(); h[0]=i?0x81000040:0x81000000; h[1]=i?1u<<29:0; h[2]=h[3]=0; PREF(h); } tri3(q[t[i*3]],q[t[i*3+1]],q[t[i*3+2]]); } } }',
 'if (bad) continue; for (int i=0;i<36;i++) shadow_point(q[t[i]][0],q[t[i]][1],q[t[i]][2]); } }')
# models
a=s.index('static APART void model('); b=s.index('/* ---- pictures that always look at the camera',a)
s=s[:a]+r'''static APART void model(const Part* p,const Pose* o,u32 tcw,int size,int shadowed) { at(o); float near=LP[11]; if (near<-3) return; const MV* v=p->v; const u8* s=p->s; solid(tcw,size,size,shadowed);
	float a=LL[0],b=LL[1],c=LL[2],d=ambient;
	for (int k=p->n;k;k--) { int n=*s++; const MV* e=v+n; if (near<6) { int bad=0; for (const MV* t=v;t<e;t++) if (LP[8]*t->x+LP[9]*t->y+LP[10]*t->z+near<.3f) bad=1; if (bad) { v=e; continue; } } npoly+=n-2; npts+=n;
		for (;v<e;v++) { float x=v->x,y=v->y,z=v->z,iz=1/(LP[8]*x+LP[9]*y+LP[10]*z+LP[11]); int i=(int)(v->nx*a+v->ny*b+v->nz*c+v->one*d); vert((LP[0]*x+LP[1]*y+LP[2]*z+LP[3])*iz,(LP[4]*x+LP[5]*y+LP[6]*z+LP[7])*iz,iz,unhi(v->uv),unlo(v->uv),lit[i<0?0:i>63?63:i],v==e-1); } } }

'''+s[b:]
s=s.replace('usexf(); ','').replace('static void usexf(void) { float m[16]; for (int k=0;k<4;k++) { for (int i=0;i<3;i++) m[k*4+i]=LP[i*4+k]; m[k*4+3]=0; } xmtrx(m); }','static void usexf(void) { }')
s=s.replace('static void usexf(void) { float m[16];','static void usexf(void) { } /*')
open(out+'shapes.h','w').write(s)
a=open(dc+'art.h').read()
a=sub(a,'static u16 whole[6][2*256*256] __attribute__((aligned(32)));','static u16 whole[6][2*256*256];')
a=sub(a,'int k=t==TX_WALL?4:t==TX_TONGUE?5:t<TX_WALL?(int)(t-TX_SKY(0))>>17:-1;','int k=t==TX_WALL?4:t==TX_TONGUE?5:t<TX_WALL?(int)(t/0x8000):-1;')
a=sub(a,'volatile u16* t=(volatile u16*)(VR+TX_FIRE+fireside*0x8000); for (int y=0;y<128;y++) for (int x=0;x<64;x+=1) t[tw[y&63]|(tw[x]<<1)|((y>>6)<<12)]=color[heat[y][x]]; }',
 'u32 t=TX_FIRE+fireside*0x8000; for (int y=0;y<128;y++) for (int x=0;x<64;x++) put16(t,x,y,color[heat[y][x]]); changed(t,0,128); }')
a=sub(a,'vu32* q=(vu32*)(0xE1000000|(TX_LIVE(slot*2+(liveside^1))+half*512));','u32* q=(u32*)pixels(TX_LIVE(slot*2+(liveside^1)))+half*128;')
a=sub(a,'u=u+4&508; w=w+4&508; } PREF(q); } } }','u=u+4&508; w=w+4&508; } } } changed(TX_LIVE(slot*2+(liveside^1)),half,128); }')
a=sub(a,'static u32 live(int slot) { return (1u<<27)|(1u<<26)|(TX_LIVE(slot*2+liveside)>>3); }','static u32 live(int slot) { return T565(TX_LIVE(slot*2+liveside)); }')

a=re.sub(r'\tfor \(int i=0;i<256;i\+\+\) \{ u32 r=0;.*?tw\[i\]=r; \}\n','',a)
a=sub(a,'put16(TX_FONT,x,y,on?0xffff:0x0fff); }','put16(TX_FONT,x,y,on?0xffff:0x0fff); }\n\tfor (int i=0;i<NTEX;i++) if (tex[i].px) changed(TX(i),0,tex[i].h);')
# a picture every other step: the living pictures' two halves, the Dreamcast's work of two steps, both for every picture
a=sub(a,'int half=(int)(step_&1)*128; u32* q','for (int half=0;half<256;half+=128) { u32* q')
a=sub(a,'changed(TX_LIVE(slot*2+(liveside^1)),half,128); }','changed(TX_LIVE(slot*2+(liveside^1)),half,128); } }')
open(out+'art.h','w').write(a)

m=open(dc+'benchmark.c').read()
head='''/* PurMark Emulation Benchmarks: PlayStation 2. The Dreamcast version on this console: the same scenes, figures, camera, colors, order, timing and music, 600 steps a scene, one picture a step, 60 a second wanted.
   scenes.h, load.h, models.h, colormap.h, jokes.h, font.h and the music are the Dreamcast's own files; build.sh takes them from there. ps2.h is this console's way to do what the Dreamcast's chips do.
   No clock that runs in real time in an emulator: GAME FPS counts in the console's own time, as on the arcade boards. */
#define CONSOLE "PLAYSTATION 2"
#define FOOT 1.0f
#include "ps2.h"
'''
i=m.index('static float power('); m=head+m[i:]
m=sub(m,'__asm__(".section .rodata\\n.align 5\\n.globl track\\ntrack: .incbin \\"music.adp\\"\\n.align 5\\n.globl track_end\\ntrack_end:\\n.text\\n");\n#include "card.h"\n',
 '#include "ps2sound.h"\n/* the results, as the Dreamcast keeps them on its memory card; here they are not kept */\ntypedef struct { u32 magic,version,runs,score,best,check,sum; } Kept; static Kept kept; static u32 lastscore;\n/* as on the Dreamcast, so that the check number can be compared with it */\nstatic u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; for (u32 i=0;i<n;i++) h=(h^b[i])*16777619u; return h; }\n/* what a result page shows also goes into memory, where the computer that runs the game can read it: "PMRK", done, check, 4 x GAME FPS*10, 4 x lowest */\nstatic volatile u8 mark_[5+18]={\'P\',\'M\',\'R\',\'K\',1};\n')
m=sub(m,'ask(); if','if')
m=m.replace('#include "sound.h"\n','')
m=sub(m,'#include "load.h"\n','#include "load.h"\n#undef VERSION\n#undef VERSION_TEXT\n#define VERSION 2\n#define VERSION_TEXT "VERSION 2"\n')
m=m.replace('sq=(vu32*)0xE0000000; ','').replace('eol(); MARK(8); if (nshadow) { shadows(); eol(); } MARK(9)','MARK(8); if (nshadow) shadows(); MARK(9)')
m=m.replace('eol();','')
# results page: the variant for machines without a clock
a=m.index('#ifdef BOARD\n	text(280,116'); b=m.index('#else\n',a); c=m.index('#endif',b)
board=m[a+len('#ifdef BOARD\n'):b]; m=m[:a]+board+m[c+len('#endif\n'):]
# main
i=m.index('extern u32 bss0[]')
m=m[:i]+r'''int main(void) {
	start(); textures(); clay_start(); sound_start();
	int part=PART<0?0:PART,cur=-1,done=0; if (PART<0) play(0); u32 over=0,began=0,zero=ticks,begun=0,ep=0,et=0,lastp=0;
	for (;;) { u32 v=ticks; int first=PART<0&&cur<0&&v-zero<INTRO;
		if (!done&&!first&&(cur<0||(step>=STEPS&&(PART>=0||v-begun>=SLOT)))) { if (cur>=0&&PART<0&&++part==4) { part=3; done=1; total=v-began; finish(); over=ticks;
				mark_[5]=9; for (int i=0;i<4;i++) mark_[6+i]=kept.check>>(24-i*8); for (int i=0;i<4;i++) { u32 f=res[i].ticks?STEPS*600/res[i].ticks:0; mark_[10+i*2]=f>>8; mark_[11+i*2]=f; mark_[18+i]=res[i].low; } flush((void*)mark_,sizeof mark_); } if (!done) { if (cur<0) began=v; cur=part; begin(part); begun=ticks; } }
		if (PART<0&&!first&&!done&&!late&&step<STEPS&&v-begun>=SLOT) { late=1; play(48); }
		int move=!first&&!done&&step<STEPS; if (move) { logic(part); if (part==BATTLE) fire(step&1); }
		new_picture(); npoly=npts=0;
		if (first) intro(v-zero); else if (done) results(v-over); else show(part);
		draw_picture(zoom);
		while (ticks==lastp) wait_vsync(); lastp=ticks;
		if (move) { step++; Result* q=&res[part]; u32 cv=ticks; if (step==1) { *q=(Result){0,0,0,0,999,0}; et=begun; ep=0; } if (++ep==30) { u32 n=(1800+(cv-et)/2)/(cv-et); if (n<q->low) q->low=n; ep=0; et=cv; }
			if (step==STEPS) { q->ticks=ticks-begun; q->check=mixin(2166136261u,&g,sizeof g); if (q->low==999) q->low=0; } } } }
'''
# 20 pictures a second in FLIGHT and RACE, 30 in CROWD and BATTLE: three or two of the scene's steps for every picture, so that the scenes, their timing and the sums of the check stay as they are
def turn(a,b,n=1):
    global m; assert m.count(a)==n,(a,m.count(a)); m=m.replace(a,b)
turn('#include "ps2.h"\n','#include "ps2.h"\n/* vertical refreshes, and steps, for one picture of each scene */\nstatic const int PACE_[4]={3,3,2,2};\n')
turn('if (!(step&1)) liveside^=1;','liveside^=1;')
turn('int move=!first&&!done&&step<STEPS;','int move=!first&&!done&&step<STEPS,n_=cur<0?2:PACE_[cur];')
turn('if (move) { logic(part); if (part==BATTLE) fire(step&1); }','if (move) { for (int k=0;k<n_;k++) { if (k) step++; logic(part); if (part==BATTLE) fire(step&1); } step-=n_-1; }')
turn('while (ticks==lastp) wait_vsync(); lastp=ticks;','while (ticks-lastp<n_) wait_vsync(); lastp=ticks;')
turn('if (move) { step++; Result* q','if (move) { step+=n_; Result* q')
turn('if (step==1) {','if (step==n_) {')
turn('STEPS*600/res[i].ticks','STEPS*600/PACE_[i]/res[i].ticks'); turn('STEPS*600/q->ticks','STEPS*600/PACE_[i]/q->ticks')
open(out+'main.c','w').write(m)
