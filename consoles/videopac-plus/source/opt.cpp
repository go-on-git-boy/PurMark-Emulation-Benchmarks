// opt.cpp : one scene (tN.bin, tN.txt) as cells of the Videopac+: 40 x 25 cells of 8 x 10 points, two colours each, shapes: 128 blocks + 27 signs + 96 + 96 of our own
// opt N OUT lambda maxshapes : OUT.cells, OUT.rgb
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
#include <string>
#include <map>
#include <array>
#include <cstdint>
using namespace std; typedef uint8_t u8;
#include "cset.h"
static const int PAL[16]={0x000000,0x0e3dd4,0x00981b,0x00bbd9,0xc70008,0xcc16b3,0x9d8710,0xe1dee1,0x5f6e6b,0x6aa1ff,0x3df07a,0x31ffff,0xff4255,0xff98ff,0xd9ad5d,0xffffff};
static float lin(int v){float x=v/255.f;return x<=.04045f?x/12.92f:powf((x+.055f)/1.055f,2.4f);}
static void lab(int c,float*o){float R=lin(c>>16),G=lin(c>>8&255),B=lin(c&255);float l=cbrtf(.4122f*R+.5363f*G+.0515f*B),m=cbrtf(.2119f*R+.6807f*G+.1074f*B),s=cbrtf(.0883f*R+.2817f*G+.6300f*B);o[0]=100*(.2105f*l+.7936f*m-.0041f*s);o[1]=130*(1.9780f*l-2.4286f*m+.4506f*s);o[2]=130*(.0259f*l+.7828f*m-.8087f*s);}
struct Shape{u8 row[10];int kind,code;float m[80];int nq[4];};
static int quad(int i){return (i/8>=5)*2+(i%8>=4);}
static Shape mk(int kind,int code,const u8*r){Shape s;s.kind=kind;s.code=code;memcpy(s.row,r,10);memset(s.nq,0,16);for(int i=0;i<80;i++){int b=r[i/8]>>(7-i%8)&1;s.m[i]=b;s.nq[quad(i)]+=b;}return s;}
float C[8][3],DD[8][8];float WQ=.25f;
struct Tgt{u8 p[80];float w;int n[8];float E[8][80],tot[8];float q[4][3];vector<array<u8,2>> pr;};
struct Ch{short s;u8 f,b;float c;};
static float cost(const Tgt&t,const Shape&s,int f,int b){float e=0;for(int i=0;i<80;i++)e+=s.m[i]*(t.E[f][i]-t.E[b][i]);e+=t.tot[b];float q=0;for(int z=0;z<4;z++){float a=s.nq[z]/20.f;for(int d=0;d<3;d++){float v=C[b][d]+(C[f][d]-C[b][d])*a-t.q[z][d];q+=v*v;}}return t.w*(e+WQ*20*q);}
static Ch best1(const Tgt&t,const Shape&s,int si){Ch r{(short)si,0,0,1e30f};for(auto&p:t.pr)for(int o=0;o<2;o++){int f=p[o],b=p[1-o];if(s.kind==2&&f&&b)continue;float e=cost(t,s,f,b);if(e<r.c)r={(short)si,(u8)f,(u8)b,e};}return r;}
int main(int c,char**v){string N=v[1];float lam=atof(v[3]);int mx=atoi(v[4]);FILE*f=fopen(("t"+N+".txt").c_str(),"r");int lum,np;if(fscanf(f,"%d %d",&lum,&np)!=2)return 1;
 struct Part{char n[32];int ns,ne;vector<array<int,2>> e;string m;vector<u8> p;};vector<Part> P(np);for(auto&q:P){fscanf(f,"%s %d %d",q.n,&q.ns,&q.ne);q.e.resize(q.ne);for(auto&x:q.e)fscanf(f,"%d %d",&x[0],&x[1]);char z[1100];fscanf(f,"%s",z);q.m=z;}fclose(f);
 f=fopen(("t"+N+".bin").c_str(),"rb");vector<u8> base(80000);fread(base.data(),1,80000,f);for(auto&q:P){q.p.resize(80000*q.ns);fread(q.p.data(),1,q.p.size(),f);}fclose(f);
 for(int i=0;i<8;i++)lab(PAL[i|((lum>>i&1)?8:0)],C[i]);for(int i=0;i<8;i++)for(int j=0;j<8;j++){DD[i][j]=0;for(int d=0;d<3;d++)DD[i][j]+=(C[i][d]-C[j][d])*(C[i][d]-C[j][d]);}
 vector<Shape> S;for(int e=0;e<128;e++)S.push_back(mk(0,e,CS1[e]));for(int i=0;i<CN0;i++)S.push_back(mk(2,CS0[i][0],CS0[i]+1));int FIX=S.size();
 // every picture of every cell; the same ones only once
 vector<Tgt> T;vector<vector<int>> id(1000);vector<int> part(1000,-1);map<string,int> seen;
 for(int k=0;k<1000;k++){for(int j=0;j<np;j++)if(P[j].m[k]=='#')part[k]=j;int n=part[k]<0?1:P[part[k]].ns;for(int s=0;s<n;s++){const u8*a=part[k]<0||s==0?base.data():P[part[k]].p.data()+80000*s;string z(80,0);for(int i=0;i<80;i++)z[i]=a[(k/40*10+i/8)*320+k%40*8+i%8];
   auto it=seen.find(z);int q;if(it==seen.end()){Tgt t;memcpy(t.p,z.data(),80);t.w=0;memset(t.n,0,sizeof t.n);memset(t.q,0,sizeof t.q);memset(t.tot,0,sizeof t.tot);for(int i=0;i<80;i++){t.n[t.p[i]]++;for(int d=0;d<3;d++)t.q[quad(i)][d]+=C[t.p[i]][d]/20;for(int a=0;a<8;a++){t.E[a][i]=DD[a][t.p[i]];t.tot[a]+=t.E[a][i];}}
     float w=1+(t.n[7]>2?1.f:0)+(t.n[2]>2?1.f:0)+(t.n[1]>5?.4f:0);vector<int> h;for(int a=0;a<8;a++)if(t.n[a])h.push_back(a);if(h.size()==1)h.push_back(h[0]?0:7);for(size_t a=0;a<h.size();a++)for(size_t b=a+1;b<h.size();b++)t.pr.push_back({(u8)h[a],(u8)h[b]});
     if(t.pr.size()>6){vector<pair<float,array<u8,2>>> r;for(auto&p:t.pr){float e=0;for(int i=0;i<80;i++)e+=min(t.E[p[0]][i],t.E[p[1]][i]);r.push_back({e,p});}sort(r.begin(),r.end());t.pr.clear();for(int i=0;i<6;i++)t.pr.push_back(r[i].second);}
     t.w=w;q=T.size();T.push_back(t);seen[z]=q;}else q=it->second;id[k].push_back(q);}}
 int M=T.size();vector<float> mult(M,0);// what people look at counts more: the eyes, the cats, the cars
 auto look=[&](int k){float w=1;if(part[k]>=0){string n=P[part[k]].n;w=n=="eye"||n=="eyes"?(N=="0"?4:7):n=="cars"?1.7f:n=="chain"?1.5f:n=="comedian"||n=="laughter"?2:1.2f;}int x=k%40,y=k/40;if(N=="1"&&x<=16&&y>=5&&y<=8)w=5;if(N=="3"&&y<=5)w=1.6f;if(N=="2"&&x>=17&&x<=23&&y>=8&&y<=20)w=2;if(N=="0"&&y>=22)w=.7f;if(N=="2"&&y>=20)w=.8f;return w;};
 for(int k=0;k<1000;k++)for(int q:id[k])mult[q]+=look(k)/sqrtf(id[k].size());for(int i=0;i<M;i++)T[i].w*=mult[i];
 vector<Ch> B(M);for(int i=0;i<M;i++){B[i].c=1e30f;for(int s=0;s<FIX;s++){Ch z=best1(T[i],S[s],s);if(z.c<B[i].c)B[i]=z;}}
 struct Cand{Shape s;float g;};vector<Cand> ca;auto cands=[&](){ca.clear();for(int i=0;i<M;i++){if(B[i].c<12*lam)continue;for(size_t z=0;z<T[i].pr.size()&&z<3;z++){int a=T[i].pr[z][0],b=T[i].pr[z][1];u8 r[10]={0};for(int j=0;j<80;j++)if(T[i].E[b][j]<T[i].E[a][j])r[j/8]|=128>>(j%8);Cand q;q.s=mk(a==0||b==0?2:1,0,r);q.g=B[i].c-cost(T[i],q.s,b,a);ca.push_back(q);}}sort(ca.begin(),ca.end(),[](auto&a,auto&b){return a.g>b.g;});};
 int cnt[3]={0,0,0};vector<char> on(FIX,1);
 auto gain=[&](const Shape&s){float g=0;for(int i=0;i<M;i++){Ch z=best1(T[i],s,0);if(z.c<B[i].c)g+=B[i].c-z.c;}return g;};
 auto add=[&](Shape s){s.code=0;if(s.kind==2&&cnt[2]>=96)s.kind=1;cnt[s.kind]++;int k=S.size();S.push_back(s);on.push_back(1);for(int i=0;i<M;i++){Ch z=best1(T[i],s,k);if(z.c<B[i].c)B[i]=z;}};
 auto fill=[&](int upto){cands();
  // the true win of every candidate is an upper limit for later: look again only at the best (lazy greedy)
  vector<char> fresh(ca.size(),0);for(auto&q:ca){q.g=gain(q.s);}
  while(cnt[1]+cnt[2]<upto){sort(ca.begin(),ca.end(),[](auto&a,auto&b){return a.g>b.g;});if(ca.empty()||ca[0].g<11*lam)break;int tries=0;while(1){float g=gain(ca[0].s);ca[0].g=g;if(ca.size()<2||g>=ca[1].g-1e-3||++tries>200)break;size_t j=0;Cand t=ca[0];while(j+1<ca.size()&&ca[j+1].g>t.g){ca[j]=ca[j+1];j++;}ca[j]=t;}
   if(ca[0].g<11*lam)break;Shape s=ca[0].s;if(s.kind==1&&cnt[1]>=96){ca.erase(ca.begin());continue;}add(s);ca.erase(ca.begin());}};
 fill(mx);
 auto rebest=[&](){for(int i=0;i<M;i++){B[i].c=1e30f;for(size_t s=0;s<S.size();s++)if(on[s]){Ch z=best1(T[i],S[s],s);if(z.c<B[i].c)B[i]=z;}}};
 // make every shape the middle of the cells that use it, then drop the least useful and fill again
 for(int round=0;round<atoi(getenv("ROUNDS")?getenv("ROUNDS"):"3");round++){
  for(size_t s=FIX;s<S.size();s++)if(on[s]){float a[80]={0};int n=0;for(int i=0;i<M;i++)if(B[i].s==(int)s){n++;for(int j=0;j<80;j++)a[j]+=T[i].w*(T[i].E[B[i].f][j]-T[i].E[B[i].b][j]);}if(!n)continue;u8 r[10]={0};for(int j=0;j<80;j++)if(a[j]<0)r[j/8]|=128>>(j%8);Shape o=S[s],z=mk(o.kind,0,r);float eo=0,en=0;for(int i=0;i<M;i++)if(B[i].s==(int)s){eo+=cost(T[i],o,B[i].f,B[i].b);en+=cost(T[i],z,B[i].f,B[i].b);}if(en<eo)S[s]=z;}
  rebest();vector<float> loss(S.size(),0);for(int i=0;i<M;i++)if(B[i].s>=FIX){float b=1e30f;for(size_t s=0;s<S.size();s++)if(on[s]&&(int)s!=B[i].s)b=min(b,best1(T[i],S[s],s).c);loss[B[i].s]+=b-B[i].c;}
  vector<pair<float,int>> r;for(size_t s=FIX;s<S.size();s++)if(on[s])r.push_back({loss[s],(int)s});sort(r.begin(),r.end());int drop=0;for(auto&q:r)if(q.first<10*lam||drop<12){on[q.second]=0;cnt[S[q.second].kind]--;drop++;}rebest();fill(mx);}
 // the background of a letter or of a sign of set 2 is that of the last cell to its left with two colours of its own (black at the edge). So every row is a way through 8 backgrounds
 vector<vector<Ch>> R(1000);vector<int> bin(1000,0),bout(1000,0);double err=0;
 struct Tab{Ch two[8],let[8];};vector<Tab> TB(M);
 for(int i=0;i<M;i++){Tab&t=TB[i];for(int y=0;y<8;y++)t.two[y].c=t.let[y].c=1e30f;vector<int> h;for(int a=0;a<8;a++)if(T[i].n[a])h.push_back(a);
  for(size_t s=0;s<S.size();s++)if(on[s]){float g[8];float base=0;for(int a=0;a<8;a++){g[a]=0;for(int j=0;j<80;j++)g[a]+=S[s].m[j]*T[i].E[a][j];}
   for(int fg:h)for(int bg=0;bg<8;bg++){float e=T[i].w*(g[fg]+T[i].tot[bg]-g[bg]);if(S[s].kind!=2){if(e<t.two[bg].c){e=cost(T[i],S[s],fg,bg);if(e<t.two[bg].c)t.two[bg]={(short)s,(u8)fg,(u8)bg,e};}}else{if(e<t.let[bg].c){e=cost(T[i],S[s],fg,bg);if(e<t.let[bg].c)t.let[bg]={(short)s,(u8)fg,(u8)bg,e};}
      e=T[i].w*(g[bg]+T[i].tot[fg]-g[fg]);if(e<t.let[bg].c){e=cost(T[i],S[s],bg,fg);if(e<t.let[bg].c)t.let[bg]={(short)s,(u8)bg,(u8)fg,e};}}}}}
 for(int r=0;r<25;r++){float D[41][8];int F[41][8];for(int x=0;x<8;x++)D[0][x]=x?1e30f:0;
  for(int c_=0;c_<40;c_++){int k=r*40+c_;int n=id[k].size();for(int y=0;y<8;y++){D[c_+1][y]=1e30f;for(int x=0;x<8;x++)if(D[c_][x]<1e29f){float e=D[c_][x];for(int q:id[k]){float v=TB[q].two[y].c;if(x==y)v=min(v,TB[q].let[x].c);e+=v*look(k)/mult[q]/sqrtf(n);}if(x!=y)e+=.3f*lam;if(N>="4"&&T[id[k][0]].n[0]==80&&y)e+=1e6f;if(e<D[c_+1][y]){D[c_+1][y]=e;F[c_+1][y]=x;}}}}
  int y=0;for(int x=1;x<8;x++)if(D[40][x]<D[40][y])y=x;for(int c_=40;c_>0;c_--){bout[r*40+c_-1]=y;y=F[c_][y];bin[r*40+c_-1]=y;}}
 for(int k=0;k<1000;k++){int n=id[k].size(),x_=bin[k],y_=bout[k];auto top=[&](int q){Ch z=TB[q].two[y_];if(x_==y_&&TB[q].let[x_].c<=z.c)z=TB[q].let[x_];return z;};if(n==1){R[k]={top(id[k][0])};err+=R[k][0].c;continue;}
  vector<Ch> O;for(int q:id[k]){Ch z=top(q);bool h=false;for(auto&o:O)h|=o.s==z.s&&o.f==z.f&&o.b==z.b;if(!h)O.push_back(z);}int m=O.size();vector<vector<float>> e(n,vector<float>(m));for(int s=0;s<n;s++){Tgt&t=T[id[k][s]];float w=t.w*look(k)/mult[id[k][s]]/sqrtf(n);float keep=t.w;t.w=w;for(int o=0;o<m;o++)e[s][o]=cost(t,S[O[o].s],O[o].f,O[o].b);t.w=keep;}
  vector<int> x(n);for(int s=0;s<n;s++)x[s]=min_element(e[s].begin(),e[s].end())-e[s].begin();auto&E=P[part[k]].e;auto J=[&](){float j=0;for(int s=0;s<n;s++)j+=e[s][x[s]];for(auto&q:E)j+=(x[q[0]]!=x[q[1]])*2.3f*lam;return j;};
  float bj=J();vector<int> bx=x;for(int o=0;o<m;o++){for(auto&q:x)q=o;for(int it=0;it<4;it++)for(int s=0;s<n;s++){int g=x[s];float h=J();for(int a=0;a<m;a++){x[s]=a;float j=J();if(j<h){h=j;g=a;}}x[s]=g;}float j=J();if(j<bj){bj=j;bx=x;}}
  x=bx;for(int it=0;it<4;it++)for(int s=0;s<n;s++){int g=x[s];float h=J();for(int a=0;a<m;a++){x[s]=a;float j=J();if(j<h){h=j;g=a;}}x[s]=g;}
  for(int s=0;s<n;s++){R[k].push_back(O[x[s]]);err+=e[s][x[s]];}}
 // only the shapes in use, with their places
 vector<int> use(S.size(),0);for(auto&r:R)for(auto&z:r)use[z.s]=1;int n1=0,n2=0;f=fopen((string(v[2])+".cells").c_str(),"w");for(size_t s=FIX;s<S.size();s++)if(use[s]){S[s].code=0xA0+(S[s].kind==1?n1++:n2++);fprintf(f,"S %d %d",S[s].kind,S[s].code);for(int i=0;i<10;i++)fprintf(f," %d",S[s].row[i]);fprintf(f,"\n");}
 int ch=0;for(int k=0;k<1000;k++){fprintf(f,"C %d %d %d %d",part[k],(int)R[k].size(),bin[k],bout[k]);for(auto&z:R[k])fprintf(f," %d %d %d %d",S[z.s].kind,S[z.s].code,z.f,z.b);fprintf(f,"\n");if(part[k]>=0)for(auto&q:P[part[k]].e){auto&a=R[k][q[0]];auto&b=R[k][q[1]];ch+=a.s!=b.s||a.f!=b.f||a.b!=b.b;}}fclose(f);
 // pictures: the first, then every drawing of every part
 f=fopen((string(v[2])+".rgb").c_str(),"wb");auto draw=[&](int pj,int s){vector<u8> o(240000);for(int k=0;k<1000;k++){Ch z=R[k][part[k]==pj&&pj>=0?s:0];for(int i=0;i<80;i++){int cc=S[z.s].m[i]?z.f:z.b;int r=PAL[cc|((lum>>cc&1)?8:0)];u8*q=&o[((k/40*10+i/8)*320+k%40*8+i%8)*3];q[0]=r>>16;q[1]=r>>8;q[2]=r;}}fwrite(o.data(),1,240000,f);};for(int j=0;j<np;j++)for(int s=0;s<P[j].ns;s++)draw(j,s);fclose(f);
 printf("scene %s: %d drawings of cells, shapes %d + %d, changes %d, error %.2f, about %d bytes\n",v[1],M,n1,n2,ch,sqrt(err/80000),(n1+n2)*10+1100+ch*23/10);}
