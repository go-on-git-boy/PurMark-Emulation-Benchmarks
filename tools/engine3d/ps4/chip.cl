/* chip.cl : the two programs of the graphics chip. Both get the address of a small table: the points, two lines of numbers, how the picture is read, the picture */
#include "gcn.h"
typedef struct { u4 v,f,s,pad; u8_ tex; } Table;
#define T(lo,hi) ((CP Table*)(((ulong)(hi)<<32)|(lo)))
#define IN(c,a) __builtin_amdgcn_interp_p2(__builtin_amdgcn_interp_p1(ij.x,c,a,m0),ij.y,c,a,m0)
static FN float sat(float x) { return g_min(g_max(x,0),1); }
/* a point as the game gives it: place on a screen of 640 by 480, 1/depth, place in the picture, color. The depth kept is 1/depth, so near is large */
FN void point_v(U32 lo,U32 hi,U32 id) { CP Table* t=T(lo,hi); u4 a=g_vertex(t->v,id*2),b=g_vertex(t->v,id*2+1); f4 p=as_float4(a); float iz=p.z>1e-6f?p.z:1e-6f,w=1.0f/iz; float x=p.x*(1.0f/320)-1,y=1-p.y*(1.0f/240);
	g_exp(12,(f4)(x*w,y*w,(p.z*(1.0f/128))*w,w),1); g_exp(32,(f4)(p.w,as_float(b.x),w,0),0); g_exp(33,(f4)((float)(b.y&255),(float)(b.y>>8&255),(float)(b.y>>16&255),(float)(b.y>>24))*(1/255.f),0); }
/* line 0: picture or not, where the haze ends, 1 over its length. Line 1: its color */
FN void point_f(U32 lo,U32 hi,U32 m0,f2 ij,f2 at) { CP Table* t=T(lo,hi); f4 k=g_const(t->f,0); float u=IN(0,0),v=IN(1,0),w=IN(2,0); f4 c=(f4)(IN(0,1),IN(1,1),IN(2,1),IN(3,1));
	if (k.x>0) c*=g_sample(t->tex,t->s,u,v);
	if (k.z>0) { f4 h=g_const(t->f,16); float n=sat((k.y-w)*k.z); c.xyz=h.xyz+(c.xyz-h.xyz)*n; }
	g_out((f4)(sat(c.x),sat(c.y),sat(c.z),sat(c.w))); }
