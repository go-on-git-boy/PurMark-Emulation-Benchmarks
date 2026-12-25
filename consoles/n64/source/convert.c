/* convert.c : runs on the computer that builds. Lets the Dreamcast game calculate its own pictures (dc/pictures.h) and makes them small enough for the Nintendo 64, and turns its models (dc/models.h) into points and ready-made orders for this graphics chip */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned u32; typedef unsigned short u16; typedef unsigned char u8; typedef short s16;
#define APART
#include "dc/font.h"
#include "dc/thin.h"
#include "dc/numbers.h"
#include "dc/colors.h"
#define VR 0
static u16 mem[256][65536]; static u16 tw[256]; static u32 twid(int x,int y) { return 0; } static void put16(u32 t,int x,int y,u32 c) { mem[t>>15&255][y*256+x]=c; }
#define PIC(t) mem[(t)>>15&255]
#include "dc/colormap.h"
#define fire fire_
#define volatile
#include "dc/pictures.h"
#undef volatile
typedef struct { float x,y,z; u32 uv; float nx,ny,nz,one; } MV; typedef struct { const MV* v; const u8* s; int n; float at[3]; } Part;
#include "dc/models.h"
/* ---- pictures ---- */
typedef struct { float r,g,b,a; } Col;
static Col c5(u16 v) { return (Col){(v>>11)/31.f,(v>>5&63)/63.f,(v&31)/31.f,1}; } static Col c4(u16 v) { return (Col){(v>>8&15)/15.f,(v>>4&15)/15.f,(v&15)/15.f,(v>>12)/15.f}; }
static Col im[4096*4]; static int W,H;
/* a part of w0 by h0 points of a picture becomes w by h: every new point is the mean of what it covers */
static int sharp; /* takes single points instead of the average, so that a rough surface stays rough */
static void take(const u16* p,int x0,int y0,int w0,int h0,int w,int h,int four) { W=w; H=h; int fx=w0/w,fy=h0/h; for (int y=0;y<h;y++) for (int x=0;x<w;x++) { Col s={0}; for (int j=0;j<fy;j++) for (int i=0;i<fx;i++) { if (sharp&&(i||j)) continue; u16 v=p[(y0+y*fy+j)*256+x0+x*fx+i]; Col c=four?c4(v):c5(v); float a=c.a+1e-4f; s.r+=c.r*a; s.g+=c.g*a; s.b+=c.b*a; s.a+=a; } im[y*w+x]=(Col){s.r/s.a,s.g/s.a,s.b/s.a,s.a/(fx*fy)}; } }
static int c16(Col c) { int r=c.r*31+.5f,g=c.g*31+.5f,b=c.b*31+.5f; r=r>31?31:r; g=g>31?31:g; b=b>31?31:b; return r<<11|g<<6|b<<1|(c.a>.5f); }
static void bytes(const char* n,const u8* b,int k) { printf("static const u8 tx_%s[] ALIGN16={",n); for (int i=0;i<k;i++) printf("%d,",b[i]); puts("};"); }
static void words(const char* n,const u16* b,int k) { printf("static const u16 %s[] ALIGN16={",n); for (int i=0;i<k;i++) printf("%d,",b[i]); puts("};"); }
/* 16 colours, found by moving each to the middle of what is nearest to it. A see-through point gets the last one */
static void ci4(const char* n) { int N=W*H,holes=0; static Col p[16]; static u8 id[16384]; for (int i=0;i<N;i++) holes|=im[i].a<.5f; int K=holes?15:16; float lo=9,hi=-9; for (int i=0;i<N;i++) if (im[i].a>=.5f) { float l=im[i].r+im[i].g+im[i].b; if (l<lo) lo=l; if (l>hi) hi=l; }
	for (int k=0;k<K;k++) { float want=lo+(hi-lo)*k/(K-1),bd=1e9; for (int i=0;i<N;i++) if (im[i].a>=.5f) { float d=fabsf(im[i].r+im[i].g+im[i].b-want); if (d<bd) bd=d,p[k]=im[i]; } }
	for (int it=0;it<24;it++) { Col s[16]={0}; for (int i=0;i<N;i++) { if (im[i].a<.5f) { id[i]=15; continue; } float bd=1e9; for (int k=0;k<K;k++) { float a=p[k].r-im[i].r,b=p[k].g-im[i].g,c=p[k].b-im[i].b,d=a*a*3+b*b*4+c*c*2; if (d<bd) bd=d,id[i]=k; } Col* q=s+id[i]; q->r+=im[i].r; q->g+=im[i].g; q->b+=im[i].b; q->a++; } for (int k=0;k<K;k++) if (s[k].a) p[k]=(Col){s[k].r/s[k].a,s[k].g/s[k].a,s[k].b/s[k].a,1}; }
	u8 o[8192]; for (int i=0;i<N;i+=2) o[i/2]=id[i]<<4|id[i+1]; bytes(n,o,N/2); u16 q[16]; for (int k=0;k<16;k++) q[k]=c16(p[k]); if (holes) q[15]=0; char s[40]; sprintf(s,"pl_%s",n); words(s,q,16); }
