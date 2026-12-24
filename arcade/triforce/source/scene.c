/* scene.c : puts the pictures of the four scenes together, shows the title and the result, counts the pictures */
#include "art.h"
#include <string.h>
#include <stdlib.h>
Env env; Draw draws[MAXDRAW]; int ndraws; Mtx34 mtx[MAXMTX]; int nmtx; Spr sprs[MAXSPR]; int nsprs; Quad quads[MAXQUAD]; int nquads; int show3d;
#define PI2 6.2831853f
/* a quick sine, the same on every console */
static float fsin(float x) { x*=1/PI2; x-=(int)x; if (x<0) x+=1; float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=PI2; float y=x*x; return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
#define sinf(a) fsin(a)
#define cosf(a) fsin((a)+PI2/4)
#define S(v) ((v)*(1/256.f))
#define TURN(v) ((v)*(PI2/4096))
static float clip_[4]; /* half openings of the view, for leaving out what can't be seen */
static void m_make(Mtx34* m,float x,float y,float z,float yaw,float pitch,float roll,float s) { /* roll, then pitch, then yaw */
	float a=sinf(yaw),b=cosf(yaw),c=sinf(pitch),d=cosf(pitch),e=sinf(roll),f=cosf(roll); float r[3][3]={{b*f+a*c*e,-b*e+a*c*f,a*d},{d*e,d*f,-c},{-a*f+b*c*e,a*e+b*c*f,b*d}};
	for (int i=0;i<3;i++) for (int j=0;j<3;j++) m->m[i][j]=r[i][j]*s; m->m[0][3]=x; m->m[1][3]=y; m->m[2][3]=z; }
static void m_mul(Mtx34* o,const Mtx34* a,const Mtx34* b) { Mtx34 t; for (int i=0;i<3;i++) { for (int j=0;j<4;j++) t.m[i][j]=a->m[i][0]*b->m[0][j]+a->m[i][1]*b->m[1][j]+a->m[i][2]*b->m[2][j]+(j==3?a->m[i][3]:0); } *o=t; }
static void norm(float* v) { float l=1/sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]); v[0]*=l; v[1]*=l; v[2]*=l; }
static void look(float ex,float ey,float ez,float tx,float ty,float tz,float roll,float fov) { float f[3]={tx-ex,ty-ey,tz-ez}; norm(f); float r[3]={-f[2],0,f[0]}; norm(r); float u[3]={r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]}; float c=cosf(roll),s=sinf(roll); float r2[3],u2[3]; for (int i=0;i<3;i++) { r2[i]=r[i]*c+u[i]*s; u2[i]=u[i]*c-r[i]*s; }
	env.eye[0]=ex; env.eye[1]=ey; env.eye[2]=ez; for (int i=0;i<3;i++) { env.right[i]=r2[i]; env.up[i]=u2[i]; env.view.m[0][i]=r2[i]; env.view.m[1][i]=u2[i]; env.view.m[2][i]=-f[i]; } for (int i=0;i<3;i++) env.view.m[i][3]=-(env.view.m[i][0]*ex+env.view.m[i][1]*ey+env.view.m[i][2]*ez); env.fov_y=fov;
	float ty_=tanf(fov*.5f),tx_=ty_*(D>2?16/9.f:4/3.f); clip_[0]=tx_; clip_[1]=ty_; clip_[2]=sqrtf(1+tx_*tx_); clip_[3]=sqrtf(1+ty_*ty_); }
