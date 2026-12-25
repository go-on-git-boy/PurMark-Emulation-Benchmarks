/* ---- from here on: what takes the place of the picture chip. A list of triangles, each with where it comes from: mark (part of the scene), at (which object since then), tube (which piece of it) */
typedef struct { float x,y,iz,u,v; u32 c; } V; typedef struct { V v[3]; u32 h[4]; int mark,at,tube; } Tri;
static Tri* tris; static int ntri,captri; static u32 cur[4]; static V strip[2]; static int nstrip; typedef struct { float p[3][3]; int vol; } VolT; static VolT* vols; static int nvolt,nvol; static u32 vhalf[8]; static int half2,hdrs;
static float sf(u32 a) { W w; w.u[0]=a; return w.f[0]; }
static void submit(const u32* w) { u32 t=w[0]>>29; int list=cur[0]>>24&7;
	if (half2) { half2=0; if (nvolt<20000) { VolT* o=vols+nvolt++; const float* f=(const float*)vhalf; o->p[0][0]=f[1]; o->p[0][1]=f[2]; o->p[0][2]=f[3]; o->p[1][0]=f[4]; o->p[1][1]=f[5]; o->p[1][2]=f[6]; o->p[2][0]=f[7]; f=(const float*)w; o->p[2][1]=f[0]; o->p[2][2]=f[1]; o->vol=nvol; } return; }
	if (t==4) { memcpy(cur,w,16); nstrip=0; hdrs++; if ((w[0]>>24&7)==1&&!(w[1]>>29)) nvol++; if ((w[0]>>24&7)==2) { nat++; ntube=0; } return; }
	if (t!=7) return; if (list==1) { memcpy(vhalf,w,32); half2=1; return; }
	V v; const float* f=(const float*)w; v.x=f[1]; v.y=f[2]; v.iz=f[3]; if (cur[0]&1) { v.u=sf(w[4]&0xffff0000); v.v=sf(w[4]<<16); } else { v.u=f[4]; v.v=f[5]; } v.c=w[6];
	if (nstrip>=2) { if (ntri==captri) tris=realloc(tris,sizeof(Tri)*(captri=captri*2+65536)); Tri* o=tris+ntri++; o->v[0]=strip[0]; o->v[1]=strip[1]; o->v[2]=v; memcpy(o->h,cur,16); o->mark=mark_; o->at=nat; o->tube=ntube; strip[0]=strip[1]; strip[1]=v; } else strip[nstrip]=v;
	nstrip++; if (w[0]>>28&1) nstrip=0; }
static void texel(u32 tcw,int us,int vs,int x,int y,float* o) { int w=8<<us,h=8<<vs; x&=w-1; y&=h-1; u32 a=(tcw&0x1fffff)*8,i; if (tcw>>26&1) i=y*w+x; else { int m=w<h?w:h; i=(tw[y&(m-1)]|tw[x&(m-1)]<<1)+(w>h?(x/m)*m*m:(y/m)*m*m); } u16 c=*(u16*)(vram+a+i*2);
	if ((tcw>>27&7)==1) { o[0]=(c>>11)/31.f; o[1]=(c>>5&63)/63.f; o[2]=(c&31)/31.f; o[3]=1; } else { o[3]=(c>>12)/15.f; o[0]=(c>>8&15)/15.f; o[1]=(c>>4&15)/15.f; o[2]=(c&15)/15.f; } }
