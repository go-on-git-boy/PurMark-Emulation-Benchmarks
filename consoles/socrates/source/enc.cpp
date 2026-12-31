// enc.cpp : pictures -> the bytes that change, as the player reads them, laid into banks of 16 KB. Two pages in turn, so every picture is compared with the one before the last.
// enc OUT.bin FIRSTBANK LAST LB jobs...   job: name file(pictures of 200*120 bytes) palette-errors n limits...
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <string>
using namespace std; typedef unsigned char u8; typedef unsigned u32;
const int W=120,H=200,N=W*H,BANK=0x4000,TOP=10,LEFT=6;
vector<u8> rom; int first; unordered_map<u32,vector<int>> idx; double LB; long nl=0,nf=0,nr=0,bl=0,bf=0,br=0;
static u32 key(const u8*p){u32 k;memcpy(&k,p,4);return k;}
// one byte: length 1 to 6, skip 0 to 31. Two bytes: skip only or length up to 24 with a skip up to 255; or skip up to 31 and what comes: a long piece, a fill, a piece from elsewhere
const int CS=88,CM=128,CL=124,CF=177,CR=310,CK=128; // cycles a run costs, on top of 16 (11) a byte
static int bytesof(int k,int n,int sk){ int e=0; while(sk>255){sk-=255;e+=2;} if(k==1){ if(n<=6&&sk<=31) return e+1; if(n<=24) return e+2; } if(sk>31) e+=2; return e+(k==1?2:k==2?4:6); }
static int cycof(int k,int n,int sk){ int e=0; while(sk>255){sk-=255;e+=CK;} if(k==1){ if(n<=6&&sk<=31) return e+CS+16*n; if(n<=24) return e+CM+16*n; } if(sk>31) e+=CK; return e+(k==1?CL+16*n:k==2?CF+11*n:CR+16*n); }
enum{FILL=243,REF=246,END=249,NB=252};
int room(int n){ int left=BANK-(int)(rom.size()%BANK); if(left<n+2){ rom.push_back(0); rom.push_back(NB); while(rom.size()%BANK) rom.push_back(0xff); return 1; } return 0; }
void put(int a){ rom.push_back((u8)a); }
struct Op{int p,k,n,a,v;}; // place in the picture, kind, length, where from, colour
static float *ER; // [100][256][256]
static inline float er(int y,u8 a,u8 b){ return a==b?0:ER[(y>>1)*65536+a*256+b]; }
struct Match{int len,at;};
double plan(const u8*cur,const u8*t,const float*age,vector<vector<Match>>&M,double lc,double lb,vector<Op>&out){
    out.clear(); double cyc=0;
    for(int y=0;y<H;y++){
        const u8*c=cur+y*W,*q=t+y*W; const float*g=age+y*W; if(!memcmp(c,q,W)) continue;
        float S[W+1],e[W]; int from[W+1],kind[W+1],arg[W+1]; float cl=CM*lc+2*lb,cs=CS*lc+1.15f*lb,cb=16*lc+lb,cf=CF*lc+4.3f*lb,fb=11*lc,cr=CR*lc+6.3f*lb,rb=16*lc; for(int x=0;x<=W;x++) S[x]=1e30f; S[0]=0; from[0]=0;kind[0]=-1;
        for(int x=0;x<W;x++) e[x]=er(y,c[x],q[x])*(1+g[x]);
        float L=1e30f; int Ls=0;
        for(int x=0;x<W;x++){
            float s=S[x]; if(s+e[x]<S[x+1]){S[x+1]=s+e[x];from[x+1]=x;kind[x+1]=0;}
            if(s+cl<L){L=s+cl;Ls=x;} L+=cb; if(L<S[x+1]){S[x+1]=L;from[x+1]=Ls;kind[x+1]=1;}
            if(c[x]==q[x]) continue;
            for(int n=1;n<=6&&x+n<=W;n++){ float r=s+cs+cb*n; if(r<S[x+n]){S[x+n]=r;from[x+n]=x;kind[x+n]=1;} }
            float f=s+cf; u8 v=q[x]; for(int n=1;x+n<=W;n++){ f+=fb+er(y,v,q[x+n-1])*2.5f; if(n>3&&f<S[x+n]){S[x+n]=f;from[x+n]=x;kind[x+n]=2;arg[x+n]=v;} if(f>S[x]+cl+cb*n+60*lb) break; }
            for(auto&m:M[y*W+x]) for(int n=5;n<=m.len;n++){ float r=s+cr+rb*n; if(r<S[x+n]){S[x+n]=r;from[x+n]=x;kind[x+n]=3;arg[x+n]=m.at;} }
        }
        int k0=out.size(); for(int x=W;x>0;x=from[x]) if(kind[x]>0){ Op o={y*W+from[x],kind[x],x-from[x],arg[x],arg[x]}; out.push_back(o); }
        reverse(out.begin()+k0,out.end());
    }
    int pos=0,half=0; for(auto&o:out){ int p=(o.p/W+TOP)*128+LEFT+o.p%W; if(!half&&p>=0x4000){half=1;pos=0x4000;cyc+=160;} cyc+=cycof(o.k,o.n,p-pos); pos=p+o.n; } return cyc;
}
double picture(vector<u8>&cur,const u8*t,vector<float>&age,double limit,double lb,double lc0,double&used){
    vector<vector<Match>> M(N); static vector<u8> D; 
    for(int y=0;y<H;y++) for(int x=0;x+5<=W;x++){ int i=y*W+x; if(cur[i]==t[i]) continue; auto it=idx.find(key(t+i)); if(it==idx.end()) continue; Match b={0,0}; auto&v=it->second; int k=0; for(int j=v.size()-1;j>=0&&k<40;j--,k++){ int a=v[j],m=min(W-x,min(BANK-a%BANK,(int)rom.size()-a)),n=4; while(n<m&&rom[a+n]==t[i+n]) n++; if(n>b.len) b={n,a}; } if(0) M[i].push_back(b); }
    vector<Op> o; double lo=lc0,hi; double c=plan(cur.data(),t,age.data(),M,lo,lb,o);
    if(c>limit){ hi=lo*2; while(plan(cur.data(),t,age.data(),M,hi,lb,o)>limit) hi*=2; for(int i=0;i<9;i++){ double m=(lo+hi)/2; if(plan(cur.data(),t,age.data(),M,m,lb,o)>limit) lo=m; else hi=m; } c=plan(cur.data(),t,age.data(),M,hi,lb,o); lo=hi; }
    used=lo; int pos=0,half=0; int mark=rom.size();
    vector<pair<int,int>> fresh;
    for(size_t j=0;j<=o.size();j++){
        int p=1<<20; if(j<o.size()) p=(o[j].p/W+TOP)*128+LEFT+o[j].p%W;
        if(!half&&p>=0x4000){ room(2); put(0); put(END); half=1; pos=0x4000; }
        if(j==o.size()) break;
        int sk=p-pos; Op&q=o[j]; while(sk>255){ room(2); put(0xE0|24); put(255); sk-=255; }
        if(q.k==1){ room(q.n+4); if(q.n<=6&&sk<=31) put(q.n<<5|sk); else if(q.n<=24){ put(0xE0|(24-q.n)); put(sk);} else { if(sk>31){put(0xE0|24);put(sk);sk=0;} put(sk); put(240-2*q.n); }
            fresh.push_back({(int)rom.size(),q.n}); for(int i=0;i<q.n;i++) put(t[q.p+i]); nl++; bl+=q.n; memcpy(&cur[q.p],t+q.p,q.n); }
        else { room(8); if(sk>31){put(0xE0|24);put(sk);sk=0;} put(sk);
          if(q.k==2){ put(FILL); put(q.v); put(240-2*q.n); nf++; bf+=q.n; memset(&cur[q.p],q.v,q.n); }
          else { put(REF); int b=q.a/BANK+first; put(240-2*q.n); put((b&15)|16|(b>>4)<<5); put(q.a&255); put(0x40|(q.a%BANK)>>8); nr++; br+=q.n; memcpy(&cur[q.p],t+q.p,q.n); } }
        pos=p+q.n;
    }
    room(2); put(0); put(END);
    for(auto&f:fresh) for(int i=0;i+4<=f.second;i++) idx[key(&rom[f.first+i])].push_back(f.first+i);
    for(int i=0;i<N;i++) age[i]=cur[i]==t[i]?0:min(4.f,age[i]+.5f);
    return c;
}
int main(int n,char**v){
    first=atoi(v[2]); int last=atoi(v[3]); FILE*so=fopen((string(v[1])+".state").c_str(),"wb"); double lb0=atof(v[4]); int i=5; FILE*f; FILE*st=fopen((string(v[1])+".txt").c_str(),"w");
    while(i<n){
        string name=v[i++]; f=fopen(v[i++],"rb"); vector<u8> P; u8 b[65536]; size_t r; while((r=fread(b,1,65536,f))>0) P.insert(P.end(),b,b+r); fclose(f); int num=P.size()/N;
        ER=(float*)malloc(100*65536*4); f=fopen(v[i++],"rb"); if(fread(ER,4,100*65536,f)!=100*65536) return 1; fclose(f); double lim=atof(v[i++]),lb=atof(v[i++])*lb0; int firsts=atoi(v[i++]); // pictures that may take longer: limit times this for the first two
        vector<u8> cur[2]={vector<u8>(N,0),vector<u8>(N,0)}; vector<float> age[2]={vector<float>(N,0),vector<float>(N,0)}; long a0=rom.size(); double mc=0,sc=0,late=0; room(64); int l0=nl;
        for(int p=0;p<num;p++){ double u; fprintf(st,"%s %d %zu",name.c_str(),p,rom.size()); int g=p&1; double c=picture(cur[g],&P[p*(long)N],age[g],p==0?1e12:p==1?lim*firsts:lim,lb,lb/16,u); double e=0; for(int y=0;y<H;y++) for(int x=0;x<W;x++) e+=er(y,cur[g][y*W+x],P[p*(long)N+y*W+x]); fprintf(st," %.0f %.1f %.2f\n",c,e/N,u*16/lb); if(p>1){mc=max(mc,c);sc+=c;late+=e/N;} fwrite(cur[g].data(),1,N,so); }
        printf("%s: %d pictures, %ld bytes, cycles mean %.0f max %.0f, left over (dE2) %.2f\n",name.c_str(),num,(long)rom.size()-a0,sc/max(1,num-2),mc,late/max(1,num-2)); free(ER);
    }
    while(rom.size()%BANK) rom.push_back(0xff); printf("banks %zu of %d; plain %ld (%ld), fills %ld (%ld), again %ld (%ld)\n",rom.size()/BANK,last-first,nl,bl,nf,bf,nr,br);
    f=fopen(v[1],"wb"); fwrite(rom.data(),1,rom.size(),f); fclose(f); fclose(st); fclose(so); return (int)(rom.size()/BANK)>last-first;
}
