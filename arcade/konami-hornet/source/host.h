/* host.h : the maker, runs on a PC: makes all pictures, models and tables and plays the whole game once for the check number */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define ROMWORDS 0x200000 /* 8 of the 16 MB of the ROM for pictures and models */
static u32 rom[ROMWORDS]; static u32 at=TEXTURES*PICWORDS; static u8 data[DATASIZE]; static int nmodel=1,nland,triangles,most,most_points,things; static int count[MODELS+LANDS]; static int tex,state; /* a table's number: where the model is, how to draw it, its picture */
#define ENTRY (at|(u32)(state>>3&7)<<24|(u32)tex<<28)
static void be16(u32 a,u32 v) { data[a]=v>>8; data[a+1]=v; } static void be32(u32 a,u32 v) { be16(a,v>>16); be16(a+2,v); }
static u32 now; u32 stage_time(void) { return now; } void stage_idle(void) { now+=1000; } const char* stage_name(void) { return "HOST"; } void stage_finish(void) { }
void stage_show(void) { now+=34240; if (things>most) most=things; things=0; }
static void put(u32 v) { if (at>=ROMWORDS) { fprintf(stderr,"ROM full\n"); exit(1); } rom[at++]=v; } static void putf(float f) { u32 v; memcpy(&v,&f,4); put(v); }
/* a model: 1 if light falls on it, how many points and triangles; the points; three places of points for each triangle */
static void head(int lit,int np,int ni,float size) { if (np>1024) { fprintf(stderr,"too many points\n"); exit(1); } if (np>most_points) most_points=np; put(lit); put(np); put(ni/3); putf(size*1.6f); /* a bit more than needed: 1.2 as models are drawn larger, 1.27 as the sides of the view lean */ triangles+=ni/3; } static void body(const u16* I,int ni) { int i; for (i=0;i<ni;++i) put(0x2A000+I[i]*16); }
static float ball(const float* p,int n,int step) { float m=0; for (;n--;p+=step) { float d=p[0]*p[0]+p[1]*p[1]+p[2]*p[2]; if (d>m) m=d; } return sqrtf(m); } static int points(const u16* I,int ni) { int i,m=0; for (i=0;i<ni;++i) if (I[i]>=m) m=I[i]+1; return m; } static void colour(u32 c) { putf((c&255)/255.f); putf((c>>8&255)/255.f); putf((c>>16&255)/255.f); }
int stage_model(const P3* P,const u16* I,int ni,u32 solid) { int i,n=points(I,ni); be32(AT_MODEL+nmodel*4,ENTRY); count[nmodel]=ni/3; head(1,n,ni,ball(&P->x,n,8)); for (i=0;i<n;++i,++P) { putf(P->x); putf(P->y); putf(P->z); putf(P->nx); putf(P->ny); putf(P->nz); colour(0xFFFFFF); putf(P->s*256); putf(P->t*256); } body(I,ni); return nmodel++; }
int stage_parts(const P3* P,const u32* c,const u16* I,int ni) { int i,n=points(I,ni); if (nland>=LANDS) exit(9); be32(AT_LAND+nland*4,ENTRY); count[MODELS+nland]=ni/3; head(1,n,ni,ball(&P->x,n,8)); for (i=0;i<n;++i,++P) { putf(P->x); putf(P->y); putf(P->z); putf(P->nx); putf(P->ny); putf(P->nz); colour(c[i]); putf(P->s*256); putf(P->t*256); } body(I,ni); return nland++; }
int stage_land(const V* v,const u16* I,int ni) { int i,n=points(I,ni); if (nland>=LANDS) exit(9); if (!ni) { be32(AT_LAND+nland*4,0); return nland++; } be32(AT_LAND+nland*4,ENTRY); count[MODELS+nland]=ni/3; head(0,n,ni,ball(&v->x,n,6)); for (i=0;i<n;++i,++v) { putf(v->x); putf(v->y); putf(v->z); colour(v->c); putf(v->s*256); putf(v->t*256); } body(I,ni); return nland++; }
void stage_eye(const float* m) { } void stage_light(int plain) { } void stage_state(int id,int how) { tex=id; state=how; } void stage_clear(u32 c) { } void stage_fog(u32 c,int from,int to) { }
void stage_mesh(int id,const float* m,u32 c,int bright) { things+=count[id]; } void stage_put(int id,const float* m,int s) { things+=count[MODELS+id+s]; } void stage_shadow(int id,float x,float y,float z) { things+=2; }
void stage_card(float x,float y,float z,float w,float h,int mirrored,u32 c) { things+=2; } void stage_area(int x,int y,int w,int h,u32 c) { things+=2; } void stage_letter(int n,int x,int y,int k,u32 c) { things+=2; }
void stage_noise(int loud) { } void stage_quiet(void) { } void stage_play(void) { }
void host_table(int n,const void* p,int bytes) { static const u32 to[4]={AT_SINE,AT_SINE12,AT_HEIGHTS,AT_ROAD}; int i; if (n==0||n==3) for (i=0;i<bytes;i+=4) be32(to[n]+i,(u32)(s32)lrintf(*(const float*)((const char*)p+i)*65536)); else for (i=0;i<bytes;i+=2) be16(to[n]+i,*(const u16*)((const char*)p+i)); }
/* pictures: 5 6 5 bits, or 4 for each colour and how solid, with all halves */
void host_picture(int id,const u32* P) { static u32 q[65536]; int hole=id==4||id==7||id==8||id==9,w,x,y,c; u32* o=rom+id*PICWORDS; memcpy(q,P,sizeof q); for (w=256;w;w>>=1) { for (y=0;y<w*w;y+=w>1?2:1) { u32 v[2]; for (x=0;x<2;++x) { u32 p=q[w>1?y+x:0]; v[x]=hole?(p>>28)<<12|(p>>4&15)<<8|(p>>12&15)<<4|(p>>20&15):(p>>3&31)<<11|(p>>10&63)<<5|(p>>19&31); } *o++=v[0]|v[1]<<16; }
	for (y=0;y<w/2;++y) for (x=0;x<w/2;++x) { u32 r=0; for (c=0;c<32;c+=8) r|=((q[y*2*w+x*2]>>c&255)+(q[y*2*w+x*2+1]>>c&255)+(q[(y*2+1)*w+x*2]>>c&255)+(q[(y*2+1)*w+x*2+1]>>c&255)+2>>2)<<c; q[y*(w/2)+x]=r; } } if (o-rom!=(id+1)*PICWORDS) { fprintf(stderr,"picture %d\n",id); exit(1); } }
