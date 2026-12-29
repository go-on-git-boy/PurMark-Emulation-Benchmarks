// enc MODE(0 grey,1 colour) FRAMES.raw N OUTBASE K VK : picks per picture the K cells whose renewal helps most
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned char u8;
#define NC 360
static u8 *F; static int N,mode; static float dit=.9,AGE=.03,THR=18,SAT=1; static float lo,hi,gam;
static float set_[20][4][4][3]; static int pal5[20][4][4]; static float grey_[4][3];
static inline int SET(int row,int h){ int s=(row&1)==h?row:row+1; return s==18?0:s; }
static float pal2[4][4][3]; static int attr[NC];
static inline float (*PAL_(int row,int p))[3]{ return mode?set_[SET(row,p>>2)][p&3]:grey_; }
#define PAL(c,p) (mode==2?pal2[attr[c]]:PAL_((c)/20,p))
static const u8 by[4][4]={{0,8,2,10},{12,4,14,6},{3,11,1,9},{15,7,13,5}};
static float cor[32768][3];
static void corr(void){ for(int i=0;i<32768;i++){ float r=(i&31)/31.f,g=(i>>5&31)/31.f,b=(i>>10)/31.f; if(getenv("CORR")){ r=powf(r,1.699f);g=powf(g,1.699f);b=powf(b,1.699f); float R=.904f*r+.265f*g-.066f*b,G=.138f*r+.734f*g+.232f*b,B=.215f*r+.083f*g+.806f*b,k=.455f; r=.904f*powf(R>0?R:0,k);g=.904f*powf(G,k);b=.904f*powf(B,k);} cor[i][0]=r*255;cor[i][1]=g*255;cor[i][2]=b*255; } }
static inline float dd(float x,float y,float z){ float L=.3f*x+.59f*y+.11f*z; x-=L; z-=L; y-=L; return 2.f*L*L+.9f*(x*x+y*y+.7f*z*z); }
static inline float dist(const float*a,const float*b){ return dd(a[0]-b[0],a[1]-b[1],a[2]-b[2]); }
static int near5(const float*c){ int b=0; float e=1e9; for(int i=0;i<32768;i++){ float d=dist(cor[i],c); if(d<e){e=d;b=i;} } return b; }
static unsigned rs=1; static unsigned rnd(){ rs=rs*1103515245u+12345u; return rs>>8; }
static void cell(int f,int c,float o[64][3]){ const u8*p=F+(size_t)f*69120+((c/20)*8*160+(c%20)*8)*3; for(int y=0;y<8;y++)for(int x=0;x<8;x++)for(int k=0;k<3;k++){float v=p[(y*160+x)*3+k]; v=255*powf(v/255,gam); o[y*8+x][k]=v;} if(SAT!=1)for(int n=0;n<64;n++){ float*q=o[n],L=.3f*q[0]+.59f*q[1]+.11f*q[2]; for(int k=0;k<3;k++)q[k]=(L+(q[k]-L)*SAT)*.95f+2; } }
static int fixed; static const float FP[4][3]={{0x1a,0x0a,0x12},{255,208,64},{240,228,200},{224,112,140}};
static void palettes(void){ int st=N>200?N/50:N>20?6:1,m=0; int cap=N/st+1; float (*S)[NC][64][3]=malloc(cap*sizeof *S); for(int f=0;f<N;f+=st,m++)for(int c=0;c<NC;c++)cell(f,c,S[m][c]);
 for(int r=0;r<19;r++)for(int i=0;i<4;i++){int R=r>17?17:r-(r&&rnd()&1);int t=rnd()%m,c=R*20+rnd()%20;for(int k=0;k<4;k++)memcpy(set_[r][i][k],S[t][c][rnd()%64],12);} float E=0; int cnt=0;
 for(int it=0;it<22;it++){ E=0;cnt=0; static double sm[19][4][4][3],w[19][4][4]; memset(sm,0,sizeof sm);memset(w,0,sizeof w); float worst[19]={0};float*wt[19]={0};
  for(int t=m>1?it&1:0;t<m;t+=m>1?2:1)for(int c=0;c<NC;c++){ int R=c/20; float be=1e30;int bs=0,bi=0; float (*Z)[3]=S[t][c]; for(int h=0;h<2;h++)for(int i=0;i<4;i++){int s=SET(R,h);float e=0;for(int p=0;p<64&&e<be;p++){float d=1e9;for(int k=0;k<4;k++){float q=dist(Z[p],set_[s][i][k]);if(q<d)d=q;}e+=d;} if(e<be){be=e;bs=s;bi=i;}} E+=be;cnt++; for(int h=0;h<2;h++){int s=SET(R,h);if(be>worst[s]&&(rnd()&3)){worst[s]=be;wt[s]=Z[0];}} for(int p=0;p<64;p++){float d=1e9;int b=0;for(int k=0;k<4;k++){float q=dist(Z[p],set_[bs][bi][k]);if(q<d){d=q;b=k;}} for(int j=0;j<3;j++)sm[bs][bi][b][j]+=Z[p][j]; w[bs][bi][b]++;} }
  for(int s=0;s<19;s++)for(int i=0;i<4;i++){ if(fixed&&i==3){memcpy(set_[s][3],FP,48);continue;} double*W=w[s][i],tot=W[0]+W[1]+W[2]+W[3]; if(tot<64*10&&it<15&&wt[s]){for(int k=0;k<4;k++)memcpy(set_[s][i][k],wt[s]+3*(rnd()%64),12);wt[s]=0;continue;} for(int k=0;k<4;k++){ if(W[k]<1){ if(it<20)memcpy(set_[s][i][k],S[rnd()%m][(s>17?17:s)*20+rnd()%20][rnd()%64],12);} else for(int j=0;j<3;j++)set_[s][i][k][j]=sm[s][i][k][j]/W[k]; } } }
 if(fixed)for(int s=0;s<19;s++)memcpy(set_[s][3],FP,48);
 for(int s=0;s<19;s++)for(int i=0;i<4;i++)for(int k=0;k<4;k++){int q=pal5[s][i][k]=near5(set_[s][i][k]);memcpy(set_[s][i][k],cor[q],12);} fprintf(stderr,"rms %.1f\n",sqrtf(E/cnt/64/3)); free(S);}