static float depth_; static int seen(float x,float y,float z,float r) { const Mtx34* v=&env.view; float d=-(v->m[2][0]*x+v->m[2][1]*y+v->m[2][2]*z+v->m[2][3]); depth_=d; if (d<-r||d>env.far_+r) return 0; float a=v->m[0][0]*x+v->m[0][1]*y+v->m[0][2]*z+v->m[0][3]; if (a<0) a=-a; if (a-d*clip_[0]>r*clip_[2]) return 0; float b=v->m[1][0]*x+v->m[1][1]*y+v->m[1][2]*z+v->m[1][3]; if (b<0) b=-b; return b-d*clip_[1]<=r*clip_[3]; }
static int shaded(float x,float z,float r) { float a=x-env.shx,b=z-env.shz; if (a<0) a=-a; if (b<0) b=-b; return a<env.shsize+r&&b<env.shsize+r; }
static Mtx34* put(int mesh,int t,int fl,int n,uint32_t tint) { static Mtx34 waste[10]; if (ndraws>=MAXDRAW||nmtx+n>MAXMTX) return waste; Draw* d=&draws[ndraws++]; d->mesh=mesh; d->tex=t; d->flags=fl; d->first=nmtx; d->n=n; d->tint[0]=tint>>24; d->tint[1]=tint>>16; d->tint[2]=tint>>8; d->tint[3]=tint; nmtx+=n; return &mtx[nmtx-n]; }
static void spr(float x,float y,float z,float size,float r,float g,float b,float a) { if (nsprs>=MAXSPR) return; Spr* s=&sprs[nsprs++]; s->x=x; s->y=y; s->z=z; s->size=size; float v[4]={r*a,g*a,b*a,a}; for (int i=0;i<4;i++) s->c[i]=v[i]>1?255:v[i]<0?0:(uint8_t)(v[i]*255); }
static void rect(float x,float y,float w,float h,float u0,float v0,float u1,float v1,uint32_t c) { if (nquads>=MAXQUAD) return; Quad* q=&quads[nquads++]; q->x=x; q->y=y; q->w=w; q->h=h; q->u0=u0; q->v0=v0; q->u1=u1; q->v1=v1; q->c[0]=c>>24; q->c[1]=c>>16; q->c[2]=c>>8; q->c[3]=c; }
static void fill(float x,float y,float w,float h,uint32_t c) { rect(x,y,w,h,124/128.f,124/128.f,125/128.f,125/128.f,c); }
static void text(float x,float y,float s,uint32_t c,const char* t) { for (;*t;t++,x+=7*s) { int g=*t-32; if (g<=0||g>63) continue; float u=(g&7)/16.f,v=(g>>3)/8.f; rect(x,y,7*s,12*s,u,v,u+7/128.f,v+12/128.f,c); } }
static char* num(char* p,uint32_t v,int w) { p+=w; char* e=p; *p=0; do { *--p='0'+v%10; v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }
static void num1(char* b,uint32_t v10) { char* e=num(b,v10/10,4); *e++='.'; *e++='0'+v10%10; *e=0; }

static void scenery(int s) { for (int i=0;i<nblocks[s];i++) { const Block* b=&blocks[s][i]; int in=seen(b->x,b->y,b->z,b->r); int fl=b->flags; if (!in) { if (!(fl&F_CAST)||!shaded(b->x,b->z,b->r*.5f)) continue; } else if ((fl&F_CAST)&&!shaded(b->x,b->z,b->r)) fl&=~F_CAST; Mtx34* m=put(b->mesh,tex[b->tex],fl|(in?0:F_SHADOWONLY),1,0xffffffff); memset(m,0,sizeof *m); m->m[0][0]=m->m[1][1]=m->m[2][2]=1; m->m[0][3]=b->x; m->m[2][3]=b->z; } }
static void sky(int s) { Mtx34* m=put(m_sky[s],tex[T_WHITE],F_NOLIGHT|F_NOFOG|F_NODEPTH,1,0xffffffff); float r=env.far_*.9f; m_make(m,env.eye[0],env.eye[1]-r*.02f,env.eye[2],0,0,0,r); m=put(m_sky[s],tex[T_CLOUD],F_NOLIGHT|F_NOFOG|F_NODEPTH|F_ALPHA,1,s==0?0xffffffff:s==1?0xffc8a0c0:s==2?0xffb0a090:0xffd0b0b0); m_make(m,env.eye[0],env.eye[1]-r*.02f,env.eye[2],env.time*.004f,0,0,r); float* e=env.eye; float k=env.far_*.8f; spr(e[0]+env.sun[0]*k,e[1]+env.sun[1]*k,e[2]+env.sun[2]*k,k*.10f,1,.95f,.8f,1); spr(e[0]+env.sun[0]*k,e[1]+env.sun[1]*k,e[2]+env.sun[2]*k,k*.42f,env.suncol[0],env.suncol[1]*.8f,env.suncol[2]*.6f,.45f); }
static void light(int s) { static const float sun[4][3]={{-.45f,.55f,.70f},{.55f,.32f,.45f},{-.40f,.42f,-.65f},{.35f,.34f,.72f}},sc[4][3]={{1.0f,.95f,.82f},{1.0f,.72f,.48f},{.95f,.62f,.50f},{1.0f,.74f,.50f}},sk[4][3]={{.42f,.52f,.66f},{.38f,.38f,.54f},{.36f,.36f,.56f},{.44f,.40f,.46f}},gr[4][3]={{.24f,.25f,.20f},{.24f,.20f,.20f},{.24f,.19f,.22f},{.30f,.22f,.17f}},fg[4][3]={{.72f,.85f,.95f},{.92f,.62f,.46f},{.70f,.46f,.52f},{.93f,.66f,.45f}}; static const float fd[4]={.0042f,.0045f,.0050f,.0056f},fa[4]={420,520,420,340},gl[4]={.35f,.6f,.8f,.8f};
	memcpy(env.sun,sun[s],12); norm(env.sun); memcpy(env.suncol,sc[s],12); memcpy(env.sky,sk[s],12); memcpy(env.ground,gr[s],12); memcpy(env.fog,fg[s],12); env.fogdens=fd[s]; env.far_=fa[s]; env.near_=.3f; env.glow=gl[s]; env.time=cam_t/60.f; }
/* flat particles and flashes of all scenes */
static void dust(int s) { for (int i=0;i<NPART;i++) { const Part* p=&parts[i]; if (!p->life) continue; float a=1-p->age/(float)p->life,x=S(p->x),y=S(p->y),z=S(p->z),g=p->age/60.f; switch (s*8+p->kind) {
	case 0: spr(x,y,z,.35f+g*1.1f,.9f,.95f,1,a*.45f); break; case 8: spr(x,y,z,.3f+g*1.2f,.6f,.55f,.5f,a*.09f); break; case 9: spr(x,y,z,.6f+g*2.4f,.85f,.8f,.8f,a*.5f); break;
	case 16: spr(x,y,z,.35f,1,.75f,.3f,a*1.2f); break; case 17: spr(x,y,z,.35f,.4f,.8f,1,a*1.2f); break; case 18: spr(x,y,z,.35f,1,.4f,.8f,a*1.2f); break; case 20: spr(x,y,z,.13f,1,.3f,.3f,.9f); break; case 21: spr(x,y,z,.13f,.3f,1,.4f,.9f); break; case 22: spr(x,y,z,.13f,.4f,.6f,1,.9f); break; case 23: spr(x,y,z,.13f,1,.9f,.3f,.9f); break;
	case 24: spr(x,y,z,.3f,.7f,.8f,1,a*.8f); break; case 25: spr(x,y,z,.45f+g*.8f,1,.6f,.25f,a); break; default: spr(x,y,z,1.0f+g*3.2f,1,.45f+.4f*a,.15f+.4f*a*a,a*.8f); } } }
static void flight(void) { float zl=S(things[3].z),xl=0,yl=0; for (int i=0;i<7;i++) { xl+=S(things[i].x)/7; yl+=S(things[i].y)/7; zl+=0; } float t=env.time,side=sinf(t*.55f)*9; look(xl*.8f+side,yl+5.5f+2*sinf(t*.4f),zl-22,xl,yl-1.5f,zl+14,sinf(t*.5f)*.09f,1.05f); env.shx=xl; env.shy=yl; env.shz=zl+(D>2?30:12); env.shsize=D>2?75:34; sky(0); scenery(0); Mtx34* m=put(m_water,tex[T_WATER],F_WATER|F_LAND|F_SHINY|F_ALPHA,1,0xffffffe0); m_make(m,floorf(env.eye[0]/14)*14,0,floorf(env.eye[2]/14)*14,0,0,0,1);
	for (int i=0;i<nthings;i++) { const Thing* p=&things[i]; float x=S(p->x),y=S(p->y),z=S(p->z); int in=seen(x,y,z,6); if (!in&&!shaded(x,z,4)) continue; Mtx34* q=put(m_plane[p->kind],tex[T_PANEL],F_CAST|F_SHINY|(in?0:F_SHADOWONLY),1,0xffffffff); m_make(q,x,y,z,TURN(p->yaw),TURN(-p->vy),TURN((p->roll+2048&4095)-2048),1); if (in) { float k=.7f+.3f*sinf(t*50+i),c=cosf(TURN(p->yaw)),s=sinf(TURN(p->yaw)); for (int e=-1;e<2;e+=2) spr(x+c*1.7f*e-s*1.6f,y-.28f+sinf(TURN(p->roll))*1.7f*e,z-s*1.7f*e-c*1.6f,.55f,1,.7f*k,.3f,1); } } dust(0); }
static void race(void) { const Thing* h=&things[NCAR/2]; float x=S(h->x),y=.6f,z=S(h->z),a=TURN(h->yaw),t=env.time; int cut=cam_t/210; if (cut==0) look(x-sinf(a)*9,3.0f,z-cosf(a)*9,x+sinf(a)*6,1.2f,z+cosf(a)*6,0,1.1f); else if (cut==1) look(x+sinf(a+2.4f)*7,1.3f+t*.1f,z+cosf(a+2.4f)*7,x+sinf(a)*3,1,z+cosf(a)*3,.03f,1.15f); else { float q=a+.9f; look(x-sinf(q)*26,9+3*sinf(t),z-cosf(q)*26,x+sinf(a)*8,0,z+cosf(a)*8,0,1.0f); }
	env.shx=x+sinf(a)*(D>2?25:12); env.shy=0; env.shz=z+cosf(a)*(D>2?25:12); env.shsize=D>2?60:30; sky(1); scenery(1);
	int nl=PICK(64,80,120,120); for (int i=0;i<nl;i++) { int32_t X,Z,Y; road(i*65536/nl,&X,&Z,&Y); float b=TURN(Y),sd=i&1?1:-1,lx=S(X)+cosf(b)*12.5f*sd,lz=S(Z)-sinf(b)*12.5f*sd; if (!seen(lx,4,lz,6)) continue; m_make(put(m_lamp,tex[T_METAL],shaded(lx,lz,2)?F_CAST:0,1,0xffffffff),lx,0,lz,b+(sd>0?-PI2/4:PI2/4),0,0,1); spr(S(X)+cosf(b)*9.3f*sd,7.7f,S(Z)-sinf(b)*9.3f*sd,1.7f,1,.85f,.55f,.8f); }
	for (int i=0;i<nthings;i++) { const Thing* p=&things[i]; float cx=S(p->x),cz=S(p->z),b=TURN(p->yaw); int in=seen(cx,.7f,cz,3); if (!in&&!shaded(cx,cz,3)) continue; Mtx34* q=put(m_car[p->kind],tex[T_WHITE],F_CAST|F_SHINY|(in?0:F_SHADOWONLY),5,0xffffffff); m_make(q,cx,.08f+.015f*sinf(p->phase*.01f),cz,b,0,-p->roll*.0009f,1); for (int w=0;w<4;w++) { Mtx34 l; m_make(&l,(w&1?.86f:-.86f),.30f,(w&2?1.35f:-1.4f),0,p->phase*.0045f,0,1); if (w&2) { Mtx34 st; float g=(p->roll)*.004f; g=g>.5f?.5f:g<-.5f?-.5f:g; m_make(&st,(w&1?.86f:-.86f),.30f,1.35f,g,p->phase*.0045f,0,1); l=st; } m_mul(q+1+w,q,&l); }
		if (in) { float s=sinf(b),c=cosf(b); for (int e=-1;e<2;e+=2) { spr(cx+s*2.3f+c*.65f*e,.7f,cz+c*2.3f-s*.65f*e,.75f,1,.95f,.8f,.8f); spr(cx-s*2.25f+c*.65f*e,.7f,cz-c*2.25f-s*.65f*e,.55f,1,.12f,.08f,.9f); } } } dust(1); }
/* a person or a machine: ten matrices from a few turns */
static void body(Mtx34* q,float x,float y,float z,float yaw,float lean,float hip,float up[4],float lo[4],float splay,float s,const float* g) { /* up, lo: arms left right, legs left right. g: sizes */
	m_make(q,x,y+hip*s,z,yaw,lean,0,s); Mtx34 l; m_make(&l,0,g[0],g[7],0,-lean,0,1); m_mul(q+1,q,&l); for (int i=0;i<2;i++) { float e=i?1:-1; m_make(&l,g[1]*e,g[2],0,0,up[i],splay*e,1); m_mul(q+2+i,q,&l); m_make(&l,0,-g[3],0,0,lo[i],0,1); m_mul(q+4+i,q+2+i,&l); m_make(&l,g[4]*e,g[5],0,0,up[2+i]-lean,g[8]*e,1); m_mul(q+6+i,q,&l); m_make(&l,0,-g[6],0,0,lo[2+i],0,1); m_mul(q+8+i,q+6+i,&l); } }
static void crowd(void) { float t=env.time,a=.6f+t*.16f,R=(D>2?44:26)-t*1.1f; int cut=cam_t/210; if (cut==1) { a+=1.5f; look(sinf(a)*19,3.1f,cosf(a)*19,sinf(a+.35f)*2,2.6f,cosf(a+.35f)*2,0,1.1f); } else look(sinf(a)*R,9+2*sinf(t*.5f)+(cut?7:0),cosf(a)*R,0,2,0,0,1.0f); env.shx=env.shy=env.shz=0; env.shsize=D>2?66:38; sky(2); scenery(2); static const float g[9]={.76f,.235f,.60f,.27f,.095f,0,.42f,.01f,.03f};
	for (int i=0;i<nthings;i++) { const Thing* p=&things[i]; float x=S(p->x),z=S(p->z); int in=seen(x,.9f,z,1.2f); if (!in&&!shaded(x,z,0)) continue; Mtx34* q=put(m_man[p->kind],tex[T_CLOTH],F_CAST|(in?0:F_SHADOWONLY),10,0xffffffff); float f=TURN(p->phase),up[4],lo[4],s=.94f+.012f*(i%11); if (p->hp) { float w=sinf(f),w2=cosf(f); up[0]=w*.6f; up[1]=-w*.6f; lo[0]=-.35f-.2f*w; lo[1]=-.35f+.2f*w; up[2]=-w*.55f; up[3]=w*.55f; lo[2]=.15f+(w2<0?-w2*.8f:0); lo[3]=.15f+(w2>0?w2*.8f:0); body(q,x,.0f+.02f*sinf(2*f),z,TURN(p->yaw),.04f,.91f,up,lo,.09f,s,g); }
		else { float w=sinf(f),v=sinf(f*.5f),j=w>0?w:0; up[0]=-2.5f+.5f*w; up[1]=-2.5f-.5f*w; if (i&1) { up[0]=-1.3f+.4f*v; } lo[0]=-.5f-.4f*v; lo[1]=-.5f+.4f*v; up[2]=-.25f*j; up[3]=-.25f*j; lo[2]=.5f*j; lo[3]=.5f*j; body(q,x,.0f+.14f*(1-j),z,TURN(p->yaw)+.3f*v,.05f*w,.88f,up,lo,.28f,s,g); } }
	/* the band on the stage */ for (int i=0;i<5;i++) { float b=i*PI2/5,f=env.time*7+i,up[4]={-1.2f+.3f*sinf(f),-1.0f+.5f*sinf(f*2),-.1f,-.1f},lo[4]={-1,-.9f,.2f,.2f}; Mtx34* q=put(m_man[i+2],tex[T_CLOTH],F_CAST,10,0xffffffff); body(q,sinf(b)*2.6f,1.36f+.05f*sinf(f),cosf(b)*2.6f,b,.05f*sinf(f),.91f,up,lo,.15f,1.15f,g); }
	/* light beams, each a row of glows */ for (int i=0;i<PICK(6,8,12,12);i++) { float b=i*PI2/PICK(6,8,12,12),sw=sinf(t*1.3f+i*2)*.5f,dx=sinf(b)*(.55f+sw),dz=cosf(b)*(.55f+sw); static const float c[3][3]={{1,.3f,.4f},{.3f,.6f,1},{1,.8f,.3f}}; const float* k=c[i%3]; int n=PICK(14,16,34,34); for (int j=0;j<n;j++) { float d=(j+1)*(30.f/n); spr(sinf(b)*5+dx*d,9+d,cosf(b)*5+dz*d,1.2f+d*.11f,k[0],k[1],k[2],(D>2?.16f:.26f)*(1-j/(float)n)); } } dust(2); }
static void battle(void) { float t=env.time; int cut=cam_t/210; if (cut==0) look(isin(-60*256/40*0)/600.f-14+t*2,11,-46+t*5,2,5,20,0,1.05f); else if (cut==1) { const Thing* p=&things[2]; float a=TURN(p->yaw),x=S(p->x),y=S(p->y),z=S(p->z); static float sx,sz,sa; if (cam_t==210) { sx=x; sz=z; sa=a; } float da=a-sa; if (da>3.14159f) da-=PI2; if (da<-3.14159f) da+=PI2; sa+=da*.04f; sx+=(x-sx)*.1f; sz+=(z-sz)*.1f; float ex=sx-sinf(sa+.35f)*13,ez=sz-cosf(sa+.35f)*13; look(ex,canyon(ex*256,ez*256)/256.f+7.5f,ez,sx+sinf(sa)*14,y+5,sz+cosf(sa)*14,0,1.1f); } else { float a=t*.35f; look(sinf(a)*38,26,cosf(a)*38,0,4,0,0,1.0f); }
	env.shx=0; env.shy=0; env.shz=0; env.shsize=D>2?85:46; sky(3); scenery(3); static const float g[9]={2.95f,2.15f,2.35f,1.35f,.75f,-.1f,2.0f,.2f,.07f};
	for (int i=0;i<nthings;i++) { const Thing* p=&things[i]; float x=S(p->x),y=S(p->y),z=S(p->z),a=TURN(p->yaw); int in; if (i<nmechs) { in=seen(x,y+4,z,5); if (!in&&!shaded(x,z,4)) continue; Mtx34* q=put(m_mech[p->kind],tex[T_PANEL],F_CAST|F_SHINY|(in?0:F_SHADOWONLY),10,0xffffffff); float f=TURN(p->phase),w=sinf(f),w2=cosf(f),up[4]={-.25f-.2f*w,-1.15f,-w*.45f-.12f,w*.45f-.12f},lo[4]={-.9f,-.42f+(p->aim<5?.12f:0),.25f+(w2<0?-w2*.6f:0),.25f+(w2>0?w2*.6f:0)}; if (p->hp<=0) { float d=(60+p->hp)/14.f; d=d>1?1:d; body(q,x,y-1.8f*d,z,a,.7f*d,4.0f,up,lo,.2f,1,g); } else body(q,x,y+.1f*sinf(2*f),z,a,.05f,4.05f,up,lo,.12f,1,g); if (in&&p->hp>0) { float s=sinf(a),c=cosf(a); for (int e=-1;e<2;e+=2) spr(x+c*.7f*e-s*2.4f,y+4.2f,z-s*.7f*e-c*2.4f,.9f+.2f*sinf(t*40+i),.4f,.75f,1,.7f); } }
		else if (p->hp>0) { in=seen(x,y,z,3); if (!in&&!shaded(x,z,2)) continue; float r=TURN((p->roll+2048&4095)-2048); Mtx34* q=put(m_drone[p->kind],tex[T_PANEL],F_CAST|F_SHINY|(in?0:F_SHADOWONLY),1,0xffffffff); m_make(q,x,y,z,a,.15f,r,1); if (in) { for (int k=0;k<4;k++) { Mtx34 l; m_make(&l,(k&1?1:-1)*1.7f,.3f,(k&2?1:-1)*1.2f,t*(k&1?31:-31)+k,0,0,1); m_mul(put(m_prop,tex[T_METAL],0,1,0xffffffff),&mtx[draws[ndraws-2-k].first],&l); } spr(x,y-.2f,z,.5f,p->kind?1:.3f,p->kind?.3f:.9f,.4f,.8f); } } }
	for (int i=0;i<NSHOT;i++) { const Part* p=&shots[i]; if (!p->life) continue; int n=PICK(5,6,12,12); for (int k=0;k<n;k++) { float d=k/(float)n; spr(S(p->x)-S(p->vx)*d*1.6f,S(p->y)-S(p->vy)*d*1.6f,S(p->z)-S(p->vz)*d*1.6f,.55f*(1-d*.6f),p->kind?1:.35f,p->kind?.4f:.8f,p->kind?.3f:1,1-d*.7f); } } dust(3); }

static const char* const names[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static uint32_t fps10[4],low[4],per[4]; /* game fps, lowest second, real seconds */
#define DIM 0x9aa4b8ff
#define LIT 0xffffffff
#define GOLD 0xffd860ff
static void page(int done) { char b[32]; show3d=0; ndraws=nmtx=nsprs=nquads=0; fill(0,0,640,480,0x101828ff); fill(40,86,560,2,0x31425fff); text(40,48,2.6f,LIT,p_name); text(40+(strlen(p_name)*7+3)*2.6f,63,1.4f,DIM,"VERSION 1");
	if (!done) { text(40,112,1.6f,LIT,"FOUR SCENES, ABOUT 46 SECONDS."); text(40,138,1.6f,LIT,"IT PLAYS BY ITSELF AND SHOWS ITS"); text(40,164,1.6f,LIT,"NUMBERS AT THE END."); for (int i=0;p_info[i];i++) text(40,220+i*24,1.4f,DIM,p_info[i]); return; }
	text(40,104,1.4f,DIM,"SCENE"); text(200,104,1.4f,DIM,p_clock?"FPS":"GAME FPS"); text(330,104,1.4f,DIM,"LOWEST"); if (p_clock) text(450,104,1.4f,DIM,"SPEED"); for (int i=0;i<4;i++) { float y=132+i*28; text(40,y,1.7f,LIT,names[i]); num1(b,fps10[i]); text(186,y,1.7f,GOLD,b); num(b,low[i],3); text(334,y,1.7f,LIT,b); if (p_clock) { char* e=num(b,(fps10[i]*10+30)/60,3); *e++='%'; *e=0; text(450,y,1.7f,LIT,b); } }
	if (p_clock) { float g=1; for (int i=0;i<4;i++) g*=fps10[i]/600.f; g=sqrtf(sqrtf(g)); text(40,258,2.6f,LIT,"SCORE"); num(b,(uint32_t)(g*1000+.5f),4); text(186,258,2.6f,GOLD,b); text(300,270,1.4f,DIM,"FULL SPEED IS 1000"); }
	else { text(40,258,1.4f,DIM,"FULL SPEED SHOWS  60.0  60.0  60.0  60.0"); text(40,280,1.4f,DIM,"TIME FROM TITLE TO THIS PAGE: 46 SECONDS."); }
	text(40,318,1.7f,DIM,"SAME RUN CHECK"); for (int i=0;i<8;i++) b[i]="0123456789ABCDEF"[check>>(28-i*4)&15]; b[8]=0; text(276,318,1.7f,!strcmp(b,p_same)?0x80f0a0ff:GOLD,b); text(40,346,1.4f,DIM,"A RIGHT EMULATOR SHOWS"); text(276,346,1.4f,DIM,p_same); text(40,412,1.4f,DIM,"FINISHED. THESE NUMBERS STAY HERE."); }
static void hud(int s) {
 fill(24,430,300,30,0x0008146e); text(36,436,1.5f,LIT,names[s]); char b[16]="1 OF 4"; b[0]+=s; text(210,436,1.5f,GOLD,b); fill(24,460,300,3,0x31425fff); fill(24,460,300.f*cam_t/STEPS,3,GOLD); int f=cam_t<16?cam_t*16:cam_t>STEPS-12?(STEPS-cam_t)*21:255; f=f<0?0:f>255?255:f; if (f<255) fill(0,0,640,480,255-f); }
void bench(void) { art_letters(); page(0); uint32_t v=p_vblanks(); r_picture(); art_textures(); 
#ifndef PART
	{ uint32_t q=v; for (;;) { page(0); r_picture(); if (p_vblanks()-v>=60&&!m_sky[3]) { art_models(); } if (p_vblanks()-v>=240&&m_sky[3]) break; } (void)q; }
	for (int s=0;s<4;s++) {
#else
	art_models(); for (int s=PART;;) {
#endif
		sim_start(s); snd_scene(s); uint32_t v0=p_vblanks(),vs=v0; uint64_t u0=p_usec(),us=u0; int n=0; uint32_t lo=999; for (int t=0;t<STEPS;t++) { sim_step(s);
#ifdef SKIP
			if (t<SKIP) continue;
#endif
#ifdef EVERY /* for checking on a slow computer: only every so many pictures are drawn */
			if (t%EVERY) continue;
#endif
			if (hit_now) snd_hit(hit_now); ndraws=nmtx=nsprs=nquads=0; show3d=1; light(s); switch (s) { case 0: flight(); break; case 1: race(); break; case 2: crowd(); break; default: battle(); } hud(s); r_picture(); n++;
			if (n==60) { uint32_t f; if (p_clock) { uint64_t u=p_usec(); f=(uint32_t)(60000000ull/((u-us)|1)); us=u; } else { uint32_t w=p_vblanks(); f=w==vs?60:3600/(w-vs); vs=w; } if (f<lo) lo=f; n=0; } }
		if (p_clock) { uint64_t d=p_usec()-u0; fps10[s]=(uint32_t)(STEPS*10000000ull/(d|1)); } else { uint32_t d=p_vblanks()-v0; fps10[s]=d?STEPS*600/d:600; } if (fps10[s]>597&&fps10[s]<604) fps10[s]=600; low[s]=lo>58&&lo<62?60:lo;
		{ char b[64]="scene "; b[6]='1'+s; b[7]=' '; num1(b+8,fps10[s]); strcat(b," check "); int k=strlen(b); for (int i=0;i<8;i++) b[k+i]="0123456789ABCDEF"[check>>(28-i*4)&15]; b[k+8]=0; p_text(b); } }
	snd_scene(-1); page(1);
#ifdef GEKKO
	{ extern uint32_t p_free(void); char b[40]="free "; num(b+5,p_free()/1024,6); p_text(b); }
#endif
 for (;;) { page(1); r_picture(); } }
