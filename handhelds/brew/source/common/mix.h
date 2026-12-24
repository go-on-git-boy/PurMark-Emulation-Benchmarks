/* mix.h : the sound for systems that ask for so many points. FS: points a second. The game writes down what each step starts; mixed() plays that a step at a time,
   in even spaces also where the pictures come slowly. */
static struct { const s8* w; u32 at,add,len; int loop,l,r,wave; } vo[VOICES]; static u32 half12[12],cent[16];
typedef struct { s16 tone; u8 v,w,loud,side; } Ev; static Ev ev[1024]; static u32 evto[64]; static volatile u32 evn,made; static u32 evdone,played; static int left_;
static u32 pitch(int t) { int o=0; while (t<0) { t+=192; o--; } while (t>=192) { t-=192; o++; } u32 f=(u32)((u64)half12[t>>4]*cent[t&15]>>16); return o<0?f>>-o:f<<o; } /* 65536 = as it is */
static void s_play(int v,int w,int tone,int loud,int side) { Ev* e=&ev[evn&1023]; e->v=(u8)v; e->w=(u8)w; e->tone=(s16)tone; e->loud=(u8)loud; e->side=(u8)side; evn++; }
static void stepsound(void) { evto[made&63]=evn; made++; }
static void start1(const Ev* e) { int v=e->v,w=e->w; if (!e->loud) { vo[v].w=0; vo[v].wave=-1; return; } u32 p=pitch(e->tone); vo[v].add=w<3?(u32)((u64)p*(440*LOOPLEN)/FS):(u32)((u64)p*16384/FS); vo[v].l=e->loud*(127-e->side)/40; vo[v].r=e->loud*e->side/40; if (!(w<3&&vo[v].wave==w&&vo[v].w)) { vo[v].at=0; vo[v].len=(u32)wlen[w]<<16; vo[v].loop=w<3; vo[v].wave=w; vo[v].w=wave[w]; } }
static void mix_ready(void) { half12[0]=65536; for (int i=1;i<12;i++) half12[i]=(u32)((u64)half12[i-1]*69433>>16); cent[0]=65536; for (int i=1;i<16;i++) cent[i]=(u32)((u64)cent[i-1]*65773>>16); for (int i=0;i<VOICES;i++) vo[i].wave=-1; }
/* n points to each side, every gap-th place */
HOT static void mixed(s16* l,s16* r,int n,int gap) { while (n>0) { if (left_<=0) { left_+=FS/60; u32 m=made; while (played!=m) { u32 to=evto[played&63]; for (;evdone!=to;evdone++) start1(&ev[evdone&1023]); played++; if (m-played<12) break; } } int k=n>left_?left_:n; if (k>128) k=128; n-=k; left_-=k; s32 m[256]; memset(m,0,sizeof m);
	for (int v=0;v<VOICES;v++) if (vo[v].w) { const s8* w=vo[v].w; u32 at=vo[v].at,add=vo[v].add; s32 a=vo[v].l,b=vo[v].r; if (vo[v].loop) { for (int i=0;i<k;i++) { s32 s=w[at>>16&(LOOPLEN-1)]; m[i*2]+=s*a; m[i*2+1]+=s*b; at+=add; } } else for (int i=0;i<k;i++) { if (at>=vo[v].len) { vo[v].w=0; break; } s32 s=w[at>>16]; m[i*2]+=s*a; m[i*2+1]+=s*b; at+=add; } vo[v].at=at; }
	for (int i=0;i<k;i++) { s32 s=m[i*2]>>1,t=m[i*2+1]>>1; if (r) { *l=(s16)(s>32767?32767:s<-32768?-32768:s); *r=(s16)(t>32767?32767:t<-32768?-32768:t); r+=gap; } else { s=(s+t)/2; *l=(s16)(s>32767?32767:s<-32768?-32768:s); } l+=gap; } } }
