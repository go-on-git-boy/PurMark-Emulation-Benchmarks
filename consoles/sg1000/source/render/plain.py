"""plain.py : gives host.c a second way to draw: PIXELS=1. The same places, figures and camera, but as pixel art: every material one colour, light in three steps, a dark line of one point around everything that stands in front of something else. Every point takes the colour most of it shows, nothing is mixed"""
s=open('host.c').read()
if 'PIXELS' in s: raise SystemExit
def sub(a,b,n=1):
    global s; assert a in s,a[:60]; s=s.replace(a,b,n)
sub('static int layer,part_;','static int PIXELS; static int layer,part_;')
sub('static u32 H[4]; static V tri[3];','static float INK=1.12f,THIN=0,SAT=1.1f,GAIN=1.3f; static u32* O; static u8* LAYER_; static int HOLD; static u32 H[4]; static V tri[3];')
sub('for (int k=0;k<4;k++) o[k]*=g[k]; } else','if (PIXELS) { u32 tx=(h[3]&0x1fffff)<<3; if (tx==TX_SMOKE) continue; if (tx==TX_GLOW) { u32 tint=t[0].c&0xffffff; if (tint==0xff80a0||tint==0x8070ff||(now_part==BATTLE&&(Z[i]>.0004f||tint==0xff3070))) continue; o[3]=o[3]>.22f?.55f:0; } if (tx==TX_LID||tx==TX_LITTLE||tx==TX_FONT) o[3]=o[3]>.5f; if (tx>=TX_FIRE&&tx<TX_LIVE(0)) for (int k=0;k<4;k++) o[k]=floorf(o[k]*3+.5f)/3; float m=fmaxf(g[0],fmaxf(g[1],g[2])),q=m<.42f?.36f:m<.7f?.62f:m<.93f?.86f:1; if (m>.001f&&solid) for (int k=0;k<3;k++) g[k]*=q/m; } for (int k=0;k<4;k++) o[k]*=g[k]; } else')
sub('f=f<0?0:f>1?1:f;','f=f<0?0:f>1?1:f; if (PIXELS) f=floorf(f*3+.5f)/3;')
sub('memcpy(c,o,16); Z[i]=iz;','memcpy(c,o,16); Z[i]=iz; O[i]=h[3]*31+layer; LAYER_[i]=layer;')
sub('D=malloc(PW*PH);','D=malloc(PW*PH); free(O); O=calloc(PW*PH,4); free(LAYER_); LAYER_=calloc(PW*PH,1);')
sub('static u32 H[4]; static','static int now_part; static u32 H[4]; static')
sub('static int now_part=-1;','''/* the drawing as pixel art: what most of the point shows, and the dark line */
static int ground_(u32 o) { for (int l=0;l<20;l++) { u32 t[3]={T565(TX_TONGUE),T565(TX_FLOOR),T565(TX_WALL)}; for (int k=0;k<3;k++) if (o==t[k]*31+l) return 1; } return 0; }
static void outplain(FILE* f,int over) { int w=PW/over,h=PH/over,n=over*over; u8* o=calloc(w*h,4),*e=calloc(w*h,1); float* z=calloc(w*h,4); u8* gr=calloc(w*h,1);
	for (int y=0;y<h;y++) for (int x=0;x<w;x++) { int best=-1,bi=0; int at[64]; for (int b=0;b<over;b++) for (int a=0;a<over;a++) at[b*over+a]=(y*over+b)*PW+x*over+a; unsigned char used[64]={0}; for (int i=0;i<n;i++) { if (used[i]) continue; int m=0; float* p=C+at[i]*4; for (int j=0;j<n;j++) { float* q=C+at[j]*4; if (fabsf(p[0]-q[0])+fabsf(p[1]-q[1])+fabsf(p[2]-q[2])+fabsf(p[3]-q[3])<.06f) m++,used[j]=1; } if (m<n&&O[at[i]]&&!ground_(O[at[i]])) m=m*5/4; if (m>best) { best=m; bi=at[i]; } } { int c=0; for (int i=0;i<n;i++) c+=C[at[i]*4+3]>.5f&&!(HOLD&&LAYER_[at[i]]==1); if (HOLD?c*2<n:c<THIN*n) { z[y*w+x]=0; continue; } } float L_=C[bi*4]*.3f+C[bi*4+1]*.59f+C[bi*4+2]*.11f; for (int k=0;k<4;k++) { float v=C[bi*4+k]; if (k<3) v=(L_+(v-L_)*SAT)*GAIN; if (v<0) v=0; o[(y*w+x)*4+k]=v>1?255:(int)(v*255+.5f); } z[y*w+x]=Z[bi]; gr[y*w+x]=ground_(O[bi]); }
	for (int y=0;y<h;y++) for (int x=0;x<w;x++) for (int k=0;k<4;k++) { int X=x+(k==0)-(k==1),Y_=y+(k==2)-(k==3); if (X<0||Y_<0||X>=w||Y_>=h) continue; if (!gr[Y_*w+X]&&z[Y_*w+X]>.0003f&&z[Y_*w+X]>z[y*w+x]*INK) e[y*w+x]=1; }
	if (INK<50) for (int i=0;i<w*h;i++) if (e[i]) { o[i*4]=10; o[i*4+1]=4; o[i*4+2]=14; o[i*4+3]=255; } fwrite(o,1,w*h*4,f); fflush(f); free(o); free(e); free(z); free(gr); }
/* every material gets one colour */
static void avg(u16* t,int x0,int y0,int w,int h,int st,int tw_) { long r=0,g_=0,b=0; for (int p=0;p<2;p++) { u16 c=r/(w*h)<<11|g_/(w*h)<<5|b/(w*h); for (int y=y0;y<y0+h;y++) for (int x=x0;x<x0+w;x++) { u16* q=t+(tw_?(tw[y]|tw[x]<<1):y*st+x); if (p) *q=c; else { r+=*q>>11; g_+=*q>>5&63; b+=*q&31; } } if (!p&&0) break; if (!p) continue; } }
static u16 sc_(u16 c,float k) { int r=(c>>11)*k,g_=(c>>5&63)*k,b=(c&31)*k; return (r>31?31:r)<<11|(g_>63?63:g_)<<5|(b>31?31:b); }
static void plain_(void) { u16* M=(u16*)0xA4000000ul; for (int s=0;s<8;s++) { u16* t=M+TX_SKIN(s)/2; avg(t,0,0,128,128,256,1); for (int c=0;c<24;c++) if (c!=EYE) avg(t,(c&7)*32,128+(c>>3)*32,32,32,256,1); else avg(t,(c&7)*32,128+(c>>3)*32,32,32,256,1); }
	avg(M+TX_TONGUE/2,0,0,256,256,256,1); avg(whole[5],0,0,256,512,256,0);
	u16 p=c565(.52f,.33f,.26f),q=c565(.26f,.17f,.14f); for (int y=0;y<256;y++) for (int x=0;x<256;x++) M[TX_FLOOR/2+(tw[y]|tw[x]<<1)]=(y&31)<3?q:p;
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) { int row=y>>5,off=(row&1)*32,j=(y&31)<4||((x+off)&63)<4; u16 c=j?c565(.17f,.12f,.12f):((x+off>>6)*5+row*3)%7==0?c565(.44f,.21f,.18f):c565(.58f,.27f,.24f); whole[4][y*256+x]=whole[4][65536+y*256+x]=M[TX_WALL/2+(tw[y]|tw[x]<<1)]=c; }
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) { static const int cy[2]={64,176},rr[2]={38,66}; u16 c=c565(.17f,.12f,.18f); for (int k=0;k<2;k++) { float dx=x-128,dy=y-cy[k],d=fsqrt_(dx*dx+dy*dy)/rr[k]; if (d<1) c=d>.8f?c565(.62f,.55f,.62f):d>.36f?c565(.27f,.22f,.28f):c565(.5f,.44f,.5f); } if (x<9||y<9||x>246||y>246) c=c565(.42f,.32f,.38f); M[TX_AMP/2+(tw[y]|tw[x]<<1)]=c; }
	for (int s=0;s<4;s++) for (int y=0;y<256;y++) for (int x=0;x<256;x++) { static u16 row[4][256]; if (!x) { int b=y/32*32+16; long r=0,g_=0,bl=0; for (int i=0;i<256;i++) { u16 c=M[TX_SKY(s)/2+(tw[b]|tw[i]<<1)]; if (y%32) c=row[s][0]; r+=c>>11; g_+=c>>5&63; bl+=c&31; } row[s][0]=r/256<<11|g_/256<<5|bl/256; } whole[s][y*256+x]=whole[s][65536+y*256+x]=M[TX_SKY(s)/2+(tw[y]|tw[x]<<1)]=row[s][0]; } }
''')
sub('int main(int c,char** v) { begin_();','int main(int c,char** v) { begin_(); if (getenv("PLAIN")) { PIXELS=atoi(getenv("PLAIN")); if (PIXELS) plain_(); } if (getenv("INK")) INK=atof(getenv("INK")); if (getenv("HOLD")) HOLD=1; if (getenv("THIN")) THIN=atof(getenv("THIN")); if (getenv("SAT")) SAT=atof(getenv("SAT")); if (getenv("GAIN_")) GAIN=atof(getenv("GAIN_"));')
sub('out(stdout,over); }','if (PIXELS) outplain(stdout,over); else out(stdout,over); }')
open('host.c','w').write(s)
q=open('build/show.h').read(); assert 'd=.0016f' in q; q=q.replace('d=.0016f','d=PIXELS?.013f:.0016f'); open('build/show.h','w').write(q)