static void rgba16(const char* n) { static u16 o[4096]; for (int i=0;i<W*H;i++) o[i]=c16(im[i]); char s[40]; sprintf(s,"tx_%s",n); words(s,o,W*H); }
static u32 c32(Col c) { return (u32)(c.r*255+.5f)<<24|(u32)(c.g*255+.5f)<<16|(u32)(c.b*255+.5f)<<8|255; }
/* 16 steps between two colours that the program gives to the chip: for pictures in shades of one colour */
static void i4(const char* n) { float lo=9,hi=-9; Col a={0},b={0}; for (int i=0;i<W*H;i++) { float l=im[i].r+im[i].g+im[i].b; if (l<lo) lo=l,a=im[i]; if (l>hi) hi=l,b=im[i]; } u8 o[8192]; for (int i=0;i<W*H;i+=2) { int q[2]; for (int k=0;k<2;k++) q[k]=(im[i+k].r+im[i+k].g+im[i+k].b-lo)/(hi-lo)*15+.5f; o[i/2]=q[0]<<4|q[1]; } bytes(n,o,W*H/2); printf("#define DARK_%s 0x%08Xu\n#define LIGHT_%s 0x%08Xu\n",n,c32(a),n,c32(b)); }
static void alpha4(const char* n) { u8 o[8192]; for (int i=0;i<W*H;i+=2) { int a=im[i].a*15+.5f,b=im[i+1].a*15+.5f; o[i/2]=a<<4|b; } bytes(n,o,W*H/2); }
/* ---- models ---- */
enum { M_FUR,M_IRIS,M_GRID,M_WHITE,M_WOUND,M_CELLS,M_CAR };
typedef struct { s16 x,y,z,s,t; signed char n[4]; } V; static V vs[32]; static int nv,nt,vn,vtn,dn; static struct { int a,b,c; } tr[400]; static char dl[1<<22],vt[1<<22]; static const char* cur; static int points,faces;
#define OUT(...) (dn+=sprintf(dl+dn,__VA_ARGS__))
static void flushb(void) { if (!nv) return; OUT("{0x%08Xu,(u32)(%s_v+%d)},",0x01000000|nv<<12|nv<<1,cur,vn); for (int i=0;i<nv;i++) vtn+=sprintf(vt+vtn,"{%d,%d,%d,0,%d,%d,{%d,%d,%d,255}},",vs[i].x,vs[i].y,vs[i].z,vs[i].s,vs[i].t,vs[i].n[0]&255,vs[i].n[1]&255,vs[i].n[2]&255); vn+=nv; for (int i=0;i<nt;i+=2) if (i+1<nt) OUT("{0x%08Xu,0x%08Xu},",0x06000000|tr[i].a<<17|tr[i].b<<9|tr[i].c<<1,tr[i+1].a<<17|tr[i+1].b<<9|tr[i+1].c<<1); else OUT("{0x%08Xu,0},",0x05000000|tr[i].a<<17|tr[i].b<<9|tr[i].c<<1); points+=nv; faces+=nt; nv=nt=0; }
static void face(const V* q) { int id[3]; for (int pass=0;pass<2;pass++) { int k=nv,bad=0; for (int i=0;i<3;i++) { int j=0; for (;j<k;j++) if (!memcmp(&vs[j],&q[i],sizeof(V))) break; if (j==k) { if (k==32) { bad=1; break; } vs[k++]=q[i]; } id[i]=j; } if (!bad) { nv=k; break; } flushb(); } if (id[0]==id[1]||id[1]==id[2]||id[0]==id[2]) return; tr[nt].a=id[0]; tr[nt].b=id[1]; tr[nt++].c=id[2]; }
/* the small memory of the chip holds 32 points: always take the triangle next that needs the fewest new ones */
static V bag[8000][3]; static u8 used[8000]; static int nbag; static void keep(const V* q) { if (memcmp(q,q+1,sizeof*q)&&memcmp(q+1,q+2,sizeof*q)&&memcmp(q,q+2,sizeof*q)) memcpy(bag[nbag++],q,3*sizeof*q); }
static void order(void) { memset(used,0,sizeof used); for (int left=nbag;left;) { int best=-1,need=4; for (int i=0;i<nbag&&need>0;i++) { if (used[i]) continue; int n=3; if (nv) for (int e=0;e<3;e++) for (int j=0;j<nv;j++) if (!memcmp(&vs[j],&bag[i][e],sizeof(V))) { n--; break; } if (n<need) need=n,best=i; } if (nv+need>32||(nv>28&&need==3)) { flushb(); continue; } face(bag[best]); used[best]=1; left--; } flushb(); nbag=0; }
static float half(u32 h) { union { u32 u; float f; } q={h<<16}; return q.f; }
static u16 carcol[2048]; static int ncar; static int carcolor(float u,float v) { int x=(int)(u*256)&255,y=(int)(v*256)&255; u16 c=colormap[y*256+x]; for (int i=0;i<ncar;i++) { int r=abs((carcol[i]>>11)-(c>>11)),g=abs((carcol[i]>>5&63)-(c>>5&63)),b=abs((carcol[i]&31)-(c&31)); if (r<2&&g<3&&b<2) return i; } if (ncar==128) { int best=0,bd=9999; for (int i=0;i<ncar;i++) { int r=abs((carcol[i]>>11)-(c>>11)),g=abs((carcol[i]>>5&63)-(c>>5&63)),b=abs((carcol[i]&31)-(c&31)),d=r*2+g+b*2; if (d<bd) bd=d,best=i; } return best; } carcol[ncar]=c; return ncar++; }
/* for things far away: points that lie close together become one. 0: every point stays */
static float grid; static struct { int x,y,z,m; V v; } seen_[4000]; static int nseen;
static void merge(V* v,int m,float S) { int x=lroundf(v->x/S/grid),y=lroundf(v->y/S/grid),z=lroundf(v->z/S/grid); for (int i=0;i<nseen;i++) if (seen_[i].x==x&&seen_[i].y==y&&seen_[i].z==z&&seen_[i].m==m) { *v=seen_[i].v; return; } seen_[nseen].x=x; seen_[nseen].y=y; seen_[nseen].z=z; seen_[nseen].m=m; seen_[nseen++].v=*v; }
static int sort(const MV* p,int car,V* o,float S) { float u[3],v[3]; for (int i=0;i<3;i++) { u[i]=half(p[i].uv>>16); v[i]=half(p[i].uv&0xffff); } float mu=(u[0]+u[1]+u[2])/3,mv=(v[0]+v[1]+v[2])/3; int m,c=0; if (car) { m=M_CAR; c=carcolor(mu,mv); } else if (mu<.5f&&mv<.5f) m=M_FUR; else if (mv<.25f) m=mu<.75f?M_IRIS:M_GRID; else { c=(int)(mu*8)+8*(int)((mv-.5f)*8); m=c==EYE?M_WHITE:c==WOUND||c==WOUNDG?M_WOUND:M_CELLS; }
	for (int i=0;i<3;i++) { float x=u[i]*256,y=v[i]*256,s,t; if (m==M_FUR) s=x/2,t=y/2; else if (m==M_IRIS) s=x-128,t=y; else if (m==M_GRID) s=x-192,t=y; else if (m==M_WHITE) s=x,t=y-128; else if (m==M_WOUND) s=x-(WOUND&7)*32,t=y-128-(WOUND>>3)*32; else if (m==M_CELLS) s=x/4,t=(y-128)/4; else s=(c&15)*4+2,t=(c>>4)*4+2; o[i]=(V){lroundf(p[i].x*S),lroundf(p[i].y*S),lroundf(p[i].z*S),lroundf((s-.5f)*32),lroundf((t-.5f)*32),{lroundf(p[i].nx*127),lroundf(p[i].ny*127),lroundf(p[i].nz*127),0}}; if (grid) merge(o+i,m*256+c,S); } return m; }
