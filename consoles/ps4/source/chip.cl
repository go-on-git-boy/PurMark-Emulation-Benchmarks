/* chip.cl : the programs of the picture chip. Every one gets the address of a small table: 0 numbers of this thing, 1 points, 2 numbers of this picture, 3 smooth reading, 4 comparing (shadows), 5 reading without repeating; then the pictures */
#include "gcn.h"
typedef struct { u4 d,v,f,lin,cmp,clamp; u4 pad[2]; u8_ tex[6]; } Table;
#define T(lo,hi) ((CP Table*)(((ulong)(hi)<<32)|(lo)))
#define D(i) g_const(t->d,(i)*16)
#define P(i) g_const(t->f,(i)*16)
#define IN(c,a) __builtin_amdgcn_interp_p2(__builtin_amdgcn_interp_p1(ij.x,c,a,m0),ij.y,c,a,m0)
#define IN4(a) ((f4)(IN(0,a),IN(1,a),IN(2,a),IN(3,a)))
static FN float dot3(f3 a,f3 b) { return a.x*b.x+a.y*b.y+a.z*b.z; } static FN float dot4(f4 a,f4 b) { return a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w; } static FN f3 cross3(f3 a,f3 b) { return a.yzx*b.zxy-a.zxy*b.yzx; }
static FN float sat(float x) { return g_min(g_max(x,0),1); } static FN f3 sat3(f3 x) { return (f3)(sat(x.x),sat(x.y),sat(x.z)); } static FN f3 unit(f3 a) { return a*g_rsq(g_max(dot3(a,a),1e-12f)); } static FN float mixf(float a,float b,float t) { return a+(b-a)*t; } static FN f3 mix3(f3 a,f3 b,float t) { return a+(b-a)*t; }
static FN float powr_(float a,float b) { return g_exp2(b*g_log2(g_max(a,1e-6f))); }
static FN float hw16(U32 v,int hi) { return (float)(hi?(int)v>>16:(int)(v<<16)>>16); }
typedef struct { f4 p; f3 n; float b; f2 uv; } Pt;
static FN Pt point(u4 q) { Pt r; r.p=(f4)(hw16(q.x,0),hw16(q.x,1),hw16(q.y,0),1); r.n=((f3)((float)(q.z&255),(float)(q.z>>8&255),(float)(q.z>>16&255))-128.f)*(1/127.f); r.b=(float)(q.z>>24)*(1/255.f); r.uv=(f2)(hw16(q.w,0),hw16(q.w,1))*(1/4096.f); return r; }
/* things: D 0-3 the place on the screen, 4-6 the place in the world, 7-9 lamps, 10-12 their colours, 13 light everywhere (w: kind), 14-15 look up by the normal, 16 how solid, fog, fog, water; 17 colour of the fog (w: how rough) ; 18 eye */
FN void solid_v(U32 lo,U32 hi,U32 id) { CP Table* t=T(lo,hi); Pt q=point(g_vertex(t->v,id)); f4 w=(f4)(dot4(D(4),q.p),dot4(D(5),q.p),dot4(D(6),q.p),1); f3 n=unit((f3)(dot3(D(4).xyz,q.n),dot3(D(5).xyz,q.n),dot3(D(6).xyz,q.n))); f4 s=(f4)(dot4(D(0),q.p),dot4(D(1),q.p),dot4(D(2),q.p),dot4(D(3),q.p));
	f4 k=D(13),m=D(16); f2 uv=k.w==1?(f2)(dot3(n,D(14).xyz),dot3(n,D(15).xyz))+.5f:q.uv; float b=k.w==2?1:q.b,a=k.w==2?q.b*m.x:m.x; g_exp(12,s,1); g_exp(32,(f4)(uv.x,uv.y,s.w*m.y+m.z,a),0); g_exp(33,(f4)(w.x,w.y,w.z,b),0); g_exp(34,(f4)(n.x,n.y,n.z,s.w),0); }
