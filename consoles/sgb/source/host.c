#include "base.h"
#include "pow.h"
#include "shapes.h"
#include "colormap.h"
#include "art.h"
#include "models.h"
#include "load.h"
#include "scenes.h"
#include "pages.h"
#undef W
#ifdef BORDER
#define W 1024
#define H 896
#define MX(x) ((x)*1.6f)
#define MY(y) ((y)*(896/480.f))
#else
#define W 640
#define H 576
#define MX(x) (x)
#define MY(y) ((y)+48)
#endif
typedef struct { float x,y,z,u,v; u32 c; } V;
static float zb[H][W]; static float cb[H][W][3]; static u8 shd[H][W],par[H][W],dark[H][W]; static int ob[H][W]; static u8 inkb[H][W],thin[H][W];
typedef struct { V v[3]; u32 h1,h2,h3; int lt; float key; int id; u8 ink,thin,red; float night; } T;
static T* tr; static int ntr,ctr; static u32 HD[4]; static V sv[3]; static int nsv,modw;
static int bright=120,part_,greys;
static void tex(u32 h2,u32 tcw,float u,float v,float* o){ int us=8<<((h2>>3)&7),vs=8<<(h2&7); if(h2>>16&1)u=u<0?0:u>.9999f?.9999f:u; if(h2>>15&1)v=v<0?0:v>.9999f?.9999f:v; int x=(int)floorf(u*us)&(us-1),y=(int)floorf(v*vs)&(vs-1); u32 a=(tcw&0x1fffff)<<3; u32 i; if(tcw>>26&1) i=y*us+x; else { int m=us<vs?us:vs; i=(tw[y&(m-1)]|tw[x&(m-1)]<<1)+((us>vs?x/m:y/m)*m*m); }
 u16 c=*(u16*)(vram+a+i*2); if((tcw>>27&7)==1){o[0]=(c>>11)/31.f;o[1]=(c>>5&63)/63.f;o[2]=(c&31)/31.f;o[3]=1;} else {o[3]=(c>>12)/15.f;o[0]=(c>>8&15)/15.f;o[1]=(c>>4&15)/15.f;o[2]=(c&15)/15.f;} }