static void model(const char* name,const Part* parts,int np,int car) { printf("/* %s */\n",name); char list[4000]; int ln=0; for (int k=0;k<np;k++) { const Part* p=parts+k; char nm[60]; sprintf(nm,"%s_%d",name,k); cur=nm; nseen=0; dn=vtn=vn=points=faces=0; float big=0,reach=0; int n=0; for (int i=0;i<p->n;i++) n+=p->s[i]; for (int i=0;i<n;i++) { const MV* v=p->v+i; float q[3]={fabsf(v->x),fabsf(v->y),fabsf(v->z)}; for (int e=0;e<3;e++) if (q[e]>big) big=q[e]; float l=sqrtf(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]); if (l>reach) reach=l; } int S=1024; while (big*S>32000) S/=2; char groups[2000]; int gn=0,ng=0; 
		for (int want=0;want<7;want++) { int at=dn; const MV* v=p->v; for (int i=0;i<p->n;i++) { int c=p->s[i]; for (int e=0;e+2<c;e++) { MV t[3]={v[e],v[e+1+(e&1)],v[e+2-(e&1)]}; V o[3]; if (sort(t,car,o,S)==want) keep(o); } v+=c; } order(); if (dn>at) { char mark[80]; OUT("{0xDF000000u,0},"); int orders=0; for (int q=0;q<at;q++) orders+=dl[q]=='{'; gn+=sprintf(groups+gn,"{%d,%s_d+%d},",want,nm,orders); ng++; } }
		printf("static const Vtx %s_v[] ALIGN16={%s};\nstatic const Gfx %s_d[] ALIGN16={%s};\nstatic const Group %s_g[]={%s};\n",nm,vt,nm,dl,nm,groups); ln+=sprintf(list+ln,"{%s_g,%d,%d.f,%.3ff,{%.4ff,%.4ff,%.4ff}},",nm,ng,S,reach,p->at[0],p->at[1],p->at[2]); fprintf(stderr,"%s: %d points, %d triangles, %d surfaces, scale %d\n",nm,points,faces,ng,S); }
	printf("static const Part %s[]={%s};\n",name,list); }