/* what the lamp sees: P 0-2 */
FN void shadow_v(U32 lo,U32 hi,U32 id) { CP Table* t=T(lo,hi); Pt q=point(g_vertex(t->v,id)); f4 w=(f4)(dot4(D(4),q.p),dot4(D(5),q.p),dot4(D(6),q.p),1); g_exp(12,(f4)(dot4(P(0),w),dot4(P(1),w),dot4(P(2),w),1),1); g_exp(32,(f4)(q.uv.x,q.uv.y,0,0),0); }
FN void shadow_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { CP Table* t=T(lo,hi); g_kill(g_sample(t->tex[0],t->lin,IN(0,0),IN(1,0)).w>.25f); g_out((f4)(0,0,0,0)); }
/* 3: how many points of light; from 4 on: place and reach, colour */
static FN void solid(U32 lo,U32 hi,U32 m0,f2 ij,f2 at,int holes) { CP Table* t=T(lo,hi); f4 a=IN4(0),wp=IN4(1),nn=IN4(2); f4 mt=D(16),fc=D(17),k=D(13); f2 uv=a.xy; f4 now=P(3);
	f4 q=g_sample(t->tex[0],t->lin,uv.x,uv.y); f4 r=g_sample(t->tex[1],t->lin,uv.x,uv.y); if (holes) g_kill(q.w>.25f);
	f3 n=unit(nn.xyz),x=unit(cross3(n,(f3)(.3f,.1f,.95f))),y=cross3(n,x),e=unit(D(18).xyz-wp.xyz); f3 b=r.xyz*2-1.00392f;
	if (mt.w>0) { f4 r2=g_sample(t->tex[1],t->lin,uv.x*.37f+now.y*.013f,uv.y*.37f-now.y*.021f),r3=g_sample(t->tex[1],t->lin,uv.x*1.7f-now.y*.05f,uv.y*1.7f+now.y*.031f),r4=g_sample(t->tex[1],t->lin,uv.x*.09f-now.y*.006f,uv.y*.09f+now.y*.004f); b=r2.xyz*2+r3.xyz*2+r4.xyz*3-3.514f; b.z=g_abs(b.z)*1.1f; q=g_sample(t->tex[0],t->lin,uv.x*.5f+b.x*.05f+now.y*.01f,uv.y*.5f+b.y*.05f); }
	n=unit(x*b.x+y*b.y+n*g_max(b.z,.05f)); float ne=sat(dot3(n,e)); f3 base=q.xyz*q.xyz*2.2f,sum=k.xyz*wp.w*(.72f+.28f*n.y),shine=(f3)(0,0,0); float rough=fc.w,tight=mixf(160,14,rough),gain=mixf(1.5f,.10f,rough)*(.3f+q.y);
	float lit=1; if (now.z>0) { f4 w=(f4)(wp.x,wp.y,wp.z,1)+(f4)(nn.x,nn.y,nn.z,0)*now.w; f3 s=(f3)(dot4(P(0),w),dot4(P(1),w),dot4(P(2),w)); f2 c=(f2)(s.x*.5f+.5f,.5f-s.y*.5f); float g=0; const float o=1.3f/2048; for (int j=-1;j<=1;j++) for (int i=-1;i<=1;i++) g+=g_shade(t->tex[2],t->cmp,s.z-.0012f,c.x+i*o,c.y+j*o); float edge=sat((1-g_max(g_max(g_abs(s.x),g_abs(s.y)),g_abs(s.z*2-1)))*12); lit=mixf(1,g*(1/9.f),edge); }
	for (int i=0;i<3;i++) { f3 l=D(7+i).xyz,c=D(10+i).xyz*wp.w; float d=sat(dot3(n,l)); if (i==0) d*=lit; f3 h=unit(l+e); float f=powr_(sat(dot3(n,h)),tight)*d; sum+=c*d; shine+=c*(f*gain); }
	int many=(int)now.x; for (int i=0;i<many;i++) { f4 p=P(4+i*2); f3 l=p.xyz-wp.xyz; float dd=dot3(l,l),z=sat(1-dd*p.w); if (z>0) { l*=g_rsq(g_max(dd,1e-4f)); f3 c=P(5+i*2).xyz*(z*z); float d=sat(dot3(n,l)*.85f+.15f); f3 h=unit(l+e); sum+=c*d; shine+=c*(powr_(sat(dot3(n,h)),tight)*d*gain); } }
	f3 c=base*sum*1.9f+shine*2; float al=q.w*a.w*2; float rim=powr_(1-ne,4); c+=fc.xyz*fc.xyz*(rim*(1-rough)*.35f*wp.w);
	if (mt.w>0) { float f=.04f+.96f*powr_(1-ne,5); f3 sky=mix3(fc.xyz*fc.xyz,(f3)(.10f,.26f,.62f),sat(1-f)); c=mix3(c,sky*1.25f,sat(f*.9f+.08f))+shine*6; al=sat(al+f); }
	c=mix3(fc.xyz*fc.xyz*.95f,c,sat(a.z)); g_out((f4)(c.x,c.y,c.z,sat(al))); }
