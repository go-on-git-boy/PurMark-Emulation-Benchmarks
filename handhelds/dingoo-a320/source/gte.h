/* gte.h : the few things the scenes ask of a geometry unit, in plain C: turn and move points, put them into the picture, tell which side of a face is seen.
   Registers have the numbers of the PlayStation's unit, because the scenes were first written for it. All whole numbers. */
static s32 gd[32],gc[32];
#define MT(r,v) (gd[r]=(s32)(v))
#define CT(r,v) (gc[r]=(s32)(v))
#define MF(r) ((u32)gd[r])
#define LW3(p) do { const u32* w_=(const u32*)(p); gd[0]=w_[0]; gd[1]=w_[1]; gd[2]=w_[2]; gd[3]=w_[3]; gd[4]=w_[4]; gd[5]=w_[5]; } while (0)
#define SW(r,p) (*(p)=(u32)gd[r])
static inline s32 sat_(s32 v) { return v>32767?32767:v<-32768?-32768:v; }
#define TURN(k,x,y,z) ((m[k*3]*(x)+m[k*3+1]*(y)+m[k*3+2]*(z))>>12)
/* one point into the picture: place in sx, distance in sz */
static inline __attribute__((always_inline)) void one_(s32 xy,s32 zz,u32* sx,s32* sz) { const s16* m=(const s16*)gc; s32 x=(s16)xy,y=xy>>16,z=(s16)zz;
	s32 a=gc[5]+TURN(0,x,y,z),b=gc[6]+TURN(1,x,y,z),c=gc[7]+TURN(2,x,y,z); a=sat_(a); b=sat_(b); s32 d=c<0?0:c>65535?65535:c; u32 h=(u32)gc[26],q=0x1FFFF; if (h<(u32)d*2) { q=((h<<16)+((u32)d>>1))/(u32)d; if (q>0x1FFFF) q=0x1FFFF; }
	s32 px=(s32)(((long long)a*(s32)q+gc[24])>>16),py=(s32)(((long long)b*(s32)q+gc[25])>>16); if (px<-1024) px=-1024; if (px>1023) px=1023; if (py<-1024) py=-1024; if (py>1023) py=1023; *sx=(px&0xFFFF)|py<<16; *sz=d; gd[9]=a; gd[10]=b; gd[11]=sat_(c); }
static void rtps(void) { u32 p; s32 z; one_(gd[0],gd[1],&p,&z); gd[12]=gd[13]; gd[13]=gd[14]; gd[14]=p; gd[16]=gd[17]; gd[17]=gd[18]; gd[18]=gd[19]; gd[19]=z; }
static void rtpt(void) { for (int i=0;i<3;i++) { u32 p; s32 z; one_(gd[i*2],gd[i*2+1],&p,&z); gd[12+i]=p; gd[17+i]=z; } }
static void nclip(void) { s32 x0=(s16)gd[12],y0=gd[12]>>16,x1=(s16)gd[13],y1=gd[13]>>16,x2=(s16)gd[14],y2=gd[14]>>16; gd[24]=x0*(y1-y2)+x1*(y2-y0)+x2*(y0-y1); }
static void mvmva(void) { const s16* m=(const s16*)gc; s32 x=(s16)gd[0],y=gd[0]>>16,z=(s16)gd[1]; for (int k=0;k<3;k++) { s32 v=TURN(k,x,y,z); gd[25+k]=v; gd[9+k]=sat_(v); } }
#define GO(c) ((c)==0x0180001?rtps():(c)==0x0280030?rtpt():(c)==0x1400006?nclip():mvmva())
