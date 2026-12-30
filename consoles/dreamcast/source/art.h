/* ---- pictures ---- */
static u16 whole[6][2*256*256] __attribute__((aligned(32))); /* the skies, the wall and the leather once more in normal memory, and again moved by one point, so that living() can read two points at once */
static void put32(u32 t,int x,int y,const float* c) { u16 v=c565(c[0],c[1],c[2]); put16(t,x,y,v); int k=t==TX_WALL?4:t==TX_TONGUE?5:t<TX_WALL?(int)(t-TX_SKY(0))>>17:-1; if (k>=0) whole[k][y*256+x]=whole[k][65536+y*256+(x-1&255)]=v; }
static void mix3(float* o,const float* a,const float* b,float t) { for (int i=0;i<3;i++) o[i]=a[i]+(b[i]-a[i])*t; }
static APART void textures(void) {
	for (int i=0;i<256;i++) { u32 r=0; for (int b=0;b<8;b++) if (i>>b&1) r|=1<<(2*b); tw[i]=r; }
	static const float sky[4][3][3]={{{.165f,.047f,.18f},{.63f,.235f,.314f},{.91f,.63f,.41f}},{{.08f,.03f,.094f},{.353f,.11f,.267f},{.94f,.44f,.376f}},{{.03f,.016f,.04f},{.05f,.02f,.06f},{.09f,.03f,.08f}},{{.02f,.01f,.03f},{.125f,.04f,.14f},{.314f,.07f,.165f}}};
	for (int s=0;s<4;s++) for (int y=0;y<256;y++) for (int x=0;x<256;x++) { float c[3],v=y/255.f; if (v<.55f) mix3(c,sky[s][0],sky[s][1],v/.55f); else mix3(c,sky[s][1],sky[s][2],(v-.55f)/.45f); float n=noise(x/32.f,y/10.f+s*3,8)*.6f+noise(x/8.f,y/4.f,32)*.4f; n=(n-.5f)*.22f*(s==2?.2f:1); float d=(((x^y)&1)-.5f)/40; for (int i=0;i<3;i++) c[i]+=c[i]*n+d*c[i]; put32(TX_SKY(s),x,y,c); }
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) { float n=noise(x/16.f,y/16.f,16)*.5f+noise(x/4.f,y/4.f,64)*.5f,c[3];
		{ float a=noise(x/8.f+3,y/8.f,32),b=noise(x/8.f,y/8.f+7,32),k=fabsf_(a-b); k=(k<.03f?.74f:k<.06f?.86f:.92f)*(.8f+n*.32f); c[0]=k*1.02f; c[1]=k*.58f; c[2]=k*.64f; put32(TX_TONGUE,x,y,c); } /* leather: also tongue and gums */
		{ int j=(y&31)<2||((x+(y>>5)*37)&127)<2; float g=noise(x/40.f+(y>>5)*5,y/2.f,128)*.5f+n*.5f,k=j?.3f:.55f+g*.5f; c[0]=k*.72f; c[1]=k*.46f; c[2]=k*.36f; put32(TX_FLOOR,x,y,c); } /* boards */
		{ int row=y>>4,off=(row&1)*16,j=(y&15)<2||((x+off)&31)<2; float h=hash((x+off)>>5&7,row),k=j?.32f:.6f+h*.3f+n*.25f; c[0]=k*(j?.5f:.72f); c[1]=k*(j?.45f:.34f); c[2]=k*(j?.45f:.30f); put32(TX_WALL,x,y,c); } /* bricks */
		{ float k=.16f+n*.08f; int cx=128,cy[2]={64,176},rr[2]={38,66}; c[0]=k*1.1f; c[1]=k*.8f; c[2]=k*1.1f; for (int q=0;q<2;q++) { float dx=x-cx,dy=y-cy[q],d=fsqrt_(dx*dx+dy*dy)/rr[q]; if (d<1) { float l=d>.9f?.75f:d>.8f?.2f:d>.35f?.30f+.12f*((int)(d*30)&1):d>.3f?.1f:.55f-d; l*=1+.25f*(dx-dy)/rr[q]*.5f; c[0]=l*.95f; c[1]=l*.85f; c[2]=l; } } if (x<5||y<5||x>250||y>250) { c[0]=.42f; c[1]=.32f; c[2]=.38f; } put32(TX_AMP,x,y,c); } }
	/* the cats */
	for (int s=0;s<8;s++) { static u16 pic[256*256]; rs=77; for (int i=0;i<256*256;i++) pic[i]=0; u32 f[3]; for (int k=0;k<3;k++) f[k]=c565(furs[s][k][0]/255.f,furs[s][k][1]/255.f,furs[s][k][2]/255.f);
		for (int y=0;y<128;y++) for (int x=0;x<128;x++) pic[y*256+x]=f[0]; for (int i=0;i<1500;i++) { int x=rnd()&127,y=rnd()&127,l=4+rnd()%7,dx=(int)(rnd()%7)-3; u32 c=f[1+(rnd()&1)]; for (int k=0;k<l;k++) { u16* p=pic+((y+k&127)*256)+((x+dx*k/l)&127); *p=((*p&0xF7DE)>>1)+((c&0xF7DE)>>1); } }
		static const float iris[4][3]={{.31f,.62f,.44f},{.42f,.5f,.66f},{.68f,.46f,.2f},{.78f,.8f,.28f}}; const float* ic=iris[s==1?1:s&3]; for (int y=0;y<64;y++) for (int x=0;x<64;x++) { float a=(x-31.5f)/32,b=(y-31.5f)/32,d=fsqrt_(a*a+b*b),k=.75f+.35f*noise(x*.9f,y*.2f,64),c[3]; if (d>.9f) k*=.4f; for (int i=0;i<3;i++) c[i]=d<.56f?.02f:ic[i]*k*1.1f; if (d>.86f) { c[0]=.62f; c[1]=.2f; c[2]=.2f; } if ((x-41)*(x-41)+(y-25)*(y-25)<22) c[0]=c[1]=c[2]=1; pic[y*256+128+x]=c565(c[0],c[1],c[2]); float g=(x&7)<2||(y&7)<2?.2f:.6f; pic[y*256+192+x]=c565(g*.95f,g,g*1.1f); }
		for (int c=0;c<COLORS;c++) for (int y=0;y<32;y++) for (int x=0;x<32;x++) { float k=.9f+.16f*noise(x/5.f+c*7,y/5.f,64); if (c==EYE) { float r=fabsf_(noise(x/3.f+9,y/6.f,64)-noise(x/3.f,y/6.f+5,64)); if (r<.05f) { pic[(128+y)*256+x]=c565(.80f,.27f,.25f); continue; } } if (c>=WOUND) k=(x+y&3)<1?.3f:(x+y&3)<2?.75f:1.05f; pic[(128+(c>>3)*32+y)*256+(c&7)*32+x]=c565(clay[c][0]/255.f*k,clay[c][1]/255.f*k,clay[c][2]/255.f*k); }
		for (int y=0;y<256;y++) for (int x=0;x<256;x++) put16(TX_SKIN(s),x,y,pic[y*256+x]); }
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) put16(TX_MAP,x,y,colormap[y*256+x]);
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { float a=(x-63.5f)/64,b=(y-63.5f)/64,d=1-fsqrt_(a*a+b*b); if (d<0) d=0; d*=d; int i=d*15.9f; put16(TX_GLOW,x,y,(i<<12)|0xfff); }
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { float u=(x-63.5f)/64,v=(y-63.5f)/64,n=noise(x/6.f,y/6.f,32),e=fabsf_(v)-.62f*(1-u*u*1.1f),k=e<.06f?.45f:e<.2f&&e>.15f?.7f:.86f+n*.2f; put16(TX_LID,x,y,e<0?0x0855:0xf000|(int)(k*13)<<8|(int)(k*7.5f)<<4|(int)(k*8.2f));
		u32 c;float o=u*u+v*v*1.5f,q=fsqrt_(u*u+(v-.12f)*(v-.12f)),w=noise(x/3.f,y/9.f,64); c=o>.86f?0x0423:v<-.12f?0xf000|(int)(5+n*3)<<8|0x43:q<.2f?0xf000:q<.4f?0xf4a7:w>.62f&&q>.5f?0xfd44:0xfeba; if ((x-74)*(x-74)+(y-64)*(y-64)<14) c=0xffff; put16(TX_LITTLE,x,y,c); }
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { float n=noise(x/16.f,y/16.f,8)*.55f+noise(x/8.f,y/8.f+3,16)*.3f+noise(x/4.f+5,y/4.f,32)*.15f; int i=(n-.3f)*26; put16(TX_SMOKE,x,y,((i<0?0:i>15?15:i)<<12)|0xfff); }
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { int g=(y>>4)*8; if (x>63) g+=64; int on=0,gy=y&15; if (g<96&&gy<12) on=font[g+(x>>3&7)][gy]>>(x&7)&1; put16(TX_FONT,x,y,on?0xffff:0x0fff); } }
/* fire, calculated in one step and painted in the next: heat rises, cools and spreads. 64 wide, 128 high */
static u8 heat[130][64]; static int fireside; static u32 firers=5;
static APART void fire(int show_) { static u16 color[256]; if (!show_) { u32 r=firers; for (int x=0;x<64;x++) { r=r*69069+1; int e=x<32?x:63-x; heat[128][x]=heat[129][x]=e<6?0:(r>>24)>90?255:(r>>24); } firers=r;
	for (int y=0;y<128;y++) { const u8* a=heat[y+1],*b=heat[y+2>129?129:y+2]; u8* o=heat[y]; for (int x=1;x<63;x++) { int v=(a[x-1]+a[x]+a[x+1]+b[x])*255>>10; v-=(x&1)+1; o[x]=v<0?0:v; } } return; }
	if (!color[255]) for (int i=0;i<256;i++) { int A=i>>3,R=i*3>>4,G=i>70?(i-70)*3>>5:0,B=i>170?(i-170)>>3:0; if (A>15) A=15; if (R>15) R=15; if (G>15) G=15; if (B>15) B=15; color[i]=A<<12|R<<8|G<<4|B; }
	fireside^=1; volatile u16* t=(volatile u16*)(VR+TX_FIRE+fireside*0x8000); for (int y=0;y<128;y++) for (int x=0;x<64;x+=1) t[tw[y&63]|(tw[x]<<1)|((y>>6)<<12)]=color[heat[y][x]]; }