static void rast(const T* t,int mode){ const V*a=t->v,*b=a+1,*c=a+2; float ar=(b->x-a->x)*(c->y-a->y)-(b->y-a->y)*(c->x-a->x); if(fabsf(ar)<1e-6f)return; 
 float x0=fminf(a->x,fminf(b->x,c->x)),x1=fmaxf(a->x,fmaxf(b->x,c->x)),y0=fminf(a->y,fminf(b->y,c->y)),y1=fmaxf(a->y,fmaxf(b->y,c->y)); if(x1<0||y1<0||x0>W||y0>H)return;
 int X0=x0<0?0:x0,X1=x1>W-1?W-1:x1,Y0=y0<0?0:y0,Y1=y1>H-1?H-1:y1; float ia=1/ar; int texd=(HD[0],t->lt>>8&1);
 int dm=t->h1>>29,wr=!(t->h1>>26&1),src=t->h2>>29,dst=t->h2>>26&7,fog=(t->h2>>22&3)==0,sh=t->lt>>9&1;
 /* top-left rule left out: half point sampling with a small rule on shared edges */
 for(int y=Y0;y<=Y1;y++){ float py=y+.5f; for(int x=X0;x<=X1;x++){ float px=x+.5f; float w1=((px-a->x)*(c->y-a->y)-(py-a->y)*(c->x-a->x))*ia,w2=((b->x-a->x)*(py-a->y)-(b->y-a->y)*(px-a->x))*ia,w0=1-w1-w2; if(w0<0||w1<0||w2<0||(mode!=1&&(w0==0&&0)))continue;
  float z=w0*a->z+w1*b->z+w2*c->z; if(mode==2){ if(z>=zb[y][x]) par[y][x]^=1; continue; }
  if(dm==6? z<zb[y][x]: dm!=7) continue; float iz=1/z;
  float u=0,v=0,o[4]={1,1,1,1}; if(texd){u=(w0*a->u*a->z+w1*b->u*b->z+w2*c->u*c->z)*iz;v=(w0*a->v*a->z+w1*b->v*b->z+w2*c->v*c->z)*iz;tex(t->h2,t->h3,u,v,o);}
  { u32 ta=(t->h3&0x1fffff)<<3; float q[4]; for(int k=0;k<4;k++){ int s=k==3?24:16-k*8; q[k]=(w0*(a->c>>s&255)+w1*(b->c>>s&255)+w2*(c->c>>s&255))/255.f; } int skinny=0;
   if(mode==0){ if(texd&&ta!=0&&!(ta<TX_WALL&&ta>=TX_SKY(0))){ float l=q[1],m=l>.5f?1:l>.27f?.72f:.5f; if(t->night<.7f)m*=.62f; if(ta>=TX_SKIN(0)&&ta<TX_SKIN(8)){ if(o[0]>.88f&&o[2]>.9f)skinny=1; if(o[0]>.96f&&o[1]>.78f&&o[1]<.85f&&o[2]<.25f)skinny=1; if(skinny)m=1; } if(t->red){ static const float rd[3]={.80f,.07f,.16f}; memcpy(o,rd,12); } for(int k=0;k<3;k++)o[k]*=m; } else if(!texd){ float v=floorf((py-0)/72.f)*72/H; for(int k=0;k<3;k++)o[k]=v*(q[k]>0?1:0); static const float top[3]={.05f,.02f,.08f},low[3]={.32f,.09f,.22f}; for(int k=0;k<3;k++)o[k]=top[k]+(low[k]-top[k])*v; if(t->night<.7f||part_==2)for(int k=0;k<3;k++)o[k]=top[k]*.6f; if(part_==6){o[0]=.24f;o[1]=.03f;o[2]=.12f;} } else for(int k=0;k<3;k++)o[k]*=q[k];
    if(fog){ float f=(iz-fog0)/(fog1-fog0); f=f<.3f?0:f<.62f?.34f:.62f; for(int k=0;k<3;k++)o[k]+=((fogc>>(16-k*8)&255)/255.f-o[k])*f; } }
   else { if(!texd){ for(int k=0;k<4;k++)o[k]=q[k]; if(o[3]<.5f)continue; }
    else if(ta==TX_SMOKE)continue;
    else if(ta==TX_GLOW){ if(dst==1){ if(part_==3&&greys)continue; if(o[3]<(part_==3?.55f:.36f)||q[3]<.06f)continue; float g=q[3]>.7f?.8f:.2f; if((a->c>>24)==0x58)continue; for(int k=0;k<3;k++)o[k]=cb[y][x][k]+(q[k]-cb[y][x][k]*.3f)*g; cb[y][x][0]=fminf(1,o[0]);cb[y][x][1]=fminf(1,o[1]);cb[y][x][2]=fminf(1,o[2]); continue; } if(o[3]<.3f||q[3]<.14f)continue; for(int k=0;k<3;k++)o[k]=q[k]; }
    else if(ta>=TX_FIRE&&ta<TX_FIRE+0x10000){ if(o[3]<.34f)continue; int n=o[3]>.8f?2:o[3]>.55f; static const float fc[3][3]={{.85f,.10f,.10f},{1,.48f,.08f},{1,.90f,.36f}}; memcpy(o,fc[n],12); }
    else { if(o[3]*q[3]<.5f)continue; if(ta==TX_LITTLE){ skinny=1; if(x1-x0<44){o[0]=1;o[1]=.94f;o[2]=.45f;} } if(ta==TX_FONT)for(int k=0;k<3;k++)o[k]=q[k]; } }
   for(int k=0;k<3;k++)cb[y][x][k]=o[k]>1?1:o[k]; if(wr||mode)zb[y][x]=z>zb[y][x]?z:zb[y][x]; if(!mode||(texd&&ta!=TX_GLOW)){ ob[y][x]=t->id; inkb[y][x]=t->ink; thin[y][x]=t->thin||skinny; } if(!mode)shd[y][x]=sh; } } } }
static float half(u32 h){ union{u32 u[1];float f[1];} w; w.u[0]=h<<16; return w.f[0]; }
static void flush(void){ u32 c=SQ[0]; float* f=(float*)SQ; int ty=c>>29; if(ty==4){ memcpy(HD,SQ,16); nsv=0; modw=0; return; } if(ty!=7)  { return; } int list=HD[0]>>24&7;
 if(list==1){ return; } V p; p.x=MX(f[1]);p.y=MY(f[2]);p.z=f[3]; if(p.z<=.00021f) p.y=f[2]*(H/480.f); if(HD[0]&1){p.u=half(SQ[4]>>16);p.v=half(SQ[4]&0xffff);} else {p.u=f[4];p.v=f[5];} p.c=SQ[6];
 if(nsv==3){sv[0]=sv[1];sv[1]=sv[2];nsv=2;} sv[nsv++]=p; if(nsv==3){ if(ntr==ctr){ctr=ctr?ctr*2:65536;tr=realloc(tr,ctr*sizeof(T));} T*t=tr+ntr++; memcpy(t->v,sv,sizeof sv); t->h1=HD[1];t->h2=HD[2];t->h3=HD[3]; t->id=objid; t->ink=ink; t->thin=!fine; t->night=night; t->red=redder; t->lt=list<<16|(HD[0]>>3&1)<<8|(HD[0]>>7&1)<<9; t->key=fminf(sv[0].z,fminf(sv[1].z,sv[2].z))+fmaxf(sv[0].z,fmaxf(sv[1].z,sv[2].z)); if(list==0&&!(HD[2]>>22&3?1:1)){} }
 if(c>>28==15) nsv=0; }