static void save(const char* n,const void* d,size_t l) { FILE* f=fopen(n,"wb"); fwrite(d,1,l,f); fclose(f); }
/* the tune, at 44100 a second, left and right one after the other, then the noise. The sound chip wants all bits but the first of numbers below 0 turned round */
#define TUNE 188160
static u16 wave[TUNE*2+24000]; static u16 number(float v) { s32 s=lrintf(v); s=s>32767?32767:s<-32767?-32767:s; return s<0?s^0x7FFF:s; }
void stage_tune(const s16* t,int n,const s16* b,int m) { int i,c; float top=1; n/=2; if (n*2!=TUNE||m!=12000) exit(3); for (i=0;i<n*2;++i) if (fabsf(t[i])>top) top=fabsf(t[i]); for (c=0;c<2;++c) for (i=0;i<TUNE;++i) { const s16* q=t+c; int k=i>>1; float A=q[((k+n-1)%n)*2],B=q[k*2],C=q[((k+1)%n)*2],D=q[((k+2)%n)*2]; wave[c*TUNE+i]=number((i&1?(B+C)*.5625f-(A+D)*.0625f:B)*28000/top); } top=1; for (i=0;i<m;++i) if (fabsf(b[i])>top) top=fabsf(b[i]); for (i=0;i<m*2;++i) wave[TUNE*2+i]=number((i&1&&i<m*2-1?(b[i>>1]+b[(i>>1)+1])*.5f:b[i>>1])*32000/top); }
u32 host_check(void); int main(void) { FILE* f; game(); fprintf(stderr,"%d models, %d pieces of land, at most %d points in one, %d triangles in ROM, %u of %u words, at most %d triangles sent in a picture, check %08X\n",nmodel-1,nland,most_points,triangles,at,ROMWORDS,most,host_check()); f=fopen("dsp.bin","rb"); fread(data+AT_DSP,1,DATASIZE-AT_DSP,f); fclose(f);
	{ u8* o=malloc(at*4); u32 i; for (i=0;i<at;++i) { o[i*4]=rom[i]>>24; o[i*4+1]=rom[i]>>16; o[i*4+2]=rom[i]>>8; o[i*4+3]=rom[i]; } save("models.bin",o,at*4); } save("data.bin",data,sizeof data); { u8* o=malloc(sizeof wave); u32 i; for (i=0;i<sizeof wave/2;++i) { o[i*2]=wave[i]; o[i*2+1]=wave[i]>>8; } save("wave.bin",o,sizeof wave); } return 0; }