static float bl(const float T[64][3],const u8*q,float (*pl)[3]){ float e=0; for(int y=0;y<8;y+=2)for(int x=0;x<8;x+=2){ float s[3]={0,0,0}; for(int j=0;j<2;j++)for(int i=0;i<2;i++){int n=(y+j)*8+x+i; const float*c=pl[q[n]]; float d[3]; for(int k=0;k<3;k++){d[k]=c[k]-T[n][k];s[k]+=d[k];} e+=.35f*dd(d[0],d[1],d[2]); } e+=.25f*dd(s[0],s[1],s[2]); } return e; }
static void quant(const float T[64][3],float (*pl)[3],u8*q){ static float st=-1; if(st<0)st=mode?(getenv("DOTS")?atof(getenv("DOTS")):22):0; for(int n=0;n<64;n++){ int x=n&7,y=n>>3; float b=(by[y&3][x&3]+.5f)/16-.5f; if(!mode){ float l=(T[n][0]*.3f+T[n][1]*.59f+T[n][2]*.11f-lo)/(hi-lo)*3; int v=(int)floorf(l+.5f+b*dit); q[n]=v<0?0:v>3?3:v; } else { float t[3]={T[n][0]+b*st,T[n][1]+b*st,T[n][2]+b*st}; float d=1e9; for(int k=0;k<4;k++){float e=dist(t,pl[k]);if(e<d){d=e;q[n]=k;}} } } }
static const float FP2[4][3]={{26,10,18},{224,112,140},{240,228,200},{255,208,64}};
static void palettes2(void){ float GG=getenv("LIFT")?atof(getenv("LIFT")):.7f; if(fixed){ for(int p=0;p<4;p++)memcpy(pal2[p],FP2,48); return; }
 int st=N>200?N/40:N>20?3:1,m=0; int cap=N/st+1; float OR=getenv("ORANGE")?atof(getenv("ORANGE")):1; float (*WT)[NC][64]=malloc(cap*sizeof *WT); /* small orange things that move (cars, cats) count more */ float (*S)[NC][64][3]=malloc(cap*sizeof *S); for(int f=0;f<N;f+=st,m++)for(int c=0;c<NC;c++){ cell(f,c,S[m][c]); for(int n=0;n<64;n++){ float*q=S[m][c][n]; WT[m][c][n]=q[0]>170&&q[1]>75&&q[1]<185&&q[2]<100&&q[0]>q[1]*1.25f?OR:1; } for(int n=0;n<64;n++)for(int k=0;k<3;k++)S[m][c][n][k]=255*powf(S[m][c][n][k]/255,GG); }
 float best=1e30; static float bp[4][4][3]; static int ba[NC]; float DK=255*powf(30/255.f,GG); int R=getenv("TRIES")?atoi(getenv("TRIES")):14;
 for(int t=0;t<R;t++){ float P[4][4][3]; int A[NC]; float sh[3]={255*powf(26/255.f,GG),255*powf(10/255.f,GG),255*powf(18/255.f,GG)}; for(int p=0;p<4;p++)for(int k=1;k<4;k++)memcpy(P[p][k],S[rnd()%m][rnd()%NC][rnd()%64],12); for(int p=0;p<4;p++){ int c=rnd()%NC; for(int k=1;k<4;k++)memcpy(P[p][k],S[rnd()%m][c][rnd()%64],12); } float E=0,last=1e30;
  for(int it=0;it<40;it++){ for(int p=0;p<4;p++)memcpy(P[p][0],sh,12); E=0; static double sm[4][4][3],w[4][4]; memset(sm,0,sizeof sm); memset(w,0,sizeof w); int full=it>12; float worst=0;int wc=0;
   for(int c=0;c<NC;c++){ float be=1e30;int b=0; for(int p=0;p<4;p++){ float e=0; for(int f=full?0:it&1;f<m&&e<be;f+=full?1:2)for(int n=(f+it)&1;n<64;n+=full?1:3){ float d=1e9; for(int k=0;k<4;k++){float q=dist(S[f][c][n],P[p][k]);if(q<d)d=q;} e+=d*WT[f][c][n]; } if(e<be){be=e;b=p;} } A[c]=b; E+=be; if(be>worst){worst=be;wc=c;}
    for(int f=full?0:it&1;f<m;f+=full?1:2)for(int n=(f+it)&1;n<64;n+=full?1:3){ float d=1e9;int j=0; for(int k=0;k<4;k++){float q=dist(S[f][c][n],P[b][k]);if(q<d){d=q;j=k;}} float g=WT[f][c][n]; for(int k=0;k<3;k++)sm[b][j][k]+=g*S[f][c][n][k]; w[b][j]+=g; } }
   double s0[3]={0,0,0},w0=0; for(int p=0;p<4;p++){ w0+=w[p][0]; for(int k=0;k<3;k++)s0[k]+=sm[p][0][k]; for(int j=1;j<4;j++){ if(w[p][j]<1){ if(it<30)memcpy(P[p][j],S[rnd()%m][wc][rnd()%64],12); } else for(int k=0;k<3;k++)P[p][j][k]=sm[p][j][k]/w[p][j]; } } if(w0>0)for(int k=0;k<3;k++)sh[k]=s0[k]/w0; if(sh[0]*.3f+sh[1]*.59f+sh[2]*.11f>DK){ float q=DK/(sh[0]*.3f+sh[1]*.59f+sh[2]*.11f); for(int k=0;k<3;k++)sh[k]*=q; }
   if(full&&fabsf(last-E)<last*1e-4f)break; if(full)last=E; }
  if(E<best){best=E;memcpy(bp,P,sizeof bp);for(int p=0;p<4;p++)memcpy(bp[p][0],sh,12);memcpy(ba,A,sizeof ba);} }
 for(int p=0;p<4;p++)for(int a=1;a<4;a++)for(int b=a+1;b<4;b++){ float*x=bp[p][a],*y=bp[p][b]; if(x[0]*.3f+x[1]*.59f+x[2]*.11f>y[0]*.3f+y[1]*.59f+y[2]*.11f){float q[3];memcpy(q,x,12);memcpy(x,y,12);memcpy(y,q,12);} }
 memcpy(attr,ba,sizeof attr); for(int p=0;p<4;p++)for(int j=0;j<4;j++)for(int k=0;k<3;k++){ int q=255*powf(bp[p][j][k]/255,1/GG)*31/255+.5f; pal2[p][j][k]=(q<0?0:q>31?31:q)*255/31.f; } free(S); fprintf(stderr,"rms %.1f\n",sqrtf(best/NC/m/64/3)); }