static int cmp(const void*a,const void*b){ float p=((T*)a)->key,q=((T*)b)->key; return p<q?-1:p>q?1:(T*)a<(T*)b?-1:1; }
static void shade(void){ static const u8 t[36]={0,1,2,1,3,2, 4,6,5,5,6,7, 0,4,1,1,4,5, 2,3,6,3,7,6, 0,2,4,2,6,4, 1,5,3,3,5,7}; memset(dark,0,sizeof dark); Pose w=placed(0,0,0,0,1); at(&w); usexf();
 for(int n=0;n<nshadow;n++){ const Shadow*s=shadows_+n; P3 e[2]={s->a,s->b}; float p[8][3]; V q[8]; float dx=e[1].x-e[0].x+(e[1].y-e[0].y)*(-LX/LY),dz=e[1].z-e[0].z+(e[1].y-e[0].y)*(-LZ/LY),l=s->r/fsqrt_(dx*dx+dz*dz+1e-4f),wx=-dz*l,wz=dx*l,gx=dx*l,gz=dz*l; int bad=0;
  for(int i=0;i<2;i++)for(int j=0;j<2;j++){ float S=j?1:-1,E=i?1:-1,X=e[i].x+wx*S+gx*E,Z=e[i].z+wz*S+gz*E,h=e[i].y-s->ground; float*o=p[i*2+j];o[0]=X;o[1]=e[i].y;o[2]=Z;o=p[4+i*2+j];o[0]=X-h*(LX/LY);o[1]=s->ground;o[2]=Z-h*(LZ/LY);} int X0=W,X1=0,Y0=H,Y1=0;
  for(int i=0;i<8;i++){ RP r=moved(p[i][0],p[i][1],p[i][2]); if(r.iz<0){bad=1;break;} r.x=MX(r.x);r.y=MY(r.y)-48;q[i].x=r.x;q[i].y=r.y+48;q[i].z=r.iz; if(r.x<X0)X0=r.x; if(r.x>X1)X1=r.x; if(r.y+48<Y0)Y0=r.y+48; if(r.y+48>Y1)Y1=r.y+48; } if(bad)continue; if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>W-1)X1=W-1;if(Y1>H-1)Y1=H-1;
  for(int i=0;i<12;i++){ T k={0}; for(int j=0;j<3;j++)k.v[j]=q[t[i*3+j]]; rast(&k,2);} for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){dark[y][x]|=par[y][x];par[y][x]=0;} }
 for(int y=0;y<H;y++)for(int x=0;x<W;x++)if(dark[y][x]&&shd[y][x])for(int k=0;k<3;k++)cb[y][x][k]*=.6f; }
static void picture(int sx,FILE*o){ for(int y=0;y<H;y++)for(int x=0;x<W;x++){zb[y][x]=0;cb[y][x][0]=0x30/255.f;cb[y][x][1]=0x28/255.f;cb[y][x][2]=0x60/255.f;shd[y][x]=0;ob[y][x]=0;inkb[y][x]=0;thin[y][x]=0;}
 for(int i=0;i<ntr;i++)if(tr[i].lt>>16==0)rast(tr+i,0); if(nshadow)shade(); int n=0; for(int i=0;i<ntr;i++)if(tr[i].lt>>16)tr[n++]=tr[i]; qsort(tr,n,sizeof(T),cmp); for(int i=0;i<n;i++)rast(tr+i,1);
 enum{w_=W/4,h_=H/4}; static u32 co[h_][w_]; static int oi[h_][w_]; static u8 oin[h_][w_],oth[h_][w_]; static float oz[h_][w_]; static u8 out[h_*w_*3];
 for(int y=0;y<h_;y++)for(int x=0;x<w_;x++){ int id[16]; float n[16],zz[16]; int m=0; for(int j=0;j<16;j++){ int Y=y*4+j/4,X=x*4+j%4; int k=0; while(k<m&&id[k]!=ob[Y][X])k++; if(k==m){id[m]=ob[Y][X];n[m]=0;zz[m++]=0;} n[k]+=thin[Y][X]?4:1; if(zb[Y][X]>zz[k])zz[k]=zb[Y][X]; }
  float zm=0; for(int k=0;k<m;k++)if(zz[k]>zm)zm=zz[k]; int b=0; float bw=-1; for(int k=0;k<m;k++){ float q=n[k]*(zz[k]==zm?1.4f:1); if(q>bw){bw=q;b=k;} }
  u32 cc[16]; float cn[16]; int c=0; oi[y][x]=id[b]; oz[y][x]=zz[b]; for(int j=0;j<16;j++){ int Y=y*4+j/4,X=x*4+j%4; if(ob[Y][X]!=id[b])continue; oin[y][x]=inkb[Y][X]; oth[y][x]=thin[Y][X]; u32 v=0; for(int k=0;k<3;k++)v=v<<8|(int)(cb[Y][X][k]*255+.5f); int k=0; while(k<c&&cc[k]!=v)k++; if(k==c){cc[c]=v;cn[c++]=0;} cn[k]+=thin[Y][X]?4:1; } int bc=0; for(int k=1;k<c;k++)if(cn[k]>cn[bc])bc=k; co[y][x]=cc[bc]; }
 for(int y=0;y<h_;y++)for(int x=0;x<w_;x++){ u32 v=co[y][x]; static const int dx[4]={1,-1,0,0},dy[4]={0,0,1,-1}; if(!oth[y][x])for(int k=0;k<4;k++){ int X=x+dx[k],Y=y+dy[k]; if(X<0||Y<0||X>=w_||Y>=h_)continue; if(oin[Y][X]&&!oth[Y][X]&&oi[Y][X]!=oi[y][x]&&oz[Y][X]>oz[y][x]*1.01f)v=0x140618; } for(int k=0;k<3;k++)out[(y*w_+x)*3+k]=v>>(16-k*8); } fwrite(out,1,sizeof out,o); }