static void sample(const u32* h,float u,float v,float* o) { int us=h[2]>>3&7,vs=h[2]&7,cu=h[2]>>16&1,cv=h[2]>>15&1; float W_=8<<us,H_=8<<vs; if (cu) u=u<0?0:u>.9999f?.9999f:u; if (cv) v=v<0?0:v>.9999f?.9999f:v; u=u*W_-.5f; v=v*H_-.5f; int x=floorf(u),y=floorf(v); float a=u-x,b=v-y,p[4][4]; for (int k=0;k<4;k++) { int X=x+(k&1),Y=y+(k>>1); if (cu) X=X<0?0:X>W_-1?W_-1:X; if (cv) Y=Y<0?0:Y>H_-1?H_-1:Y; texel(h[3],us,vs,X,Y,p[k]); } for (int i=0;i<4;i++) o[i]=(p[0][i]*(1-a)+p[1][i]*a)*(1-b)+(p[2][i]*(1-a)+p[3][i]*a)*b; }
void dc_init(void) { vols=malloc(sizeof(VolT)*20000); textures(); clay_start(); for (int k=0;k<200;k++) { fire(0); } }
static int apart=-1,astep; static void gen(void) { ntri=nvolt=nvol=half2=hdrs=0; mark_=nat=ntube=0; }
/* a scene from its start to this step; the moving pictures need the last steps drawn */
void dc_step(int part,int to) { if (part<4) { if (part!=apart||to<astep) { begin(part); apart=part; astep=0; } while (astep<to) { logic(part); step++; astep++; fire(1); fire(0); if (to-astep<4) { gen(); show(part); } } gen(); show(part); } else { gen(); if (part==4) intro(to); else results(to); apart=-1; } }
int dc_n(void) { return ntri; }
void dc_tags(int* o) { for (int i=0;i<ntri;i++) { o[i*4]=tris[i].mark; o[i*4+1]=tris[i].at; o[i*4+2]=tris[i].tube; o[i*4+3]=tris[i].h[0]>>24&7; } }
void dc_box(float* o) { for (int i=0;i<ntri;i++) { V* v=tris[i].v; o[i*5]=fminf(v[0].x,fminf(v[1].x,v[2].x)); o[i*5+1]=fminf(v[0].y,fminf(v[1].y,v[2].y)); o[i*5+2]=fmaxf(v[0].x,fmaxf(v[1].x,v[2].x)); o[i*5+3]=fmaxf(v[0].y,fmaxf(v[1].y,v[2].y)); o[i*5+4]=(v[0].iz+v[1].iz+v[2].iz)/3; } }
typedef struct { float z; float c[4]; int next; u32 blend; int ord; } Frag;
/* draws the triangles with keep!=0 into w*h points that show the part x0,y0 to x0+vw,y0+vh of 640x480. Colours times alpha. flags: 1 shadows, 2 haze */
void dc_draw(int w,int h,float x0,float y0,float vw,float vh,const u8* keep,int flags,float* out) { int n=w*h; float* zb=calloc(n,4); u8* sh=calloc(n,1); memset(out,0,n*16); int* first=malloc(n*4); memset(first,255,n*4); Frag* fr=0; int nf=0,cf=0; float sx=w/vw,sy=h/vh; float* tz=calloc(n,4);
	for (int i=0;i<ntri;i++) if (keep[i]) { Tri* t=tris+i; float X[3],Y[3]; for (int k=0;k<3;k++) { X[k]=(t->v[k].x-x0)*sx; Y[k]=(t->v[k].y-y0)*sy; } float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]); if (fabsf(ar)<1e-6f) continue; int list=t->h[0]>>24&7,tex=t->h[0]>>3&1,haz=(t->h[2]>>22&3)==0&&(flags&2);
		float a=fminf(X[0],fminf(X[1],X[2])),b=fmaxf(X[0],fmaxf(X[1],X[2])),c=fminf(Y[0],fminf(Y[1],Y[2])),d=fmaxf(Y[0],fmaxf(Y[1],Y[2])); int xa=a<0?0:(int)a,xb=b>w-1?w-1:(int)b,ya=c<0?0:(int)c,yb=d>h-1?h-1:(int)d; float inv=1/ar;
		for (int y=ya;y<=yb;y++) for (int x=xa;x<=xb;x++) { float px=x+.5f,py=y+.5f,w1=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))*inv,w2=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))*inv,w0=1-w1-w2; if (w0<0||w1<0||w2<0) continue;
			float iz=w0*t->v[0].iz+w1*t->v[1].iz+w2*t->v[2].iz; int q=y*w+x; if (list==0?iz<zb[q]:0) continue; float p0=w0*t->v[0].iz/iz,p1=w1*t->v[1].iz/iz,p2=w2*t->v[2].iz/iz,col[4]; for (int k=0;k<4;k++) { int s=k==3?24:16-8*k; col[k]=(p0*(t->v[0].c>>s&255)+p1*(t->v[1].c>>s&255)+p2*(t->v[2].c>>s&255))/255; }
			if (tex) { float e[4]; sample(t->h,p0*t->v[0].u+p1*t->v[1].u+p2*t->v[2].u,p0*t->v[0].v+p1*t->v[1].v+p2*t->v[2].v,e); for (int k=0;k<4;k++) col[k]*=e[k]; }
			if (haz) { float f=(1/iz-fog0)/(fog1-fog0); f=f<0?0:f>1?1:f; for (int k=0;k<3;k++) col[k]+=((fogc>>(16-8*k)&255)/255.f-col[k])*f; }
			if (keep[i]==2) { if (list==0) { zb[q]=iz; for (int k=0;k<4;k++) out[q*4+k]=0; sh[q]=0; } continue; }
			if (list==0) { zb[q]=iz; for (int k=0;k<3;k++) out[q*4+k]=col[k]; out[q*4+3]=1; sh[q]=t->h[0]>>7&1; }
			else { if (nf==cf) fr=realloc(fr,sizeof(Frag)*(cf=cf*2+1000000)); Frag* f=fr+nf; f->z=iz; memcpy(f->c,col,16); f->blend=t->h[2]>>26; f->ord=i; f->next=first[q]; first[q]=nf++; } } }
	if (flags&1) { u8* in=malloc(n); u8* any=calloc(n,1); for (int i=0;i<nvolt;) { int v=vols[i].vol; memset(in,0,n); for (;i<nvolt&&vols[i].vol==v;i++) { VolT* t=vols+i; float X[3],Y[3]; for (int k=0;k<3;k++) { X[k]=(t->p[k][0]-x0)*sx; Y[k]=(t->p[k][1]-y0)*sy; } float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]); if (fabsf(ar)<1e-6f) continue; float a=fminf(X[0],fminf(X[1],X[2])),b=fmaxf(X[0],fmaxf(X[1],X[2])),c=fminf(Y[0],fminf(Y[1],Y[2])),d=fmaxf(Y[0],fmaxf(Y[1],Y[2])); int xa=a<0?0:(int)a,xb=b>w-1?w-1:(int)b,ya=c<0?0:(int)c,yb=d>h-1?h-1:(int)d; float inv=1/ar; for (int y=ya;y<=yb;y++) for (int x=xa;x<=xb;x++) { float px=x+.5f,py=y+.5f,w1=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))*inv,w2=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))*inv,w0=1-w1-w2; if (w0<0||w1<0||w2<0) continue; if (w0*t->p[0][2]+w1*t->p[1][2]+w2*t->p[2][2]>zb[y*w+x]) in[y*w+x]^=1; } } for (int q=0;q<n;q++) any[q]|=in[q]; }
		for (int q=0;q<n;q++) if (any[q]&&sh[q]) for (int k=0;k<3;k++) out[q*4+k]*=120/256.f; free(in); free(any); }
	for (int q=0;q<n;q++) { Frag* l[256]; int m=0; for (int i=first[q];i>=0&&m<256;i=fr[i].next) if (fr[i].z>=zb[q]) l[m++]=fr+i; for (int i=1;i<m;i++) { Frag* e=l[i]; int j=i; while (j&&(l[j-1]->z>e->z||(l[j-1]->z==e->z&&l[j-1]->ord>e->ord))) { l[j]=l[j-1]; j--; } l[j]=e; }
		for (int i=0;i<m;i++) { float a=l[i]->c[3]; int dst=l[i]->blend&7; for (int k=0;k<3;k++) out[q*4+k]=out[q*4+k]*(dst==1?1:1-a)+l[i]->c[k]*a; if (dst!=1) out[q*4+3]=out[q*4+3]*(1-a)+a; for (int k=0;k<3;k++) if (out[q*4+k]>1) out[q*4+k]=1; } }
	free(zb); free(sh); free(first); free(fr); free(tz); }