int main(int c,char**v){ fixed=getenv("FIXED")!=0; if(getenv("SAT"))SAT=atof(getenv("SAT")); if(getenv("AGE"))AGE=atof(getenv("AGE")); if(getenv("THR"))THR=atof(getenv("THR")); if(c>9)dit=atof(v[9]); mode=atoi(v[1]); N=atoi(v[3]); int K=atoi(v[5]); gam=atof(v[6]); F=malloc((size_t)N*69120); FILE*f=fopen(v[2],"rb"); fread(F,69120,N,f); fclose(f); corr();
 if(mode==2)palettes2(); else if(mode)palettes(); else { static int H[256]; long t=0; for(size_t i=0;i<(size_t)N*69120;i+=3*7){int l=F[i]*.3f+F[i+1]*.59f+F[i+2]*.11f;l=255*powf(l/255.f,gam);H[l>255?255:l]++;t++;} long s=0;int i=0; for(;s<t*atof(v[7]);i++)s+=H[i]; lo=i; for(i=255,s=0;s<t*atof(v[8]);i--)s+=H[i]; hi=i; fprintf(stderr,"lo %g hi %g\n",lo,hi); for(int k=0;k<4;k++)for(int j=0;j<3;j++)grey_[k][j]=lo+(hi-lo)*k/3; }
 char nm[300]; sprintf(nm,"%s.pal",v[4]); f=fopen(nm,"wb"); if(mode==2){ static int p2[16]; for(int i=0;i<16;i++){ int v=0; for(int k=2;k>=0;k--)v=v<<5|(int)(pal2[i>>2][i&3][k]*31/255+.5f); p2[i]=v; } fwrite(p2,sizeof p2,1,f); fwrite(attr,sizeof attr,1,f); } else fwrite(pal5,sizeof pal5,1,f); fclose(f); sprintf(nm,"%s.str",v[4]); FILE*fs=fopen(nm,"wb"); sprintf(nm,"%s.rec",v[4]); FILE*fr=fopen(nm,"wb");
 static u8 cur[NC][64],cp[NC],nq[NC][64],np[NC]; static float gain[NC]; static float T[NC][64][3]; double EE=0; long useful=0; long tot=0; int P=mode==1?8:1; int same=0; static int age[NC];
 for(int i=0;i<N;i++){ int ord[NC]; 
#pragma omp parallel for schedule(dynamic,16)
  for(int k=0;k<NC;k++){ cell(i,k,T[k]); if(!mode)for(int n=0;n<64;n++){float l=T[k][n][0]*.3f+T[k][n][1]*.59f+T[k][n][2]*.11f; l=l<lo?lo:l>hi?hi:l; T[k][n][0]=T[k][n][1]=T[k][n][2]=l;}
   float be=1e30; for(int p=0;p<P;p++){ u8 q[64]; float (*pl)[3]=PAL(k,p); quant(T[k],pl,q); float e=bl(T[k],q,pl); if(fixed&&(p&3)==3)e=e*.7f-9000; if(e<be){be=e;memcpy(nq[k],q,64);np[k]=p;} } float ce=i?bl(T[k],cur[k],PAL(k,cp[k])):1e20; int s=cp[k]==np[k]&&!memcmp(cur[k],nq[k],64); gain[k]=s&&i?0:(ce-be)*(1+age[k]*AGE); if(i&&ce-be<64*THR) gain[k]=0; }
  for(int k=0;k<NC;k++)ord[k]=k; for(int a=1;a<NC;a++){int t=ord[a],b=a;while(b&&gain[ord[b-1]]<gain[t]){ord[b]=ord[b-1];b--;}ord[b]=t;}
  int n=i?K:NC; /* always the same number of cells: those with nothing to gain are written once more as they are */ for(int a=0;a<n&&i;a++)if(gain[ord[a]]<=0){int k=ord[a];memcpy(nq[k],cur[k],64);np[k]=cp[k];} else useful++; short h=n; fwrite(&h,2,1,fs); static u8 up[NC]; memset(up,0,NC); for(int a=0;a<n;a++)up[ord[a]]=1; for(int k=0;k<NC;k++)if(up[k]){ short w=k; fwrite(&w,2,1,fs); fwrite(np+k,1,1,fs); fwrite(nq[k],64,1,fs); memcpy(cur[k],nq[k],64);cp[k]=np[k];age[k]=0;} else age[k]++; tot+=n;
  static u8 out[144*160*3]; for(int k=0;k<NC;k++)for(int y=0;y<8;y++)for(int x=0;x<8;x++){float*q=PAL(k,cp[k])[cur[k][y*8+x]]; u8*o=out+(((k/20)*8+y)*160+(k%20)*8+x)*3; if(!mode){o[0]=o[1]=o[2]=cur[k][y*8+x]*85;} else for(int j=0;j<3;j++)o[j]=q[j];} fwrite(out,sizeof out,1,fr);
  for(int k=0;k<NC;k++)EE+=bl(T[k],cur[k],PAL(k,cp[k])); }
 fprintf(stderr,"%s: %.1f cells a picture, error %.1f\n",v[4],(double)useful/N,sqrt(EE/N/NC/64)); return 0; }