FN void solid_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { solid(lo,hi,m0,ij,at,0); }
FN void holes_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { solid(lo,hi,m0,ij,at,1); }
/* flat pictures: four corners make two triangles. A corner: place (4 numbers), then picture place (2 halves), colour */
FN void flat_v(U32 lo,U32 hi,U32 id) { CP Table* t=T(lo,hi); U32 q=id/6,c=id-q*6; c=c<3?c:c==3?0:c-2; U32 i=(q*4+c)*2; u4 a=g_vertex(t->v,i),b=g_vertex(t->v,i+1); f4 p=as_float4(a); g_exp(12,p,1); g_exp(32,(f4)(as_float(b.x),as_float(b.y),p.w,0),0); g_exp(33,(f4)((float)(b.z&255),(float)(b.z>>8&255),(float)(b.z>>16&255),(float)(b.z>>24))*(1/255.f),0); }
static FN f4 sat4_(f4 x) { return (f4)(sat(x.x),sat(x.y),sat(x.z),sat(x.w)); }
FN void flat_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { CP Table* t=T(lo,hi); f4 a=IN4(0),c=IN4(1),q=g_sample(t->tex[0],t->clamp,a.x,a.y); g_out(sat4_((q*c)*2)); }
/* light and smoke in the scenes: softer where they meet a surface */
FN void puff_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { CP Table* t=T(lo,hi); f4 a=IN4(0),c=IN4(1),q=g_sample(t->tex[0],t->clamp,a.x,a.y)*c*2; f4 m=D(0); g_out((f4)(q.x*q.x*m.x,q.y*q.y*m.x,q.z*q.z*m.x,sat(q.w))); }
/* whole screen steps. D0: size of what is read (1/w, 1/h, w, h), D1: numbers */
FN void full_v(U32 lo,U32 hi,U32 id) { float x=id==1?3:-1,y=id==2?-3:1; g_exp(12,(f4)(x,y,0,1),1); g_exp(32,(f4)(x*.5f+.5f,.5f-y*.5f,0,0),0); }
FN void bright_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { CP Table* t=T(lo,hi); float u=IN(0,0),v=IN(1,0); f4 s=D(0),k=D(1); f3 c=(f3)(0,0,0); for (int i=0;i<4;i++) { f3 q=g_samplel(t->tex[0],t->clamp,u+(i&1?1:-1)*s.x,v+(i&2?1:-1)*s.y,0).xyz; float b=g_max(g_max(q.x,q.y),q.z); c+=q*(sat((b-k.x)*k.y)/(1+b*.25f)); } g_out((f4)(c.x*.25f,c.y*.25f,c.z*.25f,1)); }
FN void blur_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { CP Table* t=T(lo,hi); float u=IN(0,0),v=IN(1,0); f4 s=D(0),k=D(1); f3 c=g_samplel(t->tex[0],t->clamp,u,v,0).xyz*.16f; float w=.15f; for (int i=1;i<7;i++) { float o=i*1.5f; c+=(g_samplel(t->tex[0],t->clamp,u+o*k.x*s.x,v+o*k.y*s.y,0).xyz+g_samplel(t->tex[0],t->clamp,u-o*k.x*s.x,v-o*k.y*s.y,0).xyz)*w; w*=.66f; } g_out((f4)(c.x,c.y,c.z,1)); }
/* corners are darker: how much of the room around a point is filled. D1: ZA, ZB, reach over the height of the picture */
static FN float far_(f4 k,float z) { return k.y/(z-k.x); }
FN void corner_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { CP Table* t=T(lo,hi); float u=IN(0,0),v=IN(1,0); f4 k=D(1),s=D(0); float z=far_(k,g_samplel(t->tex[0],t->clamp,u,v,0).x); U32 gx=(U32)at.x&3,gy=(U32)at.y&3; float turn=(float)((gx*4+gy*9+(gx&1)*7)&15)*(1/16.f)*.618f+(float)((gx+gy*2)&3)*.09f; float r=g_min(k.z/z,.12f),o=0; for (int i=0;i<12;i++) { float an=(i*.381966f+turn),l=r*g_sqrt((i+.5f)*(1/12.f)); float x=u+g_sin(g_fract(an))*l*.5625f,y=v+g_sin(g_fract(an+.25f))*l; float q=far_(k,g_samplel(t->tex[0],t->clamp,x,y,0).x),d=(z-q)*k.w; o+=d>.02f*z*k.w?sat(d*2)*sat(2-d*.5f):0; } float g=1-o*(1/12.f)*.85f; g_out((f4)(g,g,g,1)); }
static FN f3 tone(f3 c) { c*=.80f; float g=dot3(c,(f3)(.3f,.59f,.11f)); c=(f3)(g_max(0,g+(c.x-g)*1.18f),g_max(0,g+(c.y-g)*1.18f),g_max(0,g+(c.z-g)*1.18f)); c=(c*(c*2.51f+.03f))/(c*(c*2.43f+.59f)+.14f); c=sat3(c); return (f3)(g_sqrt(c.x),g_sqrt(c.y),g_sqrt(c.z)); }
FN void last_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { CP Table* t=T(lo,hi); float u=IN(0,0),v=IN(1,0); f4 s=D(0),k=D(1);
	#define Q(X,Y) tone(g_samplel(t->tex[0],t->clamp,u+(X)*s.x,v+(Y)*s.y,0).xyz)
	#define L(c) dot3(c,(f3)(.3f,.59f,.11f))
	f3 m=Q(0,0),a=Q(-1,-1),b=Q(1,-1),c=Q(-1,1),d=Q(1,1); float lm=L(m),la=L(a),lb=L(b),lc=L(c),ld=L(d),lo_=g_min(lm,g_min(g_min(la,lb),g_min(lc,ld))),hi_=g_max(lm,g_max(g_max(la,lb),g_max(lc,ld))); 
	if (hi_-lo_>.06f) { float dx=-(la+lb)+(lc+ld),dy=(la+lc)-(lb+ld),q=g_max((la+lb+lc+ld)*.03125f,.0078f),i=1/(g_min(g_abs(dx),g_abs(dy))+q); dx=g_min(g_max(dx*i,-6),6); dy=g_min(g_max(dy*i,-6),6); f3 e=(Q(dx*-.16667f,dy*-.16667f)+Q(dx*.16667f,dy*.16667f))*.5f,f=e*.5f+(Q(dx*-.5f,dy*-.5f)+Q(dx*.5f,dy*.5f))*.25f; float lf=L(f); m=lf<lo_||lf>hi_?e:f; }
	float ao=0; for (int i=0;i<4;i++) ao+=g_samplel(t->tex[2],t->clamp,u+(i&1?2:-2)*s.x,v+(i&2?2:-2)*s.y,0).x*.25f; f3 g=g_samplel(t->tex[1],t->clamp,u,v,0).xyz*k.x; m*=ao; g=sat3(g); m=m+g-m*g; float vx=(u-.5f)*1.1f,vy=v-.5f; m*=1-.45f*(vx*vx+vy*vy); g_out((f4)(m.x,m.y,m.z,1)); }
