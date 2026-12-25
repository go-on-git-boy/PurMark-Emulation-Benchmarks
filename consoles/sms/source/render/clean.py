# clean.py HOSTDIR : makes capc out of cap (cap.py): the same scenes with plain colours, light in steps, dark lines round the things, one clear colour for every point. For consoles with few colours
import sys,re,subprocess
H=sys.argv[1]
def sub(s,a,b,n=1): assert s.count(a)>=1,a; return s.replace(a,b)
c=open(H+'/cap.c').read().replace('build2/','build3/')
import os,shutil
os.makedirs(H+'/build3',exist_ok=True)
for f in os.listdir(H+'/build2'): shutil.copy(H+'/build2/'+f,H+'/build3/'+f)
for f in os.listdir(H+'/build3'):
    p=H+'/build3/'+f; s=open(p).read(); s=re.sub(r'(static (?:APART )?void ray\([^)]*\) \{)',r'\1 if (NORAY) return; ',s); s=re.sub(r'(static (?:APART )?float) noise\(([^)]*)\) \{',r'\1 noise(\2) { return .5f; ',s); open(p,'w').write(s)
p=H+'/build3/art.h'; s=open(p).read()
s=sub(s,'if (r<.05f)','if (0)'); s=sub(s,'k=(k<.03f?.74f:k<.06f?.86f:.92f)','k=.92f'); s=sub(s,'i<1500','i<0'); s=sub(s,'k=(x+y&3)<1?.3f:(x+y&3)<2?.75f:1.05f','k=.95f'); s=sub(s,'int row=y>>4,off=(row&1)*16,j=(y&15)<2||((x+off)&31)<2; float h=hash((x+off)>>5&7,row)','int row=y>>5,off=(row&1)*32,j=(y&31)<4||((x+off)&63)<4; float h=(hash((x+off)>>6&3,row)>.7f)*.6f'); s=sub(s,'d=(((x^y)&1)-.5f)/40','d=0'); s=sub(s,'.12f*((int)(d*30)&1)','.04f'); s=sub(s,'pic[y*256+x]=f[0]','pic[y*256+x]=((f[0]&0xF7DE)>>1)+((f[1]&0xF7DE)>>1)')
open(p,'w').write(s)
p=H+'/build3/scenes.h'; s=open(p).read(); s=sub(s,'float b=fsin(T*.6f+hash(i+90,k));','float b=fsin(5*.6f+hash(i+90,k));'); s=sub(s,'amp(&p,.22f+.2f*b+g.shake*.12f,z<34)','amp(&p,.22f+.2f*b,z<34)'); s=re.sub(r'(static (?:APART )?void ray\([^)]*\) \{)',r'\1 if (NORAY) return; ',s); s=sub(s,'card3(0,5,10.8f,7,7,0,0,1,1,0x58ff3070,0x58ff3070);','if (!NORAY) card3(0,5,10.8f,7,7,0,0,1,1,0x58ff3070,0x58ff3070);'); s=sub(s,'ice(RT,1); ice(RT,0);','if (!NORAY) { ice(RT,1); ice(RT,0); }'); s=sub(s,'sky(live(0),T*.004f)','sky(T565(TX_SKY(0)),0)'); s=sub(s,'sky(T565(TX_SKY(1)),T*.006f)','sky(T565(TX_SKY(1)),0)'); s=sub(s,'sky(T565(TX_SKY(3)),T*.002f)','sky(T565(TX_SKY(3)),0)'); open(p,'w').write(s)
c=sub(c,'static int layer,part_;','static int layer,part_,NORAY;')
c=sub(c,'static float *Z,*C;','static float *Z,*C; static u8* LA; static float lines_=.09f; static float st_(float v,float n) { return floorf(v*n+.5f)/n; }')
c=sub(c,'o,g,16);','o,g,16); ')
c=sub(c,'if (h[0]&8) { texel(','if (solid&&layer) { float m=fmaxf(g[0],fmaxf(g[1],g[2])),q_=st_(m,LEV_); if (q_<1/LEV_) q_=1/LEV_; if (m>.01f) for (int k=0;k<3;k++) g[k]*=q_/m; } if (h[0]&8) { texel(')
c=sub(c,'for (int k=0;k<4;k++) o[k]*=g[k]; }','if (!solid) o[3]=o[3]>.55f?1:o[3]>.22f?.55f:o[3]>.06f?.2f:0; for (int k=0;k<4;k++) o[k]*=g[k]; }')
c=sub(c,'f=f<0?0:f>1?1:f;','f=f<0?0:f>1?1:f; f=st_(f,5);')
c=sub(c,'Z[i]=iz; Y[i]=','Z[i]=iz; LA[i]=fine?layer:1; Y[i]=')
c=sub(c,'Y=malloc(PW*PH); }','Y=malloc(PW*PH); free(LA); LA=malloc(PW*PH); }')
c=sub(c,'static float *Z,*C;','static float LEV_=5; static float *Z,*C;')
i=c.index('static void out(FILE* f,int over)'); j=c.index('\n',i)
c=c[:i]+r'''static void out(FILE* f,int over) { int w=PW/over,h=PH/over,n=over*over; u8* o=malloc(w*h*4); float* z=malloc(w*h*4); u8* l=malloc(w*h);
	for (int y=0;y<h;y++) for (int x=0;x<w;x++) { float m[4]={0}; for (int b=0;b<n;b++) { float* c=C+((y*over+b/over)*PW+x*over+b%over)*4; for (int k=0;k<4;k++) m[k]+=c[k]/n; } int best=0; float bd=1e9; int full=m[3]>=.5f; for (int b=0;b<n;b++) { int at=(y*over+b/over)*PW+x*over+b%over; float* c=C+at*4; if (full&&c[3]<.5f) continue; float d=0; for (int k=0;k<3;k++) d+=fabsf(c[k]-m[k]); if (d<bd) { bd=d; best=at; } } float* c=C+best*4; int i=y*w+x; for (int k=0;k<3;k++) o[i*4+k]=c[k]>1?255:(int)(c[k]*255+.5f); o[i*4+3]=!full&&c[3]>=.5f?0:c[3]>1?255:(int)(c[3]*255+.5f); z[i]=full||c[3]>.01f?Z[best]:0; l[i]=z[i]>0?LA[best]:0; }
	u8* e=calloc(1,w*h); for (int y=0;y<h;y++) for (int x=0;x<w;x++) { int i=y*w+x; static const int D[4][2]={{1,0},{-1,0},{0,1},{0,-1}}; for (int k=0;k<4;k++) { int X=x+D[k][0],Y_=y+D[k][1],X2=x-D[k][0],Y2=y-D[k][1]; if (X<0||Y_<0||X>=w||Y_>=h) continue; int j=Y_*w+X; if (l[j]<2||z[j]<LINEFAR) continue; float bk=X2>=0&&Y2>=0&&X2<w&&Y2<h?fabsf(z[i]-z[Y2*w+X2]):0; if (z[j]-z[i]>lines_*z[j]+1.5f*bk) e[i]=1; } }
	if (NOLINES==0) for (int i=0;i<w*h;i++) if (e[i]) { for (int k=0;k<3;k++) o[i*4+k]=k==1?4:k?20:14; o[i*4+3]=255; } fwrite(o,1,w*h*4,f); fflush(f); free(o); free(z); free(l); free(e); }'''+c[j:]
c=sub(c,'static void clear(void)','static float LINEFAR; static int NOLINES; static void clear(void)') if c.index('static void clear(void)')<c.index('static void out(FILE') else c
c=sub(c,'begin_(); TCAM=','begin_(); NORAY=env("NORAY",0); LINEFAR=getenv("LINEFAR")?atof(getenv("LINEFAR")):0; NOLINES=env("NOLINES",0); LEV_=getenv("LEV")?atof(getenv("LEV")):5; TCAM=')
c=sub(c,'T3* t=late+nlate++;','T3* t=late+nlate++; ')
open(H+'/capc.c','w').write(c); subprocess.run(['gcc','-O3','-march=native','-ffast-math','-w','-fno-strict-aliasing','capc.c','-o','capc','-lm'],cwd=H,check=True)