/* a whole car as one piece, for cars far away whose wheels nobody sees rolling */
static void joined(const char* name,const Part* p,int np) { static MV v[9000]; static u8 s[2000]; int n=0,k=0; for (int i=0;i<np;i++) { int c=0; for (int e=0;e<p[i].n;e++) { s[k++]=p[i].s[e]; c+=p[i].s[e]; } for (int e=0;e<c;e++) { v[n]=p[i].v[e]; v[n].x+=p[i].at[0]; v[n].y+=p[i].at[1]; v[n++].z+=p[i].at[2]; } } Part w={v,s,k,{0,0,0}}; model(name,&w,1,1); }
int main(void) { puts("/* made by convert.c */"); textures();
	for (int s=0;s<7;s++) { char n[9]; take(PIC(TX_SKIN(s)),0,0,128,128,64,64,0); sprintf(n,"fur%d",s); ci4(n); } for (int s=0;s<4;s++) { char n[9]; take(PIC(TX_SKIN(s)),128,0,64,64,64,64,0); sprintf(n,"iris%d",s); ci4(n); }
	take(PIC(TX_SKIN(0)),192,0,64,64,64,64,0); ci4("grid"); take(PIC(TX_SKIN(0)),0,128,32,32,32,32,0); ci4("white"); take(PIC(TX_SKIN(0)),(WOUND&7)*32,128+(WOUND>>3)*32,64,32,64,32,0); ci4("wound"); take(PIC(TX_SKIN(0)),0,128,256,128,64,32,0); rgba16("cells");
	take(PIC(TX_AMP),0,0,256,256,64,64,0); ci4("amp"); take(PIC(TX_TONGUE),0,0,256,256,128,64,0); i4("tongue"); sharp=1; take(PIC(TX_TONGUE),0,0,256,256,64,128,0); sharp=0; /* one colour in 15 steps: its red says how bright, the points give the colour */ /* on the Dreamcast the road shows fine ripples across, because its moving picture has four times as many points: here they are in the picture */ { static float r[128][64]; float mean=0; for (int y=0;y<128;y++) for (int x=0;x<64;x++) { float t=0; for (int k=-3;k<4;k++) t+=im[y*64+(x+k&63)].r; r[y][x]=t/7; mean+=t/7/8192; } for (int y=0;y<128;y++) for (int x=0;x<64;x++) { float v=mean-.02f+(r[y][x]-mean)*2.0f+(im[y*64+x].r-mean)*.5f; im[y*64+x].r=v<0?0:v; } } { u8 o[4096]; for (int i=0;i<W*H;i+=2) { int a=im[i].r*15+.5f,b=im[i+1].r*15+.5f; o[i/2]=(a>15?15:a)<<4|(b>15?15:b); } bytes("leather",o,4096); } take(PIC(TX_FLOOR),0,0,256,256,128,64,0); i4("floor"); take(PIC(TX_WALL),0,0,256,256,64,64,0); ci4("wall");
	/* only the clouds of the sky: how much brighter or darker than its colours. 1.0 is 228 */ { static u8 o[4096]; for (int y=0;y<64;y++) for (int x=0;x<64;x++) { float s=0; for (int j=0;j<4;j++) for (int i=0;i<4;i++) { float X=x*4+i,Y=y*4+j,n=noise(X/32.f,Y/10.f,8)*.6f+noise(X/8.f,Y/4.f,32)*.4f; s+=1+(n-.5f)*.22f; } o[y*64+x]=s/16*228; } bytes("sky",o,4096); }
	take(PIC(TX_GLOW),0,0,128,128,64,64,1); alpha4("glow"); take(PIC(TX_SMOKE),0,0,128,128,64,64,1); alpha4("smoke"); take(PIC(TX_LID),0,0,128,128,64,64,1); ci4("lid"); take(PIC(TX_LITTLE),0,0,128,128,32,32,1); ci4("little");
	/* the letters, 8 by 10 points each, 16 in a row: thick ones and thin ones */ for (int k=0;k<2;k++) { static u8 o[64*60]; memset(o,0,sizeof o); for (int q=0;q<96;q++) for (int y=0;y<10;y++) for (int x=0;x<8;x++) if ((k?thin:font)[q][y+1]>>x&1) { int X=(q&15)*8+x,Y=(q>>4)*10+y; o[Y*64+X/2]|=X&1?15:0xF0; } bytes(k?"thin":"font",o,sizeof o); }
#define MOD(n) model(#n,n,sizeof n/sizeof*n,0);
	MOD(head_open) MOD(head_open2) MOD(head_title) MOD(back0) MOD(back1) MOD(back2) MOD(comedian) MOD(kitten0) MOD(kitten1) MOD(kitten2) MOD(kitten3) MOD(kitten4) MOD(kitten5) MOD(kitten6) MOD(bigguitar) MOD(guitar) MOD(mic) MOD(micmouth) MOD(laughter) MOD(leg) MOD(person0) MOD(person1) MOD(person2) MOD(tooth0) MOD(tooth1) MOD(tooth2) MOD(wide0) MOD(wide1) MOD(wide2) MOD(wide3)
#define CARM(n) model(#n,n,sizeof n/sizeof*n,1);
	CARM(car0) CARM(car1) CARM(car2) CARM(far0) CARM(far1) CARM(far2)
#define LOWCAR(n,o) model(#n,o,sizeof o/sizeof*o,1);
	grid=.17f; joined("low0",far0,6); joined("low1",far1,6); LOWCAR(low2,far2) grid=1.3f; model("lowperson0",person0,1,0); model("lowperson1",person1,1,0); model("lowperson2",person2,1,0); grid=.17f; model("lowback",back1,1,0); grid=.13f; model("lowkit0",kitten0,1,0); model("lowkit1",kitten1,1,0); model("lowkit2",kitten2,1,0); model("lowkit3",kitten3,1,0); model("lowkit4",kitten4,1,0); model("lowkit5",kitten5,1,0); model("lowkit6",kitten6,1,0); grid=.9f; model("lowtooth0",tooth0,1,0); model("lowtooth1",tooth1,1,0); model("lowtooth2",tooth2,1,0); grid=0;
	{ static u16 o[2048]; for (int y=0;y<32;y++) for (int x=0;x<64;x++) { int c=(y/4)*16+x/4; u16 v=c<ncar?carcol[c]:0; o[y*64+x]=(v>>11)<<11|(v>>6&31)<<6|(v&31)<<1|1; } words("tx_car",o,2048); fprintf(stderr,"%d colours of the cars\n",ncar); } return 0; }