static int nosparks=0;
/* host PART SHRINK OUT from to every : raw rgb. PART 4 title, 5 title with the name, 6 results */
int main(int c,char**v){ int part=atoi(v[1]); part_=part; greys=getenv("GREY")!=0; int sx=atoi(v[2]); FILE*o=fopen(v[3],"wb"); int from=atoi(v[4]),to=atoi(v[5]),ev=atoi(v[6]); FILE*sp=c>7?fopen(v[7],"wb"):0; nosparks=sp!=0; textures(); clay_start();
 if(part>=4){ words=part==5; for(int t=from;t<to;t+=ev){ ntr=0;nshadow=0; if(part==6)results(t); else intro(t); picture(sx,o);} return 0; }
 step=0;rs=7;memset(&g,0,sizeof g);for(int i=0;i<24;i++)g.s[i]=fsin(i*.37f);
 /* the textures that move are filled once before the first picture */
 { static __typeof__(g) g0; memcpy(&g0,&g,sizeof g); u32 rs0=rs; for(int s=0;s<2;s++){ float TT=(int)step/60.f; step_=step; ntr=0;nshadow=0; if(!(step&1))liveside^=1; if(part==FLIGHT)flight(TT);else if(part==RACE)race(TT);else if(part==CROWD)crowd(TT);else battle(TT); glass(part,TT); step++; } memcpy(&g,&g0,sizeof g); rs=rs0; step=0; ntr=0; nshadow=0; }
 for(int s=0;s<to;s++){ logic(part); if(part==BATTLE)fire(step&1); 
  float TT=(int)step/60.f; fogged=2u<<22; ambient=24; nshadow=0; step_=step; if(!(step&1))liveside^=1; int draw=s>=from&&(s-from)%ev==0; ntr=0;
  if(part==FLIGHT)flight(TT);else if(part==RACE)race(TT);else if(part==CROWD)crowd(TT);else battle(TT); 
  if(draw){ static float Q[96][4]; if(sp){ for(int i=0;i<96;i++){ Bit*p=g.bits+i; float X,Y,iz; Q[i][0]=-99; if(p->life>0&&spot(p->x,p->y,p->z,&X,&Y,&iz)){ Q[i][0]=X;Q[i][1]=Y+48;Q[i][2]=iz;Q[i][3]=p->life; } } static Bit keep[96]; memcpy(keep,g.bits,sizeof keep); for(int i=0;i<96;i++)g.bits[i].life=0; glass(part,TT); memcpy(g.bits,keep,sizeof keep);} else glass(part,TT); picture(sx,o);
   if(sp){ for(int i=0;i<96;i++){ int x=Q[i][0],y=Q[i][1]; if(x<0||y<0||x>=W||y>=H||zb[y][x]>Q[i][2]*1.02f)Q[i][0]=-99; } fwrite(Q,sizeof Q,1,sp); } }
  step++; }
 u32 h=2166136261u; for(u32 i=0;i<sizeof g;i++)h=(h^((u8*)&g)[i])*16777619u; fprintf(stderr,"part %d check %08X\n",part,h); return 0; }