/* one loudspeaker of FLIGHT alone, as the camera of that scene sees it */
void dc_amp(float T,float x,float y,float z,float turn,float s,float tall,float skew,float breath) { flight(T); gen(); lights(.42f,.26f,.40f,1,.86f,.72f); Pose p=placed(x,y,z,turn,s); p.m[5]*=tall; p.m[4]=skew*s; amp(&p,breath,1); }
float dc_hills(float x,float z) { return hills(x,z); }
float dc_hash(int x,int y) { return hash(x,y); }
int dc_seen(float x,float y,float z,float r) { return seen(x,y,z,r); }
int dc_spot(float x,float y,float z,float* o) { return spot(x,y,z,o,o+1,o+2); }
void dc_camera(int part,float T) { gen(); if (part==0) flight(T); else if (part==1) race(T); else if (part==2) crowd(T); else battle(T); }
void dc_freeze(int v) { freeze=v; }
/* one cat of the audience alone: which model, which fur, with open eyes behind or not */
void dc_seat(float T,int lod,int skin_,float z,int eyes) { static const Part* const h[3]={back0,back1,back2}; crowd(T); gen(); lights(.13f,.07f,.17f,.62f,.42f,.40f); Pose p=placed(-.8f,.05f,z,.5f,.47f),q; turned(&q,&p,0,0,0,.02f,0,0,1); q.m[0]=-q.m[0]; q.m[4]=-q.m[4]; q.m[8]=-q.m[8]; model(h[lod],&q,SKIN_T(skin_),5,0); if (eyes) { hdr(SEETHROUGH,4,5,6,0,T4444(TX_LITTLE),4,4,0); for (int k=-1;k<2;k+=2) card3(-.8f+k*.17f,q.m[7]+.05f,z-(lod==1?.8f:.5f),.13f,.13f,0,0,1,1,0xffffffff,0xffffffff); } }
/* one cat of the pit in front of the band alone */
void dc_pit(float T,int skin_,float x,float z) { battle(T); gen(); lights(.16f,.08f,.18f,.8f,.5f,.42f); Pose p=placed(x,-1.5f,z,.5f,.72f),q; turned(&q,&p,0,0,0,.04f,0,0,1); q.m[0]=-q.m[0]; q.m[4]=-q.m[4]; q.m[8]=-q.m[8]; model(back1,&q,SKIN_T(skin_),5,0); }
void dc_calm(int v) { calm=v; }
/* one tooth of RACE alone */
void dc_tooth(int kind,int s,float z,float turn) { static const Part* const te[3]={tooth0,tooth1,tooth2}; race(0); gen(); lights(.44f,.26f,.36f,1,.9f,.78f); Pose p=placed(cx_(z)+s*8.6f,cy_(z)+.7f,z,turn+(s<0?.5f:0),1); p.m[1]=s*-.12f; model(te[kind],&p,SKIN_T(7),5,1); }
/* the sparks and dust: x, y, depth, life */
int dc_bits(float* o) { int n=0; for (int i=0;i<96;i++) { Bit* p=&g.bits[i]; float X,Y,z; if (p->life>0&&spot(p->x,p->y,p->z,&X,&Y,&z)) { o[n*4]=X; o[n*4+1]=Y; o[n*4+2]=z; o[n*4+3]=p->life; n++; } } return n; }
void dc_state(float* o) { memcpy(o,g.s,96); memcpy(o+24,g.v,96); o[48]=g.shake; }
