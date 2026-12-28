/* job.h : what the main processor and the small ones tell each other */
enum { K_WATER,K_SKY,K_SCREEN,K_FIRE,K_SMOKE,K_SOUND };
typedef struct { i32 kind; float t; U32 at,at2,pal,fill[27]; } Job;
#ifdef __SPU__
typedef struct { U32 wh,w,pos,end,step; int loop,on; float l,r,e; float up,down,level,hold,rel; int upx,holdx,holddn,relx,fill; } Voice; /* as in mixer.h, where w is twice as long */
static U32 zigof(int x,int y) { U32 z=0; for (int b=0;b<3;b++) z|=(x>>b&1)<<(b*2)|(y>>b&1)<<(b*2+1); return z; }
#endif