/* nothing stands still: a picture of 256x256 is bent and laid over itself, the upper half in one step, the lower half in the next. Two pictures at most in a scene */
static int liveside; static u32 step_;
static APART void living(int slot,int from,float T,float drift,float bend) { static int by[128];
#ifdef ELAN
	R(0xFF000038)=0x10; R(0xFF00003C)=0x10; /* Naomi 2: the queues point at the geometry chip, for this picture they go to picture memory */
#endif
 const u16* s=whole[from]; for (int i=0;i<128;i++) by[i]=(int)((fsin(i/64.f+T*.09f)+fsin(i/128.f*5+T*.05f)*.5f)*bend*256);
	int d1=(int)(T*drift),d2=-(int)(T*drift*.6f); int half=(int)(step_&1)*128; vu32* q=(vu32*)(0xE1000000|(TX_LIVE(slot*2+(liveside^1))+half*512)); for (int y=half;y<half+128;y++) { int sx=(int)((fsin(y/64.f+T*.11f)+fsin(y/128.f*3-T*.07f)*.6f)*bend),u=sx+d1&255,w=d2-sx&255; const char* a=(const char*)(s+((u&1)<<16)),*b=(const char*)(s+((w&1)<<16)); u=(u&254)*2; w=(w&254)*2; int sy=y*256; const int* p=by;
		for (int x=0;x<128;x+=8,q+=8) { for (int k=0;k<8;k++) { int m=*p++,v=(sy+m&0xff00)*2,v2=(sy-m&0xff00)*2; q[k]=((*(const u32*)(a+(v|u))&0xF7DEF7DE)>>1)+((*(const u32*)(b+(v2|w))&0xF7DEF7DE)>>1); u=u+4&508; w=w+4&508; } PREF(q); } }
#ifdef ELAN
	R(0xFF000038)=8; R(0xFF00003C)=8;
#endif
}
static u32 live(int slot) { return (1u<<27)|(1u<<26)|(TX_LIVE(slot*2+liveside)>>3); }
